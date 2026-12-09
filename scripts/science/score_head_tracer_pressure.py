"""Score weakly tagged gas at the three frozen pressure-led faces on the 2-kpc disk."""

import argparse
import csv
import gzip
import io
import json
from pathlib import Path

import numpy as np

import five_kpc_head_profiles as disks
from measure_ambient_tracer_sensitivity import checked_bytes, publish


ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
WINDOWS = ASSETS / "adaptive_head_sampling_2026-12-09/measurements.csv.gz"
RECEIPTS = ASSETS / "axial_head_tracks_2026-12-01/profile_receipts.csv"
PROTOCOL = ASSETS.parent / "head_tracer_pressure_protocol_2026-12-09.md"
PROTOCOL_SHA = "9a86241a1e241d6312ef3bcafdf04abbe57973a3b55f2504368fe6ecce010e0b"
WINDOWS_SHA = "efe2b5a5b0e47d3490476fb015850a871c99b242e71f946dace38933161011a7"
SIDES = (("C-HI", 30, "positive_z"), ("C-HI", 32, "negative_z"), ("G-HI", 40, "negative_z"))
PRIMARY_RADIUS = 2
PRIMARY_CUT = 0.1
SEARCH_PLANES = 8


def frozen_windows(path):
    frozen = checked_bytes(path, WINDOWS_SHA)
    selected = {}
    with gzip.open(io.BytesIO(frozen), "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["case"], int(row["index"]), row["side"]
            if (key in SIDES and row["anchor"] == "pressure_face" and row["band"] == "peak3"
                    and float(row["disk_kpc"]) == PRIMARY_RADIUS and row["selected"] == "True"):
                if key in selected or row["band_status"] != "compressive":
                    raise ValueError(f"Expected one frozen compressive window for {key}")
                selected[key] = row
    if set(selected) != set(SIDES):
        raise ValueError("Missing a frozen pressure-led face")
    return selected


def downstream_indices(profile, side, face):
    if side not in ("positive_z", "negative_z"):
        raise ValueError(f"Unknown side {side}")
    negative = side == "negative_z"
    edges = -profile["z_edges"][::-1] if negative else profile["z_edges"]
    edge = int(np.searchsorted(edges, face))
    if (edge >= len(edges) or edges[edge] != face or edge < SEARCH_PLANES or
            edges[edge - SEARCH_PLANES] < 0):
        raise ValueError(f"No complete eight-plane window at the frozen face {face} on {side}")
    outward = np.arange(edge - 1, edge - SEARCH_PLANES - 1, -1)
    return len(profile["z"]) - 1 - outward if negative else outward


def pressure_verdict(ratio):
    if ratio is None:
        return "inconclusive"
    if ratio < 0.50:
        return "contradicted"
    if 0.75 <= ratio <= 1.25:
        return "supported"
    return "inconclusive"


def partition(profile, disk, cut_index, plane):
    cut = disks.TRACER_CUTS[cut_index]
    area = float(profile["patch_area_kpc2"][disk])
    weak_area = float(profile["cut_area_kpc2"][disk, cut_index, plane])
    max_tracer = profile["max_tr1"][disk, plane]
    # Independently summing a full subset and the disk area can differ by roundoff.
    above_area = 0.0 if max_tracer <= cut else area - weak_area
    if max_tracer > cut and above_area <= 0:
        raise ValueError("A plane with tracer above the cut must have positive complementary area")
    result = dict(tracer_cut=cut, disk_kpc=disks.RADII[disk], disk_area_kpc2=area,
                  weak_area_kpc2=weak_area, above_cut_area_kpc2=above_area,
                  weak_area_fraction=weak_area / area)
    for field, integral, label in (("prs", "cut_pressure_area_code_kpc2", "pressure"),
                                   ("rho", "cut_density_area_code_kpc2", "density")):
        all_mean = float(profile[field][disk, plane])
        weak_sum = float(profile[integral][disk, cut_index, plane])
        weak_mean = weak_sum / weak_area if weak_area else None
        total = area * all_mean
        above_sum = total - weak_sum
        above_mean = above_sum / above_area if above_area and above_sum > 3e-12 * total else None
        result.update({f"all_{label}_code": all_mean, f"weak_{label}_code": weak_mean,
                       f"above_cut_{label}_code": above_mean})
    weak, above = result["weak_pressure_code"], result["above_cut_pressure_code"]
    result["weak_over_all_pressure"] = weak / result["all_pressure_code"] if weak is not None else None
    result["weak_over_above_cut_pressure"] = weak / above if weak is not None and above is not None else None
    return result


def score_side(profile, side, face):
    disk = disks.RADII.index(PRIMARY_RADIUS)
    cut_index = disks.TRACER_CUTS.index(PRIMARY_CUT)
    area = float(profile["patch_area_kpc2"][disk])
    search = []
    for plane_index in downstream_indices(profile, side, face):
        plane = int(plane_index)
        lo, hi = sorted(abs(profile["z_edges"][plane:plane + 2]))
        fraction = float(profile["cut_area_kpc2"][disk, cut_index, plane]) / area
        max_tracer = float(profile["max_tr1"][disk, plane])
        centre = abs(float(profile["z"][plane]))
        search.append(dict(native_z_index=plane, outward_inner_kpc=float(lo), outward_outer_kpc=float(hi),
                           outward_centre_kpc=centre, distance_behind_face_kpc=face - centre,
                           all_pressure_code=float(profile["prs"][disk, plane]), max_tracer=max_tracer,
                           weak_area_fraction=fraction, eligible=max_tracer > PRIMARY_CUT and fraction >= 0.10))
    # The native planes are ordered from the face inwards; max retains the nearer exact tie.
    crest = max(search, key=lambda row: row["all_pressure_code"])
    eligible = [row for row in search if row["eligible"]]
    selected = max(eligible, key=lambda row: row["all_pressure_code"], default=None)
    result = dict(face_kpc=face, disk_kpc=PRIMARY_RADIUS, tracer_cut=PRIMARY_CUT, search_planes=search,
                  eligible_planes=len(eligible), all_gas_crest=crest, chosen_plane=selected,
                  chosen_over_crest_pressure=None, chosen_is_all_gas_crest=None,
                  weak_over_all_pressure=None, weak_over_above_cut_pressure=None,
                  verdict="inconclusive", reason="no_qualifying_plane", chosen_plane_partitions=[])
    if selected is not None:
        plane = selected["native_z_index"]
        parts = [partition(profile, d, c, plane)
                 for d in range(len(disks.RADII)) for c in range(len(disks.TRACER_CUTS))]
        primary = next(p for p in parts if p["disk_kpc"] == PRIMARY_RADIUS and p["tracer_cut"] == PRIMARY_CUT)
        ratio = primary["weak_over_all_pressure"]
        result.update(chosen_over_crest_pressure=selected["all_pressure_code"] / crest["all_pressure_code"],
                      chosen_is_all_gas_crest=plane == crest["native_z_index"], weak_over_all_pressure=ratio,
                      weak_over_above_cut_pressure=primary["weak_over_above_cut_pressure"],
                      verdict=pressure_verdict(ratio), reason="conditional_pressure_ratio", chosen_plane_partitions=parts)
    return result


def score_return(profiles_dir, receipts, windows):
    checked_bytes(PROTOCOL, PROTOCOL_SHA)
    faces = frozen_windows(windows)
    profiles = disks.load_returned_profiles(profiles_dir, receipts)
    results = []
    for key in SIDES:
        case, index, side = key
        profile, row = profiles[case, index], faces[key]
        for band in ("up", "down"):
            stats = disks.band_summary(profile, disks.RADII.index(PRIMARY_RADIUS), side,
                                       float(row[f"{band}_inner_kpc"]), float(row[f"{band}_outer_kpc"]))
            if not np.allclose([stats["p_code"], stats["rho_code"]],
                               [float(row[f"p_{band}_code"]), float(row[f"rho_{band}_code"])],
                               rtol=2e-11, atol=0):
                raise ValueError(f"Native band differs from frozen pressure or density at {key}")
        result = score_side(profile, side, float(row["face_kpc"]))
        results.append(dict(case=case, snapshot_index=index, side=side, **result))
    return dict(test="conditional pressure of cells with tracer at or below 0.1",
                protocol_sha256=PROTOCOL_SHA, scorer_sha256=disks.sha(Path(__file__)),
                frozen_windows_sha256=WINDOWS_SHA, historical_receipts_sha256=disks.RECEIPTS_SHA,
                bound_snapshot_count=len(profiles), sides=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles", type=Path, required=True, help="Directory of the 12 returned NPZ/JSON pairs")
    parser.add_argument("--receipts", type=Path, default=RECEIPTS)
    parser.add_argument("--windows", type=Path, default=WINDOWS)
    parser.add_argument("--output", type=Path, help="Write a reproducible decision receipt")
    args = parser.parse_args()
    result = score_return(args.profiles, args.receipts, args.windows)
    if args.output:
        publish(args.output, result)
    else:
        print(json.dumps(result, indent=2, allow_nan=False))
