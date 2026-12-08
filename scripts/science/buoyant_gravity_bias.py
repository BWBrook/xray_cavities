"""Separate gravity-proxy and buoyant-clock biases on fixed native lobe geometry."""

import argparse
from collections import Counter, defaultdict
import copy
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np

from radio_luminosity_reference import ASSETS, read_rows, write_rows


OUTPUT = ASSETS / "buoyant_gravity_bias_2026-12-08"
INPUTS = OUTPUT / "literature_inputs.json"
NATIVE = ASSETS / "native_clocks_2026-11-28"
RADIO = ASSETS / "cavity_power_radio_literature_2026-12-08"
KPC_CM = 3.085677581491367e21
MYR_S = 31557600000000.0
DRAG = 0.75
CASES = ("C-HI", "C-LO", "G-HI", "G-LO")
COLORS = {"C-HI": "#1d5a90", "C-LO": "#008275", "G-HI": "#c25a22", "G-LO": "#96518a"}
STATUSES = ("measured_parent", "assumed_parent", "scaled_sound", "undocumented")


def positive(value):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("A finite positive physical quantity is required")
    return value


def sigma_equivalent(radius, gravity):
    return math.sqrt(positive(radius) * KPC_CM * positive(gravity) / 2) / 1e5


def stellar_gravity(radius, sigma):
    return 2 * (positive(sigma) * 1e5) ** 2 / (positive(radius) * KPC_CM)


def buoyant_time(radius, volume, area, gravity):
    speed = math.sqrt(2 * positive(gravity) * positive(volume) * KPC_CM / (DRAG * positive(area)))
    return positive(radius) * KPC_CM / speed / MYR_S


def harmonic_age(energies, ages):
    if len(energies) != len(ages) or not energies:
        raise ValueError("Matched nonempty side arrays are required")
    return sum(positive(h) for h in energies) / sum(positive(h) / positive(t) for h, t in zip(energies, ages))


def describe(values):
    values = [positive(value) for value in values]
    if not values:
        raise ValueError("A nonempty sample is required")
    logs = np.log10(values)
    return dict(count=len(values), median_ratio=float(np.median(values)),
                min_ratio=min(values), max_ratio=max(values),
                p16_ratio=float(np.percentile(values, 16)), p84_ratio=float(np.percentile(values, 84)),
                median_log10_ratio=float(np.median(logs)), std_log10_ratio=float(np.std(logs)))


def literature_sources(data):
    parent = data["parent_sources"]
    added = data["c10_new_sources"]
    if len(parent) != 24 or len({row["source"] for row in parent}) != 24:
        raise ValueError("Expected the 24 named B08 sources")
    if len(added) != 21 or len({row["source"] for row in added}) != 21:
        raise ValueError("Expected the 21 C10 table entries")
    new = {row["source"]: row for row in added}
    results = []
    for row in parent + [row for row in added if row["source"] not in {r["source"] for r in parent}]:
        name = row["source"]
        is_parent = "cavities" in row
        extra = new.get(name)
        sigma, error = "", ""
        if is_parent:
            measured = row["sigma_km_s"] is not None
            status = "measured_parent" if measured else "assumed_parent"
            sigma = positive(row["sigma_km_s"] if measured else data["assumed_parent_sigma_km_s"])
            error = positive(row["sigma_error_km_s"]) if measured else ""
            origin = "Rafferty 2006 Table 1 and its default-dispersion footnote"
        elif extra["poorly_confined"]:
            status, origin = "scaled_sound", "Cavagnolo 2010 section 4.3: v = 0.65 cs"
        else:
            status, origin = "undocumented", "Cavagnolo 2010 cites unpublished gE input analyses"
        results.append(dict(source=name, alias=extra.get("alias", "") if extra else "",
                            in_b08_parent=is_parent, in_c10_table=extra is not None,
                            sigma_status=status, sigma_input_km_s=sigma, sigma_error_km_s=error,
                            input_provenance=origin, c10_fm=extra["fm"] if extra else "",
                            c10_poorly_confined=extra["poorly_confined"] if extra else "",
                            c10_new_fit_excluded=(extra["poorly_confined"] or extra["fm"] == "C") if extra else "",
                            c10_table_pcav_1e42_erg_s=positive(extra["pcav_1e42_erg_s"]) if extra else "",
                            c10_updated_sigma_confirmed=False,
                            observed_true_age_myr=""))
    results.sort(key=lambda row: (STATUSES.index(row["sigma_status"]), row["source"]))
    if len(results) != 44:
        raise ValueError("The union must deduplicate M84 / NGC 4374")
    return results


def tracer_sky_areas():
    path = ASSETS / "heldout_xray_2026-11-24/scores.csv.gz"
    with gzip.open(str(path), "rt", newline="") as stream:
        import csv
        rows = list(csv.DictReader(stream))
    areas = {}
    for row in rows:
        if row["kind"] != "science" or row["primary"] != "True":
            continue
        key = (row["case"], int(row["snapshot_index"]), row["hemisphere"], int(row["view_deg"]))
        value = positive(row["truth_area_kpc2"])
        if key in areas and not math.isclose(areas[key], value, rel_tol=1e-12):
            raise ValueError("Inconsistent full tracer footprint across scoring arms")
        areas[key] = value
    for row in read_rows(ASSETS / "ghi20_peak_ellipse_development_2026-12-07/side_scores.csv"):
        key = ("G-HI", 20, row["hemisphere"], int(row["azimuth_deg"]))
        value = positive(row["truth_area_kpc2"])
        if key in areas and not math.isclose(areas[key], value, rel_tol=1e-12):
            raise ValueError("The pilot footprint differs between ellipse arms")
        areas[key] = value
    return areas


def native_sides():
    rows = read_rows(NATIVE / "side_clocks.csv")
    expected = {(case, index, side) for case in CASES for index in (10, 20, 30, 40, 50)
                if (case, index) != ("G-HI", 50) for side in ("negative_z", "positive_z")}
    keys = [(row["case"], int(row["snapshot_index"]), row["side"]) for row in rows]
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise ValueError("Native sides must cover the retained 19 case-ages exactly")
    output = []
    sky = tracer_sky_areas()
    expected_sky = {key + (view,) for key in expected for view in (0, 45, 90)}
    if set(sky) != expected_sky:
        raise ValueError("Tracer sky areas must cover the retained 38 sides in all three views")
    for row in rows:
        radius, volume, area, gravity, true_age = [positive(row[key]) for key in
            ("centroid_radius_kpc", "volume_kpc3", "axial_max_section_kpc2", "gravity_cm_s2", "true_age_myr")]
        native = buoyant_time(radius, volume, area, gravity)
        if not math.isclose(native, float(row["buoyant_rise_myr"]), rel_tol=1e-12):
            raise ValueError("Independent buoyant calculation does not reproduce the native clock")
        sigma = sigma_equivalent(radius, gravity)
        entry = dict(case=row["case"], index=int(row["snapshot_index"]), side=row["side"],
                     true_age_myr=true_age, centroid_radius_kpc=radius, volume_kpc3=volume,
                     drag_area_kpc2=area, gravity_cm_s2=gravity, sigma_equivalent_km_s=sigma,
                     enthalpy_erg=positive(row["enthalpy_2p5pv_erg"]),
                     sound_speed_km_s=positive(row["sound_speed_km_s"]),
                     native_buoyant_myr=native, native_age_over_true=native / true_age,
                     sigma_required_for_true_age_km_s=sigma * native / true_age)
        for assumed in (280, 295):
            age = buoyant_time(radius, volume, area, stellar_gravity(radius, assumed))
            if not math.isclose(age / native, sigma / assumed, rel_tol=1e-12):
                raise ValueError("The analytic gravity-bias identity failed")
            entry["sigma{}_buoyant_myr".format(assumed)] = age
            entry["sigma{}_age_over_true".format(assumed)] = age / true_age
        entry["scaled_sound_myr"] = radius * KPC_CM / (0.65 * entry["sound_speed_km_s"] * 1e5) / MYR_S
        if not math.isclose(entry["scaled_sound_myr"], float(row["sound_crossing_myr"]) / 0.65, rel_tol=1e-12):
            raise ValueError("The scaled-sound prescription must reproduce the archived sound clock / 0.65")
        for view in (0, 45, 90):
            sky_area = sky[entry["case"], entry["index"], entry["side"], view]
            entry["sky_area_{}deg_kpc2".format(view)] = sky_area
        geometry_factor = math.sqrt(entry["sky_area_0deg_kpc2"] / area)
        entry["sky0_to_frontal_age_factor"] = geometry_factor
        entry["native_sky_buoyant_myr"] = native * geometry_factor
        entry["sigma295_sky_buoyant_myr"] = entry["sigma295_buoyant_myr"] * geometry_factor
        output.append(entry)
    return output


def source_side_predictions(sides, sources):
    output = []
    for source in sources:
        for side in sides:
            status = source["sigma_status"]
            estimate, gravity, fractional_error = "", "", ""
            if status in ("measured_parent", "assumed_parent"):
                gravity = stellar_gravity(side["centroid_radius_kpc"], source["sigma_input_km_s"])
                estimate = buoyant_time(side["centroid_radius_kpc"], side["volume_kpc3"],
                                        side["drag_area_kpc2"], gravity)
                if source["sigma_error_km_s"] != "":
                    fractional_error = source["sigma_error_km_s"] / source["sigma_input_km_s"]
            elif status == "scaled_sound":
                estimate = side["scaled_sound_myr"]
            sky_estimate = (estimate * side["sky0_to_frontal_age_factor"] if status in
                            ("measured_parent", "assumed_parent") else estimate)
            output.append(dict(source=source["source"], sigma_status=status,
                               sigma_input_km_s=source["sigma_input_km_s"],
                               case=side["case"], index=side["index"], side=side["side"],
                               true_age_myr=side["true_age_myr"],
                               native_buoyant_myr=side["native_buoyant_myr"],
                               proxy_gravity_cm_s2=gravity, proxy_age_myr=estimate,
                               proxy_age_over_native=estimate / side["native_buoyant_myr"] if estimate != "" else "",
                               proxy_age_over_true=estimate / side["true_age_myr"] if estimate != "" else "",
                               sky_area_proxy_age_myr=sky_estimate,
                               sky_area_proxy_over_true=sky_estimate / side["true_age_myr"] if sky_estimate != "" else "",
                               sigma_only_fractional_age_uncertainty=fractional_error))
    return output


def aggregate(sides, predictions):
    grouped = defaultdict(list)
    for row in sides:
        grouped[row["case"], row["index"]].append(row)
    prediction_lookup = {(row["source"], row["case"], row["index"], row["side"]): row for row in predictions}
    epochs, source_epochs = [], []
    for (case, index), pair in grouped.items():
        if len(pair) != 2:
            raise ValueError("Bipolar aggregation requires both sides")
        energy = [row["enthalpy_erg"] for row in pair]
        true_age = pair[0]["true_age_myr"]
        record = dict(case=case, index=index, true_age_myr=true_age,
                      sigma_equivalent_min_km_s=min(row["sigma_equivalent_km_s"] for row in pair),
                      sigma_equivalent_max_km_s=max(row["sigma_equivalent_km_s"] for row in pair))
        for method in ("native", "sigma280", "sigma295", "scaled_sound", "native_sky", "sigma295_sky"):
            key = "scaled_sound_myr" if method == "scaled_sound" else method + "_buoyant_myr"
            age = harmonic_age(energy, [row[key] for row in pair])
            record[method + "_effective_myr"] = age
            record[method + "_over_true"] = age / true_age
        epochs.append(record)
        source_names = sorted({row["source"] for row in predictions})
        for source in source_names:
            estimate = [prediction_lookup[source, case, index, row["side"]] for row in pair]
            missing = any(row["proxy_age_myr"] == "" for row in estimate)
            age = "" if missing else harmonic_age(energy, [row["proxy_age_myr"] for row in estimate])
            sky_age = "" if missing else harmonic_age(energy, [row["sky_area_proxy_age_myr"] for row in estimate])
            source_epochs.append(dict(source=source, sigma_status=estimate[0]["sigma_status"],
                                      sigma_input_km_s=estimate[0]["sigma_input_km_s"],
                                      case=case, index=index, true_age_myr=true_age,
                                      proxy_effective_myr=age,
                                      age_over_true=age / true_age if age != "" else "",
                                      sky_area_effective_myr=sky_age,
                                      sky_area_over_true=sky_age / true_age if sky_age != "" else "",
                                      native_effective_myr=record["native_effective_myr"],
                                      proxy_over_native=age / record["native_effective_myr"] if age != "" else ""))
    published = {(row["case"], int(row["snapshot_index"])): row for row in read_rows(NATIVE / "bipolar_powers.csv")
                 if row["clock"] == "buoyant_rise"}
    for row in epochs:
        if not math.isclose(row["native_effective_myr"], float(published[row["case"], row["index"]]["effective_age_myr"]),
                            rel_tol=1e-12):
            raise ValueError("The bipolar native age does not reproduce the published power weighting")
    return epochs, source_epochs


def observed_cavities(data, sources):
    lookup = {row["source"]: row for row in sources}
    output = []
    for source in data["parent_sources"]:
        adopted = lookup[source["source"]]
        for number, (a, b, radius, published) in enumerate(source["cavities"], 1):
            volume, area = 4 * math.pi * a * b * b / 3, math.pi * b * b
            gravity = stellar_gravity(radius, adopted["sigma_input_km_s"])
            age = buoyant_time(radius, volume, area, gravity)
            sky_area = math.pi * a * b
            sky_age = buoyant_time(radius, volume, sky_area, gravity)
            output.append(dict(source=source["source"], cavity_number=number,
                               sigma_status=adopted["sigma_status"], sigma_km_s=adopted["sigma_input_km_s"],
                               semimajor_kpc=a, semiminor_kpc=b, centroid_radius_kpc=radius,
                               prolate_volume_kpc3=volume, section_kpc2=area, gravity_cm_s2=gravity,
                               recomputed_prolate_age_myr=age, parent_published_age_myr=published * 10,
                               recomputed_over_published=age / (published * 10),
                               projected_section_kpc2=sky_area, projected_section_age_myr=sky_age,
                               projected_section_over_published=sky_age / (published * 10),
                               true_dynamical_age_myr=""))
    return output


def clock_slope_effects(epochs):
    radio = {(row["case"], int(row["index"])): row for row in read_rows(RADIO / "full_loss_tracks.csv")}
    clocks = {(row["case"], row["index"]): row for row in epochs}
    reference = {(row["environment"], int(row["index"]), row["radio_coordinate"]): row
                 for row in read_rows(RADIO / "matched_slopes.csv")}
    if set(radio) != set(clocks):
        raise ValueError("Radio tracks and buoyant clocks must cover the same retained case-ages")
    output = []
    for environment in ("C", "G"):
        for index in (10, 20, 30, 40, 50):
            high, low = (environment + "-HI", index), (environment + "-LO", index)
            if high not in clocks or low not in clocks:
                continue
            for frequency in ("151mhz", "1p4ghz"):
                delta_l = math.log10(positive(radio[high]["full_loss_" + frequency + "_lnu_w_hz"]) /
                                    positive(radio[low]["full_loss_" + frequency + "_lnu_w_hz"]))
                beta_delivery = math.log10(positive(radio[high]["q_true_erg_s"]) /
                                          positive(radio[low]["q_true_erg_s"])) / delta_l
                beta_true_age = math.log10(positive(radio[high]["q_true_age_2p5pv_erg_s"]) /
                                          positive(radio[low]["q_true_age_2p5pv_erg_s"])) / delta_l
                for method in ("native", "sigma280", "sigma295", "scaled_sound", "native_sky", "sigma295_sky"):
                    high_bias, low_bias = clocks[high][method + "_over_true"], clocks[low][method + "_over_true"]
                    ratio = high_bias / low_bias
                    change = -math.log10(ratio) / delta_l
                    if method == "native" and not math.isclose(beta_true_age + change,
                            float(reference[environment, index, frequency]["slope_buoyant_rise_2p5pv"]), rel_tol=1e-12):
                        raise ValueError("Clock-slope decomposition does not reproduce the archived radio comparison")
                    output.append(dict(environment=environment, index=index, radio_coordinate=frequency, method=method,
                                       high_true_age_myr=clocks[high]["true_age_myr"],
                                       low_true_age_myr=clocks[low]["true_age_myr"],
                                       high_age_over_true=high_bias, low_age_over_true=low_bias,
                                       high_over_low_age_bias=ratio, delta_log10_lnu=delta_l,
                                       slope_delivery=beta_delivery, slope_enthalpy_true_age=beta_true_age,
                                       clock_only_slope_change=change, slope_enthalpy_clock=beta_true_age + change,
                                       clock_effect="flattening" if change < 0 else "steepening"))
    return output


def size_and_projection_checks(sides, observed):
    cluster = [row for row in observed if row["source"] not in ("HCG 62", "M84")]
    distributions, matches, projections = [], [], []
    for label, sample in (("all_parent", observed), ("cluster_parent", cluster)):
        record = dict(sample=label, cavities=len(sample), sources=len({row["source"] for row in sample}))
        for key in ("centroid_radius_kpc", "prolate_volume_kpc3", "semimajor_kpc", "semiminor_kpc", "parent_published_age_myr"):
            values = [row[key] for row in sample]
            record[key + "_median"] = float(np.median(values))
            record[key + "_min"], record[key + "_max"] = min(values), max(values)
        for threshold in (30, 40, 50):
            selected = [row for row in sample if row["parent_published_age_myr"] >= threshold]
            record["published_age_ge_{}myr_cavities".format(threshold)] = len(selected)
            record["published_age_ge_{}myr_sources_any_cavity".format(threshold)] = len({row["source"] for row in selected})
        for threshold in (30, 40, 50, 80):
            record["centroid_ge_{}kpc_cavities".format(threshold)] = sum(row["centroid_radius_kpc"] >= threshold for row in sample)
        distributions.append(record)
    grouped = defaultdict(list)
    for row in sides:
        grouped[row["case"], row["index"]].append(row)
    for (case, index), pair in grouped.items():
        if case.startswith("C-"):
            radius = min(row["centroid_radius_kpc"] for row in pair)
            volume = min(row["volume_kpc3"] for row in pair)
            matches.append(dict(case=case, index=index, true_age_myr=pair[0]["true_age_myr"],
                                centroid_radius_min_kpc=radius, centroid_radius_max_kpc=max(row["centroid_radius_kpc"] for row in pair),
                                native_volume_min_kpc3=volume, native_volume_max_kpc3=max(row["volume_kpc3"] for row in pair),
                                parent_cluster_cavities=len(cluster),
                                observed_ge_min_centroid_count=sum(row["centroid_radius_kpc"] >= radius for row in cluster),
                                observed_ge_min_volume_count=sum(row["prolate_volume_kpc3"] >= volume for row in cluster)))
        energy = [row["enthalpy_erg"] for row in pair]
        view_records = []
        for view in (0, 45, 90):
            age = harmonic_age(energy, [buoyant_time(row["centroid_radius_kpc"], row["volume_kpc3"],
                    row["sky_area_{}deg_kpc2".format(view)], row["gravity_cm_s2"]) for row in pair])
            view_records.append(dict(case=case, index=index, side_on_azimuth_deg=view,
                                     true_age_myr=pair[0]["true_age_myr"], native_sky_effective_myr=age,
                                     native_sky_over_true=age / pair[0]["true_age_myr"]))
        ratio = max(row["native_sky_effective_myr"] for row in view_records) / min(row["native_sky_effective_myr"] for row in view_records)
        for row in view_records:
            row["max_over_min_side_on_age"] = ratio
        projections.extend(view_records)
    return distributions, matches, projections


def summaries(epochs, predictions):
    source_summary, fixed_epoch, histories = [], [], []
    source_keys = sorted({(row["source"], row["sigma_status"], row["case"]) for row in predictions})
    for source, status, case in source_keys:
        rows = [row for row in predictions if row["source"] == source and row["case"] == case]
        values = [row["age_over_true"] for row in rows if row["age_over_true"] != ""]
        record = dict(source=source, sigma_status=status, case=case,
                      sigma_input_km_s=rows[0]["sigma_input_km_s"])
        record.update(describe(values) if values else {key: "" for key in describe([1])})
        source_summary.append(record)
    for epoch in epochs:
        for status in STATUSES:
            rows = [row for row in predictions if (row["case"], row["index"], row["sigma_status"])
                    == (epoch["case"], epoch["index"], status)]
            values = [row["age_over_true"] for row in rows if row["age_over_true"] != ""]
            record = dict(case=epoch["case"], index=epoch["index"], sigma_status=status, named_sources=len(rows))
            record.update(describe(values) if values else {key: "" for key in describe([1])})
            fixed_epoch.append(record)
    for case in CASES:
        rows = [row for row in epochs if row["case"] == case]
        for method in ("native", "sigma280", "sigma295", "scaled_sound", "native_sky", "sigma295_sky"):
            histories.append(dict(case=case, method=method,
                                  **describe([row[method + "_over_true"] for row in rows])))
    return source_summary, fixed_epoch, histories


def plot_profiles(profiles, sides, sources, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    measured = [row["sigma_input_km_s"] for row in sources if row["sigma_status"] == "measured_parent"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    for ax, environment, label in zip(axes, ("C", "G"), ("Cluster", "Group")):
        rows = [row for row in profiles if row["environment"] == environment]
        ax.axhspan(min(measured), max(measured), color="#777777", alpha=0.13, label="Measured parent-source range")
        ax.plot([row["radius_kpc"] for row in rows], [row["sigma_equivalent_km_s"] for row in rows],
                color="#151515", lw=2, label="Initial simulation potential")
        ax.axhline(295, color="#b23c35", ls="--", label="R06 assumed 295 km/s")
        ax.axhline(280, color="#41678a", ls=":", label="B04 sensitivity: 280 km/s")
        for case in (environment + "-HI", environment + "-LO"):
            selected = [row for row in sides if row["case"] == case and row["side"] == "negative_z"]
            ax.scatter([row["centroid_radius_kpc"] for row in selected],
                       [row["sigma_equivalent_km_s"] for row in selected], color=COLORS[case],
                       marker="o" if case.endswith("HI") else "s", label=case + " centroids", zorder=4)
        ax.set_title(label)
        ax.set_xlim(0, 220)
        ax.set_xlabel("Radius (kpc)")
        ax.grid(alpha=0.2)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    axes[0].set_ylabel("Effective isothermal dispersion (km/s)")
    handles, labels = axes[0].get_legend_handles_labels()
    h2, l2 = axes[1].get_legend_handles_labels()
    fig.legend(handles + h2[-2:], labels + l2[-2:], loc="lower center", ncol=4, frameon=False, fontsize=9)
    fig.suptitle("sigma equivalent = sqrt[r g(initial) / 2], not a simulated stellar measurement", fontsize=12)
    fig.subplots_adjust(bottom=0.24, top=0.86, wspace=0.12)
    fig.savefig(str(target) + ".png", dpi=170, bbox_inches="tight")
    fig.savefig(str(target) + ".pdf", bbox_inches="tight")
    plt.close(fig)


def plot_bias(epochs, source_epochs, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharex=True, sharey=True)
    for ax, case in zip(axes.flat, CASES):
        sample = sorted((row for row in epochs if row["case"] == case), key=lambda row: row["index"])
        x = [row["true_age_myr"] for row in sample]
        low, high = [], []
        for row in sample:
            values = [item["age_over_true"] for item in source_epochs if
                      (item["case"], item["index"], item["sigma_status"]) == (case, row["index"], "measured_parent")]
            low.append(min(values))
            high.append(max(values))
        ax.fill_between(x, low, high, color="#777777", alpha=0.16, label="11 measured host inputs: full range")
        for method, color, style, label in (
                ("native", "#151515", "-", "True initial gravity"),
                ("sigma295", "#b23c35", "--", "Assumed sigma = 295 km/s"),
                ("sigma280", "#41678a", ":", "Sensitivity: sigma = 280 km/s"),
                ("scaled_sound", "#a35d13", "-.", "Poorly confined rule: v = 0.65 cs")):
            ax.plot(x, [row[method + "_over_true"] for row in sample], style, color=color,
                    marker="o", markersize=3, label=label)
        ax.axhline(1, color="#555555", lw=0.8)
        ax.set_title(case, color=COLORS[case])
        ax.set_yscale("log")
        ax.set_ylim(0.5, 12)
        ax.set_yticks((0.5, 1, 2, 5, 10))
        ax.set_yticklabels(("0.5", "1", "2", "5", "10"))
        ax.set_xticks((10, 20, 30, 40, 50))
        ax.grid(alpha=0.2)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("Estimated age / true simulation age")
    for ax in axes[1]:
        ax.set_xlabel("True simulation age (Myr)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=9,
               bbox_to_anchor=(0.5, 0.025))
    fig.suptitle("Clock bias with geometry held fixed: gravity substitution is only one contribution", fontsize=12)
    fig.text(0.5, 0.005, "19 case-ages; native tracer lobes and actual source times. G-HI/50 excluded. Bands are source-input variation, not confidence intervals.",
             ha="center", fontsize=8)
    fig.subplots_adjust(bottom=0.20, top=0.91, hspace=0.25, wspace=0.15)
    fig.savefig(str(target) + ".png", dpi=170, bbox_inches="tight")
    fig.savefig(str(target) + ".pdf", bbox_inches="tight")
    plt.close(fig)


def plot_source_heatmap(sources, predictions, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lookup = {(row["source"], row["case"]): row for row in predictions if row["index"] == 30}
    values = np.array([[float(lookup[row["source"], case]["age_over_true"] or "nan")
                        for case in CASES] for row in sources])
    cmap = copy.copy(plt.cm.RdBu_r)
    cmap.set_bad("#eeeeee")
    fig, ax = plt.subplots(figsize=(9.5, 13))
    image = ax.imshow(np.ma.masked_invalid(np.log10(values)), aspect="auto", cmap=cmap, vmin=-1.1, vmax=1.1)
    names = []
    for row in sources:
        status = row["sigma_status"]
        text = ("measured {}".format(int(row["sigma_input_km_s"])) if status == "measured_parent" else
                "assumed 295" if status == "assumed_parent" else
                "0.65 cs; no sigma" if status == "scaled_sound" else "unpublished input")
        names.append(row["source"] + "  |  " + text)
    ax.set_yticks(range(len(sources)))
    ax.set_yticklabels(names, fontsize=8)
    ax.set_xticks(range(4))
    ax.set_xticklabels(CASES)
    ax.xaxis.tick_top()
    for i in range(len(sources)):
        if i and sources[i]["sigma_status"] != sources[i - 1]["sigma_status"]:
            ax.axhline(i - 0.5, color="#151515", lw=1.5)
        for j in range(4):
            ax.text(j, i, "{:.2f}".format(values[i, j]) if math.isfinite(values[i, j]) else "n/a",
                    ha="center", va="center", fontsize=8, color="#111111")
    cb = fig.colorbar(image, ax=ax, fraction=0.04, pad=0.03)
    cb.set_ticks((-1, -0.5, 0, 0.5, 1))
    cb.set_ticklabels(("0.1", "0.32", "1", "3.2", "10"))
    cb.set_label("Proxy age / true simulation age")
    fig.suptitle("Each source's published input applied to the same 30-Myr simulated geometry", fontsize=11, y=0.99)
    fig.text(0.5, 0.01, "Counterfactual simulation test, not ages of the observed galaxies. Parent inputs are not confirmed updated C10 inputs. M84 counted once.",
             ha="center", fontsize=8)
    fig.subplots_adjust(left=0.40, right=0.90, top=0.94, bottom=0.04)
    fig.savefig(str(target) + ".png", dpi=170, bbox_inches="tight")
    fig.savefig(str(target) + ".pdf", bbox_inches="tight")
    plt.close(fig)


def plot_geometry(epochs, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.5), sharex=True, sharey=True)
    for ax, case in zip(axes.flat, CASES):
        rows = sorted((row for row in epochs if row["case"] == case), key=lambda row: row["index"])
        for method, color, style, label in (
                ("native", "#151515", "-", "Initial gravity, frontal area"),
                ("native_sky", "#151515", "--", "Initial gravity, sky area"),
                ("sigma295", "#b23c35", "-", "295 km/s, frontal area"),
                ("sigma295_sky", "#b23c35", "--", "295 km/s, sky area")):
            ax.plot([row["true_age_myr"] for row in rows], [row[method + "_over_true"] for row in rows],
                    style, color=color, marker="o", markersize=3, label=label)
        ax.axhline(1, color="#777777", lw=0.8)
        ax.set_title(case, color=COLORS[case])
        ax.set_yscale("log")
        ax.set_yticks((1, 2, 5, 10))
        ax.set_yticklabels(("1", "2", "5", "10"))
        ax.grid(alpha=0.2)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("Estimated age / true simulation age")
    for ax in axes[1]:
        ax.set_xlabel("True simulation age (Myr)")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Gravity and area conventions varied separately; all volumes remain native", fontsize=12)
    fig.text(0.5, 0.075, "Sky area is the full tracer footprint at 0 degrees, not a recovered X-ray cavity outline.", ha="center", fontsize=8)
    fig.subplots_adjust(bottom=0.20, top=0.90, hspace=0.25, wspace=0.15)
    fig.savefig(str(target) + ".png", dpi=170, bbox_inches="tight")
    fig.savefig(str(target) + ".pdf", bbox_inches="tight")
    plt.close(fig)


def plot_matched_bias(rows, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8), sharex=True, sharey=True)
    for ax, environment, label in zip(axes, ("C", "G"), ("Cluster", "Group")):
        for method, color, style, name in (
                ("native", "#151515", "-", "Initial gravity, frontal area"),
                ("native_sky", "#151515", "--", "Initial gravity, sky area"),
                ("sigma295", "#b23c35", "-", "295 km/s, frontal area"),
                ("sigma295_sky", "#b23c35", "--", "295 km/s, sky area")):
            selected = [row for row in rows if row["environment"] == environment and
                        row["method"] == method and row["radio_coordinate"] == "1p4ghz"]
            ax.plot([row["index"] for row in selected], [row["high_over_low_age_bias"] for row in selected],
                    style, color=color, marker="o", markersize=4, label=name)
        ax.axhline(1, color="#777777", lw=0.8)
        ax.set_title(label)
        ax.set_xticks((10, 20, 30, 40, 50))
        ax.set_xlabel("Nominal matched source age (Myr)")
        ax.grid(alpha=0.2)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    axes[0].set_ylabel("High-power age bias / low-power age bias")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=9)
    fig.suptitle("Clock contribution: above 1 flattens Q-radio slopes; below 1 steepens them", fontsize=12)
    fig.text(0.5, 0.085, "Age bias = buoyant estimate / true age. Matched atmosphere and output; G-HI/50 excluded.",
             ha="center", fontsize=8)
    fig.subplots_adjust(bottom=0.28, top=0.86, wspace=0.12)
    fig.savefig(str(target) + ".png", dpi=170, bbox_inches="tight")
    fig.savefig(str(target) + ".pdf", bbox_inches="tight")
    plt.close(fig)


def build(output):
    data = json.loads(INPUTS.read_text())
    sources = literature_sources(data)
    sides = native_sides()
    predictions = source_side_predictions(sides, sources)
    epochs, source_epochs = aggregate(sides, predictions)
    observed = observed_cavities(data, sources)
    slope_effects = clock_slope_effects(epochs)
    size_distributions, size_matches, projection_ages = size_and_projection_checks(sides, observed)
    for source in sources:
        cavities = [row for row in observed if row["source"] == source["source"]]
        source["parent_cavity_count"] = len(cavities)
        for label, key in (("published", "parent_published_age_myr"),
                           ("recomputed_sky_area", "projected_section_age_myr")):
            values = [row[key] for row in cavities]
            source[label + "_parent_age_min_myr"] = min(values) if values else ""
            source[label + "_parent_age_max_myr"] = max(values) if values else ""
    source_summary, fixed_epoch, histories = summaries(epochs, source_epochs)
    profile = []
    for row in read_rows(NATIVE / "initial_atmospheres.csv"):
        radius, gravity = positive(row["radius_kpc"]), positive(row["gravity_cm_s2"])
        profile.append(dict(environment=row["environment"], radius_kpc=radius,
                            gravity_cm_s2=gravity, sigma_equivalent_km_s=sigma_equivalent(radius, gravity)))
    output.mkdir(parents=True, exist_ok=True)
    for filename, rows in (("observed_source_audit.csv", sources), ("simulation_sides.csv", sides),
                           ("simulation_epochs.csv", epochs), ("source_simulation_sides.csv", predictions),
                           ("source_simulation_epochs.csv", source_epochs), ("source_bias_summary.csv", source_summary),
                           ("fixed_epoch_source_scatter.csv", fixed_epoch), ("simulation_history_summary.csv", histories),
                           ("observed_parent_cavities.csv", observed), ("equivalent_dispersion_profiles.csv", profile)):
        write_rows(output / filename, rows)
    write_rows(output / "matched_clock_slope_effects.csv", slope_effects)
    write_rows(output / "observed_size_age_distributions.csv", size_distributions)
    write_rows(output / "native_observed_size_comparison.csv", size_matches)
    write_rows(output / "side_on_projection_ages.csv", projection_ages)
    measured = [row["sigma_input_km_s"] for row in sources if row["sigma_status"] == "measured_parent"]
    inputs = [INPUTS, ASSETS / "heldout_xray_2026-11-24/scores.csv.gz",
              ASSETS / "ghi20_peak_ellipse_development_2026-12-07/side_scores.csv"]
    inputs += [NATIVE / filename for filename in ("side_clocks.csv", "initial_atmospheres.csv", "bipolar_powers.csv")]
    inputs += [RADIO / filename for filename in ("full_loss_tracks.csv", "matched_slopes.csv")]
    summary = dict(named_source_entries=45, unique_named_sources=len(sources), source_status_counts=dict(Counter(
        row["sigma_status"] for row in sources)), measured_sigma_range_km_s=[min(measured), max(measured)],
        measured_input_std_log10_sigma=float(np.std(np.log10(measured))), simulated_case_ages=len(epochs),
        native_lobe_sides=len(sides), source_side_rows=len(predictions), parent_cavities=len(observed),
        parent_frontal_area_reconstruction_ratio=describe([row["recomputed_over_published"] for row in observed]),
        parent_projected_area_reconstruction_ratio=describe([row["projected_section_over_published"] for row in observed]),
        side_on_age_max_over_min=describe([row["max_over_min_side_on_age"] for row in projection_ages if row["side_on_azimuth_deg"] == 0]),
        input_sha256={str(path.relative_to(ASSETS)): hashlib.sha256(path.read_bytes()).hexdigest() for path in inputs},
        inference_scope="Descriptive fixed-geometry counterfactual; observed true ages unavailable; sources and epochs not independent replicates")
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    plot_profiles(profile, sides, sources, output / "equivalent_dispersion_profiles")
    plot_bias(epochs, source_epochs, output / "buoyant_age_bias")
    plot_source_heatmap(sources, source_epochs, output / "per_source_bias_at_30myr")
    plot_geometry(epochs, output / "drag_area_sensitivity")
    plot_matched_bias(slope_effects, output / "matched_high_low_clock_bias")
    print(json.dumps({key: summary[key] for key in ("source_status_counts", "simulated_case_ages", "parent_cavities")}, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    build(parser.parse_args().output)
