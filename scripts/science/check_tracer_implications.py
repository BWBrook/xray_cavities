"""Public replay of tracer-cut consequences. No fitting or additional native reads.

The detector replay uses published volumes. Pixel overlaps need the private masks
and are checked separately by review_tracer_sweep_results.py. Clock perturbations
are proxies only. They do not recover the missing 3-D sections or centroids.
"""
import csv
import gzip
import math
from pathlib import Path

import numpy as np

ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
SWEEP = ASSETS / "lobe_tracer_sweep_2026-12-15"
REVIEW = ASSETS / "tracer_sweep_review_2026-12-15"
CLOCKS = ASSETS / "buoyant_gravity_bias_2026-12-08"
OUTPUT = ASSETS / "tracer_implications_2026-12-16"
PRIMARY = .001
TEST = (.0001, .01)
SIDES = ("negative_z", "positive_z")
METHODS = {"observer_refit__seed_grow_goal045__retained_linear__v0": "seed_grow",
           "observer_refit__deficit_threshold_observer_radial_0.05__retained_linear__v0": "radial"}


def read(path):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else path.open()) as stream:
        return list(csv.DictReader(stream))


def check(a, b, tol=1e-11):
    if not math.isclose(float(a), float(b), rel_tol=tol, abs_tol=tol):
        raise ValueError(f"Inconsistent inputs: {a} vs {b}")


def side(row):
    return row["case"], row["index"], row["side"]


def detector_distributions(curves):
    masks = [r for r in read(ASSETS/"heldout_xray_2026-11-24/scores.csv.gz")
             if r["kind"] == "science" and r["key"] in METHODS]
    if len(masks) != 216 or len({(r["unit_id"], r["hemisphere"], r["key"]) for r in masks}) != 216:
        raise ValueError("Expected two masks on each of 108 sides")
    review = {(r["method"], float(r["cut"])): r for r in read(REVIEW/"detector_sensitivity.csv")}
    rows = []
    for key, method in METHODS.items():
        for cut in sorted({k[3] for k in curves}):
            ratios = np.array([float(r["revolution_volume_kpc3"]) / float(curves[
                r["case"], r["snapshot_index"], r["hemisphere"], cut]["volume_kpc3"])
                for r in masks if r["key"] == key])
            p16, median, p84 = np.quantile(ratios, [.16, .5, .84])
            low, high = int(sum(ratios < .5)), int(sum(ratios > 2))
            within = len(ratios) - low - high
            ref = review[method, cut]
            check(len(ratios), 108)
            check(within, ref["within_factor_two"])
            check(median, ref["median_volume_ratio"], 5.1e-6)
            rows.append(dict(method=method, cut=cut, sides=len(ratios), p16=p16, median=median, p84=p84,
                             below_half=low, within_factor_two=within, above_twice=high))
    return rows


def true_age_slopes():
    """Compare slopes of powers with the independent energy-based review."""
    tracks = {(r["case"], r["index"]): r for r in read(ASSETS/"cavity_power_radio_bias_2026-12-07/staged_tracks.csv")}
    data = {(r["case"], r["snapshot_index"], float(r["cut"])): r for r in read(SWEEP/"bipolar.csv")}
    pairs = read(REVIEW/"radio_slopes_by_cut.csv")
    if len(data) != 209 or len(pairs) != 99 or len({(r["pair"], r["index"], r["cut"]) for r in pairs}) != 99:
        raise ValueError("Incomplete or duplicate radio comparisons")
    count = 0
    for r in pairs:
        powers = []
        for power in ("HI", "LO"):
            unit = r["pair"]+"-"+power, r["index"]
            cut = float(r["cut"])
            a, t = data[(*unit, cut)], tracks[unit]
            check(a["age_myr"], t["true_age_myr"])
            check(a["delivery_erg"], t["cumulative_net_gas_delivery_erg"])
            if cut == PRIMARY:
                check(a["enthalpy_2p5pv_erg"], t["h_2p5pv_erg"])
            dt = float(a["age_myr"])
            powers.append((float(a["delivery_erg"])/dt, float(a["enthalpy_2p5pv_erg"])/dt,
                           float(t["praise2_full_loss_rest1p4ghz_lnu_w_hz"])))
        dq, dh, dl = (math.log10(high/low) for high, low in zip(*powers, strict=True))
        check(dq/dl, r["slope_delivered"], 5.1e-9)
        check(dh/dl, r["slope_enthalpy"], 5.1e-9)
        check(100*(1-dh/dq), r["flattening_pct"], 5.1e-9)
        count += dh/dl < dq/dl
    return count

def age_factor(method, area, volume, radius=1.0, width=None):
    """Ratios relative to the primary cut. Keep sound speed and native g fixed.

    In the stress test only, stand in for the frontal area ratio with the
    squared ratio of greatest 0-degree widths. With g=2*sigma^2/R, the
    combined distance and gravity factor is R^(3/2).
    """
    if method == "scaled_sound":
        return radius
    if width is not None and not method.endswith("_sky"):
        area = width**2
    return radius**(1.5 if method.startswith("sigma") else 1.) * math.sqrt(area/volume)


def clock_term(high, low, dl):
    """Change in the matched power slope from replacing true ages by clocks."""
    def q_ratio(pair):
        return math.fsum(h/t for h, t, elapsed in pair) / math.fsum(h/elapsed for h, t, elapsed in pair)
    return math.log10(q_ratio(high)/q_ratio(low)) / dl


def clock_checks(curves):
    times = {side(r): r for r in read(CLOCKS/"simulation_sides.csv")}
    proxies = {side(r): r for r in read(REVIEW/"projected_proxies.csv")}
    if set(times) != set(proxies) or len(times) != 38:
        raise ValueError("Side correspondence failed")
    for k, r in times.items():
        primary = curves[(*k, PRIMARY)]
        for old, new in (("enthalpy_erg", "enthalpy_2p5pv_erg"), ("volume_kpc3", "volume_kpc3"),
                         ("true_age_myr", "age_myr"), ("sky_area_0deg_kpc2", "area_0_kpc2")):
            check(r[old], primary[new])

    def lobes(case, index, cut, method, stress):
        pair = []
        for label in SIDES:
            k = case, index, label
            base, alt = curves[(*k, PRIMARY)], curves[(*k, cut)]
            area = float(alt["area_0_kpc2"])/float(base["area_0_kpc2"])
            volume = float(alt["volume_kpc3"])/float(base["volume_kpc3"])
            width, radius = None, 1.
            if stress and cut != PRIMARY:
                width = float(proxies[k][f"width_{cut}"])
                radius = float(proxies[k][f"centroid_{cut}"])
            ratio = age_factor(method, area, volume, radius, width)
            field = "scaled_sound_myr" if method == "scaled_sound" else method+"_buoyant_myr"
            pair.append((float(alt["enthalpy_2p5pv_erg"]), float(times[k][field])*ratio, float(alt["age_myr"])))
        return pair

    output = []
    for ref in read(CLOCKS/"matched_clock_slope_effects.csv"):
        if ref["radio_coordinate"] != "1p4ghz":
            continue
        env, idx, method = ref["environment"], ref["index"], ref["method"]
        def calc(cut, stress=False):
            return clock_term(lobes(env+"-HI", idx, cut, method, stress),
                              lobes(env+"-LO", idx, cut, method, stress), float(ref["delta_log10_lnu"]))
        old = calc(PRIMARY)
        check(old, ref["clock_only_slope_change"])
        for cut in TEST:
            fixed, stress = calc(cut), calc(cut, True)
            output.append(dict(environment=env, index=idx, method=method, cut=cut, primary_term=old,
                               fixed_centroid_term=fixed, fixed_shift=fixed-old, fixed_sign_change=fixed*old <= 0,
                               width_centroid_term=stress, stress_sign_change=stress*old <= 0))
    if len(output) != 108 or len({(x["environment"], x["index"], x["method"], x["cut"]) for x in output}) != 108:
        raise ValueError("Expected nine pairs, six clocks and two perturbations")
    return output


def main(folder=OUTPUT):
    curves = {(r["case"], r["snapshot_index"], r["hemisphere"], float(r["cut"])): r for r in read(SWEEP/"curves.csv")}
    if len(curves) != 418:
        raise ValueError("Incomplete tracer grid")
    counts = detector_distributions(curves)
    flatter = true_age_slopes()
    clocks = clock_checks(curves)
    folder.mkdir(exist_ok=True, parents=True)
    for filename, rows in (("volume_distributions.csv", counts), ("clock_checks.csv", clocks)):
        with (folder/filename).open("w", newline="") as out:
            writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    print("Volume comparisons", sum(r["sides"] for r in counts), "flatter matched slopes", flatter)
    print("Clock sign changes with fixed centroids", sum(r["fixed_sign_change"] for r in clocks),
          "with width and centroid stress", sum(r["stress_sign_change"] for r in clocks))


if __name__ == "__main__":
    main()
