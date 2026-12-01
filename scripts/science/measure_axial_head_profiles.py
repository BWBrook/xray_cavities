"""Extract four finite-area axial profiles from each registered native snapshot."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

import h5py
import numpy as np

from capture_injector_states import check_identity, sha
from measure_ambient_tracer_sensitivity import REGISTRATION_SHA, checked_bytes, fields, publish
from pluto_h5_level3_ambient_extract import GAMMA_GAS


PATCHES = ("central4", "disk1", "disk2", "disk4")
LAST = {"C-HI": 50, "C-LO": 50, "G-HI": 47, "G-LO": 50}
MEANS = ("rho", "prs", "vx1", "vx2", "uout", "speed", "mach_out", "mach_3d",
         "frac_sup", "frac_sup_ambient", "frac_lobe")
EXTREMA = ("max_tr1", "max_mach_out", "tr1_at_max_mach", "mach_3d_at_max_mach")


def profiles(variables, grid, stripe=4):
    if stripe < 1:
        raise ValueError("Stripe must have at least one plane")
    xw, yw = (np.flatnonzero(abs(axis) <= 4.) for axis in (grid.x, grid.y))
    xs, ys = slice(xw[0], xw[-1]+1), slice(yw[0], yw[-1]+1)
    x, y = grid.x[xs], grid.y[ys]
    radius2 = x[None, :]**2 + y[:, None]**2
    central = (abs(y[:, None]) == min(abs(y))) & (abs(x[None, :]) == min(abs(x)))
    if np.count_nonzero(central) != 4:
        raise ValueError("Native axis is not surrounded by four equally near cell centres")
    masks = [central, *(radius2 <= radius**2 for radius in (1., 2., 4.))]
    da = grid.dy[ys, None] * grid.dx[None, xs]
    total = [da[m].sum() for m in masks]
    weights = [da[m] / a for m, a in zip(masks, total)]
    dx, dy = np.broadcast_arrays(grid.dx[None, xs], grid.dy[ys, None])
    arrays = {k: np.empty((len(masks), len(grid.z))) for k in (*MEANS, *EXTREMA)}
    for j in range(0, len(grid.z), stripe):
        zsl = slice(j, min(j+stripe, len(grid.z)))
        # Each read streams full HDF5 planes. Copy only the central column to RAM for the reduction.
        v = {k: np.ascontiguousarray(variables[k][zsl][:, ys, xs], dtype=np.float64)
             for k in ("rho", "prs", "vx1", "vx2", "vx3", "tr1")}
        if (any(not np.isfinite(a).all() for a in v.values()) or
                v["rho"].min() <= 0 or v["prs"].min() <= 0 or v["tr1"].min() < 0 or v["tr1"].max() > 1):
            raise ValueError(f"Invalid native primitive in axial column at plane {j}")
        v["uout"] = v["vx3"] * np.where(grid.z[zsl] >= 0, 1., -1.)[:, None, None]
        v["speed"] = np.sqrt(v["vx1"]**2 + v["vx2"]**2 + v["vx3"]**2)
        cs = np.sqrt(GAMMA_GAS * v["prs"] / v["rho"])
        v["mach_out"], v["mach_3d"] = v["uout"] / cs, v["speed"] / cs
        v["frac_sup"], v["frac_lobe"] = v["mach_out"] > 1, v["tr1"] > .001
        v["frac_sup_ambient"] = v["frac_sup"] & ~v["frac_lobe"]
        for h, (mask, w) in enumerate(zip(masks, weights)):
            for key in MEANS:
                arrays[key][h, zsl] = np.einsum("ki,i->k", v[key][:, mask], w)
            tracer, outward, scalar = (v[key][:, mask] for key in ("tr1", "mach_out", "mach_3d"))
            peak = outward.argmax(axis=1)[:, None]
            arrays["max_tr1"][h, zsl] = tracer.max(axis=1)
            arrays["max_mach_out"][h, zsl] = np.take_along_axis(outward, peak, axis=1)[:, 0]
            arrays["tr1_at_max_mach"][h, zsl] = np.take_along_axis(tracer, peak, axis=1)[:, 0]
            arrays["mach_3d_at_max_mach"][h, zsl] = np.take_along_axis(scalar, peak, axis=1)[:, 0]
    return dict(z=grid.z, z_edges=grid.z_edges, patch_area_kpc2=np.array(total),
                xy_cells=np.array([m.sum() for m in masks]),
                min_xy_width_kpc=np.array([min(dx[m].min(),dy[m].min()) for m in masks]),
                max_xy_width_kpc=np.array([max(dx[m].max(),dy[m].max()) for m in masks]), **arrays)


def extract(stage, case, indices, output):
    frozen = json.loads(checked_bytes(stage/"registration.json", REGISTRATION_SHA))["cases"][case]
    directory = stage/"requests"/case
    request = json.loads(checked_bytes(directory/"request.json", frozen["input_request_sha256"]))
    axes_sha = frozen["static_sha256"]["axes.npz"]
    bound_axes = checked_bytes(directory/"axes.npz", axes_sha)
    if request["case"] != case or any(i < 0 or i > LAST[case] for i in indices):
        raise ValueError("Outside the registered annual case-history")
    output.mkdir(parents=True, exist_ok=True)
    for i in indices:
        r, s = request["history"][i], frozen["snapshots"][i]
        if (r["index"] != i or s["index"] != i or r["age_myr"] != s["age_myr"] or
                r["native"]["sha256"] != s["native_sha256"] or r["fixed_receipt_sha256"] != s["fixed_sha256"]):
            raise ValueError("Native snapshot disagrees with registered history")
        path = Path(r["native"]["resolved_path"])
        check_identity(path, r["native"])
        with h5py.File(path, "r") as h5, np.load(io.BytesIO(bound_axes), allow_pickle=False) as axes:
            variables, grid = fields(h5, r, axes)
            if any(variables[k].dtype != np.dtype("<f4") for k in ("rho", "vx1", "vx2", "vx3")):
                raise ValueError("Unexpected native primitive precision")
            arrays = profiles(variables, grid)
        check_identity(path, r["native"])
        dst = output/f"{case}_{i:04d}.npz"
        with NamedTemporaryFile(dir=output) as temp:
            np.savez_compressed(temp, **arrays)
            temp.flush()
            temp.seek(0)
            digest = hashlib.sha256(temp.read()).hexdigest()
            try:
                os.link(temp.name, dst)
            except FileExistsError:
                if sha(dst) != digest:
                    raise ValueError(f"Existing profile differs: {dst.name}") from None
        publish(dst.with_suffix(".json"), dict(case=case, index=i, actual_age_myr=r["age_myr"],
                native_sha256=s["native_sha256"], fixed_receipt_sha256=s["fixed_sha256"],
                registration_sha256=REGISTRATION_SHA, axes_sha256=axes_sha,
                request_sha256=frozen["input_request_sha256"], reader_sha256=sha(Path(__file__)),
                profile_sha256=digest, patches=list(PATCHES), shape_zyx=r["shape"]))
        print(f"{case} {i:04d} {digest}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--case", choices=LAST, required=True)
    parser.add_argument("--indices", required=True, help="Comma-separated annual snapshot indices")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    indices = [int(i) for i in args.indices.split(",")]
    if len(set(indices)) != len(indices):
        raise ValueError("Repeated annual index")
    extract(args.stage, args.case, indices, args.output)
