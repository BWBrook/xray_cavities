"""Illustrate a radio-only C-LO composition shift, not a PRAiSE rerun."""

import hashlib
import json
import math
from pathlib import Path

from audit_radio_particle_budget import radio_factors
from plot_radio_literature_overlays import COLORS, cavagnolo_power
from plot_supervisor_radio_power import save_figure, setup_plotting
from radio_luminosity_reference import ASSETS, read_rows, write_rows


INPUT = ASSETS / "cavity_power_radio_literature_2026-12-08/full_loss_tracks.csv"
OUTPUT = ASSETS / "radio_composition_effect_2026-12-16"
CASES = ("C-HI", "C-LO", "G-HI", "G-LO")
SCENARIOS = {
    "original": 1.0,
    "chi_3p4_fixed_B": radio_factors(3.4)["fixed_B_luminosity_factor"],
    "chi_6p8_fixed_B": radio_factors(6.8)["fixed_B_luminosity_factor"],
}
METHODS = (
    ("delivered", "q_true_erg_s", "Measured delivery / true age"),
    ("enthalpy_true_age", "q_true_age_2p5pv_erg_s", "Native 2.5pV / true age"),
    ("enthalpy_buoyant", "q_buoyant_rise_4pv_erg_s", "Native 4pV / buoyant age"),
)


def prepare():
    source = read_rows(INPUT)
    expected = {(case, age) for case in CASES for age in (10, 20, 30, 40, 50)}
    expected.remove(("G-HI", 50))
    keys = [(r["case"], int(r["index"])) for r in source]
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise ValueError("require the 19 retained, boundary-safe case-ages")
    points = []
    for scenario, factor in SCENARIOS.items():
        for original in source:
            applied = factor if original["case"] == "C-LO" else 1.0
            old_lnu = float(original["full_loss_1p4ghz_lnu_w_hz"])
            old_cav = float(original["q_cavagnolo_erg_s"])
            if not math.isclose(cavagnolo_power(old_lnu), old_cav, rel_tol=1e-12):
                raise ValueError("archived radio units and Cavagnolo curve do not agree")
            row = dict(scenario=scenario, case=original["case"],
                       index=int(original["index"]), true_age_myr=float(original["true_age_myr"]),
                       radio_factor=applied, original_lnu_w_hz=old_lnu,
                       illustrative_lnu_w_hz=old_lnu * applied,
                       nu_lnu_erg_s=old_lnu * applied * 1.4e16,
                       cavagnolo_prediction_erg_s=cavagnolo_power(old_lnu * applied))
            for label, key, _ in METHODS:
                row[key] = float(original[key])
                row[label + "_over_cavagnolo"] = row[key] / row["cavagnolo_prediction_erg_s"]
            points.append(row)
    lookup = {(r["scenario"], r["case"], r["index"]): r for r in points}
    slopes = []
    for scenario in SCENARIOS:
        for environment in ("C", "G"):
            for age in (10, 20, 30, 40, 50):
                if environment == "G" and age == 50:
                    continue
                high = lookup[scenario, environment + "-HI", age]
                low = lookup[scenario, environment + "-LO", age]
                dx = math.log10(high["nu_lnu_erg_s"] / low["nu_lnu_erg_s"])
                row = dict(scenario=scenario, environment=environment, index=age)
                for label, key, _ in METHODS:
                    row[label + "_slope"] = math.log10(high[key] / low[key]) / dx
                slopes.append(row)
    return points, slopes


def plot(points):
    plt = setup_plotting()
    from matplotlib.lines import Line2D
    import numpy as np

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 5.5), sharex=True, sharey=True)
    grid = np.linspace(39.5, 43.5, 200)
    reference = [math.log10(cavagnolo_power(10 ** x / 1.4e16)) for x in grid]
    original = [r for r in points if r["scenario"] == "original"]
    for ax, (_, column, title) in zip(axes, METHODS):
        ax.plot(grid, reference, "-.", color="#777777", lw=1.2)
        for case in CASES:
            sample = sorted((r for r in original if r["case"] == case), key=lambda r: r["index"])
            ax.plot([math.log10(r["nu_lnu_erg_s"]) for r in sample],
                    [math.log10(r[column]) for r in sample], color=COLORS[case],
                    marker="o", markersize=4, lw=1.7)
        for scenario, style, marker in (("chi_3p4_fixed_B", "--", "s"),
                                        ("chi_6p8_fixed_B", ":", "D")):
            sample = sorted((r for r in points if r["scenario"] == scenario and r["case"] == "C-LO"),
                            key=lambda r: r["index"])
            ax.plot([math.log10(r["nu_lnu_erg_s"]) for r in sample],
                    [math.log10(r[column]) for r in sample], color=COLORS["C-LO"],
                    ls=style, marker=marker, markersize=4, markerfacecolor="white", lw=1.7)
        at30 = next(r for r in original if r["case"] == "C-LO" and r["index"] == 30)
        x, y = math.log10(at30["nu_lnu_erg_s"]), math.log10(at30[column])
        ax.annotate("", xy=(x + math.log10(SCENARIOS["chi_6p8_fixed_B"]), y),
                    xytext=(x, y), arrowprops=dict(arrowstyle="->", color="#202020", lw=1.1))
        ax.text(x + 0.07, y + 0.14, "30 Myr", fontsize=9)
        ax.set_title(title, pad=11)
        ax.set(xlim=(39.5, 43.5), ylim=(42.1, 47.15), xticks=(40, 41, 42, 43),
               yticks=(42, 43, 44, 45, 46, 47))
        ax.grid(axis="y", alpha=0.20, lw=0.6)
    axes[0].set_ylabel(r"$\log_{10}$ bipolar power (erg s$^{-1}$)")
    axes[1].set_xlabel(r"$\log_{10}$ rest-frame 1.4-GHz $\nu L_\nu$ (erg s$^{-1}$)", labelpad=11)
    fig.suptitle("Composition can dim the radio without changing the inferred mechanical power", fontsize=15, y=0.98)
    fig.text(0.5, 0.916, "C-LO-only, fixed-field normalization illustrations; NOT new PRAiSE spectra. Other cases unchanged.",
             ha="center", fontsize=10)
    handles = [Line2D([], [], color=COLORS[c], marker="o", lw=1.7, label=c + " original") for c in CASES]
    handles.append(Line2D([], [], color="#777777", ls="-.", lw=1.2, label="Cavagnolo mean"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.13), ncol=5, frameon=False, fontsize=10)
    handles = [Line2D([], [], color=COLORS["C-LO"], ls=style, marker=marker,
                      markerfacecolor="white", lw=1.7, label=label)
               for style, marker, label in (("--", "s", "C-LO: L / 4.4 (pressure ratio 3.4)"),
                                            (":", "D", "C-LO: L / 7.8 (thermal energy ratio 3.4)"))]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.075), ncol=2, frameon=False, fontsize=10)
    fig.text(0.5, 0.018, "Native pressure and geometry, tracer > 0.001; G-HI/50 excluded. Fixed-eta field changes require new loss calculations.",
             ha="center", fontsize=9)
    fig.subplots_adjust(left=0.065, right=0.99, bottom=0.28, top=0.84, wspace=0.10)
    save_figure(fig, OUTPUT / "composition_power_radio")
    plt.close(fig)


def build():
    points, slopes = prepare()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_rows(OUTPUT / "illustrative_points.csv", points)
    write_rows(OUTPUT / "paired_slopes.csv", slopes)
    summary = dict(input=str(INPUT.relative_to(ASSETS)), input_sha256=hashlib.sha256(INPUT.read_bytes()).hexdigest(),
                   new_PRAiSE_calculation=False, corrected_case_only="C-LO", gamma_min_unchanged=500,
                   fixed_field_factors=SCENARIOS, powers_unchanged=True,
                   warning="Pressure-ratio and thermal-energy-ratio interpretations are conditional alternatives, not two adopted Croston corrections.",
                   at_30_myr=[r for r in points if r["case"] == "C-LO" and r["index"] == 30],
                   cluster_30_myr_slopes=[r for r in slopes if r["environment"] == "C" and r["index"] == 30])
    (OUTPUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    plot(points)
    print("Wrote illustrative data and figure to " + str(OUTPUT))


if __name__ == "__main__":
    build()
