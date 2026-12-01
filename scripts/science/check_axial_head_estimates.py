"""Independently enumerate the registered head tests on the 19 native clock anchors."""

import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import zipfile

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
C = 299792.458
GAMMA = 5 / 3
VARIANTS = {"primary": (2, 1, 2), "disk1": (1, 1, 2), "disk4": (3, 1, 2), "near": (2, 0, 2), "wide": (2, 1, 3)}


def independent_front(now, zero, side, patch, gap, count):
    indices = [i for i, z in enumerate(now["z"]) if (z < 0) == (side == "negative_z")]
    indices.sort(key=lambda i: abs(now["z"][i]))
    inner = [min(abs(now["z_edges"][i]), abs(now["z_edges"][i + 1])) for i in indices]
    outer = [max(abs(now["z_edges"][i]), abs(now["z_edges"][i + 1])) for i in indices]
    marked = [j for j, i in enumerate(indices) if now["max_tr1"][patch, i] > 0.001]
    if not marked:
        return None, 0
    tip = outer[max(marked)]
    elig = []

    def sample(profile, field, indices_in_band):
        numerator = math.fsum(
            float(profile[field][patch, indices[j]]) * (outer[j] - inner[j]) for j in indices_in_band
        )
        return numerator / math.fsum(outer[j] - inner[j] for j in indices_in_band)

    for j, R in enumerate(outer):
        down = tuple(range(j - gap - count + 1, j - gap + 1))
        up = tuple(range(j + gap + 1, j + gap + count + 1))
        if down[0] < 0 or up[-1] >= len(indices) - 1 or inner[down[0]] < tip or R - tip > max(5.0, tip / 4):
            continue
        rp, rr = [sample(now, f, down) / sample(now, f, up) for f in ("prs", "rho")]
        if not (rp > 1.05 and 1.05 < rr < 4):
            continue
        corrected = [
            ratio * sample(zero, f, up) / sample(zero, f, down) for ratio, f in ((rp, "prs"), (rr, "rho"))
        ]
        updrift = [sample(now, f, up) / sample(zero, f, up) for f in ("prs", "rho")]
        if min(corrected) <= 1.05 or min(updrift) < 0.75 or max(updrift) > 1.25:
            continue
        cs = math.sqrt(GAMMA * sample(now, "prs", up) / sample(now, "rho", up))
        uu = sample(now, "uout", up)
        if abs(uu) >= 0.5 * cs or sample(now, "uout", down) - uu < 0.1 * cs:
            continue
        strength = now["prs"][patch, indices[j]] / now["prs"][patch, indices[j + 1]]
        elig.append(
            (
                j,
                strength,
                dict(
                    front_kpc=R,
                    pressure_jump=rp,
                    density_jump=rr,
                    mach_pressure=math.sqrt((4 * rp + 1) / 5),
                    mach_density=math.sqrt(3 * rr / (4 - rr)),
                    u_up_out_kms=C * uu,
                    cs_up_kms=C * cs,
                ),
            )
        )
    runs = []
    for item in elig:
        if not runs or runs[-1][-1][0] != item[0] - 1:
            runs.append([])
        runs[-1].append(item)
    return (max(runs[-1], key=lambda each: each[1])[2], len(runs)) if runs else (None, 0)


def verify(profiles, products):
    with gzip.open(products / "patch_band_sensitivity.csv.gz", "rt") as fd:
        rows = {(r["case"], int(r["index"]), r["side"], r["variant"]): r for r in csv.DictReader(fd)}
    receipts = list(csv.DictReader((products / "annual_sides.csv").open()))

    def load(case, i):
        with np.load(profiles / f"{case}_{i:04d}.npz", allow_pickle=False) as archive:
            return {k: archive[k] for k in archive.files}

    checks, energies, contrasts, times = 0, 0, [], 0
    anchors = ASSETS / "native_clocks_2026-11-28/native_receipts.zip"
    if (
        hashlib.sha256(anchors.read_bytes()).hexdigest()
        != "4167bf854780352f3b0d915e13f184f850d2b1ed6a9a0055afce70a55278c8d3"
    ):
        raise ValueError("Native clock anchor archive changed")
    zeros = {}
    with zipfile.ZipFile(anchors) as native:
        for name in sorted(native.namelist()):
            x = json.loads(native.read(name))
            case, i = x["case"], x["index"]
            r = rows[case, i, "positive_z", "primary"]
            if x["native_sha256"] != r["native_sha256"] or x["actual_age_myr"] != float(r["age_myr"]):
                raise ValueError(f"Anchor input differs at {case}/{i}")
            sums = {
                f: sum(side[f"enthalpy_{t}pV_erg"] for side in x["sides"].values())
                for f, t in (("u_2p5", "2p5"), ("u_4", "4"))
            }
            for f, H in sums.items():
                if abs(1 - H / float(r["cumulative_delivery_erg"]) - float(r[f])) >= 1e-12:
                    raise ValueError(f"Native enthalpy contrast differs at {case}/{i}, {f}")
            energies += 1
            if not (profiles / f"{case}_0000.json").exists() or not (profiles / name).exists():
                continue
            if case not in zeros:
                zeros[case] = load(case, 0)
            p = load(case, i)
            for side in ("negative_z", "positive_z"):
                for variant, config in VARIANTS.items():
                    data = rows[case, i, side, variant]
                    found, n = independent_front(p, zeros[case], side, *config)
                    if n != int(data.get("eligible_groups") or 0) or (found is not None) != bool(
                        data.get("front_kpc")
                    ):
                        raise ValueError(f"Face enumeration differs at {case}/{i}/{side}/{variant}")
                    if found:
                        for key, value in found.items():
                            error = abs(value - float(data[key])) / max(abs(value), 1)
                            contrasts.append(error)
                            if error >= 1e-9:
                                raise ValueError(f"{key} differs at {case}/{i}/{side}/{variant}: {error:.6g}")
                    checks += 1
    for row in receipts:
        if not row.get("front_speed_kms"):
            continue
        case, i, side = row["case"], int(row["index"]), row["side"]
        left, right = (rows[case, k, side, "primary"] for k in (i - 1, i + 1))
        v = (float(right["front_kpc"]) - float(left["front_kpc"])) / (
            float(right["age_myr"]) - float(left["age_myr"])
        )
        v *= 3.0856775814913673e16 / (1e6 * 365.25 * 86400)
        mach = (v - float(row["u_up_out_kms"])) / float(row["cs_up_kms"])
        if not (
            math.isclose(v, float(row["front_speed_kms"]), rel_tol=1e-10, abs_tol=1e-10)
            and math.isclose(mach, float(row["mach_propagation"]), rel_tol=1e-10, abs_tol=1e-10)
        ):
            raise ValueError(f"Signed speed or Mach differs at {case}/{i}/{side}")
        scale = (float(left["local_dz_kpc"]) + float(right["local_dz_kpc"])) / 2
        scale *= 3.0856775814913673e16 / ((float(right["age_myr"]) - float(left["age_myr"])) * 3.15576e13)
        passes = mach - scale / float(row["cs_up_kms"]) > 1
        if not math.isclose(scale, float(row["half_cell_speed_scale_kms"]), rel_tol=1e-10) or passes != (
            row["posthoc_mach_minus_halfcell_exceeds_one"] == "True"
        ):
            raise ValueError(f"Half-cell sensitivity differs at {case}/{i}/{side}")
        times += 1
    out = dict(
        native_enthalpy_anchors=energies,
        independent_candidate_checks=checks,
        compared_candidate_values=len(contrasts),
        max_scaled_absolute_difference=max(contrasts, default=None),
        signed_primary_speeds_recalculated=times,
        shared_inputs="Frozen native profile arrays for front arithmetic; annual delivery for deficits. Anchor enthalpies use the separate native clock reader.",
    )
    (products / "independent_checks.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles", type=Path, required=True)
    parser.add_argument("--products", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.profiles, args.products), indent=2))
