"""Cross-lab review of the 9 December head-sampling result (board 4476-4477).

Question reviewed: do the retained axial profiles support separating "the
front is located" from "its strength in the ambient gas is unresolved"?

Relations and tolerance fixed before the cohort comparison was run
(gamma = 5/3, r = downstream/upstream pressure, M the front's Mach number
relative to the upstream gas):

  plain jump        r = (5 M^2 - 1) / 4
  stagnation point  r = (4 M^2 / 3)^2.5 / ((5 M^2 - 1) / 4)^1.5   (M > 1)

A pressure Mach "agrees" with a kinematic Mach on a side when their ratio
lies in [0.80, 1.25]. Kinematic Mach = (front speed - upstream outward
speed) / upstream sound speed. Front speeds: (a) the 1 December registered
speeds, frozen before any crest band existed; (b) a straight-line fit to
the pressure-led face over five consecutive annual outputs; (c) the same
fit to the tracer tip.

Inputs are public tables plus, for the location and density checks, the
201 retained disk profiles (private archive, not committed).

Run:
  uv run --no-project --with pandas python scripts/science/review_head_front_strength.py \
      --profiles private_archive/stas_2026-12-01/shock/results
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
NEW = ASSETS / "adaptive_head_sampling_2026-12-09"
OUT = ASSETS / "head_front_strength_review_2026-12-09"
C_KMS = 299792.458
KPC_PER_MYR_KMS = 977.7922
GAMMA = 5.0 / 3.0
TRACER_CUT = 1e-3
DISK = 2  # index of the 2-kpc disk in the retained profiles
PATCHES = ["central4", "disk1", "disk2", "disk4"]
TRACER_BOUNDS = [1e-3, 1e-2, 3e-2, 1e-1]
KEYS = ["case", "index", "side"]
CASES = ["C-HI", "C-LO", "G-HI", "G-LO"]
LOW, HIGH = 0.80, 1.25


def mach_plain(r):
    return np.sqrt((4.0 * r + 1.0) / 5.0)


def stagnation_ratio(m):
    return (4.0 * m**2 / 3.0) ** 2.5 / ((5.0 * m**2 - 1.0) / 4.0) ** 1.5


def mach_stagnation(r):
    r = np.asarray(r, dtype=float)
    out = np.full(r.shape, np.nan)
    grid = np.linspace(1.0, 60.0, 600001)
    table = stagnation_ratio(grid)
    ok = np.isfinite(r) & (r >= table[0])
    out[ok] = np.interp(r[ok], table, grid)
    return out


def fit_speed(frame, column, half=2):
    """Slope (km/s) of `column` against age over 2*half+1 consecutive outputs."""
    speeds = pd.Series(np.nan, index=frame.index)
    for _, g in frame.groupby(["case", "side"]):
        g = g.sort_values("index")
        idx = g["index"].to_numpy()
        age = g["age_myr"].to_numpy()
        pos = g[column].to_numpy(dtype=float)
        bad = g["lobe_contacts_domain"].to_numpy(dtype=bool)
        for k in range(len(g)):
            lo, hi = k - half, k + half
            if lo < 0 or hi >= len(g):
                continue
            if idx[hi] - idx[lo] != 2 * half:
                continue
            window = slice(lo, hi + 1)
            if np.isnan(pos[window]).any() or bad[window].any():
                continue
            slope = np.polyfit(age[window], pos[window], 1)[0]
            speeds.loc[g.index[k]] = slope * KPC_PER_MYR_KMS
    return speeds


def agreement(ratio):
    ratio = ratio.dropna()
    if ratio.empty:
        return {"n": 0}
    return {
        "n": int(len(ratio)),
        "median": float(ratio.median()),
        "q25": float(ratio.quantile(0.25)),
        "q75": float(ratio.quantile(0.75)),
        "within": int(((ratio >= LOW) & (ratio <= HIGH)).sum()),
    }


def load_tables():
    sides = pd.read_csv(NEW / "sides.csv")
    meas = pd.read_csv(NEW / "measurements.csv.gz")
    old = pd.read_csv(ASSETS / "axial_head_tracks_2026-12-01/annual_sides.csv")
    old = old[old["age_myr"] > 0]
    return sides, meas, old


def kinematics(sides, meas, old):
    sel = meas[(meas["anchor"] == "pressure_face") & meas["selected"]]
    wide = sel.pivot_table(index=KEYS, columns="band", values=["pressure_jump", "density_jump", "down_lobe_fraction", "down_max_tr1"])
    wide.columns = [f"{a}_{b}" for a, b in wide.columns]
    up = sel[sel["band"] == "registered"].set_index(KEYS)[["p_up_code", "rho_up_code", "u_up_code"]]
    t = sides.merge(wide, on=KEYS, how="left").merge(up, on=KEYS, how="left")
    unique = t["pressure_status"] == "unique"
    t.loc[~unique, "pressure_face_kpc"] = np.nan
    t["cs_up_kms"] = np.sqrt(GAMMA * t["p_up_code"] / t["rho_up_code"]) * C_KMS
    t["u_up_kms"] = t["u_up_code"] * C_KMS
    t["face_speed_kms"] = fit_speed(t, "pressure_face_kpc")
    t["tip_speed_kms"] = fit_speed(t, "tip_kpc")
    t["mach_face"] = (t["face_speed_kms"] - t["u_up_kms"]) / t["cs_up_kms"]
    t["mach_tip"] = (t["tip_speed_kms"] - t["u_up_kms"]) / t["cs_up_kms"]
    reg = old[KEYS + ["front_speed_kms", "mach_propagation", "half_cell_mach_scale", "mach_pressure", "track_status", "front_kpc"]]
    t = t.merge(reg.rename(columns={"mach_pressure": "dec1_mach_pressure"}), on=KEYS, how="left")
    t["peak_mach_stagnation"] = mach_stagnation(t["pressure_jump_peak3"])
    t["predicted_plain_ratio"] = (5.0 * t["mach_face"] ** 2 - 1.0) / 4.0
    t["predicted_stagnation_ratio"] = np.where(t["mach_face"] > 1, stagnation_ratio(t["mach_face"].clip(lower=1.0)), np.nan)
    return t


def kinematic_summary(t):
    rows = []
    for case in CASES + ["all"]:
        g = t if case == "all" else t[t["case"] == case]
        for subset, mask in [
            ("all unique faces", g["pressure_status"] == "unique"),
            ("peak band wholly ambient", g["new_peak_ambient"] == True),  # noqa: E712
            ("peak band contains lobe-classified cells", (g["pressure_status"] == "unique") & (g["new_peak_ambient"] == False)),  # noqa: E712
        ]:
            h = g[mask]
            for clock in ["mach_face", "mach_tip", "mach_propagation"]:
                k = h[h[clock] > 0]
                for label, column in [
                    ("fixed band at pressure face", "new_fixed_mach"),
                    ("peak band, plain jump", "new_peak_mach"),
                    ("peak band, stagnation", "peak_mach_stagnation"),
                    ("ambient-only band", "new_ambient_mach"),
                    ("7 Dec fixed band at old face", "old_fixed_mach"),
                    ("peak band at old face", "old_peak_mach"),
                ]:
                    rows.append({"case": case, "subset": subset, "clock": clock, "pressure_measure": label, **agreement(k[column] / k[clock])})
    return pd.DataFrame(rows)


def clean_selection(t):
    u = t[t["pressure_status"] == "unique"].copy()
    u["standoff"] = np.where(u["pressure_offset_kpc"] > 0, "face outside tip", "face at or inside tip")
    rows = []
    for (case, standoff, clean), g in u.groupby(["case", "standoff", "new_peak_ambient"]):
        rows.append({
            "case": case, "standoff": standoff, "peak_band_wholly_ambient": bool(clean), "sides": len(g),
            "median_peak_mach": g["new_peak_mach"].median(),
            "max_peak_mach": g["new_peak_mach"].max(),
            "median_face_kinematic_mach": g["mach_face"].median(),
            "median_offset_kpc": g["pressure_offset_kpc"].median(),
            "median_age_myr": g["age_myr"].median(),
        })
    return pd.DataFrame(rows)


def ordering(t):
    rows = []
    u = t[t["pressure_status"] == "unique"]
    for atmosphere in ["C", "G"]:
        hi = u[u["case"] == f"{atmosphere}-HI"].set_index(["index", "side"])
        lo = u[u["case"] == f"{atmosphere}-LO"].set_index(["index", "side"])
        for label, column, clean in [
            ("fixed band", "new_fixed_mach", False),
            ("peak band", "new_peak_mach", False),
            ("peak band, both wholly ambient", "new_peak_mach", True),
            ("ambient-only band", "new_ambient_mach", False),
            ("face kinematics", "mach_face", False),
        ]:
            a, b = hi, lo
            if clean:
                a, b = hi[hi["new_peak_ambient"] == True], lo[lo["new_peak_ambient"] == True]  # noqa: E712
            j = a[[column]].merge(b[[column]], left_index=True, right_index=True, suffixes=("_hi", "_lo")).dropna()
            rows.append({"atmosphere": atmosphere, "measure": label, "pairs": len(j), "hi_larger": int((j[f"{column}_hi"] > j[f"{column}_lo"]).sum()),
                         "distinct_outputs": int(j.index.get_level_values(0).nunique())})
    return pd.DataFrame(rows)


def read_profile(directory, case, index):
    d = np.load(directory / f"{case}_{index:04d}.npz")
    out = {k: (d[k][DISK] if d[k].ndim == 2 else d[k]) for k in ["z", "z_edges", "prs", "rho", "uout", "frac_lobe", "max_tr1"]}
    out["prs_all"] = d["prs"]
    return out


def side_planes(profile, side):
    z = profile["z"]
    order = np.where(z > 0)[0] if side == "positive_z" else np.where(z < 0)[0][::-1]
    edges = np.abs(profile["z_edges"])
    inner = np.minimum(edges[order], edges[order + 1])
    outer = np.maximum(edges[order], edges[order + 1])
    return order, inner, outer


def profile_checks(sides, directory):
    """Independent locator and the composition of the planes behind each face."""
    initial = {case: read_profile(directory, case, 0) for case in CASES}
    rows = []
    for row in sides.itertuples():
        prof = read_profile(directory, row.case, row.index)
        order, inner, outer = side_planes(prof, row.side)
        p = prof["prs"][order]
        p0 = initial[row.case]["prs"][order]
        rho = prof["rho"][order] / initial[row.case]["rho"][order]
        tracer = prof["max_tr1"][order]
        lobe = prof["frac_lobe"][order]
        tagged = np.where(tracer > TRACER_CUT)[0]
        if tagged.size == 0:
            continue
        tip = tagged[-1]
        reach = max(5.0, 0.25 * outer[tip])
        last = np.searchsorted(outer, outer[tip] + reach, side="right") - 1
        last = min(last, len(order) - 3)
        faces = np.arange(max(tip - 3, 1), last + 1)
        ratio = np.log(p / p0)
        centre = 0.5 * (inner + outer)
        drop = (ratio[faces] - ratio[faces + 1]) / (centre[faces + 1] - centre[faces])
        best = faces[int(np.argmax(drop))]
        out = {
            "case": row.case, "index": row.index, "side": row.side, "age_myr": row.age_myr,
            "tip_kpc_review": outer[tip], "steepest_face_kpc": outer[best],
            "steepest_drop_factor": float(np.exp(ratio[best] - ratio[best + 1])),
            "steepest_minus_tip_planes": int(best - tip),
        }
        if row.pressure_status == "unique":
            face = int(np.argmin(np.abs(outer - row.pressure_face_kpc)))
            out["steepest_minus_pressure_face_planes"] = int(best - face)
            behind = np.arange(max(face - 7, 0), face + 1)
            scaled = p[behind] / p0[behind]
            crest = behind[int(np.argmax(scaled))]
            heavy = behind[rho[behind] >= 1.0]
            out.update({
                "crest_pressure_over_initial": float(scaled.max()),
                "crest_density_over_initial": float(rho[crest]),
                "crest_max_tracer": float(tracer[crest]),
                "crest_lobe_area_fraction": float(lobe[crest]),
                "tip_plane_pressure_over_initial": float(p[tip] / p0[tip]),
                "tip_plane_density_over_initial": float(rho[tip]),
                "tip_plane_max_tracer": float(tracer[tip]),
                "tip_plane_lobe_area_fraction": float(lobe[tip]),
                "first_untagged_plane_pressure_over_initial": float(p[tip + 1] / p0[tip + 1]),
            })
            if face + 3 < len(order):
                ahead = np.array([face + 2, face + 3])
                width = outer[ahead] - inner[ahead]
                upstream = (p[ahead] * width).sum() / (p0[ahead] * width).sum()
                for cut in TRACER_BOUNDS:
                    allowed = behind[tracer[behind] <= cut]
                    if allowed.size:
                        out[f"mach_bound_tracer_{cut:g}"] = float(mach_plain(scaled[np.isin(behind, allowed)].max() / upstream))
                for patch, name in enumerate(PATCHES):
                    q = prof["prs_all"][patch][order]
                    q0 = initial[row.case]["prs_all"][patch][order]
                    up = (q[ahead] * width).sum() / (q0[ahead] * width).sum()
                    out[f"crest_mach_{name}"] = float(mach_plain((q[behind] / q0[behind]).max() / up))
            if heavy.size:
                h = heavy[int(np.argmax(scaled[np.isin(behind, heavy)]))]
                out.update({
                    "dense_plane_pressure_over_initial": float(p[h] / p0[h]),
                    "dense_plane_density_over_initial": float(rho[h]),
                    "dense_plane_max_tracer": float(tracer[h]),
                    "dense_plane_lobe_area_fraction": float(lobe[h]),
                    "dense_plane_over_crest_pressure": float((p[h] / p0[h]) / scaled.max()),
                })
        rows.append(out)
    return pd.DataFrame(rows)


def lower_bound_check():
    r = pd.read_csv(NEW / "review_profiles.csv.gz")
    q = r[(r["case"] == "C-HI") & (r["index"] == 32) & (r["side"] == "negative_z") & (r["inner_kpc"] > 145.2) & (r["outer_kpc"] < 149.1)]
    weight = q["p_code"] * (q["outer_kpc"] - q["inner_kpc"])
    return float(weight[q["frac_lobe"] >= 1.0].sum() / weight.sum())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profiles", type=Path)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    sides, meas, old = load_tables()
    t = kinematics(sides, meas, old)
    summary = {"sides": int(len(t)), "tolerance": [LOW, HIGH]}

    kin = kinematic_summary(t)
    kin.to_csv(OUT / "kinematic_agreement.csv", index=False, float_format="%.4f")
    clean = clean_selection(t)
    clean.to_csv(OUT / "clean_band_selection.csv", index=False, float_format="%.4f")
    order = ordering(t)
    order.to_csv(OUT / "hi_lo_ordering.csv", index=False)

    timed = t[t["mach_propagation"].notna()]
    check = timed[(timed["pressure_face_kpc"] - timed["front_kpc"]).abs() < 1e-6]
    summary["derived_vs_registered_speed"] = {
        "sides_same_face": int(check["mach_face"].notna().sum()),
        **agreement(check["mach_face"] / check["mach_propagation"]),
    }
    summary["c_hi_32_negative_lobe_only_pressure_share"] = lower_bound_check()

    columns = KEYS + ["age_myr", "pressure_status", "tip_kpc", "pressure_face_kpc", "pressure_offset_kpc", "cs_up_kms", "u_up_kms",
                      "face_speed_kms", "tip_speed_kms", "mach_face", "mach_tip", "mach_propagation", "half_cell_mach_scale", "track_status",
                      "new_fixed_mach", "new_peak_mach", "peak_mach_stagnation", "new_ambient_mach", "old_fixed_mach", "old_peak_mach",
                      "pressure_jump_peak3", "predicted_plain_ratio", "predicted_stagnation_ratio", "density_jump_peak3",
                      "new_peak_lobe_fraction", "new_peak_ambient", "new_width_stable"]
    table = t[columns]
    if args.profiles:
        prof = profile_checks(sides, args.profiles)
        table = table.merge(prof.drop(columns=["age_myr"]), on=KEYS, how="left")
        u = table[table["pressure_status"] == "unique"]
        summary["tip_agreement_max_kpc"] = float((table["tip_kpc_review"] - table["tip_kpc"]).abs().max())
        summary["independent_location"] = {
            case: {str(k): int(v) for k, v in g["steepest_minus_pressure_face_planes"].value_counts().sort_index().items()}
            for case, g in u.groupby("case")
        }
        mixed = u[u["new_peak_ambient"] == False]  # noqa: E712
        comp = []
        for case, g in mixed.groupby("case"):
            d = g[g["dense_plane_pressure_over_initial"].notna()]
            comp.append({
                "case": case, "sides_with_lobe_in_peak_band": len(g), "sides_with_dense_plane": len(d),
                "median_dense_plane_density_over_initial": d["dense_plane_density_over_initial"].median(),
                "median_dense_plane_max_tracer": d["dense_plane_max_tracer"].median(),
                "median_dense_plane_lobe_area_fraction": d["dense_plane_lobe_area_fraction"].median(),
                "median_dense_plane_over_crest_pressure": d["dense_plane_over_crest_pressure"].median(),
                "dense_plane_at_least_half_crest": int((d["dense_plane_over_crest_pressure"] >= 0.5).sum()),
                "median_crest_density_over_initial": g["crest_density_over_initial"].median(),
                "crest_density_at_least_initial": int((g["crest_density_over_initial"] >= 1).sum()),
            })
        pd.DataFrame(comp).to_csv(OUT / "band_composition.csv", index=False, float_format="%.4f")
        bounds = []
        for case, g in u.groupby("case"):
            for subset, h in [("all unique faces", g), ("face at tracer tip or inside", g[g["pressure_offset_kpc"] <= 0]),
                              ("peak band contains lobe-classified cells", g[g["new_peak_ambient"] == False])]:  # noqa: E712
                row = {"case": case, "subset": subset, "sides": len(h), "median_face_kinematic_mach": h["mach_face"].median(),
                       "median_peak_band_mach": h["new_peak_mach"].median(), "median_fixed_band_mach": h["new_fixed_mach"].median()}
                for cut in TRACER_BOUNDS:
                    col = f"mach_bound_tracer_{cut:g}"
                    row[f"sides_tracer_{cut:g}"] = int(h[col].notna().sum())
                    row[f"median_mach_tracer_{cut:g}"] = h[col].median()
                    row[f"median_over_kinematic_tracer_{cut:g}"] = (h[col] / h["mach_face"]).median()
                for name in PATCHES:
                    row[f"median_crest_mach_{name}"] = h[f"crest_mach_{name}"].median()
                    row[f"median_crest_over_kinematic_{name}"] = (h[f"crest_mach_{name}"] / h["mach_face"].where(h["mach_face"] > 0)).median()
                bounds.append(row)
        pd.DataFrame(bounds).to_csv(OUT / "tracer_bounds_and_disk_trend.csv", index=False, float_format="%.4f")
    table.to_csv(OUT / "sides.csv", index=False, float_format="%.6g")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 400)
    print(kin[(kin["subset"] != "all unique faces") | (kin["case"] == "all")].to_string(index=False))
    print(clean.to_string(index=False))
    print(order.to_string(index=False))


if __name__ == "__main__":
    main()
