"""Approximate X-ray/radio matching without using measured cavity powers as truth."""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import re

import numpy as np

from buoyant_gravity_bias import INPUTS as AGE_INPUTS, literature_sources
from plot_radio_literature_overlays import cavagnolo_power, convert_lnu, positive, willott_power
from radio_luminosity_reference import ASSETS, read_rows, write_rows


OUTPUT = ASSETS / "source_simulation_matching_2026-12-08"
INPUTS = OUTPUT / "literature_inputs.json"
CATALOGUE = OUTPUT / "mcxc_input_rows.csv"
MPC_CM = 3.085677581491367e24
H0, OMEGA_M = 70.0, 0.3


def expansion(z):
    z = float(z)
    if not math.isfinite(z) or z < 0:
        raise ValueError("Redshift must be finite and nonnegative")
    return math.sqrt(OMEGA_M * (1 + z) ** 3 + 1 - OMEGA_M)


def luminosity_distance(z):
    z = float(z)
    expansion(z)
    nodes, weights = np.polynomial.legendre.leggauss(64)
    integral = z / 2 * sum(weight / expansion(z * (node + 1) / 2) for node, weight in zip(nodes, weights))
    return (1 + z) * 299792.458 / H0 * integral


def radio_lnu_from_flux(flux_jy, z, alpha):
    distance = luminosity_distance(z) * MPC_CM
    return 4 * math.pi * distance ** 2 * positive(flux_jy, "flux") * 1e-23 * (1 + z) ** (alpha - 1) / 1e7


def mass_from_lx(lx, z):
    """Invert the REXCESS mean L500(M500) relation, not a posterior mass estimator."""
    scaled = positive(lx, "L500") / 1e44 * expansion(z) ** (-7 / 3)
    return 3e14 * (scaled / 10 ** 0.274) ** (1 / 1.64)


def lovisari_all_mass(lx, z):
    if z > 0.1:
        return ""
    return 5e13 * (positive(lx, "L500") / (1e43 * 10 ** -0.12)) ** (1 / 1.39)


def nearest(value, anchors):
    value = positive(value, "matching coordinate")
    return min(anchors, key=lambda label: abs(math.log10(value / anchors[label])))


def environment(m500, config, conversion=None):
    conversion = config["assumed_m500_to_reference_halo_mass"] if conversion is None else conversion
    return nearest(m500, {label: mass * conversion for label, mass in config["halo_reference_mass_msun"].items()})


def power_class(power, config):
    return nearest(power, config["bipolar_kinetic_reference_power_erg_s"])


def extract_mcxc(path, config, output):
    raw = path.read_bytes()
    payload = gzip.decompress(raw).decode("utf-8")
    fields = re.search(r"^line\[1\] = (.+)$", payload, re.MULTILINE).group(1).split()
    body = payload.split("<DATA>\n", 1)[1].split("<END>", 1)[0]
    rows = list(csv.DictReader(io.StringIO(body), fieldnames=fields, delimiter="|"))
    rows = [row for row in rows if row["name"] and not row["name"].startswith("<")]
    if len(rows) != 1743 or len({row["name"] for row in rows}) != 1743:
        raise ValueError("Unexpected or duplicate MCXC records")
    wanted = {row[-1] for row in config["b08"] + config["c10"] if row[-1]}
    wanted.update(row[0] for row in config["parent_halo_bindings"].values())
    keep = ("name", "alt_name", "other_names", "ra", "dec", "redshift", "lx_500", "mass_500", "radius_500", "notes")
    selected = [{key: row[key] for key in keep} for row in rows if row["name"] in wanted]
    if {row["name"] for row in selected} != wanted:
        raise ValueError("An explicitly bound MCXC halo is missing")
    output.mkdir(parents=True, exist_ok=True)
    write_rows(output / "mcxc_input_rows.csv", sorted(selected, key=lambda row: row["name"]))
    receipt = dict(url=config["source_urls"]["MCXC_download"], full_download_sha256=hashlib.sha256(raw).hexdigest(),
                   full_catalogue_rows=len(rows), retained_distinct_halos=len(selected),
                   association_method="Explicit inspected catalogue IDs; shared-parent associations labelled separately")
    (output / "mcxc_download_receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")


def measurements(config):
    parent = {row[0]: dict(zip(config["b08_columns"], row)) for row in config["b08"]}
    added = {row[0]: dict(zip(config["c10_columns"], row)) for row in config["c10"]}
    source_audit = literature_sources(json.loads(AGE_INPUTS.read_text()))
    catalogue = {row["name"]: row for row in read_rows(CATALOGUE)}
    mass_anchors = [value * config["assumed_m500_to_reference_halo_mass"] for value in config["halo_reference_mass_msun"].values()]
    power_anchors = list(config["bipolar_kinetic_reference_power_erg_s"].values())
    result, mass_scenarios, radio_scenarios = [], [], []
    for source in source_audit:
        name = source["source"]
        b08, c10 = parent.get(name), added.get(name)
        if c10:
            p1400 = c10["p1400_1e39erg_s"] * 1e39
            lnu = p1400 / (1.4e9 * 1e7)
            radio_origin = "C10 Table 1 nu Lnu; updated M84 used once"
            input_z = b08["redshift"] if b08 else c10["distance_mpc"] * H0 / 299792.458
        else:
            input_z = b08["redshift"]
            flux = b08["total_s1400_jy"]
            if flux is None:
                flux = b08["total_s327_jy"] * (1400 / 327) ** (-b08["alpha"])
            lnu = radio_lnu_from_flux(flux, input_z, b08["alpha"])
            p1400 = lnu * 1e7 * 1.4e9
            radio_origin = ("B08 Table 1 total S1.4, z, alpha" if b08["total_s1400_jy"] is not None
                            else "B08 S327 and alpha extrapolated to 1.4 GHz")
        mcxc_id = c10["mcxc_id"] if c10 else b08["mcxc_id"]
        host_note = ""
        if not mcxc_id and name in config["parent_halo_bindings"]:
            mcxc_id, host_note = config["parent_halo_bindings"][name]
        matched = catalogue.get(mcxc_id)
        mass, lx, alternate_mass, env, catalogue_mass, halo_z = "", "", "", "", "", input_z
        candidates = []
        if matched:
            lx, halo_z = positive(matched["lx_500"], "catalogue L500"), float(matched["redshift"])
            mass, catalogue_mass = mass_from_lx(lx, halo_z), positive(matched["mass_500"], "catalogue mass")
            alternate_mass = lovisari_all_mass(lx, halo_z)
            env = environment(mass, config)
            for calibration, value in (("REXCESS", mass), ("Lovisari15_all_lowz", alternate_mass)):
                if value == "":
                    continue
                for conversion in config["mass_conversion_scenarios"]:
                    choice = environment(value, config, conversion)
                    candidates.append(value)
                    mass_scenarios.append(dict(source=name, input_status="catalogue_parent" if host_note else "catalogue_direct",
                                               calibration=calibration, lx_unit_assumption="not_needed", core_to_total=1,
                                               soft_band_factor=1, reference_m500_fraction=conversion,
                                               lx500_erg_s=lx, m500_msun=value, environment=choice))
        else:
            # These are explicit what-if calculations, not a correction claimed for the printed unit.
            for unit, aperture, band in itertools.product(config["c10_lx_fallback_scenarios"],
                                                        config["core_to_total_scenarios"], config["soft_band_conversion_scenarios"]):
                trial_lx = c10["lx_raw"] * unit * aperture * band
                trial_mass = mass_from_lx(trial_lx, input_z)
                candidates.append(trial_mass)
                mass_scenarios.append(dict(source=name, input_status="conditional_unit_and_aperture",
                                           calibration="REXCESS", lx_unit_assumption=unit, core_to_total=aperture,
                                           soft_band_factor=band, reference_m500_fraction=config["assumed_m500_to_reference_halo_mass"],
                                           lx500_erg_s=trial_lx, m500_msun=trial_mass, environment=environment(trial_mass, config)))
        choices = sorted({row["environment"] for row in mass_scenarios if row["source"] == name})
        record = dict(source=name, cohort="C10_table" if c10 else "B08_parent", parent_member=b08 is not None,
                      sigma_provenance=source["sigma_status"], c10_fm=source["c10_fm"],
                      c10_poorly_confined=source["c10_poorly_confined"], radio_provenance=radio_origin,
                      radio_upper_limit=name in config["c10_p1400_upper_limits"], p1400_nu_lnu_erg_s=p1400,
                      lnu1400_w_hz=lnu, mcxc_id=mcxc_id or "", halo_association=host_note,
                      xray_input_status=("catalogue_parent" if host_note else "catalogue_direct") if matched else "conditional_unit_and_aperture",
                      lx500_01_24_kev_erg_s=lx, halo_redshift=halo_z if matched else "",
                      m500_rexcess_msun=mass, mcxc_catalogue_m500_msun=catalogue_mass,
                      m500_lovisari_all_lowz_msun=alternate_mass,
                      virial_scale_mass_proxy_msun=mass / config["assumed_m500_to_reference_halo_mass"] if mass != "" else "",
                      environment_primary=env, environment_sensitivity_options="|".join(choices),
                      conditional_m500_min_msun=min(candidates) if not matched else "",
                      conditional_m500_max_msun=max(candidates) if not matched else "",
                      raw_c10_lx=c10["lx_raw"] if c10 else "",
                      r06_core_bolometric_lx_erg_s=b08["r06_core_lx_bol_1e42erg_s"] * 1e42 if b08 else "",
                      mass_below_1e13_scaling_extrapolation=mass < 1e13 if mass != "" else min(candidates) < 1e13,
                      outside_simulation_mass_bracket=(not (min(mass_anchors) <= mass <= max(mass_anchors))) if mass != "" else "",
                      q_cavagnolo_erg_s=cavagnolo_power(lnu))
        if c10 and name in config["c10_p200_400_nu_lnu_1e39erg_s"]:
            low_power = config["c10_p200_400_nu_lnu_1e39erg_s"][name] * 1e39
            low_frequency, low_lnu = 300e6, low_power / (300e6 * 1e7)
            frequency_trials = (200e6, 300e6, 400e6)
            low_origin = "C10 nu Lnu in 200-400 MHz, fiducial 300 MHz; frequency endpoints tested"
        elif b08 and not c10:
            low_frequency = 327e6
            low_lnu = radio_lnu_from_flux(b08["total_s327_jy"], input_z, b08["alpha"])
            frequency_trials = (low_frequency,)
            low_origin = "B08 Table 1 measured total S327"
        else:
            low_frequency, low_lnu, frequency_trials = 1.4e9, lnu, (1.4e9,)
            low_origin = "No low-frequency value in C10; extrapolate its 1.4-GHz measurement"
        record["willott_radio_origin"] = low_origin
        record["willott_reference_frequency_hz"] = low_frequency
        record["willott_reference_lnu_w_hz"] = low_lnu
        record["willott_is_upper_limit"] = record["radio_upper_limit"] and low_frequency == 1.4e9
        record["q_willott_from1p4_f10_erg_s"] = willott_power(convert_lnu(lnu, 1.4e9, 151e6, 0.8), 10)
        for factor in (1, 10, 20):
            record["q_willott_f{}_erg_s".format(factor)] = willott_power(convert_lnu(low_lnu, low_frequency, 151e6, 0.8), factor)
            for alpha in (0.6, 0.8, 1.0):
                for frequency in frequency_trials:
                    trial_lnu = low_lnu * low_frequency / frequency if c10 and len(frequency_trials) == 3 else low_lnu
                    power = willott_power(convert_lnu(trial_lnu, frequency, 151e6, alpha), factor)
                    radio_scenarios.append(dict(source=name, method="Willott", f_factor=factor, alpha=alpha,
                                                reference_frequency_hz=frequency, q_erg_s=power, power_class=power_class(power, config)))
        for method in ("cavagnolo", "willott_f1", "willott_f10", "willott_f20", "willott_from1p4_f10"):
            power = record["q_" + method + "_erg_s"]
            label = power_class(power, config)
            record["power_class_" + method] = label
            record["closest_case_" + method] = env + "-" + label if env else ""
            record["conditional_cases_" + method] = "|".join(choice + "-" + label for choice in choices) if not matched else ""
            record["outside_power_bracket_" + method] = not (min(power_anchors) <= power <= max(power_anchors))
        result.append(record)
    if len(result) != 44 or len({row["source"] for row in result}) != 44:
        raise ValueError("Matching must retain all 44 unique named sources")
    return result, mass_scenarios, radio_scenarios


def counts(rows):
    result = []
    for cohort, sample in (("all", rows), ("parent24", [row for row in rows if row["parent_member"]]),
                           ("added20", [row for row in rows if not row["parent_member"]])):
        for method in ("cavagnolo", "willott_f1", "willott_f10", "willott_f20", "willott_from1p4_f10"):
            for status in ("catalogue_direct", "catalogue_parent", "conditional_unit_and_aperture"):
                selected = [row for row in sample if row["xray_input_status"] == status]
                tally = Counter(row["closest_case_" + method] or "unassigned_mass" for row in selected)
                for case in ("C-LO", "C-HI", "G-LO", "G-HI", "unassigned_mass"):
                    result.append(dict(cohort=cohort, method=method, xray_input_status=status,
                                       closest_case=case, sources=tally[case]))
    return result


def source_table(rows, config, target):
    lookup = {row["source"]: row for row in rows}
    lines = ["# Approximate source-to-simulation matches", "",
             "Mass is M500, not virial mass. Powers are total/bipolar and inferred from radio, not measured cavity powers.",
             "C/G are nearest simulation atmospheres, not a universal group/cluster division.",
             "H marks a shared parent-halo proxy rather than a mass measurement of the galaxy corona.",
             "Conditional ranges use unconfirmed X-ray unit and aperture scenarios, not confidence limits; no preferred mass is assigned.", "",
             "| Source | L500 (1e43 erg/s) | M500 (1e14 solar masses) | Q Cavagnolo (1e44 erg/s) | Q Willott f=10 (1e44 erg/s) | Closest: Cavagnolo / Willott |",
             "| --- | ---: | ---: | ---: | ---: | --- |"]
    order = [row[0] for row in config["b08"]] + [row[0] for row in config["c10"] if row[0] != "M84"]
    for name in order:
        row = lookup[name]
        label = name + (" (H)" if row["halo_association"] else "")
        if row["m500_rexcess_msun"] == "":
            lx = "unconfirmed input"
            mass = "{:.2g}-{:.2g} conditional".format(row["conditional_m500_min_msun"] / 1e14,
                                                      row["conditional_m500_max_msun"] / 1e14)
            left, right = (row["conditional_cases_" + method].replace("|", " or ") + " (conditional)"
                           for method in ("cavagnolo", "willott_f10"))
        else:
            lx, mass = "{:.3g}".format(row["lx500_01_24_kev_erg_s"] / 1e43), "{:.3g}".format(row["m500_rexcess_msun"] / 1e14)
            left, right = (row["closest_case_" + method] for method in ("cavagnolo", "willott_f10"))
        cav = ("<" if row["radio_upper_limit"] else "") + "{:.3g}".format(row["q_cavagnolo_erg_s"] / 1e44)
        willott = ("<" if row["willott_is_upper_limit"] else "") + "{:.3g}".format(row["q_willott_f10_erg_s"] / 1e44)
        lines.append("| {} | {} | {} | {} | {} | {} / {} |".format(label, lx, mass, cav, willott, left, right))
    lines += ["", "Willott uses the lowest-frequency published input where available, extrapolated to 151 MHz with alpha = 0.8.",
              "C10 200-400 MHz values use 300 MHz as the fiducial reference; the endpoints are tested separately.",
              "The accompanying CSV retains catalogue IDs, alternative mass/power calibrations, flags and input provenance.", ""]
    target.write_text("\n".join(lines))


def plot(rows, config, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig, axes = plt.subplots(1, 2, figsize=(12, 6), sharex=True, sharey=True)
    reference = {label: value * config["assumed_m500_to_reference_halo_mass"]
                 for label, value in config["halo_reference_mass_msun"].items()}
    mass_mid = math.sqrt(reference["C"] * reference["G"])
    power_mid = math.sqrt(config["bipolar_kinetic_reference_power_erg_s"]["HI"] * config["bipolar_kinetic_reference_power_erg_s"]["LO"])
    for ax, method, title in zip(axes, ("cavagnolo", "willott_f10"), ("Cavagnolo: observed 1.4 GHz", "Willott: lowest-frequency data, f = 10")):
        ax.axvline(mass_mid, color="#777777", ls=":", lw=1)
        ax.axhline(power_mid, color="#777777", ls=":", lw=1)
        for row in rows:
            color = "#205f8d" if row["parent_member"] else "#b55324"
            power = row["q_" + method + "_erg_s"]
            mass = row["m500_rexcess_msun"]
            if mass == "":
                lower, upper = row["conditional_m500_min_msun"], row["conditional_m500_max_msun"]
                mass = math.sqrt(lower * upper)
                ax.plot((lower, upper), (power, power), color=color, alpha=0.35, lw=1)
                ax.scatter(mass, power, marker="o", facecolors="none", edgecolors=color, s=28, zorder=3)
            else:
                ax.scatter(mass, power, marker="s" if row["xray_input_status"] == "catalogue_parent" else "o",
                           color=color, s=25, alpha=0.85, zorder=3)
            if (row["radio_upper_limit"] if method == "cavagnolo" else row["willott_is_upper_limit"]):
                ax.annotate("", (mass, power / 2.5), (mass, power), arrowprops=dict(arrowstyle="->", color=color))
        for env, mass in reference.items():
            for label, power in config["bipolar_kinetic_reference_power_erg_s"].items():
                ax.scatter(mass, power, color="#111111", marker="*", s=150, zorder=5)
                ax.annotate(env + "-" + label, (mass, power), xytext=(6, 7), textcoords="offset points", fontsize=9)
        for name in ("Cygnus A", "Hydra A", "MS 0735.6+7421", "NGC 5044"):
            row = next(row for row in rows if row["source"] == name)
            ax.annotate(name, (row["m500_rexcess_msun"], row["q_" + method + "_erg_s"]),
                        xytext=(5, -10 if name == "Hydra A" else 5), textcoords="offset points", fontsize=7)
        ax.set_title(title)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(2e11, 2e15)
        ax.set_ylim(2e39, 2e47)
        ax.set_xlabel("Approximate M500 from X-ray luminosity (solar masses)")
        ax.grid(alpha=0.18)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    axes[0].set_ylabel("Radio-inferred total jet power (erg/s)")
    handles = [Line2D([], [], color="#205f8d", marker="o", ls="", label="24 B08 parents"),
               Line2D([], [], color="#b55324", marker="o", ls="", label="20 added unique sources"),
               Line2D([], [], color="#555555", marker="s", ls="", label="Shared parent halo"),
               Line2D([], [], color="#555555", marker="o", markerfacecolor="none", ls="", label="Conditional mass range"),
               Line2D([], [], color="#111111", marker="*", ls="", markersize=10, label="Simulation anchors")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9, bbox_to_anchor=(0.5, 0.005))
    fig.suptitle("Nearest simulation in log mass and log power; not an independent jet-power measurement", fontsize=12)
    fig.text(0.5, 0.10, "Simulation M500 = 0.7 Mhalo is an explicit approximation. Open horizontal ranges are unit/aperture scenarios, not error bars.",
             ha="center", fontsize=8)
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.23, top=0.88, wspace=0.10)
    fig.savefig(str(target) + ".png", dpi=170, bbox_inches="tight")
    fig.savefig(str(target) + ".pdf", bbox_inches="tight")
    plt.close(fig)


def build(output, mcxc=None):
    config = json.loads(INPUTS.read_text())
    if mcxc is not None:
        extract_mcxc(mcxc, config, OUTPUT)
    rows, mass_scenarios, radio_scenarios = measurements(config)
    output.mkdir(parents=True, exist_ok=True)
    for name, values in (("source_matches.csv", rows), ("halo_mass_sensitivity.csv", mass_scenarios),
                         ("radio_power_sensitivity.csv", radio_scenarios), ("case_counts.csv", counts(rows))):
        write_rows(output / name, values)
    source_table(rows, config, output / "source_matches.md")
    summary = dict(sources=len(rows), xray_input_status_counts=dict(Counter(row["xray_input_status"] for row in rows)),
                   assumed_simulation_m500_msun={label: mass * config["assumed_m500_to_reference_halo_mass"]
                                                for label, mass in config["halo_reference_mass_msun"].items()},
                   nearest_mass_divider_m500_msun=math.sqrt(config["halo_reference_mass_msun"]["C"] * config["halo_reference_mass_msun"]["G"]) * config["assumed_m500_to_reference_halo_mass"],
                   nearest_power_divider_erg_s=math.sqrt(config["bipolar_kinetic_reference_power_erg_s"]["HI"] * config["bipolar_kinetic_reference_power_erg_s"]["LO"]),
                   input_sha256={str(path.relative_to(ASSETS)):
                       hashlib.sha256(path.read_bytes()).hexdigest() for path in (INPUTS, CATALOGUE, AGE_INPUTS)},
                   scope="Descriptive proxy classification; unconfirmed X-ray units yield conditional ranges, not measured masses; no true ages assigned")
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    plot(rows, config, output / "source_mass_power_matching")
    print(json.dumps(summary["xray_input_status_counts"], sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--mcxc", type=Path, help="Import the original HEASARC gzip download; later replays use the archived matched rows")
    args = parser.parse_args()
    build(args.output, args.mcxc)
