"""Audit the December pressure-led face and band experiment directly from registered disk profiles."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
RESULT = ASSETS / "adaptive_head_sampling_2026-12-09"
LEGACY = ASSETS / "pressure_mach_enthalpy_2026-12-07/annual_sides.csv"
RECEIPTS = ASSETS / "axial_head_tracks_2026-12-01/profile_receipts.csv"
PROFILES = ROOT / "private_archive/stas_2026-12-01/shock/results"
FIELDS = ("prs", "rho", "uout", "max_tr1", "frac_lobe")
EXAMPLES = {("C-HI", 32, "negative_z"), ("C-HI", 30, "positive_z"),
            ("G-HI", 40, "negative_z"), ("C-LO", 30, "negative_z")}


def read_rows(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as stream:
        return list(csv.DictReader(stream))


def load_disk(directory, identity):
    case, index = identity["case"], int(identity["index"])
    path = directory / f"{case}_{index:04d}.npz"
    receipt = json.loads(path.with_suffix(".json").read_text())
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if ((case, index) != (receipt["case"], receipt["index"])
            or digest != receipt["profile_sha256"] or digest != identity["profile_sha256"]
            or receipt["native_sha256"] != identity["native_sha256"]):
        raise ValueError(f"Unbound profile {path.name}")
    with np.load(io.BytesIO(raw), allow_pickle=False) as data:
        k = receipt["patches"].index("disk2")
        result = {}
        for side, sign in (("negative_z", -1), ("positive_z", 1)):
            x = sign * data["z"]
            indices = np.sort(np.flatnonzero(x > 0))
            if sign == -1:
                indices = indices[::-1]
            edges = np.abs(np.r_[data["z_edges"][indices[0] + (sign < 0)],
                                 data["z_edges"][indices + (sign > 0)]])
            if not np.all(np.diff(edges) > 0):
                raise ValueError(f"Unordered outward grid {case}/{index}/{side}")
            result[side] = {name: data[name][k, indices] for name in FIELDS}
            result[side].update(edges=edges, w=np.diff(edges), x=x[indices],
                                minimum_cell_share=data["min_xy_width_kpc"][k]**2 / data["patch_area_kpc2"][k])
        return result


def average(values, widths, first, stop):
    return float(np.dot(values[first:stop], widths[first:stop]) / sum(widths[first:stop]))


def candidate_faces(view, base, tip):
    p, p0, edges, x, w = (view["prs"], base["prs"], view["edges"], view["x"], view["w"])
    enhanced = p / p0
    outer = edges[tip + 1] + max(5., .25 * edges[tip + 1])
    slopes = {}
    for j in range(max(1, tip - 2), len(p) - 4):
        if edges[j + 1] > outer:
            break
        if max(view["max_tr1"][j+2:j+4]) > .001:
            continue
        if not .75 <= average(p, w, j+2, j+4) / average(p0, w, j+2, j+4) <= 1.25:
            continue
        down, up = (j - 1, j + 1), (j + 1, j + 3)
        jump = average(p, w, *down) / average(p, w, *up)
        initial = average(p0, w, *down) / average(p0, w, *up)
        if (jump > 1.05 and jump / initial > 1.05 and p[j] > p[j+1]
                and enhanced[j] / enhanced[j+1] > 1.01):
            slopes[j] = math.log(enhanced[j] / enhanced[j+1]) / (x[j+1] - x[j])
    faces = []
    for _, adjacent in groupby(enumerate(slopes), key=lambda pair: pair[1] - pair[0]):
        indices = [j for _, j in adjacent]
        face = max(indices, key=lambda j: (slopes[j], -abs(edges[j+1] - edges[tip+1]), -j))
        faces.append((face, indices[0], indices[-1]))
    return faces


def bands(view, base, j):
    p, w = view["prs"], view["w"]
    first = max(0, j - 7)
    valid = range(first + 1, j)
    starts = {}
    value = {center: average(p, w, center-1, center+2) /
             average(base["prs"], w, center-1, center+2) for center in valid}
    plateaux = [(height, list(centers)) for height, centers in groupby(valid, key=value.get)]
    for k in reversed(range(len(plateaux))):
        height, indices = plateaux[k]
        lower = plateaux[k-1][0] if k > 0 else -math.inf
        upper = plateaux[k+1][0] if k < len(plateaux)-1 else -math.inf
        if height > max(1.05, lower, upper):
            crest = indices[-1]
            starts["peak3"] = crest-1, crest+2
            starts["peak2"] = crest, crest+2
            if j+1-first >= 5:
                lo = max(first, min(crest-2, j-4))
                starts["peak5"] = lo, lo+5
            break
    ambient = [center for center in valid if max(view["max_tr1"][center-1:center+2]) <= .001]
    if ambient:
        crest = max(ambient, key=lambda c: (value[c], c))
        starts["ambient3"] = crest-1, crest+2
    if j >= 2:
        starts["registered"] = j-2, j
    return starts


def record(view, base, j, limits):
    lo, stop = limits
    p, w, edges, tagged = (view[k] for k in ("prs", "w", "edges", "frac_lobe"))
    pd, pu = average(p, w, lo, stop), average(p, w, j+2, j+4)
    occupied = tagged[lo:stop] > 1 - view["minimum_cell_share"] / 2
    pi = p[lo:stop] * w[lo:stop]
    values = dict(face_kpc=float(edges[j+1]), down_inner_kpc=float(edges[lo]), down_outer_kpc=float(edges[stop]),
                up_inner_kpc=float(edges[j+2]), up_outer_kpc=float(edges[j+4]),
                p_down_code=pd, p_up_code=pu, mach_pressure=math.sqrt((4*pd/pu+1)/5) if pd > pu else None,
                down_lobe_fraction=average(tagged, w, lo, stop),
                down_max_tr1=float(max(view["max_tr1"][lo:stop])),
                up_lobe_fraction=average(tagged, w, j+2, j+4),
                min_tagged_pressure_share=float(sum(pi[occupied]) / sum(pi)),
                fully_tagged_planes=int(np.sum(occupied)))
    for field, primitive in (("rho", "rho"), ("u", "uout")):
        values[f"{field}_down_code"] = average(view[primitive], w, lo, stop)
        values[f"{field}_up_code"] = average(view[primitive], w, j+2, j+4)
    for field, primitive, jumpname in (("p", "prs", "pressure"), ("rho", "rho", "density")):
        ratio = values[f"{field}_down_code"] / values[f"{field}_up_code"]
        initial = average(base[primitive], w, lo, stop) / average(base[primitive], w, j+2, j+4)
        values[f"{jumpname}_jump"] = ratio
        values[f"corrected_{jumpname}_jump"] = ratio / initial
    values["p_up_over_initial"] = pu / average(base["prs"], w, j+2, j+4)
    cs = math.sqrt(5/3 * pu / values["rho_up_code"])
    values["u_up_over_cs_up"] = values["u_up_code"] / cs
    values["delta_u_over_cs_up"] = (values["u_down_code"] - values["u_up_code"]) / cs
    values["ambient_band"] = values["down_max_tr1"] <= .001
    return values


def recompute(directory):
    identities = read_rows(RECEIPTS)
    originals = {(r["case"], int(r["index"]), r["side"]): r for r in read_rows(LEGACY)}
    cases = defaultdict(Counter)
    by_side, evidence = {}, {}
    baseline = {}
    for identity in identities:
        case, index = identity["case"], int(identity["index"])
        snapshot = load_disk(directory, identity)
        if index == 0:
            baseline[case] = snapshot
            continue
        for side, view in snapshot.items():
            key = case, index, side
            base = baseline[case][side]
            if not np.array_equal(view["edges"], base["edges"]):
                raise ValueError(f"Different initial and evolved mesh at {key}")
            marked = np.flatnonzero(view["max_tr1"] > .001)
            old = originals[key]
            groups = candidate_faces(view, base, int(marked[-1])) if len(marked) else []
            faces = [j for j, _, _ in groups]
            controls = candidate_faces(base, base, int(marked[-1])) if len(marked) else []
            cases[case]["sides"] += 1
            cases[case]["unique"] += len(faces) == 1
            cases[case]["multiple"] += len(faces) > 1
            cases[case]["no_face"] += len(faces) == 0
            cases[case]["time_zero_faces"] += len(controls)
            located = [("pressure_face", j) for j in faces]
            if old["front_kpc"]:
                matches = np.flatnonzero(view["edges"][1:] == float(old["front_kpc"]))
                if len(matches) != 1:
                    raise ValueError(f"Legacy face off grid at {key}")
                located.append(("legacy_face", int(matches[0])))
            tip = float(view["edges"][marked[-1]+1]) if len(marked) else None
            horizon = tip + max(5., .25 * tip) if tip is not None else None
            by_side[key] = dict(faces=tuple(float(view["edges"][j+1]) for j in faces), tip_kpc=tip,
                                initial_control_groups=len(controls), group_count=len(faces),
                                near_wall=any(j+3==len(view["x"])-2 for j in faces),
                                search_reaches_wall=bool(horizon is not None and horizon>=view["edges"][-1]),
                                old_qualified=old["pressure_status"]=="measured",
                                old_face_kpc=float(old["front_kpc"]) if old["front_kpc"] else None)
            by_side[key]["groups"] = [(float(view["edges"][lo+1]), float(view["edges"][hi+1]))
                                     for _, lo, hi in groups]
            for anchor, j in located:
                for band, limits in bands(view, base, j).items():
                    sample = record(view, base, j, limits)
                    evidence[(key, anchor, sample["face_kpc"], band)] = sample
    if len(identities) != 201 or len(by_side) != 394:
        raise ValueError("Incomplete cohort")
    return by_side, cases, evidence


def audit(directory, result):
    sides, cases, bands_by_key = recompute(directory)
    checked = Counter()
    differences = defaultdict(float)

    def compare(column, text, expected):
        if expected is None:
            equal = text == ""
        elif isinstance(expected, bool):
            equal = text == str(expected)
        elif isinstance(expected, str):
            equal = text == expected
        else:
            actual = float(text)
            differences[column] = max(differences[column], abs(actual - expected))
            equal = math.isclose(actual, expected, rel_tol=2.e-11, abs_tol=1.e-25)
        if not equal:
            raise ValueError(f"{key}, {column}: reported {text!r}, independent {expected!r}")
        checked[column] += 1

    seen_sides, seen_bands = set(), set()
    examples = defaultdict(dict)
    for row in read_rows(result / "sides.csv"):
        key = row["case"], int(row["index"]), row["side"]
        view = sides[key]
        if key in seen_sides:
            raise ValueError(f"Repeated side {key}")
        seen_sides.add(key)
        for column in ("tip_kpc", "initial_control_groups", "group_count", "near_wall",
                       "search_reaches_wall", "old_qualified", "old_face_kpc"):
            compare(column, row[column], view[column])
        unique = len(view["faces"]) == 1
        new_face = view["faces"][0] if unique else None
        compare("pressure_face_kpc", row["pressure_face_kpc"], new_face)
        for prefix, anchor, face in (("new", "pressure_face", new_face),
                                     ("old", "legacy_face", view["old_face_kpc"])):
            if face is None:
                continue
            windows = {band: band_data for band in ("registered", "peak2", "peak3", "peak5", "ambient3")
                       if (band_data := bands_by_key.get((key, anchor, face, band))) is not None}
            for tag, band in (("fixed", "registered"), ("peak", "peak3"), ("ambient", "ambient3")):
                val = windows.get(band, {}).get("mach_pressure")
                compare(f"{prefix}_{tag}_mach", row[f"{prefix}_{tag}_mach"], val)
            widths = [windows[band]["mach_pressure"] for band in ("peak2", "peak3", "peak5")]
            clean = windows["peak3"]["ambient_band"]
            ratio = max(widths) / min(widths)
            compare(f"{prefix}_width_ratio", row[f"{prefix}_width_ratio"], ratio)
            compare(f"{prefix}_width_stable", row[f"{prefix}_width_stable"], ratio <= 1.1)
            compare(f"{prefix}_peak_ambient", row[f"{prefix}_peak_ambient"], clean)
            if prefix == "new":
                counts = cases[key[0]]
                counts["unique_width_stable"] += ratio <= 1.1
                counts["unique_tracer_clean_peak3"] += clean
                counts["unique_stable_clean_peak3"] += clean and ratio <= 1.1
                counts["unique_stable_clean_all_widths"] += ratio <= 1.1 and all(
                    windows[band]["ambient_band"] for band in ("peak2", "peak3", "peak5"))
                counts["unique_with_ambient_window"] += "ambient3" in windows
            if key in EXAMPLES:
                sample = dict(windows["peak3"])
                sample.update(fixed_mach=windows["registered"]["mach_pressure"], min_width_mach=min(widths),
                              max_width_mach=max(widths), ambient3_mach=windows.get("ambient3", {}).get("mach_pressure"))
                examples["/".join(map(str, key))][anchor] = sample
    if seen_sides != set(sides):
        raise ValueError("Missing sides")
    all_rows = read_rows(result / "measurements.csv.gz")
    for row in all_rows:
        key = row["case"], int(row["index"]), row["side"]
        face, anchor, band = float(row["face_kpc"]), row["anchor"], row["band"]
        band_key = key, anchor, face, band
        if band_key in seen_bands:
            raise ValueError(f"Repeated band {band_key}")
        seen_bands.add(band_key)
        side = sides[key]
        if anchor == "pressure_face":
            loc = side["faces"].index(face)
            lo, hi = side["groups"][loc]
            compare("group_inner_face_kpc", row["group_inner_face_kpc"], lo)
            compare("group_outer_face_kpc", row["group_outer_face_kpc"], hi)
            compare("group_id", row["group_id"], loc+1)
        elif face != side["old_face_kpc"] or anchor != "legacy_face":
            raise ValueError(f"Unrecognised primary face {band_key}")
        selected = len(side["faces"]) == 1 if anchor == "pressure_face" else side["old_qualified"]
        compare("selected", row["selected"], selected)
        compare("offset_kpc", row["offset_kpc"], face - side["tip_kpc"])
        sample = bands_by_key.get(band_key)
        if sample is None:
            compare("band_status", row["band_status"], "unavailable")
            continue
        compare("band_status", row["band_status"], "compressive" if sample["mach_pressure"] else "noncompressive")
        for column, value in sample.items():
            if column not in ("min_tagged_pressure_share", "fully_tagged_planes"):
                compare(column, row[column], value)
    expected_rows = {(key, anchor, face, band)
                     for key, anchor, face, _ in bands_by_key
                     for band in ("registered", "peak2", "peak3", "peak5", "ambient3")}
    if seen_bands != expected_rows:
        raise ValueError("Missing or extra face and band combinations")
    receipts = {(r["case"], int(r["index"])): r for r in read_rows(RECEIPTS)}
    for key in sorted(EXAMPLES):
        case, index, side = key
        profile = load_disk(directory, receipts[case, index])[side]
        face = sides[key]["faces"][0]
        j = int(np.flatnonzero(profile["edges"][1:] == face)[0])
        crest = j - min(7, j) + int(np.argmax(profile["prs"][max(0,j-7):j+1]))
        examples["/".join(map(str, key))]["pressure_face"].update(
            tip_kpc=sides[key]["tip_kpc"], single_plane_peak_kpc=float(profile["x"][crest]),
            single_plane_peak_lobe_fraction=float(profile["frac_lobe"][crest]),
            face_inner_plane_lobe_fraction=float(profile["frac_lobe"][j]),
            face_outer_plane_lobe_fraction=float(profile["frac_lobe"][j+1]))
    return {"profile_receipts_verified": len(receipts), "matched_controls": len(sides),
            "published_measurement_rows_compared": len(all_rows), "available_band_rows": len(bands_by_key),
            "absent_band_rows": len(all_rows) - len(bands_by_key), "comparisons": dict(checked),
            "max_absolute_difference": dict(differences), "cases": dict(cases), "examples": dict(examples),
            "fully_tagged_plane_definition": "The disk area fraction exceeds one minus half of the minimum "
            "cell-area share (minimum native transverse cell width squared divided by disk area). "
            "Each such plane contributes all its pressure integral to tracer-classified cells. Mixed-plane "
            "pressure is unpartitioned, so omitting mixed planes gives a lower bound. Lobe means tracer > 0.001."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles", type=Path, default=PROFILES)
    parser.add_argument("--results", type=Path, default=RESULT)
    args = parser.parse_args()
    output = audit(args.profiles, args.results)
    (args.results / "independent_check.json").write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n")
