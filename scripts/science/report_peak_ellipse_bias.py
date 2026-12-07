"""Summarise paired cavity-volume scores from compact tables on the registered side-on cohort.

The default run reports the published baselines. After prediction release, --ellipse-scores
may supply one arm=image_tip row for each of the 72 science and 24 control sides, with
unit_id, hemisphere and the DET-05 area, revolution-volume, aperture and nondetection fields.
Native volumes and aperture membership always come from the registered baseline references.
"""
import argparse
import csv
from collections import defaultdict
import gzip
import json
import math
from pathlib import Path

import numpy as np

from summarise_heldout_xray import METHODS, SIDES


ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
BASELINES = dict(zip(METHODS, ("seed_grow", "radial"), strict=True))


def nonnegative(row, field):
    try:
        value = float(row[field])
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError(f"Missing or invalid {field} on {row['unit_id']}") from exc
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"Invalid {field} on {row['unit_id']}")
    return value


def flag(row, field):
    value = str(row[field]).lower()
    if value not in {"true", "false"}:
        raise ValueError(f"Invalid {field} on {row['unit_id']}")
    return value == "true"


def bind_rows(rows, cohort, reference=None):
    result = {}
    for row in rows:
        key = (row["unit_id"], row["hemisphere"])
        if key not in cohort or key in result:
            raise ValueError(f"Unexpected or duplicate side {key}")
        unit = cohort[key]
        if any(source in row and str(row[source]) != unit[expected] for source, expected in (
                ("case", "case"), ("snapshot_index", "snapshot_index"), ("view_deg", "azimuth_deg"),
                ("kind", "role"))):
            raise ValueError(f"Side metadata differs from the view manifest on {key}")
        area = nonnegative(row, "recovered_area_kpc2")
        target = nonnegative(row, "truth_area_kpc2")
        overlap = nonnegative(row, "intersection_area_kpc2")
        volume = nonnegative(row, "revolution_volume_kpc3")
        empty, contact = flag(row, "nondetection"), flag(row, "aperture_contact")
        if ((area == 0) != empty or (volume == 0) != empty or (contact and empty)
                or overlap > min(area, target) * (1 + 1e-12)):
            raise ValueError(f"Inconsistent detection, volume or projected areas on {key}")
        if unit["role"] == "initial_null":
            if target or overlap:
                raise ValueError(f"Initial control with nonempty target on {key}")
            result[key] = {"empty": empty}
            continue
        inside = nonnegative(row, "truth_fraction_inside_candidate_aperture")
        native = reference[key]["native"] if reference else nonnegative(row, "native_volume_kpc3")
        if not target or not native or inside > 1:
            raise ValueError(f"Invalid native reference on {key}")
        if reference:
            ref = reference[key]
            if (not math.isclose(inside, ref["inside"], rel_tol=1e-14, abs_tol=2e-15)
                    or (inside == 1) != (ref["inside"] == 1)
                    or not math.isclose(target, ref["target"], rel_tol=1e-12)
                    or ("native_volume_kpc3" in row and not math.isclose(
                        nonnegative(row, "native_volume_kpc3"), native, rel_tol=1e-12))):
                raise ValueError(f"Different target, aperture fraction or native volume on {key}")
        ratio = volume / native
        result[key] = dict(target=target, inside=inside, native=native, ratio=ratio, empty=empty,
                           error=abs(volume - native) / (volume + native), within=0.5 <= ratio <= 2,
                           coverage=overlap / target, iou=overlap / (area + target - overlap),
                           strict=not empty and not contact and overlap / target >= .75 and overlap / area >= .95)
    if set(result) != set(cohort):
        raise ValueError(f"Missing {len(set(cohort) - set(result))} required side rows")
    return result


def signed_volume(ratios):
    values = np.asarray(ratios, dtype=float)
    positive = values[values > 0]
    q16, med, q84 = (map(float, np.percentile(np.log10(positive), [16, 50, 84], method="linear"))
                     if len(positive) else (None, None, None))
    return dict(sides=len(values), detections=len(positive), nondetections=len(values)-len(positive),
                median_ratio_all=float(np.median(values)), detected_log10_p16=q16, detected_log10_median=med,
                detected_log10_p84=q84, detected_log10_p84_minus_p16=None if med is None else q84-q16)


def method_summary(rows, keys, lobes):
    ratios = [rows[k]["ratio"] for k in keys]
    per_lobe = [float(np.median([rows[k]["ratio"] for k in group])) for group in lobes.values()]
    successes = [sum(rows[k]["within"] for k in group) for group in lobes.values()]
    return {
        **signed_volume(ratios), "within_factor_two": sum(rows[k]["within"] for k in keys),
        "det05_passing_sides": sum(rows[k]["strict"] for k in keys),
        "median_coverage": float(np.median([rows[k]["coverage"] for k in keys])),
        "median_iou": float(np.median([rows[k]["iou"] for k in keys])),
        "lobe_sides": len(per_lobe), "median_of_lobe_median_ratios_all": float(np.median(per_lobe)),
        "lobe_sides_with_at_least_two_of_three_within_factor_two": sum(n >= 2 for n in successes),
        "lobe_sides_unanimous_across_azimuths": sum(n in (0, 3) for n in successes),
    }


def compare(candidate, baseline, keys, lobes, margin, controls_empty):
    extra = sum(int(candidate[k]["within"]) - int(baseline[k]["within"]) for k in keys)
    failures = sum(int(candidate[k]["empty"]) - int(baseline[k]["empty"]) for k in keys)
    differences, grouped = {}, {}
    by_lobe = {lobe: {"within_factor_two_change_at_0_45_90": [
        int(candidate[k]["within"]) - int(baseline[k]["within"]) for k in group]}
        for lobe, group in lobes.items()}
    for metric, name, direction in (("error", "error_reduction", -1), ("coverage", "coverage_gain", 1),
                                    ("iou", "iou_gain", 1)):
        delta = {k: direction * (candidate[k][metric] - baseline[k][metric]) for k in keys}
        differences[name] = float(np.median(list(delta.values())))
        for lobe, group in lobes.items():
            by_lobe[lobe][name] = float(np.median([delta[k] for k in group]))
        grouped[name] = float(np.median([r[name] for r in by_lobe.values()]))
    passes = (extra >= margin and differences["error_reduction"] > 0 and differences["coverage_gain"] >= 0
              and differences["iou_gain"] >= 0 and failures <= 0 and controls_empty)
    return dict(additional_within_factor_two=extra, additional_failed_sides=failures,
                median_paired=differences, median_of_lobe_median_paired=grouped, all_control_sides_empty=controls_empty,
                by_lobe_side={"/".join(lobe): row for lobe, row in by_lobe.items()}, meets_proposed_conditions=passes)


def build_report(ellipse_path=None):
    with (ASSETS / "peak_ellipse_protocol_2026-12-07/views.csv").open() as fp:
        cohort = {(r["unit_id"], side): r for r in csv.DictReader(fp) if r["role"] != "development" for side in SIDES}
    baseline_rows = defaultdict(list)
    with (ASSETS / "ellipse_registration_review_2026-12-07/baseline_sides.csv").open() as fp:
        for row in csv.DictReader(fp):
            baseline_rows[row["baseline"]].append(row)
    with gzip.open(ASSETS / "heldout_xray_2026-11-24/scores.csv.gz", "rt") as fp:
        for row in csv.DictReader(fp):
            if (row["kind"] == "initial_null" and row["mode"] == "observer_refit"
                    and row["correction"] == "retained_linear" and row["primary"] == "True"):
                baseline_rows[BASELINES[row["method"]]].append(row)
    if set(baseline_rows) != set(BASELINES.values()):
        raise ValueError("Expected both registered image-only baselines")
    reference = bind_rows(baseline_rows["radial"], cohort)
    methods = {"radial": reference, "seed_grow": bind_rows(baseline_rows["seed_grow"], cohort, reference)}
    if ellipse_path is not None:
        with ellipse_path.open() as fp:
            rows = list(csv.DictReader(fp))
        if any(r["arm"] != "image_tip" for r in rows):
            raise ValueError("Comparison requires primary image_tip scores only")
        methods["image_tip"] = bind_rows(rows, cohort, reference)

    controls = [k for k, u in cohort.items() if u["role"] == "initial_null"]
    science = [k for k, u in cohort.items() if u["role"] == "science"]
    unclipped = [k for k in science if reference[k]["inside"] == 1]
    clipped = [k for k in science if reference[k]["inside"] < 1]
    if (len(science), len(unclipped), len(controls)) != (72, 48, 24):
        raise ValueError("Registered cohort or primary-truth aperture split differs")
    nulls = {m: {"sides": len(controls), "detections": sum(not rows[k]["empty"] for k in controls)}
             for m, rows in methods.items()}
    samples = {}
    for name, keys, margin in (("primary_all", science, 8), ("secondary_unclipped", unclipped, 5),
                               ("descriptive_clipped", clipped, None)):
        lobes = defaultdict(list)
        for k in keys:
            u = cohort[k]
            lobes[u["case"], u["snapshot_index"], k[1]].append(k)
        if any({cohort[k]["azimuth_deg"] for k in group} != {"0", "45", "90"} for group in lobes.values()):
            raise ValueError(f"Incomplete lobe azimuth group in {name}")
        for group in lobes.values():
            group.sort(key=lambda k: int(cohort[k]["azimuth_deg"]))
        sample = {"minimum_additional_within_factor_two": margin,
                  "methods": {m: method_summary(rows, keys, lobes) for m, rows in methods.items()}}
        if "image_tip" in methods and margin is not None:
            comparisons = {b: compare(methods["image_tip"], methods[b], keys, lobes, margin,
                                      nulls["image_tip"]["detections"] == nulls[b]["detections"] == 0)
                           for b in BASELINES.values()}
            sample["image_tip_vs_baselines"] = comparisons
            sample["meets_proposed_conditions_vs_both"] = all(r["meets_proposed_conditions"] for r in comparisons.values())
        samples[name] = sample
    return {"common_initial_controls": nulls, "samples": samples}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ellipse-scores", type=Path, help="Released image-tip score table at tracer cut 0.001")
    args = parser.parse_args()
    print(json.dumps(build_report(args.ellipse_scores), indent=2, allow_nan=False))
