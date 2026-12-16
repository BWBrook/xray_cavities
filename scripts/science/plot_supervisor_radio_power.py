"""Explain the separate energy, tracer-edge and clock factors in jet-power estimates."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from plot_radio_literature_overlays import COLORS, MARKERS, cavagnolo_power, matched_slopes
from radio_luminosity_reference import ASSETS, read_rows, write_rows


OUTPUT = ASSETS / "supervisor_radio_power_2026-12-16"
INPUTS = {
    "tracks": ASSETS / "cavity_power_radio_literature_2026-12-08/full_loss_tracks.csv",
    "tracer": ASSETS / "lobe_tracer_sweep_2026-12-15/bipolar.csv",
    "pressure": ASSETS / "draft_revision_2026-12-09/pressure/centroid_pressures.csv",
}
CASES = ("C-HI", "C-LO", "G-HI", "G-LO")
CUTS = (1e-4, 1e-3, 1e-2)
METHODS = ("true_age", "sound_crossing", "buoyant_rise", "refill")
METHOD_LABELS = ("True simulation age", "Sound-crossing age", "Buoyant-rise age", "Refill age")
METHOD_COLORS = ("#242424", "#367CB0", "#CA6E23", "#7D569B")


def prepare(inputs=INPUTS):
    tracks = []
    expected = {(case, age) for case in CASES for age in (10, 20, 30, 40, 50)} - {("G-HI", 50)}
    for source in read_rows(inputs["tracks"]):
        row = dict(case=source["case"], index=int(source["index"]), true_age_myr=float(source["true_age_myr"]))
        for key, value in source.items():
            if key.startswith("q_") or key.startswith("full_loss_") or key.startswith("lossless_"):
                row[key] = float(value)
        row["nu_lnu_1p4_erg_s"] = row["full_loss_1p4ghz_lnu_w_hz"] * 1.4e9 * 1e7
        for method in METHODS:
            row["recovered_" + method] = row["q_{}_2p5pv_erg_s".format(method)] / row["q_true_erg_s"]
        if not math.isclose(cavagnolo_power(row["full_loss_1p4ghz_lnu_w_hz"]), row["q_cavagnolo_erg_s"], rel_tol=1e-12):
            raise ValueError("Radio units or Cavagnolo relation do not reproduce the archive")
        tracks.append(row)
    keys = [(row["case"], row["index"]) for row in tracks]
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise ValueError("Expected 19 valid radio epochs, excluding G-HI/50")
    sweep = {}
    for source in read_rows(inputs["tracer"]):
        key = source["case"], int(source["snapshot_index"]), float(source["cut"])
        if key in sweep:
            raise ValueError("Duplicate tracer measurement")
        sweep[key] = source
    for row in tracks:
        for cut, name in zip(CUTS, ("loose", "primary", "strict")):
            source = sweep[row["case"], row["index"], cut]
            if not math.isclose(float(source["age_myr"]), row["true_age_myr"], rel_tol=0, abs_tol=1e-9):
                raise ValueError("Tracer and radio output ages differ")
            fraction = float(source["enthalpy_2p5pv_erg"]) / float(source["delivery_erg"])
            if not math.isclose(fraction, float(source["enthalpy_over_delivery"]), rel_tol=1e-12):
                raise ValueError("Tracer ratio does not reproduce the energy inputs")
            row["true_age_recovery_cut_" + name] = fraction
        if not math.isclose(row["true_age_recovery_cut_primary"], row["recovered_true_age"], rel_tol=1e-10):
            raise ValueError("New tracer sweep does not reproduce the primary enthalpy reference")
        if not (row["true_age_recovery_cut_loose"] >= row["recovered_true_age"] >= row["true_age_recovery_cut_strict"]):
            raise ValueError("A stricter full-cell tracer cut cannot increase the pressure integral")
        for method in METHODS:
            if not math.isclose(row["q_{}_4pv_erg_s".format(method)] / row["q_{}_2p5pv_erg_s".format(method)], 1.6, rel_tol=1e-12):
                raise ValueError("Unexpected enthalpy normalisation")
    pressure = read_rows(inputs["pressure"])
    if len(pressure) != 38 or len({(r["case"], int(r["snapshot_index"]), r["side"]) for r in pressure}) != 38:
        raise ValueError("Expected 38 separate native lobe-side pressure measurements")
    pressure_ranges = {case: [min(float(r["initial_over_lobe_pressure"]) for r in pressure if r["case"] == case),
                              max(float(r["initial_over_lobe_pressure"]) for r in pressure if r["case"] == case)]
                       for case in CASES}
    return tracks, matched_slopes(tracks), pressure_ranges


def setup_plotting():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.titlesize": 12, "axes.labelsize": 11,
                         "axes.spines.top": False, "axes.spines.right": False})
    return plt


def save_figure(fig, target):
    for extension in ("png", "pdf"):
        fig.savefig(str(target) + "." + extension, dpi=190, facecolor="white")


def power_radio(tracks, slopes, output):
    plt = setup_plotting()
    from matplotlib.lines import Line2D
    import numpy as np

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 5.7), sharex=True, sharey=True)
    columns = ("q_true_erg_s", "q_true_age_2p5pv_erg_s", "q_buoyant_rise_2p5pv_erg_s")
    headings = ("Measured energy delivered / true age", "Lobe enthalpy / true age", "Lobe enthalpy / buoyant age")
    lo = min(math.log10(r["nu_lnu_1p4_erg_s"]) for r in tracks) - 0.18
    hi = max(math.log10(r["nu_lnu_1p4_erg_s"]) for r in tracks) + 0.18
    grid = np.linspace(lo, hi, 180)
    reference = [math.log10(cavagnolo_power(10 ** x / (1.4e9 * 1e7))) for x in grid]
    slope_30 = {r["environment"]: r for r in slopes if r["index"] == 30 and r["radio_coordinate"] == "1p4ghz"}
    lookup = {(r["case"], r["index"]): r for r in tracks}
    for ax, column, heading in zip(axes, columns, headings):
        ax.plot(grid, reference, "-.", color="#737373", lw=1.2, zorder=1)
        for case in CASES:
            sample = sorted((r for r in tracks if r["case"] == case), key=lambda r: r["index"])
            x = [math.log10(r["nu_lnu_1p4_erg_s"]) for r in sample]
            ax.plot(x, [math.log10(r[column]) for r in sample], color=COLORS[case], lw=2, zorder=3)
            if column != "q_true_erg_s":
                other = column.replace("2p5pv", "4pv")
                ax.plot(x, [math.log10(r[other]) for r in sample], "--", color=COLORS[case], alpha=0.8, lw=1.3)
            for xx, row in zip(x, sample):
                ax.scatter(xx, math.log10(row[column]), marker=MARKERS[row["index"]],
                           s=62 if row["index"] == 30 else 34, color=COLORS[case],
                           edgecolors="white", linewidths=0.5, zorder=5)
        for environment, color in (("C", "#467F96"), ("G", "#A7774B")):
            pair = [lookup[environment + "-LO", 30], lookup[environment + "-HI", 30]]
            ax.plot([math.log10(r["nu_lnu_1p4_erg_s"]) for r in pair],
                    [math.log10(r[column]) for r in pair], ":", color=color, lw=1.6, zorder=2)
        slope_key = column.replace("q_", "slope_", 1).replace("_erg_s", "")
        text = "30-Myr HI/LO slope\nCluster: {:.3f}\nGroup: {:.3f}".format(
            slope_30["C"][slope_key], slope_30["G"][slope_key])
        ax.text(0.035, 0.96, text, transform=ax.transAxes, va="top", fontsize=10, color="#333333")
        ax.set_title(heading, pad=13)
        ax.set(xlim=(lo, hi), ylim=(41.6, 47.2), yticks=(42, 43, 44, 45, 46, 47))
        ax.grid(axis="y", alpha=0.23, lw=0.6)
        ax.tick_params(labelsize=10)
    axes[0].set_ylabel(r"$\log_{10}$ inferred bipolar power (erg s$^{-1}$)")
    axes[1].set_xlabel(r"$\log_{10}$ full-loss radio luminosity $\nu L_\nu$ at rest 1.4 GHz (erg s$^{-1}$)", labelpad=12)
    fig.suptitle("How enthalpy and the assumed age move the jet-power / radio-luminosity tracks", fontsize=15, y=0.985)
    fig.text(0.5, 0.923, "Same full-loss radio luminosities in every panel; buoyancy uses initial gravity and the frontal drag area.",
             ha="center", fontsize=10)
    handles = [Line2D([], [], color=COLORS[c], lw=2.2, label=c) for c in CASES]
    handles.append(Line2D([], [], color="#737373", ls="-.", lw=1.2, label="Cavagnolo mean (4pV / buoyant age)"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.145), ncol=5, frameon=False, fontsize=10)
    ages = [Line2D([], [], color="#444444", marker=MARKERS[t], ls="none", markersize=6,
                   label="{} Myr".format(t)) for t in (10, 20, 30, 40, 50)]
    fig.legend(handles=ages, loc="lower center", bbox_to_anchor=(0.5, 0.087), ncol=5, frameon=False, fontsize=10)
    styles = [Line2D([], [], color="#444444", ls=s, lw=1.7, label=t) for s, t in
              (("-", "2.5pV"), ("--", "4pV"), (":", "HI/LO comparison at 30 Myr"))]
    fig.legend(handles=styles, loc="lower center", bbox_to_anchor=(0.5, 0.033), ncol=3, frameon=False, fontsize=10)
    fig.text(0.5, 0.009, "Native lobe pressure and geometry; tracer > 0.001. Same radio coordinates in every panel. G-HI/50 excluded.",
             ha="center", fontsize=9)
    fig.subplots_adjust(left=0.067, right=0.99, bottom=0.30, top=0.85, wspace=0.10)
    save_figure(fig, output / "power_radio_tracks")
    plt.close(fig)


def recovery_time(tracks, output):
    plt = setup_plotting()
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    fig, axes = plt.subplots(2, 2, figsize=(11.4, 8.2), sharex=True, sharey=True)
    descriptions = {"C-HI": "Cluster, high power", "C-LO": "Cluster, low power",
                    "G-HI": "Group, high power", "G-LO": "Group, low power"}
    for ax, case in zip(axes.flat, CASES):
        sample = sorted((r for r in tracks if r["case"] == case), key=lambda r: r["index"])
        times = [r["true_age_myr"] for r in sample]
        ax.fill_between(times, [100 * r["true_age_recovery_cut_strict"] for r in sample],
                        [100 * r["true_age_recovery_cut_loose"] for r in sample], color="#777777", alpha=0.20)
        ax.axhline(100, color="#777777", ls=":", lw=1.2)
        for method, color in zip(METHODS, METHOD_COLORS):
            ax.plot(times, [100 * r["recovered_" + method] for r in sample], color=color,
                    lw=2, marker="o", markersize=4)
        ax.set_title(case + "  |  " + descriptions[case], loc="left", color=COLORS[case], pad=9)
        ax.set(xlim=(8, 52), ylim=(0, 120), xticks=(10, 20, 30, 40, 50), yticks=(0, 25, 50, 75, 100))
        ax.grid(axis="y", color="#DADADA", lw=0.6)
    for ax in axes[1]:
        ax.set_xlabel("True simulation age (Myr)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Actual mean jet power recovered (%)")
    handles = [Line2D([], [], color=c, marker="o", lw=2, markersize=4, label=t)
               for c, t in zip(METHOD_COLORS, METHOD_LABELS)]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.071), ncol=4, frameon=False, fontsize=10)
    fig.legend(handles=[Patch(facecolor="#777777", alpha=0.2, label="Tracer-cut range 0.0001-0.01, true age only"),
                        Line2D([], [], color="#777777", ls=":", label="100% = correct power")],
               loc="lower center", bbox_to_anchor=(0.5, 0.034), ncol=2, frameon=False, fontsize=10)
    fig.suptitle("How much of the actual jet power is recovered?", fontsize=16, y=0.985)
    fig.text(0.5, 0.945, "All curves use 2.5pV and native lobe pressure. Clock curves retain the standard tracer cut of 0.001.",
             ha="center", fontsize=11)
    fig.text(0.5, 0.011, "Grey shading is a change of lobe definition, not a statistical error bar. Exact clock changes at other cuts are not plotted.",
             ha="center", fontsize=9)
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.19, top=0.88, hspace=0.27, wspace=0.12)
    save_figure(fig, output / "recovered_power_vs_time")
    plt.close(fig)


def build(output):
    tracks, slopes, pressure = prepare()
    output.mkdir(parents=True, exist_ok=True)
    write_rows(output / "plotted_points.csv", tracks)
    write_rows(output / "matched_slopes.csv", slopes)
    summary = dict(case_ages=len(tracks), radio="Archived full-loss PRAiSE2, rest-frame 1.4 GHz, 45-degree side-on view",
                   input_sha256={name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in INPUTS.items()},
                   pressure_reference="Initial atmospheric pressure at each native side centroid, not the evolved rim pressure",
                   initial_over_native_pressure_ranges=pressure,
                   clocks_at_primary_cut_only=True, primary_cut=0.001,
                   threshold_shading_is_confidence_interval=False,
                   at_30_myr={r["case"]: {key: r[key] for key in r if key.startswith("recovered_")}
                              for r in tracks if r["index"] == 30})
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    power_radio(tracks, slopes, output)
    recovery_time(tracks, output)
    print("Wrote two figures and plotted data to " + str(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    build(parser.parse_args().output)
