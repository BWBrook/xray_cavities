"""Match frozen axial-head tracks and gas-motion diagnostics to the annual bipolar enthalpy deficits."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import spearmanr

from measure_axial_head_profiles import PATCHES, EXTREMA, MEANS, LAST
from pluto_h5_level3_ambient_extract import GAMMA_GAS, UNIT_LENGTH_CM, UNIT_VELOCITY_CMS
from snapshot_energy import SECONDS_PER_MYR
from snapshot_shocks import contiguous_runs, _rh_mach_from_pressure, _rh_mach_from_density

ROOT = Path(__file__).resolve().parents[2]
ENERGY = ROOT / "docs/science/assets/four_case_energy_partition_2026-11-26/snapshots.csv"
ENERGY_HASH = "71ad8882566f5e3e795448696eac3dc1f0b0c1dccae4b1144b28c77cbdab56cf"
HISTORIC = ROOT / "docs/science/assets/four_case_shock_partition_2026-11-26/axial_evidence.csv"
HISTORIC_HASH = "e124a92eb6612e5a90c1eb1d0edf5bc1a66266e1fd5a22854a8209a7a6a1a558"
TIPS_HASH = "11b20035cf6b3762a9f97c9535337c51d3e53a5e4da8946f6fd89ec7147ba5c9"
ATMOSPHERE = ROOT / "docs/science/assets/native_clocks_2026-11-28/initial_atmospheres.csv"
ATMOSPHERE_HASH = "898b7ab09d82b1513689ed8224d580b470f93247cbb0598fa87dccdb15f0c887"
PROTOCOL = ROOT / "docs/science/axial_head_protocol_2026-12-01.md"
PROTOCOL_HASH = "c96c7c8f14feb8b94dc3d3deaf295aa649efdc81f10eafe4ee3efe9f8d974762"
READER_HASHES = {
    "16b9f2562fbd9be81949fc2391452782fb4f1e1ffb34a4a0d67c6221834a9427",
    "9d72a57a0c79d3e8e7ad1dcdcf668c8bd6cae4a823939b221fa4204b4a7fb016",
}
REG_HASH = "2adb3221da4ed806f6d42f33be3d37dc2c2c7fc4039c785c68d3b4abf8a098b6"
FIXED = {
    c: ROOT / "private_archive" / p / "results" / f"fixed_{c}_full"
    for c, p in {
        "C-HI": "turn18_high_review_2026-11-18/stage",
        "G-HI": "turn18_high_review_2026-11-18/stage",
        "C-LO": "turn18_clo_review_2026-11-16/capture/stage",
        "G-LO": "turn18_glo_fixed_2026-11-18/stage",
    }.items()
}
SIDES = ("negative_z", "positive_z")
VARIANTS = {"primary": (2, 1, 2), "disk1": (1, 1, 2), "disk4": (3, 1, 2), "near": (2, 0, 2), "wide": (2, 1, 3)}
KMS = UNIT_VELOCITY_CMS / 1e5
KPC_MYR = UNIT_LENGTH_CM / SECONDS_PER_MYR / 1e5


def bound(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Digest differs: {path.name}")
    return data


def table(path, rows):
    names = list(dict.fromkeys(k for row in rows for k in row))
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=names, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    payload = text.getvalue().encode()
    path.write_bytes(gzip.compress(payload, mtime=0) if path.suffix == ".gz" else payload)


def outward(profile, patch, side):
    z, e = profile["z"], profile["z_edges"]
    idx = np.flatnonzero(z < 0)[::-1] if side == "negative_z" else np.flatnonzero(z >= 0)
    lo, hi = np.minimum(abs(e[idx]), abs(e[idx + 1])), np.maximum(abs(e[idx]), abs(e[idx + 1]))
    return {
        **{k: profile[k][patch, idx] for k in (*MEANS, *EXTREMA)},
        "r": abs(z[idx]),
        "lo": lo,
        "hi": hi,
        "dz": e[idx + 1] - e[idx],
    }


def motion(v):
    h = np.flatnonzero(v["max_mach_out"] > 1)
    ambient = np.flatnonzero(v["frac_sup_ambient"] > 0)
    q = np.flatnonzero((v["mach_out"][1:] > 1) & (v["mach_out"][:-1] > 1)) + 1
    row = {
        "raw_farthest_cell_center_kpc": None,
        "raw_mach_out": None,
        "raw_mach_3d": None,
        "raw_tr1_at_fastest": None,
        "raw_supersonic_area_fraction": None,
        "raw_supersonic_ambient_area_fraction": None,
        "mean_farthest_plane_center_kpc": None,
        "mean_plane_mach_out": None,
        "raw_motion_gas": "no_supersonic_cell",
        "farthest_supersonic_ambient_cell_center_kpc": v["r"][ambient[-1]] if len(ambient) else None,
    }
    if len(h):
        j = h[-1]
        row.update(
            raw_farthest_cell_center_kpc=v["r"][j],
            raw_mach_out=v["max_mach_out"][j],
            raw_mach_3d=v["mach_3d_at_max_mach"][j],
            raw_tr1_at_fastest=v["tr1_at_max_mach"][j],
            raw_supersonic_area_fraction=v["frac_sup"][j],
            raw_supersonic_ambient_area_fraction=v["frac_sup_ambient"][j],
        )
        if v["frac_sup_ambient"][j] == 0:
            row["raw_motion_gas"] = "tracer_lobe"
        elif v["frac_sup_ambient"][j] == v["frac_sup"][j]:
            row["raw_motion_gas"] = "ambient"
        else:
            row["raw_motion_gas"] = "mixed_farthest_plane"
    if len(q):
        row.update(mean_farthest_plane_center_kpc=v["r"][q[-1]], mean_plane_mach_out=v["mach_out"][q[-1]])
    return row


def candidate(v, zero, gap, n):
    marked = np.flatnonzero(v["max_tr1"] > 0.001)
    if not len(marked):
        return {"candidate_status": "no_local_tracer", "eligible_groups": 0}
    tip = float(v["hi"][marked[-1]])
    j = np.arange(gap + n - 1, len(v["r"]) - gap - n)
    down = j[:, None] + np.arange(1 - gap - n, 1 - gap)
    up = j[:, None] + np.arange(1 + gap, 1 + gap + n)
    limit = tip + max(5.0, 0.25 * tip)
    search = (v["lo"][down[:, 0]] >= tip) & (v["hi"][j] <= limit)
    j, down, up = j[search], down[search], up[search]
    row = dict(
        local_tracer_tip_kpc=tip,
        eligible_groups=0,
        n_candidate_faces=len(j),
        search_standoff_limit_kpc=limit - tip,
        standoff_search_reaches_boundary=bool(limit >= v["lo"][-1]),
        jump_window_at_outermost_cell=False,
    )
    if not len(j):
        return dict(row, candidate_status="no_complete_window_outside_tracer")

    def mean(src, key, sample):
        width = src["dz"][sample]
        return (width * src[key][sample]).sum(axis=1) / width.sum(axis=1)

    pd, pu = mean(v, "prs", down), mean(v, "prs", up)
    rd, ru = mean(v, "rho", down), mean(v, "rho", up)
    pdu0, pu0 = mean(zero, "prs", down), mean(zero, "prs", up)
    rdu0, ru0 = mean(zero, "rho", down), mean(zero, "rho", up)
    pr, rr = pd / pu, rd / ru
    pr_corr, rr_corr = pr / (pdu0 / pu0), rr / (rdu0 / ru0)
    cs = np.sqrt(GAMMA_GAS * pu / ru)
    ud, uu = mean(v, "uout", down), mean(v, "uout", up)
    clean = (pr > 1.05) & (rr > 1.05) & (rr < 4) & (pr_corr > 1.05) & (rr_corr > 1.05)
    row["n_faces_both_thermodynamic_jumps"] = int(clean.sum())
    clean &= (ud - uu) >= 0.1 * cs
    row["n_faces_thermodynamic_and_velocity_jump"] = int(clean.sum())
    clean &= (abs(pu / pu0 - 1) <= 0.25) & (abs(ru / ru0 - 1) <= 0.25) & (abs(uu) < 0.5 * cs)
    row["jump_window_at_outermost_cell"] = bool(np.any(clean & (up[:, -1] == len(v["r"]) - 1)))
    eligible = np.flatnonzero(clean & (up[:, -1] < len(v["r"]) - 1))
    groups = contiguous_runs(eligible)
    if not groups:
        return dict(row, candidate_status="no_qualified_jump_in_window")
    outer = groups[-1]
    m = int(outer[np.argmax(v["prs"][j[outer]] / v["prs"][j[outer] + 1])])
    k = j[m]
    row.update(
        candidate_status="unique_jump" if len(groups) == 1 else "multiple_jump_groups",
        eligible_groups=len(groups),
        front_kpc=v["hi"][k],
        standoff_kpc=v["hi"][k] - tip,
        local_dz_kpc=v["dz"][k],
        downstream_inner_kpc=v["lo"][down[m, 0]],
        downstream_outer_kpc=v["hi"][down[m, -1]],
        upstream_inner_kpc=v["lo"][up[m, 0]],
        upstream_outer_kpc=v["hi"][up[m, -1]],
        downstream_width_min_kpc=v["dz"][down[m]].min(),
        downstream_width_max_kpc=v["dz"][down[m]].max(),
        upstream_width_min_kpc=v["dz"][up[m]].min(),
        upstream_width_max_kpc=v["dz"][up[m]].max(),
        pressure_jump=pr[m],
        density_jump=rr[m],
        gradient_corrected_pressure_jump=pr_corr[m],
        gradient_corrected_density_jump=rr_corr[m],
        mach_pressure=_rh_mach_from_pressure(pr[m]),
        mach_density=_rh_mach_from_density(rr[m]),
        u_down_out_kms=ud[m] * KMS,
        u_up_out_kms=uu[m] * KMS,
        cs_up_kms=cs[m] * KMS,
        cs_initial_up_kms=math.sqrt(GAMMA_GAS * pu0[m] / ru0[m]) * KMS,
        upstream_prs_over_initial=pu[m] / pu0[m],
        upstream_rho_over_initial=ru[m] / ru0[m],
        axial_face_margin_kpc=v["hi"][-1] - v["hi"][k],
    )
    for prefix, sample in (("up", up), ("down", down)):
        for label, field in (("vx", "vx1"), ("vy", "vx2"), ("mean_speed3d", "speed")):
            row[f"{label}_{prefix}_kms"] = mean(v, field, sample)[m] * KMS
    return row


def spatial(rows):
    primary = rows["primary"]
    for name, row in rows.items():
        if row.get("front_kpc") is not None and primary.get("front_kpc") is not None:
            row["offset_from_primary_kpc"] = row["front_kpc"] - primary["front_kpc"]
        row["spatially_qualified"] = False
        if row["candidate_status"] != "unique_jump" or primary["candidate_status"] != "unique_jump":
            continue
        tolerance = max(1.0, 2 * primary["local_dz_kpc"])

        def matches(option):
            alt = rows[option]
            return (
                alt["candidate_status"] == "unique_jump"
                and abs(alt["front_kpc"] - primary["front_kpc"]) <= tolerance
            )

        row["spatially_qualified"] = bool(
            any(matches(s) for s in ("disk1", "disk4"))
            and any(matches(s) for s in ("near", "wide"))
            and abs(row["front_kpc"] - primary["front_kpc"]) <= tolerance
        )


def track(rows, sensitivity=False):
    def use(r):
        return r["candidate_status"] == "unique_jump" if sensitivity else r["spatially_qualified"]

    for i, row in rows.items():
        row["jointly_qualified"] = False
        if not use(row):
            row["track_status"] = (
                "patch_or_band_disagreement"
                if row["candidate_status"] == "unique_jump"
                else row["candidate_status"]
            )
            continue
        a, b = rows.get(i - 1), rows.get(i + 1)
        if a is None or b is None or not all(use(x) for x in (a, b)):
            row["track_status"] = "missing_adjacent_qualified_head"
            continue
        if any(x["wider_lobe_axial_wall"] for x in (a, row, b)):
            row["track_status"] = "axial_boundary_contact"
            continue
        continuous = True
        for left, right in ((a, row), (row, b)):
            dt = right["age_myr"] - left["age_myr"]
            if dt <= 0:
                raise ValueError("Native output age does not increase")
            if abs(right["front_kpc"] - left["front_kpc"]) * KPC_MYR / dt > 0.1 * KMS or abs(
                right["standoff_kpc"] - left["standoff_kpc"]
            ) > max(4.0, 0.15 * min(left["local_tracer_tip_kpc"], right["local_tracer_tip_kpc"])):
                continuous = False
        if not continuous:
            row["track_status"] = "possible_feature_switch"
            continue
        dt = b["age_myr"] - a["age_myr"]
        speed = (b["front_kpc"] - a["front_kpc"]) * KPC_MYR / dt
        mach = (speed - row["u_up_out_kms"]) / row["cs_up_kms"]
        m = (mach, row["mach_density"], row["mach_pressure"])
        qualified = bool(mach > 1 and max(m) <= 1.5 * min(m) and row["spatially_qualified"])
        status = "qualified_axial_estimate" if qualified else "propagation_jump_mismatch"
        if sensitivity and not row["spatially_qualified"]:
            status = "sensitivity_track_disagrees_with_primary"
        speed_scale = 0.5 * (a["local_dz_kpc"] + b["local_dz_kpc"]) * KPC_MYR / dt
        row.update(
            front_speed_kms=speed,
            mach_propagation=mach,
            mach_initial_cs=(speed - row["u_up_out_kms"]) / row["cs_initial_up_kms"],
            half_cell_speed_scale_kms=speed_scale,
            half_cell_mach_scale=speed_scale / row["cs_up_kms"],
            posthoc_mach_minus_halfcell_exceeds_one=bool(mach - speed_scale / row["cs_up_kms"] > 1),
            left_index=i - 1,
            right_index=i + 1,
            fit_span_myr=dt,
            jointly_qualified=qualified,
            track_status=status,
        )
        if row.get("initial_atmosphere_cs_at_front_kms"):
            row["mach_initial_atmosphere_at_front"] = (speed - row["u_up_out_kms"]) / row[
                "initial_atmosphere_cs_at_front_kms"
            ]


def load_profile(directory, r):
    case, i = r["case"], int(r["snapshot_index"])
    receipt = directory / f"{case}_{i:04d}.json"
    if not receipt.exists():
        return None, None
    meta = json.loads(receipt.read_bytes())
    if (
        meta["case"] != case
        or meta["index"] != i
        or meta["actual_age_myr"] != float(r["actual_age_myr"])
        or meta["native_sha256"] != r["current_h5_sha256"]
        or meta["fixed_receipt_sha256"] != r["fixed_snapshot_sha256"]
        or meta["registration_sha256"] != REG_HASH
        or meta["reader_sha256"] not in READER_HASHES
        or meta["patches"] != list(PATCHES)
    ):
        raise ValueError(f"Input identity mismatch for {case}/{i}")
    raw = bound(receipt.with_suffix(".npz"), meta["profile_sha256"])
    with np.load(io.BytesIO(raw), allow_pickle=False) as z:
        return {k: z[k] for k in z.files}, meta


def check_earlier_glo_profile(p, i, age):
    path = (
        ROOT
        / "docs/science/assets/g_lo_snapshot_science_2026-08-14/fluid/per_snapshot"
        / f"snapshot_{i:04d}_axial_profile.csv"
    )
    data = path.read_bytes()
    old = list(csv.DictReader(io.StringIO(data.decode())))
    if not np.allclose(p["z"], [float(r["z_kpc"]) for r in old], rtol=0, atol=1e-8) or any(
        abs(float(r["actual_time_myr"]) - age) > 1e-6 for r in old
    ):
        raise ValueError("G-LO historical profile at a different time or native z grid")
    row = dict(index=i, age_myr=age, plane_count=len(old), historical_sha256=hashlib.sha256(data).hexdigest())
    for new, oldkey in (("rho", "rho_code"), ("prs", "pressure_code"), ("uout", "vz_code")):
        v = np.asarray([float(r[oldkey]) for r in old])
        if new == "uout":
            v = v * np.sign(p["z"])
        diff = abs(p[new][2] - v)
        row[new + "_max_abs_error"] = float(max(diff))
        scale = float(np.max(abs(v)))
        row[new + "_max_error_over_peak"] = float(max(diff) / scale) if scale else None
        if new != "uout":
            row[new + "_max_relative_error"] = float(max(diff / v))
    return row


def write_plots(primary, directory):
    sides = dict(negative_z=("#2d67a3", "−z"), positive_z=("#ac4b27", "+z"))
    fig, axes = plt.subplots(4, 3, figsize=(11, 9.6), sharex=True, layout="constrained")
    joint, jaxes = plt.subplots(4, 2, figsize=(8.4, 9.2), sharex="row", sharey="col", layout="constrained")
    for k, case in enumerate(LAST):
        for s, (color, side) in sides.items():
            rows = [r for r in primary if (r["case"], r["side"]) == (case, s)]
            age = np.array([r["age_myr"] for r in rows])

            def vals(key, qualified=None):
                return np.array(
                    [
                        r.get(key) if r.get(key) is not None and (qualified is None or r[qualified]) else np.nan
                        for r in rows
                    ]
                )

            ax = axes[k]
            ax[0].plot(age, vals("raw_farthest_cell_center_kpc"), ":", color=color, linewidth=0.9)
            ax[0].plot(
                age, vals("front_kpc", "spatially_qualified"), ".-", color=color, ms=2, linewidth=1, label=side
            )
            ax[1].plot(age, vals("front_speed_kms"), ".-", color=color, ms=2, linewidth=1)
            ax[2].plot(age, vals("mach_propagation"), ".-", color=color, ms=2, linewidth=1)
            ax[2].scatter(age, vals("mach_propagation", "jointly_qualified"), s=9, color=color)
            for col, tag in enumerate(("u_2p5", "u_4")):
                x, y = vals("mach_propagation", "jointly_qualified"), vals(tag)
                valid = np.isfinite(x) & np.isfinite(y)
                jaxes[k, col].plot(x, np.where(valid, y, np.nan), color=color, linewidth=0.7)
                jaxes[k, col].scatter(
                    x[valid],
                    y[valid],
                    c=age[valid],
                    vmin=0,
                    vmax=50,
                    cmap="viridis",
                    s=16,
                    marker="o" if s == "negative_z" else "^",
                    edgecolors=color,
                    linewidths=0.5,
                )
        axes[k, 0].set_ylabel(case)
        jaxes[k, 0].set_ylabel(f"{case}    $1-H/D$")
        for a in jaxes[k]:
            a.axhline(0, color=".7", lw=0.7)
        if not any(r["jointly_qualified"] for r in primary if r["case"] == case):
            for a in jaxes[k]:
                a.text(0.5, 0.65, "No qualified axial strength", transform=a.transAxes, ha="center", fontsize=8)
    for a, h in zip(axes[0], ("Head distance (kpc)", "Signed front speed (km/s)", "Upstream-relative Mach")):
        a.set_title(h, fontsize=10)
    for a in axes[-1]:
        a.set_xlabel("Actual age (Myr)")
    for a in jaxes[-1]:
        a.set_xlabel("Upstream-relative Mach")
    axes[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle("Axial histories   ·   dotted distance: farthest supersonic disk cell")
    joint.suptitle("Native bipolar enthalpy deficit   ·   circles −z, triangles +z")
    for a, h in zip(jaxes[0], ("2.5pV", "4pV")):
        a.set_title(h)
    joint.colorbar(
        plt.cm.ScalarMappable(norm=plt.Normalize(0, 50), cmap="viridis"),
        ax=jaxes.ravel().tolist(),
        label="Actual age (Myr)",
        fraction=0.035,
    )
    for f, n in ((fig, "histories.png"), (joint, "enthalpy_deficit_vs_mach.png")):
        f.savefig(directory / n, dpi=155)
        plt.close(f)


def build(directory, output, tip_table=None):
    bound(PROTOCOL, PROTOCOL_HASH)
    inventory = list(csv.DictReader(io.StringIO(bound(ENERGY, ENERGY_HASH).decode())))
    atm = list(csv.DictReader(io.StringIO(bound(ATMOSPHERE, ATMOSPHERE_HASH).decode())))
    atmospheres = {
        env: np.array(
            [[float(r["radius_kpc"]), float(r["sound_speed_km_s"])] for r in atm if r["environment"] == env]
        ).T
        for env in ("C", "G")
    }
    old = {
        (r["case"], int(r["snapshot_index"]), r["side"]): r
        for r in csv.DictReader(io.StringIO(bound(HISTORIC, HISTORIC_HASH).decode()))
    }
    cached_tips = (
        {
            (r["case"], int(r["index"])): r
            for r in csv.DictReader(io.StringIO(bound(tip_table, TIPS_HASH).decode()))
        }
        if tip_table
        else {}
    )
    output.mkdir(parents=True, exist_ok=True)
    zeros, tracks, allmotion, sources, checks, tips = {}, {}, [], [], [], []
    for r in inventory:
        case, i = r["case"], int(r["snapshot_index"])
        age = float(r["actual_age_myr"])
        if i < 0 or i > LAST[case] or (case, i) in tracks:
            raise ValueError("Unexpected or duplicate science index")
        p, meta = load_profile(directory, r)
        if i == 0:
            zeros[case] = p
        if tip_table:
            found = cached_tips[case, i]
            if (
                found["fixed_sha256"] != r["fixed_snapshot_sha256"]
                or found["native_sha256"] != r["current_h5_sha256"]
                or float(found["age_myr"]) != age
            ):
                raise ValueError("Signed lobe tip and native energy input differ")
            side_tip = {side: float(found[side + "_kpc"]) for side in SIDES}
        else:
            full = json.loads(bound(FIXED[case] / f"snapshot_{i:04d}.json", r["fixed_snapshot_sha256"]))
            extent = full["operational_coverage"]["current_cocoon"]["extent"]
            side_tip = {
                "negative_z": -extent["minimum_cell_face_kpc_xyz"][2],
                "positive_z": extent["maximum_cell_face_kpc_xyz"][2],
            }
        tips.append(
            dict(
                case=case,
                index=i,
                age_myr=age,
                **{side + "_kpc": v for side, v in side_tip.items()},
                native_sha256=r["current_h5_sha256"],
                fixed_sha256=r["fixed_snapshot_sha256"],
            )
        )
        D = float(r["cumulative_net_gas_delivery_erg"])
        H, H4 = (float(r[key]) for key in ("native_lobe_2p5pV_erg", "native_lobe_4pV_erg"))
        if not math.isclose(H4, 1.6 * H, rel_tol=1e-12) or (D == 0) != (i == 0):
            raise ValueError("Native energy, age or delivery mismatch")
        if meta:
            sources.append(meta)
        if p is not None and case == "G-LO" and i % 10 == 0:
            checks.append(check_earlier_glo_profile(p, i, age))
        tracks[case, i] = {}
        for side in SIDES:
            wide_tip = side_tip[side]
            earlier = old[case, i, side]
            if not math.isclose(float(earlier["actual_age_myr"]), age, rel_tol=1e-12):
                raise ValueError("Old axial locator and native age differ")
            old_radius = float(earlier["shock_distance_kpc"]) if earlier["shock_distance_kpc"] else None
            base = dict(
                case=case,
                index=i,
                age_myr=age,
                side=side,
                cumulative_delivery_erg=D,
                bipolar_2p5pV_erg=H,
                bipolar_4pV_erg=H4,
                ratio_2p5=H / D if D else None,
                ratio_4=H4 / D if D else None,
                u_2p5=1 - H / D if D else None,
                u_4=1 - H4 / D if D else None,
                wider_tracer_tip_kpc=wide_tip,
                lobe_clearance_kpc=float(r["cocoon_clearance_kpc"]),
                earlier_unqualified_tube_position_kpc=old_radius,
                earlier_tube_minus_wider_tip_kpc=old_radius - wide_tip if old_radius is not None else None,
                lobe_in_outer_50kpc=float(r["cocoon_clearance_kpc"]) <= 50,
                lobe_contacts_domain=r["cocoon_contacts_domain"] == "True",
                native_sha256=r["current_h5_sha256"],
                fixed_sha256=r["fixed_snapshot_sha256"],
            )
            views, raw = {}, {}
            if p is not None:
                for h, name in enumerate(PATCHES):
                    views[h] = outward(p, h, side)
                    raw[h] = motion(views[h])
                    allmotion.append(
                        {**{k: base[k] for k in ("case", "index", "age_myr", "side")}, "patch": name, **raw[h]}
                    )
                base.update(raw[2])
            variants = {}
            for variant, (h, gap, n) in VARIANTS.items():
                row = dict(
                    base,
                    variant=variant,
                    patch=PATCHES[h],
                    band_planes=n,
                    gap_planes=gap,
                    wider_lobe_axial_wall=None,
                )
                if p is None or zeros[case] is None:
                    row.update(
                        candidate_status="awaiting_current_profile" if p is None else "awaiting_initial_profile"
                    )
                else:
                    z = outward(zeros[case], h, side)
                    if not np.array_equal(z["r"], views[h]["r"]):
                        raise ValueError("Current/initial native axes differ")
                    row.update(raw[h])
                    row.update(candidate(views[h], z, gap, n))
                    row.update(
                        wider_lobe_axial_wall=bool(wide_tip >= views[h]["hi"][-1] - 1.0e-6),
                        patch_area_kpc2=p["patch_area_kpc2"][h],
                        patch_cells=int(p["xy_cells"][h]),
                        min_patch_cell_width_kpc=p["min_xy_width_kpc"][h],
                        max_patch_cell_width_kpc=p["max_xy_width_kpc"][h],
                    )
                    if row.get("front_kpc") is not None:
                        row["front_minus_wider_tip_kpc"] = row["front_kpc"] - wide_tip
                        proxy = row["raw_farthest_cell_center_kpc"]
                        row["raw_motion_minus_front_kpc"] = (
                            proxy - row["front_kpc"] if proxy is not None else None
                        )
                        radii, sounds = atmospheres[case[0]]
                        R = row["front_kpc"]
                        row["initial_atmosphere_cs_at_front_kms"] = (
                            np.interp(R, radii, sounds) if radii[0] <= R <= radii[-1] else None
                        )
                variants[variant] = row
            spatial(variants)
            tracks[case, i][side] = variants
    if len(tracks) != sum(t + 1 for t in LAST.values()):
        raise ValueError("Missing annual energy stock")
    for case, end in LAST.items():
        for side in SIDES:
            for name in VARIANTS:
                track({i: tracks[case, i][side][name] for i in range(end + 1)}, sensitivity=name != "primary")
            for i in range(end + 1):
                variants = tracks[case, i][side]
                for row in variants.values():
                    for field in ("front_speed_kms", "mach_propagation"):
                        if field in row and field in variants["primary"]:
                            row[field + "_minus_primary"] = row[field] - variants["primary"][field]
    primary = [v["primary"] for sides in tracks.values() for v in sides.values()]
    allrows = [r for sides in tracks.values() for v in sides.values() for r in v.values()]
    table(output / "annual_sides.csv", primary)
    table(output / "whole_lobe_tip_faces.csv", tips)
    bound(output / "whole_lobe_tip_faces.csv", TIPS_HASH)
    table(output / "patch_band_sensitivity.csv.gz", allrows)
    if allmotion:
        table(output / "motion_proxies.csv.gz", allmotion)
    if sources:
        table(output / "profile_receipts.csv", sources)
    if checks:
        table(output / "glo_historical_profile_check.csv", checks)
    geometry_summary = []
    for case in LAST:
        for name in ("disk1", "disk4", "near", "wide"):
            pairs = [
                (v["primary"], v[name])
                for (c, i), sides in tracks.items()
                if c == case and i > 0
                for v in sides.values()
            ]
            unique = [(p, a) for p, a in pairs if p["candidate_status"] == "unique_jump"]
            joint_position = [(p, a) for p, a in unique if a["candidate_status"] == "unique_jump"]
            item = dict(
                case=case,
                variant=name,
                primary_unique_positions=len(unique),
                both_unique_positions=len(joint_position),
                primary_timed=sum("front_speed_kms" in p for p, _ in pairs),
            )
            for field, group in (
                ("front_kpc", joint_position),
                ("front_speed_kms", pairs),
                ("mach_propagation", pairs),
            ):
                diffs = [abs(float(a[field]) - float(p[field])) for p, a in group if field in p and field in a]
                item[field + "_pairs"] = len(diffs)
                item[field + "_median_absolute_difference"] = float(np.median(diffs)) if diffs else None
                item[field + "_max_absolute_difference"] = max(diffs, default=None)
            geometry_summary.append(item)
    table(output / "geometry_sensitivity_summary.csv", geometry_summary)
    counts = {}
    by_case = []
    for case in LAST:
        counts[case] = {}
        full = [r for r in primary if r["case"] == case and r["index"] > 0]
        eligible = [r for r in full if r["jointly_qualified"]]
        at_age = {}
        for row in eligible:
            at_age.setdefault(row["index"], []).append(row)
        by_case.append(
            dict(
                case=case,
                positive_age_sides=len(full),
                spatial=sum(r["spatially_qualified"] for r in full),
                timed=sum(r.get("mach_propagation") is not None for r in full),
                frozen_pass=len(eligible),
                median_side_age_mach=float(np.median([r["mach_propagation"] for r in eligible]))
                if eligible
                else None,
                median_side_age_u2p5=float(np.median([r["u_2p5"] for r in eligible])) if eligible else None,
                median_equal_age_mach=float(
                    np.median([np.median([r["mach_propagation"] for r in sides]) for sides in at_age.values()])
                )
                if eligible
                else None,
                median_equal_age_u2p5=float(np.median([sides[0]["u_2p5"] for sides in at_age.values()]))
                if eligible
                else None,
                posthoc_above_sonic_after_half_cell_scale=sum(
                    r["posthoc_mach_minus_halfcell_exceeds_one"] for r in eligible
                ),
                distinct_pass_ages=len({r["index"] for r in eligible}),
                first_pass_age_myr=min((r["age_myr"] for r in eligible), default=None),
                last_pass_age_myr=max((r["age_myr"] for r in eligible), default=None),
                all_min_u2p5=min(r["u_2p5"] for r in full),
                all_max_u2p5=max(r["u_2p5"] for r in full),
                pass_min_u2p5=min((r["u_2p5"] for r in eligible), default=None),
                pass_max_u2p5=max((r["u_2p5"] for r in eligible), default=None),
            )
        )
        for side in SIDES:
            ss = [r for r in primary if r["case"] == case and r["side"] == side and r["index"] > 0]
            qq = [r for r in ss if r["jointly_qualified"]]
            rho = (
                float(spearmanr([r["mach_propagation"] for r in qq], [r["u_2p5"] for r in qq]).statistic)
                if len(qq) >= 3
                else None
            )
            counts[case][side] = dict(
                positive_ages=len(ss),
                spatial=sum(r["spatially_qualified"] for r in ss),
                timed=sum(r.get("mach_propagation") is not None for r in ss),
                joint=len(qq),
                joint_above_sonic_after_half_cell_scale=sum(
                    r["posthoc_mach_minus_halfcell_exceeds_one"] for r in qq
                ),
                mach_range=[min(r["mach_propagation"] for r in qq), max(r["mach_propagation"] for r in qq)]
                if qq
                else None,
                spearman_mach_u2p5=rho if rho is not None and math.isfinite(rho) else None,
            )
    table(output / "case_summary.csv", by_case)
    summary = dict(
        protocol_sha256=PROTOCOL_HASH,
        energy_sha256=ENERGY_HASH,
        historic_locator_sha256=HISTORIC_HASH,
        initial_radial_atmosphere_sha256=ATMOSPHERE_HASH,
        whole_lobe_tips_sha256=hashlib.sha256((output / "whole_lobe_tip_faces.csv").read_bytes()).hexdigest(),
        native_snapshot_count=len(sources),
        annual_bipolar_energy_rows=len(tracks),
        positive_annual_energy_rows=sum(LAST.values()),
        counts=counts,
    )
    (output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    write_plots(primary, output)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--tips",
        type=Path,
        help="Published signed whole-lobe tip table; omit to read the original fixed-region receipts",
    )
    args = parser.parse_args()
    print(json.dumps(build(args.profiles, args.output, args.tips), indent=2))
