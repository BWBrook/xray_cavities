"""Cross-lab recomputation of the 15 December results (NAT-18, NAT-17 native
pressure test, detector and radio sensitivity, sealed ellipse comparison).

Everything is rebuilt from the returned products with no import from the
analysis code under review. Public tables go to
docs/science/assets/tracer_sweep_review_2026-12-15/. The sealed ellipse
comparison is written only to the private archive.

Run from the repository root with the private archive present:
  uv run --no-project --with pandas python scripts/science/review_tracer_sweep_results.py
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import tarfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
PRIVATE = ROOT / "private_archive"
SWEEP = PRIVATE / "lobe_tracer_sweep_2026-12-15/results"
PREDICTIONS = PRIVATE / "turn27_blind_2026-11-23_r1/verified_archive/predictive_evidence.tar"
SEAL = PRIVATE / "peak_ellipse_seal_2026-12-15"
HEAD = PRIVATE / "head_tracer_pressure_2026-12-15/results"
OUT = ASSETS / "tracer_sweep_review_2026-12-15"
PRIVATE_OUT = PRIVATE / "claude_review_2026-12-15"
SIDES = ["negative_z", "positive_z"]
ANGLES = [0, 45, 90]
CASES = ["C-HI", "C-LO", "G-HI", "G-LO"]
BASELINES = {
    "seed_grow": "observer_refit__seed_grow_goal045__retained_linear__v0",
    "radial": "observer_refit__deficit_threshold_observer_radial_0.05__retained_linear__v0",
}
PRIMARY = 1e-3
ALLOWANCE = 0.95


def load_sweep():
    """Side totals and footprint areas at every cut, straight from the 19 archives."""
    rows, store = [], {}
    for path in sorted(SWEEP.glob("*.npz")):
        d = np.load(path)
        case, index = path.stem.split("_")
        index = int(index)
        receipt = json.loads(str(d["receipt"]))
        all_cuts = d["cuts"].tolist()
        store[case, index] = d
        for s, side in enumerate(SIDES):
            areas = {}
            for angle in ANGLES:
                rank = d[f"rank_{angle}"]
                z = d[f"z_axis_kpc_{angle}"]
                pixel = np.outer(np.abs(np.diff(d[f"z_edges_kpc_{angle}"])), np.abs(np.diff(d[f"horizontal_edges_kpc_{angle}"])))
                half = (z > 0) if side == "positive_z" else (z < 0)
                by_rank = np.bincount(rank[half].ravel(), weights=pixel[half].ravel(), minlength=len(all_cuts) + 1)
                areas[angle] = by_rank[::-1].cumsum()[::-1]  # area with rank >= k
            for cut in d["sweep_cuts"].tolist():
                j = all_cuts.index(cut)
                rows.append({
                    "case": case, "index": index, "age_myr": receipt["age_myr"], "side": side, "cut": cut,
                    "volume_kpc3": d["volume_kpc3"][s, j], "enthalpy_erg": d["enthalpy_2p5pv_erg"][s, j],
                    **{f"area_{a}_kpc2": areas[a][j + 1] for a in ANGLES},
                    "wall": int(d["wall_rank"][s].max() > j),
                })
    return pd.DataFrame(rows), store


def decade_tests(curves):
    rows = []
    for (case, index, side), g in curves.groupby(["case", "index", "side"]):
        g = g.sort_values("cut").reset_index(drop=True)
        for i in range(len(g) - 2):
            lo, hi = g.loc[i], g.loc[i + 2]
            row = {"case": case, "index": index, "side": side, "lo": lo["cut"], "centre": g.loc[i + 1, "cut"], "hi": hi["cut"],
                   "volume": hi["volume_kpc3"] / lo["volume_kpc3"], "enthalpy": hi["enthalpy_erg"] / lo["enthalpy_erg"]}
            for a in ANGLES:
                row[f"area_{a}"] = hi[f"area_{a}_kpc2"] / lo[f"area_{a}_kpc2"]
            row["areas_pass"] = all(row[f"area_{a}"] >= ALLOWANCE for a in ANGLES)
            rows.append(row)
    return pd.DataFrame(rows)


def bipolar(curves):
    mine = pd.read_csv(ASSETS / "radio_bias_review_2026-12-07/case_ages.csv")
    b = curves.groupby(["case", "index", "cut"], as_index=False)[["volume_kpc3", "enthalpy_erg"]].sum()
    b = b.merge(mine[["case", "index", "true_age_myr", "delivery_erg", "lnu_full_rest1400"]], on=["case", "index"])
    b["h_over_d"] = b["enthalpy_erg"] / b["delivery_erg"]
    return b


def sweep_checks(curves, summary):
    public = pd.read_csv(ASSETS / "lobe_tracer_sweep_2026-12-15/curves.csv").rename(columns={"snapshot_index": "index", "hemisphere": "side"})
    j = curves.merge(public, on=["case", "index", "side", "cut"], suffixes=("", "_pub"))
    rel = lambda a, b: float(np.abs(j[a] / j[b] - 1).max())
    summary["curves"] = {
        "rows": int(len(j)), "volume_max_rel": rel("volume_kpc3", "volume_kpc3_pub"), "enthalpy_max_rel": rel("enthalpy_erg", "enthalpy_2p5pv_erg"),
        **{f"area_{a}_max_rel": rel(f"area_{a}_kpc2", f"area_{a}_kpc2_pub") for a in ANGLES}, "wall_contacts": int(curves["wall"].sum()),
    }
    tests = decade_tests(curves)
    tests.to_csv(OUT / "decades.csv", index=False, float_format="%.6g")
    loss = 1 - tests[["volume", "enthalpy"]]
    summary["decades"] = {
        "tests": int(len(tests)), "sides": int(tests.groupby(["case", "index", "side"]).ngroups),
        "volume_pass": int((tests["volume"] >= ALLOWANCE).sum()), "enthalpy_pass": int((tests["enthalpy"] >= ALLOWANCE).sum()),
        "areas_pass": int(tests["areas_pass"].sum()),
        "min_volume_loss": float(loss["volume"].min()), "min_enthalpy_loss": float(loss["enthalpy"].min()),
        "min_volume_loss_at": tests.loc[loss["volume"].idxmin(), ["case", "index", "side", "lo", "hi"]].tolist(),
    }
    named = []
    for lo, hi in [(3.16e-5, 3.16e-4), (1e-4, 1e-3), (3.16e-4, 3.16e-3), (1e-3, 1e-2)]:
        g = tests[np.isclose(tests["lo"], lo) & np.isclose(tests["hi"], hi)]
        named.append({"lo": lo, "hi": hi, "volume_loss_min": 1 - g["volume"].max(), "volume_loss_max": 1 - g["volume"].min(),
                      "enthalpy_loss_min": 1 - g["enthalpy"].max(), "enthalpy_loss_max": 1 - g["enthalpy"].min(), "areas_pass": int(g["areas_pass"].sum())})
    pd.DataFrame(named).to_csv(OUT / "named_decades.csv", index=False, float_format="%.5f")
    scan = []
    for allowance in [0.95, 0.90, 0.85, 0.80, 0.75]:
        ok = tests[tests["volume"] >= allowance]
        covers = ok[(ok["lo"] <= PRIMARY * 1.0001) & (ok["hi"] >= PRIMARY * 0.9999)]
        scan.append({"retention_required": allowance, "decades_passing": len(ok), "sides_with_any": ok.groupby(["case", "index", "side"]).ngroups,
                     "sides_with_one_covering_0.001": covers.groupby(["case", "index", "side"]).ngroups})
    pd.DataFrame(scan).to_csv(OUT / "allowance_scan.csv", index=False)
    slope = []
    for (case, index, side), g in curves.groupby(["case", "index", "side"]):
        g = g.set_index("cut")
        near = lambda c: g.index[np.argmin(np.abs(np.log10(g.index) - np.log10(c)))]
        lo, hi = g.loc[near(3.16e-4)], g.loc[near(3.16e-3)]
        slope.append({"case": case, "index": index, "side": side,
                      "dlnV_per_decade": np.log(hi["volume_kpc3"] / lo["volume_kpc3"]), "dlnH_per_decade": np.log(hi["enthalpy_erg"] / lo["enthalpy_erg"])})
    slope = pd.DataFrame(slope)
    slope.groupby("case")[["dlnV_per_decade", "dlnH_per_decade"]].agg(["min", "median", "max"]).to_csv(OUT / "local_slope_at_primary.csv", float_format="%.4f")

    b = bipolar(curves)
    pub = pd.read_csv(ASSETS / "lobe_tracer_sweep_2026-12-15/bipolar.csv").rename(columns={"snapshot_index": "index"})
    k = b.merge(pub, on=["case", "index", "cut"], suffixes=("", "_pub"))
    summary["bipolar"] = {"rows": int(len(k)), "ratio_max_rel": float(np.abs(k["h_over_d"] / k["enthalpy_over_delivery"] - 1).max()),
                          "delivery_max_rel": float(np.abs(k["delivery_erg"] / k["delivery_erg_pub"] - 1).max())}
    b.to_csv(OUT / "bipolar.csv", index=False, float_format="%.8g")
    order = []
    for (index, cut), g in b.groupby(["index", "cut"]):
        if len(g) == 4:
            order.append({"index": index, "cut": cut, "order": " < ".join(g.sort_values("h_over_d")["case"])})
    order = pd.DataFrame(order)
    order.to_csv(OUT / "case_order.csv", index=False)
    expected = "G-HI < C-HI < G-LO < C-LO"
    summary["order"] = {
        "expected": expected,
        "holds_by_age": {int(i): int((g["order"] == expected).sum()) for i, g in order.groupby("index")},
        "exceptions": order[order["order"] != expected].to_dict("records"),
    }
    clo = b[(b["case"] == "C-LO")].pivot(index="cut", columns="index", values="h_over_d")
    summary["c_lo_50"] = {f"{c:g}": float(v) for c, v in clo[50].items()}
    summary["c_lo_40_to_50_increment"] = {}
    for cut in [1e-4, 1e-3, 1e-2]:
        g = b[(b["case"] == "C-LO") & np.isclose(b["cut"], cut)].set_index("index")
        summary["c_lo_40_to_50_increment"][f"{cut:g}"] = float((g.loc[50, "enthalpy_erg"] - g.loc[40, "enthalpy_erg"]) / (g.loc[50, "delivery_erg"] - g.loc[40, "delivery_erg"]))
    g = curves[(curves["case"] == "C-LO") & (curves["index"] == 50)].groupby("cut")[["volume_kpc3", "enthalpy_erg"]].sum()
    g["pressure"] = g["enthalpy_erg"] / g["volume_kpc3"]
    ref = g.loc[[c for c in g.index if np.isclose(c, PRIMARY)][0]]
    summary["c_lo_50_change_from_primary"] = {f"{c:g}": {"volume": float(g.loc[c, "volume_kpc3"] / ref["volume_kpc3"] - 1), "mean_pressure": float(g.loc[c, "pressure"] / ref["pressure"] - 1)}
                                              for c in g.index if np.isclose(c, 1e-4) or np.isclose(c, 1e-2)}
    wide = b.pivot_table(index=["case", "index"], columns="cut", values="h_over_d")
    wide.to_csv(OUT / "h_over_d_by_cut.csv", float_format="%.4f")
    return b


def radio(b, summary):
    rows = []
    for hi, lo, ages in [("C-HI", "C-LO", [10, 20, 30, 40, 50]), ("G-HI", "G-LO", [10, 20, 30, 40])]:
        for age in ages:
            for cut, g in b[b["index"] == age].groupby("cut"):
                g = g.set_index("case")
                if hi not in g.index or lo not in g.index:
                    continue
                dl = np.log10(g.loc[hi, "lnu_full_rest1400"] / g.loc[lo, "lnu_full_rest1400"])
                dt = np.log10(g.loc[hi, "true_age_myr"] / g.loc[lo, "true_age_myr"])
                md = (np.log10(g.loc[hi, "delivery_erg"] / g.loc[lo, "delivery_erg"]) - dt) / dl
                mh = (np.log10(g.loc[hi, "enthalpy_erg"] / g.loc[lo, "enthalpy_erg"]) - dt) / dl
                rows.append({"pair": hi[0], "index": age, "cut": cut, "slope_delivered": md, "slope_enthalpy": mh, "flattening_pct": 100 * (1 - mh / md)})
    r = pd.DataFrame(rows)
    # Preserve the two smallest cuts (1e-6 and 3.16e-6) as distinct values.
    r.to_csv(OUT / "radio_slopes_by_cut.csv", index=False, float_format="%.9g")
    summary["radio"] = {
        "values": int(len(r)), "flatter": int((r["flattening_pct"] > 0).sum()),
        "reversals": r[r["flattening_pct"] <= 0].round(4).to_dict("records"),
        "range_by_cut": {f"{c:g}": [float(g["flattening_pct"].min()), float(g["flattening_pct"].max())] for c, g in r.groupby("cut")},
    }


def clock_bound(curves, summary):
    """Sky-area buoyant clock and supplied-pressure power at neighbouring cuts, centroid held fixed."""
    rows = []
    ref = curves[np.isclose(curves["cut"], PRIMARY)].set_index(["case", "index", "side"])
    for cut in [1e-4, 1e-2]:
        g = curves[np.isclose(curves["cut"], cut)].set_index(["case", "index", "side"])
        age = np.sqrt((g["area_0_kpc2"] / ref["area_0_kpc2"]) / (g["volume_kpc3"] / ref["volume_kpc3"]))
        power = (g["enthalpy_erg"] / ref["enthalpy_erg"]) / age
        for case in CASES:
            rows.append({"cut": cut, "case": case, "age_ratio_min": age.loc[case].min(), "age_ratio_max": age.loc[case].max(),
                         "power_ratio_min": power.loc[case].min(), "power_ratio_max": power.loc[case].max()})
    r = pd.DataFrame(rows)
    r.to_csv(OUT / "buoyant_clock_bound.csv", index=False, float_format="%.4f")
    summary["buoyant_clock_bound"] = {"age_ratio": [float(r["age_ratio_min"].min()), float(r["age_ratio_max"].max())],
                                      "power_ratio": [float(r["power_ratio_min"].min()), float(r["power_ratio_max"].max())]}


def earlier_table_check(store, summary):
    """My 21 November ratios at 0.001, 0.005 and 0.01 came from the clock read, not this reader."""
    mine = pd.read_csv(ASSETS / "native_delivery_review_2026-11-21/threshold_and_lobe_state.csv")
    delivery = pd.read_csv(ASSETS / "radio_bias_review_2026-12-07/case_ages.csv").set_index(["case", "index"])["delivery_erg"]
    worst, n = 0.0, 0
    for (case, index), d in store.items():
        row = mine[(mine["case"] == case) & (mine["snapshot_index"] == index)]
        cuts = d["cuts"]
        for cut, column in [(1e-3, "enthalpy_over_net_gas_tr1e-3"), (5e-3, "enthalpy_over_net_gas_tr5e-3"), (1e-2, "enthalpy_over_net_gas_tr1e-2")]:
            j = int(np.argmin(np.abs(cuts - cut)))
            worst = max(worst, abs(d["enthalpy_2p5pv_erg"][:, j].sum() / delivery[case, index] / float(row[column].iloc[0]) - 1))
            n += 1
    summary["earlier_table_check"] = {"values": n, "max_rel": worst}


def projected_proxies(store, summary):
    """Footprint centroid height, greatest width and length at 0 degrees, relative to the primary cut."""
    rows = []
    for (case, index), d in store.items():
        z = d["z_axis_kpc_0"]
        pixel = np.outer(np.abs(np.diff(d["z_edges_kpc_0"])), np.abs(np.diff(d["horizontal_edges_kpc_0"])))
        dh = np.abs(np.diff(d["horizontal_edges_kpc_0"]))
        for side in SIDES:
            half = (z > 0) if side == "positive_z" else (z < 0)
            got = {}
            for cut in [1e-4, 1e-3, 1e-2]:
                j = int(np.argmin(np.abs(d["cuts"] - cut)))
                t = (d["rank_0"] > j) & half[:, None]
                got[cut] = ((np.abs(z)[:, None] * pixel)[t].sum() / pixel[t].sum(), (t * dh[None, :]).sum(axis=1).max(), np.abs(z)[t.any(axis=1)].max())
            rows.append({"case": case, "index": index, "side": side,
                         **{f"{name}_{label}": got[cut][k] / got[1e-3][k] for k, name in enumerate(["centroid", "width", "length"]) for cut, label in [(1e-4, "0.0001"), (1e-2, "0.01")]}})
    r = pd.DataFrame(rows)
    r.to_csv(OUT / "projected_proxies.csv", index=False, float_format="%.4f")
    summary["projected_proxies"] = {c: [float(r[c].min()), float(r[c].max())] for c in r.columns[3:]}


def clock_margin(curves, summary):
    """Apply a common stress to all terms, with the review's simple mean of side factors.

    Codex, 16 December: power is inversely proportional to age. The original
    review used the opposite sign for the shift. See check_tracer_implications
    for the separate side-power calculation and the fixed-speed exception.
    """
    terms = pd.read_csv(ASSETS / "buoyant_gravity_bias_2026-12-08/matched_clock_slope_effects.csv")
    terms = terms[terms["radio_coordinate"] == "1p4ghz"]
    ref = curves[np.isclose(curves["cut"], PRIMARY)].set_index(["case", "index", "side"])
    rows = []
    for cut in [1e-4, 1e-2]:
        g = curves[np.isclose(curves["cut"], cut)].set_index(["case", "index", "side"])
        age = np.sqrt((g["area_0_kpc2"] / ref["area_0_kpc2"]) / (g["volume_kpc3"] / ref["volume_kpc3"])).groupby(level=[0, 1]).mean()
        for q in terms.itertuples():
            shift = -np.log10(age[q.environment + "-HI", q.index] / age[q.environment + "-LO", q.index]) / q.delta_log10_lnu
            rows.append({"cut": cut, "environment": q.environment, "index": q.index, "method": q.method, "clock_term": q.clock_only_slope_change,
                         "shift": shift, "sign_changes": bool(np.sign(q.clock_only_slope_change + shift) != np.sign(q.clock_only_slope_change))})
    r = pd.DataFrame(rows)
    r.to_csv(OUT / "clock_term_margin.csv", index=False, float_format="%.5f")
    summary["clock_term_margin"] = {"values": int(len(r)), "sign_changes": int(r["sign_changes"].sum()), "largest_shift": float(r["shift"].abs().max()),
                                    "smallest_term": float(r["clock_term"].abs().min()), "largest_shift_over_term": float((r["shift"].abs() / r["clock_term"].abs()).max())}


def published_scores():
    with gzip.open(ASSETS / "heldout_xray_2026-11-24/scores.csv.gz", "rt") as handle:
        s = pd.read_csv(handle)
    return s[(s["kind"] == "science") & s["key"].isin(BASELINES.values())]


def side_geometry(d, angle, side):
    z = d[f"z_axis_kpc_{angle}"]
    pixel = np.outer(np.abs(np.diff(d[f"z_edges_kpc_{angle}"])), np.abs(np.diff(d[f"horizontal_edges_kpc_{angle}"])))
    half = (z > 0) if side == "positive_z" else (z < 0)
    return d[f"rank_{angle}"][half], pixel[half]


def detectors(store, summary):
    scores = published_scores().set_index(["unit_id", "hemisphere", "key"])
    rows = []
    with tarfile.open(PREDICTIONS) as tar:
        units = sorted({u for u, _, _ in scores.index})
        for unit in units:
            case, index, angle = unit.split("_")
            index, angle = int(index), int(angle.removesuffix("deg"))
            d = store[case, index]
            masks = np.load(io.BytesIO(tar.extractfile(f"predictions/{unit}.npz").read()))
            assert np.array_equal(masks["z_edges_kpc"], d[f"z_edges_kpc_{angle}"]) and np.array_equal(masks["horizontal_edges_kpc"], d[f"horizontal_edges_kpc_{angle}"])
            cuts = d["cuts"].tolist()
            for s, side in enumerate(SIDES):
                rank, pixel = side_geometry(d, angle, side)
                z = d[f"z_axis_kpc_{angle}"]
                half = (z > 0) if side == "positive_z" else (z < 0)
                for method, key in BASELINES.items():
                    pub = scores.loc[(unit, side, key)]
                    chosen = masks[key][half]
                    found = pixel[chosen].sum()
                    for cut in d["sweep_cuts"].tolist():
                        j = cuts.index(cut)
                        target = rank > j
                        hit = pixel[chosen & target].sum()
                        cover = hit / pixel[target].sum()
                        purity = hit / found if found else np.nan
                        rows.append({"unit": unit, "case": case, "index": index, "angle": angle, "side": side, "method": method, "cut": cut,
                                     "coverage": cover, "purity": purity, "contact": bool(pub["aperture_contact"]),
                                     "volume_ratio": pub["revolution_volume_kpc3"] / d["volume_kpc3"][s, j],
                                     "published_coverage": pub["completeness"], "published_purity": pub["purity"]})
    r = pd.DataFrame(rows)
    r["strict"] = (r["coverage"] >= 0.75) & (r["purity"] >= 0.95) & ~r["contact"]
    p = r[np.isclose(r["cut"], PRIMARY)]
    summary["detectors_primary_check"] = {
        "rows": int(len(p)), "coverage_max_abs": float((p["coverage"] - p["published_coverage"]).abs().max()),
        "purity_max_abs": float((p["purity"] - p["published_purity"]).abs().max()),
    }
    table = r.groupby(["method", "cut"]).agg(
        sides=("unit", "count"), median_volume_ratio=("volume_ratio", "median"),
        within_factor_two=("volume_ratio", lambda v: int(((v >= 0.5) & (v <= 2)).sum())),
        coverage_passes=("coverage", lambda v: int((v >= 0.75).sum())),
        purity_passes=("purity", lambda v: int((v >= 0.95).sum())),
        no_contact=("contact", lambda v: int((~v).sum())),
        strict_passes=("strict", "sum"), largest_coverage=("coverage", "max")).reset_index()
    table.to_csv(OUT / "detector_sensitivity.csv", index=False, float_format="%.5g")
    reach = r[r["coverage"] >= 0.75]
    summary["detectors"] = {"decisions": int(len(r)), "strict_passes": int(r["strict"].sum()), "reach_coverage": int(len(reach)),
                            "of_those_fail_purity": int((reach["purity"] < 0.95).sum()), "of_those_fail_only_contact": int(((reach["purity"] >= 0.95) & reach["contact"]).sum())}
    reach[["unit", "side", "method", "cut", "coverage", "purity", "contact", "volume_ratio"]].to_csv(OUT / "detector_coverage_reached.csv", index=False, float_format="%.4f")
    best = r[np.isclose(r["cut"], 0.1) & (r["method"] == "radial")]
    summary["radial_at_0.1"] = {
        "median_volume_ratio": float(best["volume_ratio"].median()),
        "over_twice": int((best["volume_ratio"] > 2).sum()), "under_half": int((best["volume_ratio"] < 0.5).sum()),
        "median_coverage": float(best["coverage"].median()), "median_purity": float(best["purity"].median()),
        "q16_q84_volume_ratio": [float(best["volume_ratio"].quantile(0.16)), float(best["volume_ratio"].quantile(0.84))],
    }
    return r


def ellipse(store, baseline_rows, summary_private):
    digest = hashlib.sha256((SEAL / "seal.json").read_bytes()).hexdigest()
    committed = (ASSETS / "peak_ellipse_seal_2026-12-15/seal.sha256").read_text().split()[0]
    seal = json.loads((SEAL / "seal.json").read_text())
    file_digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    packages = sum(file_digest(SEAL / "masks" / f"{u['unit_id']}.npz") == u["mask_package_sha256"] for u in seal["units"])
    images = sum(file_digest(SEAL / "images" / f"{u['unit_id']}.npz") == u["image_sha256"] for u in seal["units"])
    summary_private.update({"mask_packages_matching_seal": int(packages), "images_matching_seal": int(images), "sealed_units": len(seal["units"])})
    rows = []
    for unit in seal["units"]:
        if unit["role"] != "science":
            empty = all(not np.load(SEAL / "masks" / f"{unit['unit_id']}.npz")[side].any() for side in SIDES)
            rows.append({"unit": unit["unit_id"], "role": unit["role"], "detected": not empty})
            continue
        case, index, angle = unit["case"], int(unit["snapshot_index"]), int(unit["azimuth_deg"])
        d = store[case, index]
        masks = np.load(SEAL / "masks" / f"{unit['unit_id']}.npz")
        cuts = d["cuts"].tolist()
        z = d[f"z_axis_kpc_{angle}"]
        for s, side in enumerate(SIDES):
            fit = unit["sides"][side]["fit"]
            rank, pixel = side_geometry(d, angle, side)
            half = (z > 0) if side == "positive_z" else (z < 0)
            chosen = masks[side][half]
            found = pixel[chosen].sum()
            for cut in d["sweep_cuts"].tolist():
                j = cuts.index(cut)
                target = rank > j
                hit = pixel[chosen & target].sum()
                volume = fit["analytic_volume_kpc3"]
                rows.append({"unit": unit["unit_id"], "role": "science", "case": case, "index": index, "angle": angle, "side": side, "cut": cut,
                             "detected": bool(chosen.any()), "status": fit["status"],
                             "coverage": hit / pixel[target].sum(), "purity": hit / found if found else np.nan,
                             "volume_ratio": (volume or 0.0) / d["volume_kpc3"][s, j]})
    r = pd.DataFrame(rows)
    sci = r[r["role"] == "science"].copy()
    base = baseline_rows[baseline_rows["unit"].isin(sci["unit"].unique())]
    keys = ["unit", "side", "cut"]
    wide = sci.merge(base.pivot_table(index=keys, columns="method", values="volume_ratio").reset_index(), on=keys)
    wide = wide.merge(base[base["method"] == "radial"][keys + ["contact"]], on=keys)
    inside = published_scores()
    inside = inside[inside["key"] == BASELINES["radial"]][["unit_id", "hemisphere", "truth_fraction_inside_candidate_aperture"]]
    wide = wide.merge(inside.rename(columns={"unit_id": "unit", "hemisphere": "side"}), on=["unit", "side"])
    two = lambda v: (v >= 0.5) & (v <= 2)
    out = []
    for cut, g in wide.groupby("cut"):
        e, rad, sg = two(g["volume_ratio"]), two(g["radial"]), two(g["seed_grow"])
        det = g[g["detected"]]
        out.append({
            "cut": cut, "sides": len(g), "ellipse_detections": int(g["detected"].sum()),
            "ellipse_within_two": int(e.sum()), "radial_within_two": int(rad.sum()), "seed_grow_within_two": int(sg.sum()),
            "gain_vs_radial": int((e & ~rad).sum()), "loss_vs_radial": int((~e & rad).sum()),
            "gain_vs_seed_grow": int((e & ~sg).sum()), "loss_vs_seed_grow": int((~e & sg).sum()),
            "median_log_ratio_detected": float(np.log10(det["volume_ratio"]).median()) if len(det) else np.nan,
            "min_ratio_detected": float(det["volume_ratio"].min()) if len(det) else np.nan,
            "max_ratio_detected": float(det["volume_ratio"].max()) if len(det) else np.nan,
            "median_coverage_detected": float(det["coverage"].median()) if len(det) else np.nan,
            "median_purity_detected": float(det["purity"].median()) if len(det) else np.nan,
            "max_purity_detected": float(det["purity"].max()) if len(det) else np.nan,
            "strict_passes": int(((g["coverage"] >= 0.75) & (g["purity"] >= 0.95) & g["detected"]).sum()),
            "enclosed_sides": int((g["truth_fraction_inside_candidate_aperture"] >= 1).sum()),
            "ellipse_within_two_enclosed": int((e & (g["truth_fraction_inside_candidate_aperture"] >= 1)).sum()),
            "detections_enclosed": int((g["detected"] & (g["truth_fraction_inside_candidate_aperture"] >= 1)).sum()),
        })
    PRIVATE_OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(out).to_csv(PRIVATE_OUT / "ellipse_by_cut.csv", index=False, float_format="%.5g")
    primary = wide[np.isclose(wide["cut"], PRIMARY)]
    by_run = primary.groupby(["case", "index"])["detected"].sum().unstack()
    by_run.to_csv(PRIVATE_OUT / "ellipse_detections_by_run.csv")
    theirs = pd.read_csv(PRIVATE / "peak_ellipse_scores_2026-12-15/primary.csv")
    theirs = theirs[(theirs["kind"] == "science") & (theirs["arm"] == "image_tip") & np.isclose(theirs["cut"], PRIMARY)]
    c = primary.merge(theirs.rename(columns={"unit_id": "unit", "hemisphere": "side"}), on=["unit", "side"], suffixes=("", "_theirs"))
    summary_private.update({
        "seal_matches_commitment": digest == committed, "controls_detected": int(r[(r["role"] != "science")]["detected"].sum()),
        "controls": int((r["role"] != "science").sum()), "statuses": sci[np.isclose(sci["cut"], PRIMARY)]["status"].value_counts().to_dict(),
        "compared_rows": int(len(c)),
        "coverage_max_abs_vs_theirs": float((c["coverage"] - c["completeness"].fillna(0)).abs().max()),
        "volume_ratio_max_abs_vs_theirs": float((c["volume_ratio"] - c["volume_ratio_theirs"].fillna(0)).abs().max()),
    })
    (PRIVATE_OUT / "ellipse_summary.json").write_text(json.dumps(summary_private, indent=2) + "\n")
    return pd.DataFrame(out)


def head_pressure(summary):
    rows = []
    for case, index, side, face in [("C-HI", 30, "positive_z", 145.28), ("C-HI", 32, "negative_z", 150.31), ("G-HI", 40, "negative_z", 200.63)]:
        d = np.load(HEAD / f"{case}_{index:04d}.npz")
        disk = int(np.argmin(np.abs(d["radius_kpc"] - 2.0)))
        cut = int(np.argmin(np.abs(d["tracer_cuts"] - 0.1)))
        strict = int(np.argmin(np.abs(d["tracer_cuts"] - 1e-3)))
        z = d["z"]
        order = np.where(z > 0)[0] if side == "positive_z" else np.where(z < 0)[0][::-1]
        edges = np.abs(d["z_edges"])
        outer = np.maximum(edges[order], edges[order + 1])
        j = int(np.argmin(np.abs(outer - face)))
        planes = order[j - 7:j + 1]
        area = d["cut_area_kpc2"][disk, cut, planes]
        share = area / d["patch_area_kpc2"][disk]
        eligible = (d["max_tr1"][disk, planes] > 0.1) & (share >= 0.10)
        pick = planes[eligible][np.argmax(d["prs"][disk, planes][eligible])]
        weak = d["cut_pressure_area_code_kpc2"][disk, cut, pick] / d["cut_area_kpc2"][disk, cut, pick]
        total = d["prs"][disk, pick] * d["patch_area_kpc2"][disk]
        rest_area = d["patch_area_kpc2"][disk] - d["cut_area_kpc2"][disk, cut, pick]
        rest = (total - d["cut_pressure_area_code_kpc2"][disk, cut, pick]) / rest_area
        dens_weak = d["cut_density_area_code_kpc2"][disk, cut, pick] / d["cut_area_kpc2"][disk, cut, pick]
        dens_rest = (d["rho"][disk, pick] * d["patch_area_kpc2"][disk] - d["cut_density_area_code_kpc2"][disk, cut, pick]) / rest_area
        start = np.load(HEAD / f"{case}_0000.npz")
        wide = {}
        for k, radius in enumerate(d["radius_kpc"]):
            a = d["cut_area_kpc2"][k, cut, pick]
            wide[f"weak_over_all_{radius:g}kpc"] = float(d["cut_pressure_area_code_kpc2"][k, cut, pick] / a / d["prs"][k, pick]) if a > 0 else None
        rows.append({
            "case": case, "index": index, "side": side, "face_kpc": float(outer[j]), "peak_plane_kpc": float(abs(z[pick])),
            "eligible_plane_is_all_gas_peak": bool(pick == planes[np.argmax(d["prs"][disk, planes])]),
            "weak_area_share": float(d["cut_area_kpc2"][disk, cut, pick] / d["patch_area_kpc2"][disk]),
            "weak_over_all": float(weak / d["prs"][disk, pick]), "weak_over_rest": float(weak / rest), "density_weak_over_rest": float(dens_weak / dens_rest),
            "weak_density_over_initial": float(dens_weak / start["rho"][disk, pick]), "weak_pressure_over_initial": float(weak / start["prs"][disk, pick]),
            "all_gas_density_over_initial": float(d["rho"][disk, pick] / start["rho"][disk, pick]),
            "share_at_0.001": float(d["cut_area_kpc2"][disk, strict, pick] / d["patch_area_kpc2"][disk]),
            "verdict": "supported" if 0.75 <= weak / d["prs"][disk, pick] <= 1.25 else ("contradicted" if weak / d["prs"][disk, pick] < 0.5 else "inconclusive"),
            **wide,
        })
    pd.DataFrame(rows).to_csv(OUT / "head_pressure_verdicts.csv", index=False, float_format="%.5g")
    summary["head_pressure"] = rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summary, private = {}, {}
    curves, store = load_sweep()
    summary["outputs"] = len(store)
    b = sweep_checks(curves, summary)
    radio(b, summary)
    clock_bound(curves, summary)
    earlier_table_check(store, summary)
    projected_proxies(store, summary)
    clock_margin(curves, summary)
    det = detectors(store, summary)
    ell = ellipse(store, det, private)
    head_pressure(summary)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
    print(json.dumps(summary, indent=1, default=str))
    print(json.dumps(private, indent=1))
    pd.set_option("display.width", 250)
    print(pd.read_csv(OUT / "detector_sensitivity.csv").to_string(index=False))
    print(pd.read_csv(OUT / "allowance_scan.csv").to_string(index=False))
    print(pd.read_csv(OUT / "named_decades.csv").to_string(index=False))
    print(ell.T.to_string())


if __name__ == "__main__":
    main()
