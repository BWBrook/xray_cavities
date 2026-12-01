"""Package or independently replay the first numerically qualified axial-head example without site access."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile

import numpy as np

from check_axial_head_estimates import VARIANTS, independent_front


PRIMITIVES = (
    "rho",
    "prs",
    "vx1",
    "vx2",
    "uout",
    "speed",
    "mach_out",
    "mach_3d",
    "max_tr1",
    "max_mach_out",
    "frac_lobe",
    "frac_sup",
    "frac_sup_ambient",
)
STATES = (
    "front_kpc",
    "candidate_status",
    "eligible_groups",
    "spatially_qualified",
    "local_tracer_tip_kpc",
    "downstream_inner_kpc",
    "downstream_outer_kpc",
    "upstream_inner_kpc",
    "upstream_outer_kpc",
    "local_dz_kpc",
    "pressure_jump",
    "density_jump",
    "mach_pressure",
    "mach_density",
    "u_up_out_kms",
    "cs_up_kms",
)
KMS = 299792.458
KPC_MYR = 3.0856775814913673e16 / 3.15576e13


def csv_bytes(rows):
    text = io.StringIO(newline="")
    writer = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue().encode()


def side_profile(path, side):
    with np.load(path, allow_pickle=False) as full:
        take = np.flatnonzero(full["z"] < 0 if side == "negative_z" else full["z"] >= 0)
        cut = slice(take[0], take[-1] + 1)
        small = dict(z=full["z"][cut], z_edges=full["z_edges"][take[0] : take[-1] + 2])
        small.update(
            {k: full[k] for k in ("patch_area_kpc2", "xy_cells", "min_xy_width_kpc", "max_xy_width_kpc")}
        )
        small.update({k: full[k][:, cut] for k in PRIMITIVES})
    return small


def pack(profiles, products, dst):
    import gzip

    with (products / "annual_sides.csv").open() as f:
        science = list(csv.DictReader(f))
    if len(science) != 402 or any("awaiting_" in r["candidate_status"] for r in science):
        raise ValueError("The worked example requires all 201 registered profiles and controls")
    selected = min(
        (r for r in science if r["jointly_qualified"] == "True"),
        key=lambda r: (float(r["age_myr"]), r["case"], r["side"]),
        default=None,
    )
    if selected is None:
        raise ValueError("No numerically qualified example in the frozen cohort")
    case, i, side = selected["case"], int(selected["index"]), selected["side"]
    with gzip.open(products / "patch_band_sensitivity.csv.gz", "rt") as f:
        variants = [
            r
            for r in csv.DictReader(f)
            if r["case"] == case and r["side"] == side and abs(int(r["index"]) - i) <= 1
        ]
    return pack_entry(
        profiles,
        dst,
        selected,
        variants,
        json.loads((products / "summary.json").read_bytes())["protocol_sha256"],
    )


def pack_entry(profiles, dst, selected, variants, protocol_sha):
    case, i, side = selected["case"], int(selected["index"]), selected["side"]
    meta = dict(
        case=case,
        index=i,
        side=side,
        actual_age_myr=float(selected["age_myr"]),
        selection="Earliest actual output age with a frozen numerical pass; tied sides sort by name.",
        patch_names=["central4", "disk1", "disk2", "disk4"],
        units="Coordinates in kpc. Raw primitive arrays use native code units. One velocity unit is 299792.458 km/s.",
        protocol_sha256=protocol_sha,
        target={
            k: float(selected[k])
            for k in (
                "front_speed_kms",
                "mach_propagation",
                "half_cell_speed_scale_kms",
                "half_cell_mach_scale",
                "cumulative_delivery_erg",
                "bipolar_2p5pV_erg",
                "bipolar_4pV_erg",
                "u_2p5",
                "u_4",
            )
        },
        epochs={},
    )
    parts = {}
    data = {}
    for k in (0, i - 1, i, i + 1):
        stem = f"{case}_{k:04d}"
        p = profiles / (stem + ".npz")
        receipt = json.loads((profiles / (stem + ".json")).read_bytes())
        if hashlib.sha256(p.read_bytes()).hexdigest() != receipt["profile_sha256"]:
            raise ValueError("Source profile binding changed")
        arrays = side_profile(p, side)
        payload = io.BytesIO()
        np.savez_compressed(payload, **arrays)
        name = f"profile_{k:04d}.npz"
        parts[name] = payload.getvalue()
        meta["epochs"][str(k)] = dict(
            age_myr=receipt["actual_age_myr"],
            native_sha256=receipt["native_sha256"],
            full_profile_sha256=receipt["profile_sha256"],
            reader_sha256=receipt["reader_sha256"],
            side_profile_sha256=hashlib.sha256(parts[name]).hexdigest(),
        )
        data[k] = arrays
    positions = [{k: r.get(k, "") for k in ("index", "age_myr", "variant", "patch", *STATES)} for r in variants]
    bands = []
    zero = data[0]
    for row in positions:
        if not row["front_kpc"]:
            continue
        k = int(row["index"])
        h = VARIANTS[row["variant"]][0]
        p = data[k]
        de, dx, ue, ux = (
            float(row[f])
            for f in (
                "downstream_inner_kpc",
                "downstream_outer_kpc",
                "upstream_inner_kpc",
                "upstream_outer_kpc",
            )
        )
        for j, zc in enumerate(p["z"]):
            lo, hi = sorted(abs(x) for x in p["z_edges"][j : j + 2])
            if lo < de or hi > ux:
                continue
            role = "downstream" if hi <= dx else ("upstream" if lo >= ue else "omitted_jump_plane")
            bands.append(
                dict(
                    index=k,
                    age_myr=row["age_myr"],
                    variant=row["variant"],
                    role=role,
                    signed_z_center_kpc=float(zc),
                    inner_radius_kpc=lo,
                    outer_radius_kpc=hi,
                    disk_cells=int(p["xy_cells"][h]),
                    disk_area_kpc2=p["patch_area_kpc2"][h],
                    max_tr1=p["max_tr1"][h, j],
                    rho_code=p["rho"][h, j],
                    prs_code=p["prs"][h, j],
                    vx_kms=KMS * p["vx1"][h, j],
                    vy_kms=KMS * p["vx2"][h, j],
                    outward_kms=KMS * p["uout"][h, j],
                    mean_speed_3d_kms=KMS * p["speed"][h, j],
                    initial_rho_code=zero["rho"][h, j],
                    initial_prs_code=zero["prs"][h, j],
                    initial_outward_kms=KMS * zero["uout"][h, j],
                )
            )
    parts.update(
        {
            "metadata.json": (json.dumps(meta, indent=2) + "\n").encode(),
            "neighbour_positions.csv": csv_bytes(positions),
            "band_planes.csv": csv_bytes(bands),
        }
    )
    with zipfile.ZipFile(dst, "w") as archive:
        for name, payload in parts.items():
            archive.writestr(
                zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0)),
                payload,
                compress_type=zipfile.ZIP_DEFLATED,
            )
    if dst.stat().st_size >= 1_000_000:
        raise ValueError("Worked example exceeds one megabyte")
    return verify(dst)


def verify(path):
    with zipfile.ZipFile(path) as archive:
        meta = json.loads(archive.read("metadata.json"))
        data = {}
        for key, receipt in meta["epochs"].items():
            buf = archive.read(f"profile_{int(key):04d}.npz")
            if hashlib.sha256(buf).hexdigest() != receipt["side_profile_sha256"]:
                raise ValueError("Side profile digest differs")
            with np.load(io.BytesIO(buf), allow_pickle=False) as part:
                data[int(key)] = {k: part[k] for k in part.files}
        rows = list(csv.DictReader(io.StringIO(archive.read("neighbour_positions.csv").decode())))
        planes = list(csv.DictReader(io.StringIO(archive.read("band_planes.csv").decode())))
    i, side = meta["index"], meta["side"]
    checks = 0
    found = {}
    for row in rows:
        k = int(row["index"])
        state, groups = independent_front(data[k], data[0], side, *VARIANTS[row["variant"]])
        if groups != int(row["eligible_groups"] or 0) or bool(state) != bool(row["front_kpc"]):
            raise ValueError("Independent face enumeration disagrees")
        if state:
            for key, v in state.items():
                if not math.isclose(v, float(row[key]), rel_tol=1e-10, abs_tol=1e-10):
                    raise ValueError(f"Band value differs: {key}")
            band = [r for r in planes if (int(r["index"]), r["variant"]) == (k, row["variant"])]
            for field, outkey in (("prs_code", "pressure_jump"), ("rho_code", "density_jump")):
                means = []
                for role in ("downstream", "upstream"):
                    portion = [r for r in band if r["role"] == role]
                    weights = [
                        float(r["disk_area_kpc2"])
                        * (float(r["outer_radius_kpc"]) - float(r["inner_radius_kpc"]))
                        for r in portion
                    ]
                    means.append(
                        math.fsum(float(r[field]) * w for r, w in zip(portion, weights)) / math.fsum(weights)
                    )
                if not math.isclose(means[0] / means[1], state[outkey], rel_tol=1e-10):
                    raise ValueError("Readable band table differs")
            if row["variant"] == "primary":
                found[k] = (state, float(row["age_myr"]), float(row["local_dz_kpc"]))
        checks += 1
    if checks != 15 or set(found) != {i - 1, i, i + 1}:
        raise ValueError("Incomplete three-output geometry")
    (left, tl, dl), (center, _, _), (right, tr, dr) = (found[k] for k in (i - 1, i, i + 1))
    speed = (right["front_kpc"] - left["front_kpc"]) * KPC_MYR / (tr - tl)
    scale = (dl + dr) * KPC_MYR / (2 * (tr - tl))
    t = meta["target"]
    outcomes = dict(
        front_speed_kms=speed,
        mach_propagation=(speed - center["u_up_out_kms"]) / center["cs_up_kms"],
        half_cell_speed_scale_kms=scale,
        half_cell_mach_scale=scale / center["cs_up_kms"],
        u_2p5=1 - t["bipolar_2p5pV_erg"] / t["cumulative_delivery_erg"],
        u_4=1 - t["bipolar_4pV_erg"] / t["cumulative_delivery_erg"],
    )
    if any(not math.isclose(value, t[key], rel_tol=1e-10, abs_tol=1e-10) for key, value in outcomes.items()):
        raise ValueError("Worked example does not reproduce")
    return dict(
        case=meta["case"],
        side=side,
        index=i,
        age_myr=meta["actual_age_myr"],
        geometry_checks=checks,
        band_rows=len(planes),
        packet_bytes=path.stat().st_size,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        **outcomes,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="operation", required=True)
    create = cmds.add_parser("pack")
    create.add_argument("--profiles", type=Path, required=True)
    create.add_argument("--products", type=Path, required=True)
    create.add_argument("packet", type=Path)
    cmds.add_parser("check").add_argument("packet", type=Path)
    a = parser.parse_args()
    print(
        json.dumps(
            pack(a.profiles, a.products, a.packet) if a.operation == "pack" else verify(a.packet), indent=2
        )
    )
