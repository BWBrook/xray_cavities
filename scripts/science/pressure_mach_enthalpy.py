"""Measure pressure jumps at the archived axial head locations and compare them with bipolar energy."""

import argparse
import csv
import gzip
import math
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from scipy.stats import spearmanr

from build_axial_head_tracks import (
    ENERGY,
    ENERGY_HASH,
    LAST,
    ROOT,
    SIDES,
    VARIANTS,
    bound,
    load_profile,
    outward,
    table,
)
from pluto_h5_level3_ambient_extract import GAMMA_GAS, UNIT_DENSITY_CGS, UNIT_VELOCITY_CMS
from snapshot_shocks import _rh_mach_from_density, _rh_mach_from_pressure

ARCHIVE = ROOT / "docs/science/assets/axial_head_tracks_2026-12-01"
OUTPUT = ROOT / "docs/science/assets/pressure_mach_enthalpy_2026-12-07"
INPUT_PINS = {
    "annual_sides.csv": "baadd3d388290e4147e1c94d62d1498de62a5a734ede5736bbef6222ccafb720",
    "patch_band_sensitivity.csv.gz": "79942dde77654feece3578bb8ed25642f4b9d0340ffbf7c006fdd4f0d3102e30",
    "profile_receipts.csv": "49ee2c96da09afcb99c295570aa81925c1766153d63f9e4826a2b436a0de2a6e",
}
P_CGS = UNIT_DENSITY_CGS * UNIT_VELOCITY_CMS**2
COLORS = {"C-HI": "#a3462e", "C-LO": "#d89932", "G-HI": "#326591", "G-LO": "#2d887a"}
# Diagnostic windows chosen from the frozen outcomes and the gate-count audit.
REVIEW = (
    ("C-HI", 30, "positive_z"),
    ("C-LO", 36, "positive_z"),
    ("G-HI", 9, "positive_z"),
    ("G-HI", 40, "negative_z"),
)


def read(path):
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as src:
        return list(csv.DictReader(src))


def band_indices(view, row, name):
    low, high = (float(row[f"{name}_{end}_kpc"]) for end in ("inner", "outer"))
    indices = np.flatnonzero((view["lo"] >= low) & (view["hi"] <= high))
    if (
        len(indices) != int(row["band_planes"])
        or view["lo"][indices[0]] != low
        or view["hi"][indices[-1]] != high
    ):
        raise ValueError(f"Stored {name} band does not match native cell faces")
    return indices


def band_measurements(view, base, row):
    record = {}
    for band in ("downstream", "upstream"):
        ix = band_indices(view, row, band)
        if np.max(view["max_tr1"][ix]) > 0.001:
            raise ValueError("A selected band crosses the local lobe")
        for field in ("prs", "rho"):
            for label, source in (("current", view), ("initial", base)):
                means = source[field][ix]
                if not np.all(np.isfinite(means) & (means > 0)):
                    raise ValueError("Invalid native band primitive")
                # The disk area is constant along z; each stored plane already uses dx*dy.
                record[f"{field}_{band}_{label}"] = float(np.average(means, weights=source["dz"][ix]))
    for field in ("prs", "rho"):
        for epoch in ("current", "initial"):
            record[f"{field}_jump_{epoch}"] = (
                record[f"{field}_downstream_{epoch}"] / record[f"{field}_upstream_{epoch}"]
            )
    for field, frozen_field in (("prs", "pressure"), ("rho", "density")):
        jump = record[f"{field}_jump_current"]
        grad = record[f"{field}_jump_initial"]
        if not (
            math.isclose(jump, float(row[f"{frozen_field}_jump"]), rel_tol=2e-12)
            and math.isclose(
                jump / grad, float(row[f"gradient_corrected_{frozen_field}_jump"]), rel_tol=2e-12
            )
        ):
            raise ValueError(f"{field} ratio disagrees with the frozen location table")
    return record


def count_density_rejections(view, base, row):
    """Count possible faces under the existing cuts, before/after applying the three density-jump cuts."""
    gap, n = int(row["gap_planes"]), int(row["band_planes"])
    face = np.arange(gap + n - 1, len(view["r"]) - gap - n)
    down = face[:, None] + np.arange(1 - gap - n, 1 - gap)
    up = face[:, None] + np.arange(1 + gap, 1 + gap + n)
    if not row["local_tracer_tip_kpc"]:
        return {}, []
    tip = float(row["local_tracer_tip_kpc"])
    window = (view["lo"][down[:, 0]] >= tip) & (view["hi"][face] <= tip + max(5.0, 0.25 * tip))
    if window.sum() != int(row["n_candidate_faces"]):
        raise ValueError("Different inventory of candidate faces")
    down, up, face = down[window], up[window], face[window]

    def means(src, field, ix):
        w = src["dz"][ix]
        return np.sum(src[field][ix] * w, axis=1) / np.sum(w, axis=1)

    pd, pu = means(view, "prs", down), means(view, "prs", up)
    p0d, p0u = means(base, "prs", down), means(base, "prs", up)
    rd, ru = means(view, "rho", down), means(view, "rho", up)
    r0d, r0u = means(base, "rho", down), means(base, "rho", up)
    ud, uu = means(view, "uout", down), means(view, "uout", up)
    cs = np.sqrt(GAMMA_GAS * pu / ru)
    pressure_flow = (
        (pd / pu > 1.05)
        & ((pd / pu) / (p0d / p0u) > 1.05)
        & (np.abs(pu / p0u - 1) <= 0.25)
        & (np.abs(ru / r0u - 1) <= 0.25)
        & (ud - uu >= 0.1 * cs)
        & (np.abs(uu) < 0.5 * cs)
        & (up[:, -1] < len(view["r"]) - 1)
    )
    low_raw = rd / ru <= 1.05
    high_raw = rd / ru >= 4
    low_corrected = (rd / ru) / (r0d / r0u) <= 1.05
    density = ~(low_raw | high_raw | low_corrected)
    full = face[pressure_flow & density]
    n_groups = int(1 + np.count_nonzero(np.diff(full) > 1)) if len(full) else 0
    if n_groups != int(row["eligible_groups"]):
        raise ValueError("Density audit does not reproduce frozen candidate groups")
    detail = []
    for i in np.flatnonzero(pressure_flow):
        detail.append(
            dict(
                case=row["case"],
                index=row["index"],
                side=row["side"],
                face_kpc=view["hi"][face[i]],
                pressure_jump=pd[i] / pu[i],
                density_jump=rd[i] / ru[i],
                gradient_corrected_density_jump=(rd[i] / ru[i]) / (r0d[i] / r0u[i]),
                density_veto=not density[i],
                raw_density_low=low_raw[i],
                raw_density_at_or_above_four=high_raw[i],
                corrected_density_low=low_corrected[i],
            )
        )
    return dict(
        pressure_flow_faces=int(pressure_flow.sum()),
        all_cuts_faces=len(full),
        density_veto_faces=int((pressure_flow & ~density).sum()),
    ), detail


def measure(profiles, dest):
    bound(ENERGY, ENERGY_HASH)
    for name, pin in INPUT_PINS.items():
        bound(ARCHIVE / name, pin)
    candidates = {
        (r["case"], int(r["index"]), r["side"], r["variant"]): r
        for r in read(ARCHIVE / "patch_band_sensitivity.csv.gz")
    }
    frozen = read(ARCHIVE / "annual_sides.csv")
    for r in frozen:
        if candidates[r["case"], int(r["index"]), r["side"], "primary"] != r:
            raise ValueError("Frozen primary and sensitivity table differ")
    receipts = {(r["case"], int(r["index"])): r for r in read(ARCHIVE / "profile_receipts.csv")}
    examples = {
        case: min(
            (
                int(r["index"])
                for r in frozen
                if r["case"] == case and r["side"] == "negative_z" and r["spatially_qualified"] == "True"
            ),
            key=lambda i: (abs(i - 30), i),
        )
        for case in LAST
    }
    records, samples, review_planes, gates, zeros = [], [], [], [], {}
    for stock in read(ENERGY):
        case, index = stock["case"], int(stock["snapshot_index"])
        profile, meta = load_profile(profiles, stock)
        if not meta or meta["profile_sha256"] != receipts[case, index]["profile_sha256"]:
            raise ValueError(f"Missing or unbound profile for {case}/{index}")
        if index == 0:
            zeros[case] = profile
        delivery = float(stock["cumulative_net_gas_delivery_erg"])
        for side in SIDES:
            for name, (patch, _, _) in VARIANTS.items():
                row = candidates[case, index, side, name]
                if row["native_sha256"] != stock["current_h5_sha256"] or float(row["age_myr"]) != float(
                    stock["actual_age_myr"]
                ):
                    raise ValueError("Head and energy measurements refer to different snapshots")
                view, base = (outward(src, patch, side) for src in (profile, zeros[case]))
                loc = row["spatially_qualified"] == "True"
                bands = band_measurements(view, base, row) if row["front_kpc"] else {}
                jump = _rh_mach_from_pressure(bands["prs_jump_current"]) if bands else None
                if jump is not None and not math.isclose(jump, float(row["mach_pressure"]), rel_tol=2e-12):
                    raise ValueError("Recomputed pressure Mach differs from archived value")
                if index == 0:
                    status = "initial_reference"
                elif not loc:
                    status = (
                        "patch_or_band_disagreement"
                        if row["candidate_status"] == "unique_jump"
                        else row["candidate_status"]
                    )
                else:
                    status = "measured" if jump is not None else "noncompressive_pressure"
                data = dict(
                    case=case,
                    index=index,
                    age_myr=row["age_myr"],
                    side=side,
                    variant=name,
                    pressure_status=status,
                    mach_pressure=jump if status == "measured" else None,
                    candidate_mach_pressure=jump,
                )
                for factor, field in (("2p5", "native_lobe_2p5pV_erg"), ("4", "native_lobe_4pV_erg")):
                    deficit = 1 - float(stock[field]) / delivery if delivery else None
                    if delivery and not math.isclose(deficit, float(row["u_" + factor]), abs_tol=1e-13):
                        raise ValueError("Deficit differs from archived value")
                    data["deficit_" + factor] = deficit
                data.update(
                    {
                        k: row[k]
                        for k in (
                            "candidate_status",
                            "eligible_groups",
                            "track_status",
                            "jointly_qualified",
                            "front_kpc",
                            "local_tracer_tip_kpc",
                            "wider_tracer_tip_kpc",
                            "lobe_in_outer_50kpc",
                            "lobe_contacts_domain",
                            "wider_lobe_axial_wall",
                            "standoff_search_reaches_boundary",
                            "jump_window_at_outermost_cell",
                            "patch_area_kpc2",
                            "band_planes",
                            "gap_planes",
                            "downstream_inner_kpc",
                            "downstream_outer_kpc",
                            "upstream_inner_kpc",
                            "upstream_outer_kpc",
                            "mach_propagation",
                        )
                    }
                )
                data["mach_density"] = _rh_mach_from_density(bands["rho_jump_current"]) if bands else None
                data.update(bands)
                if name == "primary":
                    gate_counts, faces = count_density_rejections(view, base, row)
                    data.update(gate_counts)
                    gates.extend(faces)
                    data["profile_sha256"] = meta["profile_sha256"]
                    output_samples = None
                    if index == examples[case] and side == "negative_z":
                        front = float(row["front_kpc"])
                        extent = max(
                            8.0, 2 * (float(row["upstream_outer_kpc"]) - float(row["downstream_inner_kpc"]))
                        )
                        window = np.abs(view["r"] - front) <= extent
                        output_samples = samples
                    elif (case, index, side) in REVIEW:
                        tip = float(row["local_tracer_tip_kpc"])
                        margin = 3 * float(np.max(view["dz"]))
                        window = (view["r"] >= tip - margin) & (
                            view["r"] <= tip + max(5.0, tip / 4) + margin
                        )
                        output_samples = review_planes
                    if output_samples is not None:
                        for j in np.flatnonzero(window):
                            output_samples.append(
                                dict(
                                    case=case,
                                    index=index,
                                    side=side,
                                    lo_kpc=view["lo"][j],
                                    hi_kpc=view["hi"][j],
                                    p_current_erg_cm3=view["prs"][j] * P_CGS,
                                    p_initial_erg_cm3=base["prs"][j] * P_CGS,
                                    rho_current_g_cm3=view["rho"][j] * UNIT_DENSITY_CGS,
                                    max_tr1=view["max_tr1"][j],
                                )
                            )
                records.append(data)
    table(dest / "annual_sides.csv", [r for r in records if r["variant"] == "primary"])
    table(dest / "sampling_sides.csv.gz", [r for r in records if r["variant"] != "primary"])
    table(dest / "profile_windows.csv", samples)
    table(dest / "review_windows.csv", review_planes)
    table(dest / "candidate_faces.csv.gz", gates)


def rank(a, b):
    if len(a) < 3 or len(set(a)) < 2 or len(set(b)) < 2:
        return None
    return float(spearmanr(a, b).statistic)


def summaries(raw, alternative, dest):
    temporal, variant_stats, counts = [], [], []
    year_means = {}
    for case in LAST:
        selected = [r for r in raw if r["case"] == case and r["mach_pressure"]]
        all_sides = [r for r in raw if r["case"] == case and int(r["index"]) > 0]
        unlocated = [r for r in all_sides if not r["mach_pressure"]]
        mach = [float(r["mach_pressure"]) for r in selected]
        counts.append(
            dict(
                case=case,
                positive_sides=len(all_sides),
                located=len(selected),
                distinct_located_epochs=len({r["index"] for r in selected}),
                timed=sum(bool(r["mach_propagation"]) for r in selected),
                historical_joint=sum(r["jointly_qualified"] == "True" for r in selected),
                median_side_mach=np.median(mach),
                minimum_mach=min(mach),
                maximum_mach=max(mach),
                behind_wider_tip=sum(
                    float(r["front_kpc"]) < float(r["wider_tracer_tip_kpc"]) for r in selected
                ),
                outer_50kpc=sum(r["lobe_in_outer_50kpc"] == "True" for r in selected),
                candidate_faces=sum(int(r["pressure_flow_faces"]) for r in all_sides),
                density_veto_faces=sum(int(r["density_veto_faces"]) for r in all_sides),
                sides_with_density_veto=sum(int(r["density_veto_faces"]) > 0 for r in all_sides),
                sides_with_all_faces_vetoed=sum(
                    int(r["density_veto_faces"]) > 0 and int(r["all_cuts_faces"]) == 0 for r in all_sides
                ),
                **{
                    reason: sum(r["pressure_status"] == reason for r in unlocated)
                    for reason in (
                        "no_qualified_jump_in_window",
                        "no_complete_window_outside_tracer",
                        "patch_or_band_disagreement",
                        "multiple_jump_groups",
                    )
                },
            )
        )
        for side in (*SIDES, "side_mean_per_epoch"):
            by_index = defaultdict(list)
            for r in selected:
                if r["side"] == side or side == "side_mean_per_epoch":
                    by_index[int(r["index"])].append(r)
            indices = sorted(by_index)
            m = {i: np.mean([float(r["mach_pressure"]) for r in by_index[i]]) for i in indices}
            u = {i: float(by_index[i][0]["deficit_2p5"]) for i in indices}
            if side == "side_mean_per_epoch":
                year_means[case] = m
            paired = [i for i in indices if i - 1 in m]
            mv, uv = [m[i] for i in indices], [u[i] for i in indices]
            temporal.append(
                dict(
                    case=case,
                    side=side,
                    epochs=len(indices),
                    median_mach=float(np.median(mv)),
                    rank_mach_vs_deficit=rank(mv, uv),
                    rank_age_vs_mach=rank(indices, mv),
                    rank_age_vs_deficit=rank(indices, uv),
                    adjacent_annual_changes=len(paired),
                    rank_delta_mach_vs_delta_deficit=rank(
                        [m[i] - m[i - 1] for i in paired], [u[i] - u[i - 1] for i in paired]
                    ),
                )
            )
        primary = {(r["index"], r["side"]): r for r in selected}
        for name in VARIANTS:
            if name == "primary":
                continue
            candidates = [
                r for r in alternative if r["case"] == case and r["variant"] == name and int(r["index"]) > 0
            ]
            pairs = [(primary[r["index"], r["side"]], r) for r in candidates if r["mach_pressure"]]
            delta = [float(a["mach_pressure"]) / float(p["mach_pressure"]) - 1 for p, a in pairs]
            dist = [abs(float(a["front_kpc"]) - float(p["front_kpc"])) for p, a in pairs]
            same_face = [change for change, offset in zip(delta, dist) if offset == 0.0]
            variant_stats.append(
                dict(
                    case=case,
                    variant=name,
                    positive_sides=len(candidates),
                    unique_candidate=sum(r["candidate_status"] == "unique_jump" for r in candidates),
                    matched_primary_locations=len(pairs),
                    primary_locations=len(primary),
                    median_abs_offset_kpc=float(np.median(dist)),
                    max_abs_offset_kpc=max(dist),
                    same_face_pairs=len(same_face),
                    same_face_median_relative_change=np.median(same_face) if same_face else None,
                    **{
                        f"relative_change_{tag}": v
                        for tag, v in zip(
                            ("min", "p10", "median", "p90", "max"),
                            np.percentile(delta, [0, 10, 50, 90, 100]),
                        )
                    },
                )
            )
    common = sorted(set.intersection(*(set(m) for m in year_means.values())))
    for r in temporal:
        if r["side"] == "side_mean_per_epoch":
            r["epochs_shared_by_all_cases"] = len(common)
            r["median_mach_on_shared_epochs"] = float(np.median([year_means[r["case"]][i] for i in common]))
    table(dest / "within_case.csv", temporal)
    table(dest / "sampling_summary.csv", variant_stats)
    table(dest / "case_summary.csv", counts)
    return variant_stats


def decorate(ax):
    ax.grid(alpha=0.17)
    ax.spines[["right", "top"]].set_visible(False)


def tracks(raw, dest):
    fig, axes = plt.subplots(4, 2, figsize=(9.4, 10.6), sharex="row", sharey=True, layout="constrained")
    cmap, norm = plt.get_cmap("viridis"), plt.Normalize(0, 50)
    for k, case in enumerate(LAST):
        for col, side in enumerate(SIDES):
            ax = axes[k, col]
            rows = sorted(
                (r for r in raw if r["case"] == case and r["side"] == side), key=lambda r: int(r["index"])
            )
            mach = np.array([float(r["mach_pressure"] or "nan") for r in rows])
            age = [float(r["age_myr"]) for r in rows]
            for key, mark, style in (("deficit_2p5", "o", "-"), ("deficit_4", "s", "--")):
                u = [float(r[key] or "nan") for r in rows]
                ax.plot(mach, u, lw=0.85, c="#88909c", ls=style, zorder=1)
                ax.scatter(
                    mach,
                    u,
                    s=18,
                    c=age,
                    cmap=cmap,
                    norm=norm,
                    marker=mark,
                    edgecolors="white",
                    linewidths=0.23,
                    zorder=3,
                )
            ax.axhline(0, lw=0.8, color="#474f5d", zorder=2)
            ax.set_ylim(-0.66, 0.73)
            ax.set_title(f"{case}   {'−z' if col == 0 else '+z'}", loc="left", fontsize=11)
            decorate(ax)
            ax.tick_params(labelbottom=True)
    fig.suptitle("Energy missed by lobe enthalpy versus pressure-jump Mach", fontsize=15)
    fig.supxlabel("Pressure-jump Mach at the axial head")
    fig.supylabel("Bipolar enthalpy deficit  1 − H / D")
    axes[0, 0].legend(
        handles=[
            Line2D([], [], marker=mk, ls=sty, color="#4c5664", markersize=4, label=lb)
            for mk, sty, lb in (("o", "-", "2.5pV"), ("s", "--", "4pV"))
        ],
        ncol=2,
        loc="lower left",
        frameon=False,
        fontsize=9,
    )
    fig.colorbar(
        plt.cm.ScalarMappable(norm=norm, cmap=cmap),
        ax=axes.ravel().tolist(),
        label="True age (Myr)",
        shrink=0.66,
        aspect=28,
        pad=0.025,
    )
    fig.savefig(dest / "pressure_tracks.png", dpi=165)
    plt.close(fig)


def diagnostics(raw, variant_stats, dest):
    fig = plt.figure(figsize=(9.7, 7.2), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=(1.3, 0.85))
    for col, (field, title) in enumerate(
        (("mach_density", "Density jump"), ("mach_propagation", "Front propagation"))
    ):
        ax = fig.add_subplot(grid[0, col])
        all_pts = []
        for case, color in COLORS.items():
            subset = [r for r in raw if r["case"] == case and r["mach_pressure"] and r[field]]
            x, y = ([float(r[k]) for r in subset] for k in ("mach_pressure", field))
            ax.scatter(x, y, s=13, color=color, alpha=0.68, label=case, linewidths=0)
            all_pts.extend(y)
        x = np.array([0, 13])
        ax.fill_between(x, x / 1.5, x * 1.5, color="#eceef1", zorder=-1)
        ax.plot(x, x, ls="--", c="#4f5a63", lw=0.8)
        ax.set(
            xlim=(0, 13),
            ylim=(min(0, min(all_pts) - 0.3), max(13, max(all_pts) + 0.5)),
            xlabel="Pressure-jump Mach",
            ylabel=f"{title} Mach",
        )
        ax.set_title(title, loc="left", fontsize=12)
        decorate(ax)
        if not col:
            ax.legend(frameon=False, fontsize=8, ncol=2)
    ax = fig.add_subplot(grid[1, :])
    labels = {"disk1": "1 kpc disk", "disk4": "4 kpc disk", "near": "Near bands", "wide": "Wide bands"}
    for j, (case, color) in enumerate(COLORS.items()):
        for i, (name, label) in enumerate(labels.items()):
            entry = next(r for r in variant_stats if r["case"] == case and r["variant"] == name)
            low, mid, high = (
                100 * entry["relative_change_" + suffix] for suffix in ("p10", "median", "p90")
            )
            t = i + (j - 1.5) * 0.15
            ax.vlines(t, low, high, color=color, lw=2)
            ax.scatter(t, mid, s=26, color=color, zorder=4)
    ax.axhline(0, lw=0.7, color="#565656")
    ax.set_xticks(range(len(labels)), labels=labels.values())
    ax.set_ylabel("Change in pressure Mach (%)")
    ax.set_title("Sampling at matched heads: median and 10th–90th percentiles", loc="left", fontsize=12)
    decorate(ax)
    fig.savefig(dest / "pressure_diagnostics.png", dpi=165)
    plt.close(fig)


def profiles_plot(raw, example, dest):
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.8), layout="constrained")
    for ax, case in zip(axes.flat, LAST):
        planes = [s for s in example if s["case"] == case]
        r = next(
            r
            for r in raw
            if (r["case"], r["index"], r["side"]) == (case, planes[0]["index"], planes[0]["side"])
        )
        x = [float(s["lo_kpc"]) for s in planes] + [float(planes[-1]["hi_kpc"])]
        for field, style, color in (("current", "-", "#263552"), ("initial", "--", "#747b86")):
            ax.stairs(
                [float(s[f"p_{field}_erg_cm3"]) for s in planes],
                x,
                baseline=None,
                ls=style,
                color=color,
                lw=1.4,
            )
        for key, color in (("downstream", "#de885a"), ("upstream", "#4fa3a4")):
            low, high = (float(r[f"{key}_{suffix}_kpc"]) for suffix in ("inner", "outer"))
            ax.axvspan(low, high, color=color, alpha=0.22)
            ax.hlines(float(r[f"prs_{key}_current"]) * P_CGS, low, high, lw=3, color=color)
        ax.axvline(float(r["front_kpc"]), ls=":", lw=1, c="#353945")
        ax.set(yscale="log", xlabel="Outward axial distance (kpc)", ylabel="Gas pressure (erg cm⁻³)")
        ax.set_title(
            f"{case}, −z, {r['index']} Myr   ·   M = {float(r['mach_pressure']):.2f}",
            loc="left",
            fontsize=11,
        )
        decorate(ax)
    fig.suptitle("Archived axial pressure profiles and the two sampling bands", fontsize=14)
    fig.legend(
        handles=[
            Line2D([], [], c=c, ls=s, lw=w, label=l)
            for c, s, w, l in (
                ("#263552", "-", 1.5, "Current"),
                ("#747b86", "--", 1.5, "Initial"),
                ("#de885a", "-", 4, "Downstream mean"),
                ("#4fa3a4", "-", 4, "Upstream mean"),
                ("#353945", ":", 1, "Selected face"),
            )
        ],
        loc="outside lower center",
        ncol=5,
        frameon=False,
        fontsize=9,
    )
    fig.savefig(dest / "pressure_profiles.png", dpi=165)
    plt.close(fig)


def review_plot(raw, planes, gates, dest):
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.8), layout="constrained")
    for ax, (case, index, side) in zip(axes.flat, REVIEW):

        def matches(row):
            return row["case"] == case and int(row["index"]) == index and row["side"] == side

        info = next(r for r in raw if matches(r))
        sample = [r for r in planes if matches(r)]
        edges = [float(s["lo_kpc"]) for s in sample] + [float(sample[-1]["hi_kpc"])]
        for epoch, style, color in (("current", "-", "#263552"), ("initial", "--", "#747b86")):
            ax.stairs(
                [float(s[f"p_{epoch}_erg_cm3"]) for s in sample],
                edges,
                baseline=None,
                ls=style,
                color=color,
                lw=1.4,
            )
        for face in (g for g in gates if matches(g)):
            ax.axvline(
                float(face["face_kpc"]),
                color="#bc4829" if face["density_veto"] == "True" else "#3a958a",
                lw=1.3,
                alpha=0.85,
            )
        ax.axvline(float(info["local_tracer_tip_kpc"]), color="#855ea3", ls=":", lw=1.6)
        ax.set(yscale="log", xlabel="Outward axial distance (kpc)", ylabel="Gas pressure (erg cm⁻³)")
        desc = {
            "no_qualified_jump_in_window": "density cut",
            "patch_or_band_disagreement": "patch or band mismatch",
            "multiple_jump_groups": "two eligible groups",
        }[info["pressure_status"]]
        ax.set_title(
            f"{case}, {'−z' if side == 'negative_z' else '+z'}, {index} Myr   ·   {desc}",
            loc="left",
            fontsize=11,
        )
        decorate(ax)
    fig.suptitle("Four unqualified heads for spatial sampling review", fontsize=14)
    legend = (
        ("#263552", "-", "Current"),
        ("#747b86", "--", "Initial"),
        ("#855ea3", ":", "Local tracer tip"),
        ("#3a958a", "-", "Face passes all cuts"),
        ("#bc4829", "-", "Face vetoed by density"),
    )
    fig.legend(
        handles=[Line2D([], [], c=color, ls=style, label=label) for color, style, label in legend],
        loc="outside lower center",
        ncol=5,
        frameon=False,
        fontsize=9,
    )
    fig.savefig(dest / "pressure_location_review.png", dpi=165)
    plt.close(fig)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--profiles", type=Path, help="Directory of the 201 archived axial profiles to remeasure"
    )
    cli.add_argument(
        "--output",
        type=Path,
        default=OUTPUT,
        help="With no --profiles, redraw from the retained tables here",
    )
    args = cli.parse_args()
    if args.profiles:
        args.output.mkdir(parents=True, exist_ok=True)
        measure(args.profiles, args.output)
    raw, other, windows = (
        read(args.output / name)
        for name in ("annual_sides.csv", "sampling_sides.csv.gz", "profile_windows.csv")
    )
    variants = summaries(raw, other, args.output)
    tracks(raw, args.output)
    diagnostics(raw, variants, args.output)
    profiles_plot(raw, windows, args.output)
    review_plot(
        raw,
        read(args.output / "review_windows.csv"),
        read(args.output / "candidate_faces.csv.gz"),
        args.output,
    )


if __name__ == "__main__":
    main()
