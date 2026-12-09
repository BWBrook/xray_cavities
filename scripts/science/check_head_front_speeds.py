"""Reconstruct pressure fronts, bands and advance speeds from the retained axial disks."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np

from build_axial_head_tracks import KMS, KPC_MYR, LAST, SIDES, table
from check_adaptive_head_sampling import ASSETS, PROFILES, RECEIPTS, average, bands, candidate_faces, load_disk, read_rows


ORIGINAL = ASSETS / "axial_head_tracks_2026-12-01/annual_sides.csv"
REVIEW = ASSETS / "head_front_strength_review_2026-12-09/sides.csv"
OUT = ASSETS / "head_front_speed_check_2026-12-09"
PINS = {RECEIPTS: "49ee2c96da09afcb99c295570aa81925c1766153d63f9e4826a2b436a0de2a6e",
        ORIGINAL: "baadd3d388290e4147e1c94d62d1498de62a5a734ede5736bbef6222ccafb720",
        REVIEW: "caf9db2adb913a160c2bdaf98a431457ca49e6a22e6231502a693c8485887efc"}
EXAMPLES = (("C-HI", 30, "positive_z"), ("C-HI", 32, "negative_z"),
            ("G-HI", 40, "negative_z"), ("C-LO", 30, "negative_z"))


def row_key(row):
    return row["case"], int(row["index"]), row["side"]


def pressure_mach(ratio):
    return math.sqrt((4 * ratio + 1) / 5) if ratio > 1 else None


def at_face(view, base, j):
    ranges = bands(view, base, j)
    width = view["w"]
    upstream = (j + 2, j + 4)
    pu, ru, u = (average(view[f], width, *upstream) for f in ("prs", "rho", "uout"))
    mach = {}
    for band, limits in ranges.items():
        ratio = average(view["prs"], width, *limits) / pu
        if ratio > 1:
            mach[band] = pressure_mach(ratio)
    return ranges, mach, math.sqrt(5 * pu / (3 * ru)) * KMS, u * KMS


def unrestricted(plane_edges, centres, scaled_p, tip, extra, end_guard):
    end = np.searchsorted(plane_edges, plane_edges[tip] + max(5., .25 * plane_edges[tip]), side="right")
    start = max(1, tip - extra)
    stop = min(end, len(centres) - end_guard)
    slopes = np.log(scaled_p[:-1] / scaled_p[1:]) / np.diff(centres)
    if stop > start:
        return start + int(np.argmax(slopes[start:stop]))
    return None


def profile_side(view, base, old):
    edges, p, tracer = view["edges"][1:], view["prs"], view["max_tr1"]
    tip = int(np.flatnonzero(tracer > 0.001)[-1])
    groups = candidate_faces(view, base, tip)
    scaled_p = p / base["prs"]
    row = dict(case=old["case"], index=int(old["index"]), side=old["side"], age_myr=float(old["age_myr"]),
               tip_kpc=float(edges[tip]), old_face_kpc=None, pressure_face_kpc=None,
               domain_contact=old["lobe_contacts_domain"] == "True", group_count=len(groups))
    for name, extra, guard in (("uncut_face_kpc", 3, 2), ("same_window_uncut_kpc", 2, 4)):
        j = unrestricted(edges, view["x"], scaled_p, tip, extra, guard)
        row[name] = float(edges[j]) if j is not None else None
    if old["front_kpc"]:
        j, = np.flatnonzero(edges == float(old["front_kpc"]))
        _, mach, cs, u = at_face(view, base, j)
        row.update(old_face_kpc=float(edges[j]), old_fixed_mach=mach["registered"],
                   old_peak_mach=mach.get("peak3"), old_ambient_mach=mach.get("ambient3"),
                   old_cs=cs, old_u=u)
    if len(groups) != 1:
        return row
    j = groups[0][0]
    selection, mach, cs, u = at_face(view, base, j)
    start, stop = selection["peak3"]
    widths = [mach[k] for k in ("peak2", "peak3", "peak5")]
    row.update(pressure_face_kpc=float(edges[j]), pressure_offset_kpc=float(edges[j] - edges[tip]),
               face_minus_tip_planes=j - tip, new_fixed_mach=mach["registered"], new_peak_mach=mach["peak3"],
               new_ambient_mach=mach.get("ambient3"), cs_up_kms=cs, u_up_kms=u,
               clean_peak=bool(np.max(tracer[start:stop]) <= 0.001),
               width_stable=max(widths) / min(widths) <= 1.10,
               tagged_planes_behind=int(np.count_nonzero(tracer[max(j-7,0):j+1] > 0.001)),
               face_adjacent_fall=float(p[j] / p[j + 1]),
               inside_plane_max_tracer=float(tracer[j]), inside_plane_rho_over_initial=float(view["rho"][j] / base["rho"][j]),
               tip_plane_max_tracer=float(tracer[tip]), tip_plane_density_over_initial=float(view["rho"][tip] / base["rho"][tip]),
               tip_plane_pressure_over_initial=float(scaled_p[tip]))
    up = average(p, view["w"], j + 2, j + 4)
    up_initial = average(base["prs"], view["w"], j + 2, j + 4)
    row["inside_plane_pressure_jump"] = float(p[j] / up)
    row["inside_plane_corrected_jump"] = float(scaled_p[j] * up_initial / up)
    row["inside_plane_mach"] = pressure_mach(row["inside_plane_pressure_jump"])
    row["inside_plane_mach_gradient_corrected"] = pressure_mach(row["inside_plane_corrected_jump"])
    return row


def motion(track, centre, position, half):
    window = [track.get(i) for i in range(centre-half, centre+half+1)]
    if any(row is None or row[position] is None or row["domain_contact"] for row in window):
        return None
    times = np.array([r["age_myr"] for r in window])
    if not np.all(np.diff(times) > 0):
        raise ValueError("Track time must increase")
    times -= times.mean()
    radius = np.array([r[position] for r in window])
    return float(np.dot(times, radius - radius.mean()) / np.dot(times, times)) * KPC_MYR


def read_bound_inputs(directory):
    for path, expected in PINS.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected input at {path}")
    original = {row_key(r): r for r in read_rows(ORIGINAL) if int(r["index"])}
    stocks = {(r["case"], int(r["index"])): r for r in read_rows(RECEIPTS)}
    if len(stocks) != 201 or len(original) != 394:
        raise ValueError("Missing registered disk or kinematic record")
    rows = {}
    for case, last in LAST.items():
        base = load_disk(directory, stocks[case, 0])
        for i in range(1, last + 1):
            receipt = stocks[case, i]
            view = load_disk(directory, receipt)
            for side in SIDES:
                key = case, i, side
                old = original[key]
                if old["native_sha256"] != receipt["native_sha256"] or old["age_myr"] != receipt["actual_age_myr"]:
                    raise ValueError(f"Different time or native file at {key}")
                rows[key] = profile_side(view[side], base[side], old)
    for case in LAST:
        for side in SIDES:
            track = {i: r for (c,i,s),r in rows.items() if (c,s) == (case,side)}
            for i, row in track.items():
                for label, field, half in (("face3","pressure_face_kpc",1), ("face","pressure_face_kpc",2),
                                           ("face7","pressure_face_kpc",3), ("tip","tip_kpc",2)):
                    speed = motion(track, i, field, half)
                    if speed is not None:
                        row[f"{label}_speed_kms"] = speed
                        if "cs_up_kms" in row:
                            row["mach_" + label] = (speed - row["u_up_kms"]) / row["cs_up_kms"]
                if original[case,i,side]["front_speed_kms"]:
                    before, after = track[i-1], track[i+1]
                    speed = KPC_MYR * (after["old_face_kpc"] - before["old_face_kpc"]) / (after["age_myr"] - before["age_myr"])
                    row["mach_propagation"] = (speed - row["old_u"]) / row["old_cs"]
    return rows


def compare_published(rows):
    cols = ["old_fixed_mach", "old_peak_mach", "new_fixed_mach", "new_peak_mach", "new_ambient_mach", "tip_kpc",
            "cs_up_kms", "u_up_kms", "pressure_face_kpc", "face_speed_kms", "tip_speed_kms", "mach_face", "mach_tip",
            "mach_propagation", "tip_plane_pressure_over_initial", "tip_plane_density_over_initial", "tip_plane_max_tracer"]
    maximum = dict.fromkeys([*cols, "steepest_face_kpc"], 0.)
    counts = Counter()
    seen = set()
    for ref in read_rows(REVIEW):
        key = row_key(ref)
        if key in seen:
            raise ValueError(f"Duplicate reference row at {key}")
        seen.add(key)
        row = rows[key]
        for col in maximum:
            actual = row.get("uncut_face_kpc" if col == "steepest_face_kpc" else col)
            saved = float(ref[col]) if ref[col] else None
            if (actual is None) != (saved is None):
                raise ValueError(f"Different availability at {key} {col}: {actual} vs {saved}")
            if actual is not None:
                if not math.isclose(saved, actual, rel_tol=5.1e-6, abs_tol=1e-7):
                    raise ValueError(f"Different result at {key} {col}: {actual} vs {saved}")
                maximum[col] = max(maximum[col], abs(saved - actual))
                counts[col] += 1
    if seen != rows.keys():
        raise ValueError("Comparison is missing side records")
    return dict(numeric_fields_compared=dict(counts), maximum_absolute_difference=maximum)


def agreement(rows, pressure, advance):
    pairs = [r[pressure]/r[advance] for r in rows if r.get(pressure) and r.get(advance, 0) > 0]
    return dict(n=len(pairs), within=sum(.80 <= a <= 1.25 for a in pairs),
                below=sum(a < .80 for a in pairs), median=median(pairs) if pairs else None)


def analyse(directory, output):
    rows = read_bound_inputs(directory)
    checked = compare_published(rows)
    unique = [r for r in rows.values() if r["pressure_face_kpc"] is not None]
    outside = [r for r in unique if r["pressure_offset_kpc"] > 0]
    close = [r for r in unique if r["pressure_offset_kpc"] <= 0]
    groups = {"outside tip": outside, "outside, clean": [r for r in outside if r["clean_peak"]],
              "outside, tagged": [r for r in outside if not r["clean_peak"]],
              "on or inside, HI": [r for r in close if r["case"].endswith("HI")],
              "on or inside, LO": [r for r in close if r["case"].endswith("LO")]}
    comparison = []
    fits = ["mach_face3", "mach_face", "mach_face7"]
    for name, group in groups.items():
        for clock in fits:
            for common in (False, True):
                sample = [r for r in group if all(r.get(k, 0) > 0 for k in fits)] if common else group
                comparison.append(dict(group=name, clock=clock, common_3_5_7=common,
                                       **agreement(sample, "new_peak_mach", clock)))
    for name in ("old_fixed_mach", "old_peak_mach", "new_peak_mach"):
        comparison.append(dict(group="unique, original timed heads", clock="mach_propagation", band=name,
                               **agreement(unique, name, "mach_propagation")))
    same = [r for r in unique if r["old_face_kpc"] == r["pressure_face_kpc"] and r.get("mach_propagation",0) > 0]
    comparison.append(dict(group="same timed face", clock="mach_propagation", band="five-output advance",
                           **agreement(same,"mach_face","mach_propagation")))
    summary = dict(**checked, hashes={str(path.relative_to(ASSETS)): digest for path, digest in PINS.items()},
                   disk_receipts=201, sides=len(rows), unique=len(unique),
                   uncut_same=sum(r["uncut_face_kpc"]==r["pressure_face_kpc"] for r in unique),
                   same_window_uncut_same=sum(r["same_window_uncut_kpc"]==r["pressure_face_kpc"] for r in unique),
                   on_or_inside_with_eight_tagged_planes=sum(r["tagged_planes_behind"]==8 for r in close),
                   positive_five_output_mach=sum(r.get("mach_face", 0) > 0 for r in unique))
    output.mkdir(exist_ok=True, parents=True)
    table(output/"sides.csv.gz", list(rows.values()))
    table(output/"agreement.csv", comparison)
    table(output/"examples.csv", [rows[k] for k in EXAMPLES])
    (output/"summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles", type=Path, default=PROFILES)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    analyse(args.profiles, args.output)
