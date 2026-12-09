"""Separate changes of axial shock-face location and pressure sampling on the 2-kpc disk."""
import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np

from build_axial_head_tracks import ENERGY, ENERGY_HASH, LAST, ROOT, SIDES, bound, load_profile, outward, table
from pressure_mach_enthalpy import ARCHIVE, INPUT_PINS, read
from snapshot_shocks import _rh_mach_from_pressure


ASSETS = ROOT / "docs/science/assets"
OUTPUT = ASSETS / "adaptive_head_sampling_2026-12-09"
PROTOCOL = ROOT / "docs/science/adaptive_head_sampling_protocol_2026-12-09.md"
PROTOCOL_SHA = "e42ee81f174182b1457054532a6832fcffb92f21a37b0aa4a1549f9fd84b1204"
PRIOR = ASSETS / "pressure_mach_enthalpy_2026-12-07/annual_sides.csv"
PRIOR_SHA = "84836c6ca41961327d990fd24b452636ab900befa73beee99f257286433e0115"
CUT = 0.001
PATCH = 2
EXAMPLES = {
    ("C-HI", 32, "negative_z"), ("C-HI", 30, "positive_z"),
    ("C-LO", 30, "negative_z"), ("C-LO", 36, "positive_z"),
    ("G-HI", 30, "negative_z"), ("G-HI", 40, "negative_z"),
    ("G-HI", 9, "positive_z"), ("G-LO", 30, "negative_z"),
}


def mean(v, field, band):
    return float(np.average(v[field][band], weights=v["dz"][band]))


def search_faces(v, initial, tip_index):
    """Return every contiguous qualifying group and a representative face in each."""
    tip = v["hi"][tip_index]
    limit = tip + max(5., 0.25 * tip)
    n = len(v["r"])
    j = np.arange(max(1, tip_index - 2), n - 4)
    j = j[v["hi"][j] <= limit]
    flags = dict(search_reaches_wall=bool(limit >= v["hi"][-1]),
                 search_truncated_upstream=bool(n < 5 or limit > v["hi"][n - 5]), search_faces=len(j))
    if not len(j):
        return [], flags

    def paired(src, offset):
        k = j + offset
        return ((src["prs"][k] * src["dz"][k] + src["prs"][k + 1] * src["dz"][k + 1])
                / (src["dz"][k] + src["dz"][k + 1]))

    jump = paired(v, -1) / paired(v, 1)
    corrected = jump / (paired(initial, -1) / paired(initial, 1))
    edge = v["prs"] / initial["prs"]
    eligible = ((jump > 1.05) & (corrected > 1.05) & (edge[j] / edge[j + 1] > 1.01)
                & (v["prs"][j] > v["prs"][j + 1])
                & (np.abs(paired(v, 2) / paired(initial, 2) - 1) <= 0.25)
                & (np.maximum(v["max_tr1"][j + 2], v["max_tr1"][j + 3]) <= CUT))
    possible = j[eligible]
    if not len(possible):
        return [], flags
    gradients = -np.diff(np.log(edge)) / np.diff(v["r"])
    groups = np.split(possible, np.flatnonzero(np.diff(possible) > 1) + 1)
    choices = []
    for group in groups:
        peak = min(group, key=lambda k: (-gradients[k], abs(v["hi"][k] - tip), k))
        choices.append((int(peak), int(group[0]), int(group[-1])))
    return choices, flags


def feature_bands(v, initial, j):
    """Find the nearest three-plane pressure crest. Sample all widths at that crest."""
    lo = max(0, j - 7)
    first = np.arange(lo, j - 1)
    triples = [slice(k, k + 3) for k in first]
    ratios = [mean(v, "prs", band) / mean(initial, "prs", band) for band in triples]
    crests = []
    start = 0
    while start < len(ratios):
        end = start
        while end + 1 < len(ratios) and ratios[end + 1] == ratios[start]:
            end += 1
        if (ratios[start] > 1.05 and (start == 0 or ratios[start] > ratios[start - 1])
                and (end + 1 == len(ratios) or ratios[end] > ratios[end + 1])):
            crests.append(end)
        start = end + 1
    bands = {"registered": slice(j - 2, j) if j >= 2 else None,
             "peak3": None, "peak2": None, "peak5": None, "ambient3": None}
    flags = dict(crest_center_kpc=None, crest_at_search_edge=None, crest_count=len(crests))
    if crests:
        best = crests[-1]
        centre = int(first[best] + 1)
        flags.update(crest_center_kpc=v["r"][centre], crest_at_search_edge=best in (0, len(first) - 1))
        bands["peak2"] = slice(centre, centre + 2)
        bands["peak3"] = triples[best]
        if j - lo >= 4:
            start = min(max(centre - 2, lo), j - 4)
            bands["peak5"] = slice(start, start + 5)
    pure = [i for i, band in enumerate(triples) if np.max(v["max_tr1"][band]) <= CUT]
    if pure:
        bands["ambient3"] = triples[max(pure, key=lambda i: (ratios[i], i))]
    return bands, flags


def pressure_rows(v, initial, j, common):
    up = slice(j + 2, j + 4)
    pu, ru, uu = (mean(v, f, up) for f in ("prs", "rho", "uout"))
    pu0, ru0 = (mean(initial, f, up) for f in ("prs", "rho"))
    cs = math.sqrt((5 / 3) * pu / ru)
    bands, flags = feature_bands(v, initial, j)
    shared = dict(**common, **flags, face_kpc=v["hi"][j], offset_kpc=v["hi"][j] - common["tip_kpc"],
                  near_wall=j + 3 == len(v["r"]) - 2, up_inner_kpc=v["lo"][j + 2],
                  up_outer_kpc=v["hi"][j + 3], p_up_code=pu, rho_up_code=ru, u_up_code=uu,
                  p_up_over_initial=pu / pu0, up_lobe_fraction=mean(v, "frac_lobe", up))
    result = {}
    for name, band in bands.items():
        row = dict(**shared, band=name, band_status="unavailable")
        result[name] = row
        if band is None:
            continue
        pd, rd, ud = (mean(v, f, band) for f in ("prs", "rho", "uout"))
        pd0, rd0 = (mean(initial, f, band) for f in ("prs", "rho"))
        pj, rj = pd / pu, rd / ru
        pj0, rj0 = pd0 / pu0, rd0 / ru0
        mach = _rh_mach_from_pressure(pj) if pj > 1 else None
        row.update(band_status="compressive" if mach is not None else "noncompressive",
                   down_inner_kpc=v["lo"][band.start], down_outer_kpc=v["hi"][band.stop - 1],
                   p_down_code=pd, rho_down_code=rd, u_down_code=ud, pressure_jump=pj,
                   corrected_pressure_jump=pj / pj0, mach_pressure=mach,
                   density_jump=rj, corrected_density_jump=rj / rj0,
                   density_jump_passes_old_cut=1.05 < rj < 4 and rj / rj0 > 1.05,
                   delta_u_over_cs_up=(ud - uu) / cs, u_up_over_cs_up=uu / cs,
                   flow_passes_old_cut=(ud - uu) / cs >= 0.1 and abs(uu) / cs < 0.5,
                   down_lobe_fraction=mean(v, "frac_lobe", band),
                   down_max_tr1=float(np.max(v["max_tr1"][band])),
                   ambient_band=bool(np.max(v["max_tr1"][band]) <= CUT))
    return result


def describe_bands(rows):
    mach = {key: row.get("mach_pressure") for key, row in rows.items()}
    widths = [mach[key] for key in ("peak2", "peak3", "peak5")]
    spread = max(widths) / min(widths) if all(m is not None for m in widths) else None
    return dict(fixed_mach=mach["registered"], peak_mach=mach["peak3"], ambient_mach=mach["ambient3"],
                width_ratio=spread, width_stable=None if spread is None else spread <= 1.1,
                peak_ambient=rows["peak3"].get("ambient_band"), peak_lobe_fraction=rows["peak3"].get("down_lobe_fraction"))


def summary(sides):
    result = []
    for case in (*LAST, "all"):
        group = [r for r in sides if r["case"] == case or case == "all"]
        selected = [r for r in group if r["pressure_status"] == "unique"]
        old = [r for r in group if r["old_qualified"]]
        row = dict(case=case, sides=len(group), old_qualified=len(old), new_unique=len(selected),
                   new_multiple=sum(r["pressure_status"] == "multiple" for r in group),
                   old_qualified_and_new_unique=sum(r["old_qualified"] for r in selected),
                   new_unique_after_old_unqualified=sum(not r["old_qualified"] for r in selected),
                   search_reaches_wall=sum(r["search_reaches_wall"] for r in group),
                   initial_false_candidates=sum(r["initial_control_groups"] for r in group))
        for tag, sample in (("old", old), ("new", selected)):
            keys = lambda s: f"{tag}_{s}"
            paired = [r for r in sample if r.get(keys("fixed_mach")) and r.get(keys("peak_mach"))]
            ratio = [r[keys("peak_mach")] / r[keys("fixed_mach")] for r in paired]
            row.update({keys("paired_bands"): len(ratio), keys("median_peak_over_fixed"): median(ratio) if ratio else None,
                        keys("width_stable"): sum(r.get(keys("width_stable")) is True for r in sample),
                        keys("clean_peaks"): sum(r.get(keys("peak_ambient")) is True for r in sample),
                        keys("stable_clean_peaks"): sum(r.get(keys("peak_ambient")) is True and
                                                        r.get(keys("width_stable")) is True for r in sample)})
        result.append(row)
    return result


def measure(profiles, output):
    bound(PROTOCOL, PROTOCOL_SHA)
    bound(ENERGY, ENERGY_HASH)
    bound(PRIOR, PRIOR_SHA)
    bound(ARCHIVE / "profile_receipts.csv", INPUT_PINS["profile_receipts.csv"])
    receipts = {(r["case"], int(r["index"])): r for r in read(ARCHIVE / "profile_receipts.csv")}
    prior = {(r["case"], int(r["index"]), r["side"]): r for r in read(PRIOR)}
    inventory = {(case, i) for case, last in LAST.items() for i in range(last + 1)}
    visited, zeros = set(), {}
    sides, measurements, review = [], [], []
    for stock in read(ENERGY):
        case, i = stock["case"], int(stock["snapshot_index"])
        if (case, i) not in inventory or (case, i) in visited:
            raise ValueError(f"Unexpected or duplicate snapshot {case}/{i}")
        visited.add((case, i))
        profile, meta = load_profile(profiles, stock)
        if not meta or meta["profile_sha256"] != receipts[case, i]["profile_sha256"]:
            raise ValueError(f"Unbound or missing profile {case}/{i}")
        if i == 0:
            zeros[case] = profile
            continue
        if not np.array_equal(profile["z_edges"], zeros[case]["z_edges"]):
            raise ValueError(f"Current and time-zero planes differ at {case}/{i}")
        for side in SIDES:
            key = case, i, side
            v, base = (outward(p, PATCH, side) for p in (profile, zeros[case]))
            old = prior[key]
            marked = np.flatnonzero(v["max_tr1"] > CUT)
            k = int(marked[-1]) if len(marked) else None
            tip = float(v["hi"][k]) if k is not None else None
            if (tip != (float(old["local_tracer_tip_kpc"]) if old["local_tracer_tip_kpc"] else None)
                    or old["profile_sha256"] != meta["profile_sha256"]
                    or float(old["age_myr"]) != float(stock["actual_age_myr"])):
                raise ValueError(f"Time, tracer or profile mismatch at {key}")
            qualified = old["pressure_status"] == "measured"
            common = dict(case=case, index=i, side=side, disk_kpc=2, tip_kpc=tip, old_qualified=qualified)
            groups, flags = search_faces(v, base, k) if k is not None else (
                [], dict(search_reaches_wall=False, search_truncated_upstream=False, search_faces=0))
            controls = search_faces(base, base, k)[0] if k is not None else []
            if groups:
                status = "unique" if len(groups) == 1 else "multiple"
            elif k is None:
                status = "no_local_tracer"
            else:
                status = "none" if flags["search_faces"] else "no_complete_search"
            row = dict(**common, **flags, age_myr=old["age_myr"], group_count=len(groups), pressure_status=status,
                       initial_control_groups=len(controls), pressure_face_kpc=None, near_wall=False,
                       old_face_kpc=float(old["front_kpc"]) if old["front_kpc"] else None,
                       old_status=old["pressure_status"], lobe_in_outer_50kpc=old["lobe_in_outer_50kpc"] == "True",
                       lobe_contacts_domain=old["lobe_contacts_domain"] == "True", profile_sha256=meta["profile_sha256"])
            if old["front_kpc"]:
                j, = np.flatnonzero(v["hi"] == row["old_face_kpc"])
                bands = pressure_rows(v, base, int(j), dict(**common, anchor="legacy_face", group_id=0, selected=qualified))
                if not math.isclose(bands["registered"]["mach_pressure"], float(old["candidate_mach_pressure"]), rel_tol=2e-12):
                    raise ValueError(f"Fixed bands did not recover the original pressure Mach at {key}")
                row.update({"old_" + name: value for name, value in describe_bands(bands).items()})
                measurements.extend(bands.values())
            for gid, (j, a, b) in enumerate(groups, 1):
                bands = pressure_rows(v, base, j, dict(**common, anchor="pressure_face", group_id=gid,
                                      selected=len(groups) == 1, group_inner_face_kpc=v["hi"][a], group_outer_face_kpc=v["hi"][b]))
                if len(groups) == 1:
                    row.update(pressure_face_kpc=v["hi"][j], pressure_offset_kpc=v["hi"][j] - tip,
                               near_wall=bands["registered"]["near_wall"])
                    row.update({"new_" + name: value for name, value in describe_bands(bands).items()})
                measurements.extend(bands.values())
            sides.append(row)
            if key in EXAMPLES:
                for j in range(len(v["r"])):
                    review.append(dict(case=case, index=i, side=side, center_kpc=v["r"][j], inner_kpc=v["lo"][j],
                                       outer_kpc=v["hi"][j], p_code=v["prs"][j], p0_code=base["prs"][j],
                                       rho_code=v["rho"][j], rho0_code=base["rho"][j], uout_code=v["uout"][j],
                                       frac_lobe=v["frac_lobe"][j], max_tr1=v["max_tr1"][j]))
    if visited != inventory or len(sides) != 394 or not review:
        raise ValueError("Incomplete native cohort")
    output.mkdir(parents=True, exist_ok=True)
    for filename, data in (("sides.csv", sides), ("measurements.csv.gz", measurements),
                           ("review_profiles.csv.gz", review), ("case_summary.csv", summary(sides))):
        table(output / filename, data)
    manifest = dict(protocol_sha256=PROTOCOL_SHA, previous_table_sha256=PRIOR_SHA, snapshots=len(visited),
                    current_sides=len(sides), initial_reference_snapshots=len(zeros), pressure_status=Counter(r["pressure_status"] for r in sides),
                    control_groups=sum(r["initial_control_groups"] for r in sides),
                    sha256={name: hashlib.sha256((output / name).read_bytes()).hexdigest()
                            for name in ("sides.csv", "measurements.csv.gz", "review_profiles.csv.gz", "case_summary.csv")})
    (output / "run.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles", required=True, type=Path, help="Directory containing the 201 retained NPZ/JSON profile pairs")
    parser.add_argument("--output", default=OUTPUT, type=Path)
    args = parser.parse_args()
    measure(args.profiles, args.output)
