"""Measure transverse-aperture sensitivity at the fixed December shock-head windows."""
import argparse
import csv
import gzip
import io
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import h5py
import numpy as np

from capture_injector_states import check_identity, sha
from measure_ambient_tracer_sensitivity import REGISTRATION_SHA, checked_bytes, fields, publish


RADII = (2, 4, 5)
INDICES = {"C-HI": (0, 30, 32), "C-LO": (0, 30, 36), "G-HI": (0, 9, 30, 40), "G-LO": (0, 30)}
CONTROL_FIELDS = ("prs", "rho", "uout", "frac_lobe", "max_tr1")
AMBIENT_FIELDS = ("ambient_area_kpc2", "ambient_pressure_area_code_kpc2")
RECEIPTS_SHA = "49ee2c96da09afcb99c295570aa81925c1766153d63f9e4826a2b436a0de2a6e"


def disk_profiles(variables, grid, stripe=4):
    if stripe < 1:
        raise ValueError("The stripe must contain at least one axial plane")
    cells = [np.flatnonzero(abs(v) <= max(RADII)) for v in (grid.x, grid.y)]
    xs, ys = (slice(ix[0], ix[-1] + 1) for ix in cells)
    radius2 = grid.x[None, xs] ** 2 + grid.y[ys, None] ** 2
    area = grid.dx[None, xs] * grid.dy[ys, None]
    masks = [radius2 <= r * r for r in RADII]
    areas = [area[m] for m in masks]
    totals = np.array([a.sum() for a in areas])
    if not np.all(np.diff(totals) > 0) or totals[0] <= 0:
        raise ValueError("Every disk must contain cells and the 4–5 kpc annulus must be resolved")
    weights = [a / t for a, t in zip(areas, totals)]
    values = {field: np.empty((len(RADII), len(grid.z))) for field in (*CONTROL_FIELDS, *AMBIENT_FIELDS)}
    for i in range(0, len(grid.z), stripe):
        zs = slice(i, min(i + stripe, len(grid.z)))
        # Sequential full-plane reads match the faster access pattern measured on the production filesystem.
        p, rho, vz, tr = (np.ascontiguousarray(variables[f][zs][:, ys, xs], dtype=np.float64)
                          for f in ("prs", "rho", "vx3", "tr1"))
        if (not all(np.isfinite(a).all() for a in (p, rho, vz, tr)) or p.min() <= 0
                or rho.min() <= 0 or tr.min() < 0 or tr.max() > 1):
            raise ValueError("Invalid native gas fields in transverse patch")
        uout = vz * np.where(grid.z[zs] >= 0, 1, -1)[:, None, None]
        for j, (mask, a, w) in enumerate(zip(masks, areas, weights)):
            marked = tr[:, mask] > 0.001
            for field, cells_in_disk in (("prs", p[:, mask]), ("rho", rho[:, mask]),
                                         ("uout", uout[:, mask]), ("frac_lobe", marked)):
                values[field][j, zs] = np.einsum("ki,i->k", cells_in_disk, w)
            values["max_tr1"][j, zs] = tr[:, mask].max(axis=1)
            values["ambient_area_kpc2"][j, zs] = np.einsum("ki,i->k", ~marked, a)
            values["ambient_pressure_area_code_kpc2"][j, zs] = np.einsum("ki,i->k", p[:, mask] * ~marked, a)
    return dict(z=grid.z, z_edges=grid.z_edges, radius_kpc=np.array(RADII), patch_area_kpc2=totals,
                xy_cells=np.array([np.count_nonzero(m) for m in masks]), **values)


def validate_controls(current, legacy):
    for name in ("z", "z_edges"):
        if not np.array_equal(current[name], legacy[name]):
            raise ValueError(f"Native coordinates differ for {name}")
    errors = {}
    for radius, old_index in ((2, 2), (4, 3)):
        new_index = RADII.index(radius)
        for field in ("patch_area_kpc2", "xy_cells", *CONTROL_FIELDS):
            old = legacy[field][old_index]
            new = current[field][new_index]
            error = np.max(abs(old - new))
            if not np.allclose(new, old, rtol=2e-12, atol=2e-15 * np.max(abs(old))):
                raise ValueError(f"{radius} kpc disk disagrees with archived {field}")
            errors[f"disk{radius}_{field}"] = float(error)
    return errors


def write_profile(path, values):
    with NamedTemporaryFile(dir=path.parent) as tmp:
        np.savez_compressed(tmp, **values)
        tmp.flush()
        digest = sha(Path(tmp.name))
        try:
            os.link(tmp.name, path)
        except FileExistsError:
            if sha(path) != digest:
                raise ValueError(f"Conflicting profile already present at {path.name}") from None
    return digest


def extract(args):
    stage = args.stage
    case = args.case
    reg = json.loads(checked_bytes(stage / "registration.json", REGISTRATION_SHA))["cases"][case]
    directory = stage / "requests" / case
    request = json.loads(checked_bytes(directory / "request.json", reg["input_request_sha256"]))
    axes_sha = reg["static_sha256"]["axes.npz"]
    axes_data = checked_bytes(directory / "axes.npz", axes_sha)
    rows = list(csv.DictReader(io.StringIO(checked_bytes(args.receipts, RECEIPTS_SHA).decode())))
    old = {(r["case"], int(r["index"])): r for r in rows}
    if request["case"] != case or len(rows) != len(old):
        raise ValueError("Wrong request case or repeated historical profile")
    args.output.mkdir(parents=True, exist_ok=True)
    for i in INDICES[case]:
        rec, reg_row, prior = request["history"][i], reg["snapshots"][i], old[case, i]
        if (rec["index"] != i or reg_row["index"] != i or rec["age_myr"] != reg_row["age_myr"]
                or rec["native"]["sha256"] != reg_row["native_sha256"] or prior["native_sha256"] != reg_row["native_sha256"]
                or rec["fixed_receipt_sha256"] != reg_row["fixed_sha256"] or prior["fixed_receipt_sha256"] != reg_row["fixed_sha256"]
                or prior["axes_sha256"] != axes_sha or prior["request_sha256"] != reg["input_request_sha256"]):
            raise ValueError(f"Source and control identities disagree at {case}/{i}")
        name = f"{case}_{i:04d}.npz"
        legacy = checked_bytes(args.legacy_profiles / name, prior["profile_sha256"])
        native = Path(rec["native"]["resolved_path"])
        check_identity(native, rec["native"])
        with h5py.File(native, "r") as h5, np.load(io.BytesIO(axes_data), allow_pickle=False) as axes:
            variables, grid = fields(h5, rec, axes)
            if any(variables[k].dtype != np.dtype("<f4") for k in ("rho", "vx3")):
                raise ValueError("Unexpected precision in native gas fields")
            result = disk_profiles(variables, grid)
        check_identity(native, rec["native"])
        with np.load(io.BytesIO(legacy), allow_pickle=False) as historical:
            errors = validate_controls(result, historical)
        dest = args.output / name
        digest = write_profile(dest, result)
        publish(dest.with_suffix(".json"), dict(case=case, index=i, age_myr=rec["age_myr"],
                native_sha256=prior["native_sha256"], fixed_receipt_sha256=prior["fixed_receipt_sha256"],
                historical_profile_sha256=prior["profile_sha256"], axes_sha256=axes_sha,
                request_sha256=reg["input_request_sha256"], registration_sha256=REGISTRATION_SHA,
                radii_kpc=list(RADII), control_max_abs_errors=errors,
                reader_sha256=sha(Path(__file__)), profile_sha256=digest))
        print(f"{name}  {digest}", flush=True)


def band_summary(profile, disk, side, inner, outer):
    edges = profile["z_edges"] if side == "positive_z" else -profile["z_edges"][::-1]
    il, iu = (int(np.searchsorted(edges, v)) for v in (inner, outer))
    if il >= iu or iu >= len(edges) or edges[il] != inner or edges[iu] != outer or inner < 0:
        raise ValueError("Frozen band endpoints must be complete native cell faces on this side")
    def field(name):
        vals = profile[name][disk]
        return (vals if side == "positive_z" else vals[::-1])[il:iu]
    dz = np.diff(edges[il:iu + 1])
    summary = dict(p_code=float(np.average(field("prs"), weights=dz)),
                   rho_code=float(np.average(field("rho"), weights=dz)),
                   uout_code=float(np.average(field("uout"), weights=dz)),
                   max_tr1=float(field("max_tr1").max()),
                   lobe_volume_fraction=float(np.average(field("frac_lobe"), weights=dz)))
    if "ambient_area_kpc2" in profile:
        volume = np.dot(field("ambient_area_kpc2"), dz)
        summary["ambient_volume_fraction"] = float(volume / (dz.sum() * profile["patch_area_kpc2"][disk]))
        summary["p_ambient_code"] = float(np.dot(field("ambient_pressure_area_code_kpc2"), dz) / volume) if volume > 0 else None
    return summary


def mach(pressure_ratio):
    return float(np.sqrt((4.0 * pressure_ratio + 1.0) / 5.0)) if pressure_ratio is not None and pressure_ratio > 1 else None


def compare(args):
    archived = list(csv.DictReader(io.StringIO(checked_bytes(args.receipts, RECEIPTS_SHA).decode())))
    controls = {(r["case"], int(r["index"])): r for r in archived}
    profiles = {}
    radii = RADII[:2] if args.archived_controls else RADII
    for case, indices in INDICES.items():
        for i in indices:
            path = args.profiles / f"{case}_{i:04d}.npz"
            old = controls[case, i]
            if args.archived_controls:
                with np.load(io.BytesIO(checked_bytes(path, old["profile_sha256"])), allow_pickle=False) as data:
                    profile = {k: data[k] for k in ("z", "z_edges")}
                    profile.update({k: data[k][[2, 3]] for k in ("patch_area_kpc2", *CONTROL_FIELDS)})
                    profiles[case, i] = profile
                continue
            meta = json.loads(path.with_suffix(".json").read_bytes())
            if ((meta["case"], meta["index"], meta["radii_kpc"]) != (case, i, list(RADII))
                    or meta["reader_sha256"] != sha(Path(__file__)) or meta["registration_sha256"] != REGISTRATION_SHA
                    or meta["native_sha256"] != old["native_sha256"] or meta["historical_profile_sha256"] != old["profile_sha256"]
                    or meta["axes_sha256"] != old["axes_sha256"] or meta["request_sha256"] != old["request_sha256"]
                    or meta["fixed_receipt_sha256"] != old["fixed_receipt_sha256"]):
                raise ValueError(f"Unbound returned disk profile for {case}/{i}")
            with np.load(io.BytesIO(checked_bytes(path, meta["profile_sha256"])), allow_pickle=False) as data:
                profiles[case, i] = dict(data)
    frozen = checked_bytes(args.windows, args.window_sha256)
    with gzip.open(io.BytesIO(frozen), "rt", newline="") as stream:
        windows = [r for r in csv.DictReader(stream) if float(r["disk_kpc"]) == 2
                   and (r["case"], int(r["index"])) in profiles and int(r["index"]) > 0]
    if {(r["case"], int(r["index"])) for r in windows} != {k for k in profiles if k[1] > 0}:
        raise ValueError("Frozen fixed-window table does not cover all eight published case-ages")
    rows = []
    fields = ("down_inner_kpc", "down_outer_kpc", "up_inner_kpc", "up_outer_kpc")
    for row in windows:
        case, i, side = row["case"], int(row["index"]), row["side"]
        if side not in ("negative_z", "positive_z"):
            raise ValueError(f"Unknown hemisphere {side}")
        for j, radius in enumerate(radii):
            result = {k: row[k] for k in ("case", "index", "side", "anchor", "group_id", "band", "face_kpc", *fields)}
            result.update(disk_kpc=radius, window_source_sha256=args.window_sha256, status="missing_frozen_geometry")
            if all(row[k] != "" for k in fields):
                dl, du, ul, uu = (float(row[k]) for k in fields)
                if not du <= float(row["face_kpc"]) <= ul:
                    raise ValueError("Frozen pressure windows do not bracket the frozen face")
                p, p0 = profiles[case, i], profiles[case, 0]
                down, up = band_summary(p, j, side, dl, du), band_summary(p, j, side, ul, uu)
                dn0, up0 = band_summary(p0, j, side, dl, du), band_summary(p0, j, side, ul, uu)
                if radius == 2:
                    if not np.allclose([down["p_code"], up["p_code"]], [float(row["p_down_code"]), float(row["p_up_code"])],
                                       rtol=2e-11, atol=0):
                        raise ValueError(f"Fixed bands do not reproduce the 2-kpc pressure means for {case}/{i}")
                ratio = down["p_code"] / up["p_code"]
                result.update(status="complete", pressure_jump=ratio, mach_pressure=mach(ratio),
                              pressure_jump_over_initial=ratio / (dn0["p_code"] / up0["p_code"]),
                              density_jump=down["rho_code"] / up["rho_code"],
                              flow_step_over_upstream_sound=(down["uout_code"] - up["uout_code"])
                              / float(np.sqrt((5 / 3) * up["p_code"] / up["rho_code"])))
                if not args.archived_controls:
                    ambient = (down["p_ambient_code"] / up["p_ambient_code"]
                               if down["p_ambient_code"] is not None and up["p_ambient_code"] is not None else None)
                    result.update(ambient_only_pressure_jump=ambient, ambient_only_mach_pressure=mach(ambient))
                for label, stats in (("down", down), ("up", up)):
                    result.update({f"{k}_{label}": v for k, v in stats.items()})
            rows.append(result)
    header = dict.fromkeys(k for row in rows for k in row)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=args.output.parent, delete=False, newline="") as temp:
        try:
            writer = csv.DictWriter(temp, fieldnames=list(header), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
            temp.flush()
            os.replace(temp.name, args.output)
        finally:
            Path(temp.name).unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    reader = commands.add_parser("extract")
    reader.add_argument("--case", required=True, choices=INDICES)
    reader.add_argument("--stage", type=Path, required=True)
    reader.add_argument("--legacy-profiles", type=Path, required=True)
    merge = commands.add_parser("compare")
    merge.add_argument("--profiles", type=Path, required=True)
    merge.add_argument("--archived-controls", action="store_true", help="Use only the archived 2 and 4 kpc gas profiles")
    merge.add_argument("--windows", type=Path, required=True, help="Frozen 2-kpc measurements.csv.gz")
    merge.add_argument("--window-sha256", required=True, help="SHA-256 of the pre-read frozen windows")
    for sub in (reader, merge):
        sub.add_argument("--receipts", type=Path, required=True, help="Registered December 1 profile_receipts.csv")
        sub.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "extract":
        extract(args)
    else:
        compare(args)
