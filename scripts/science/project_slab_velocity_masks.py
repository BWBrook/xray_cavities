"""Project the full 3-D velocity cut through the two registered native y slabs."""

import argparse
import io
import json
import tempfile
from pathlib import Path

import h5py
import numpy as np

from capture_injector_states import check_identity, sha
from measure_ambient_tracer_sensitivity import REGISTRATION_SHA, checked_bytes, fields
from pluto_h5_level3_ambient_extract import UNIT_VELOCITY_CMS


def project(variables, y_edges, nz, nx, planes=4):
    y_edges = np.asarray(y_edges, dtype=float)
    if (not np.isfinite(y_edges).all() or not np.all(np.diff(y_edges) > 0)
            or y_edges[0] > -30 or y_edges[-1] < 30 or planes < 1):
        raise ValueError("Invalid native slab geometry")
    shape = (nz, len(y_edges) - 1, nx)
    for key in ("vx1", "vx2", "vx3"):
        if variables[key].shape != shape:
            raise ValueError(f"Unexpected velocity shape for {key}")
    slices = {"full": slice(None)}
    for half in (30, 10):
        ix = np.flatnonzero((y_edges[1:] > -half) & (y_edges[:-1] < half))
        slices[f"slab{half}"] = slice(int(ix[0]), int(ix[-1] + 1))
    masks = {key: np.zeros((nz, nx), dtype=bool) for key in slices}
    counts = dict.fromkeys(slices, 0)
    for first in range(0, nz, planes):
        stop = min(nz, first + planes)
        squared = np.zeros((stop - first, shape[1], nx), dtype=np.float64)
        for key in ("vx1", "vx2", "vx3"):
            v = np.asarray(variables[key][first:stop], dtype=np.float64)
            if not np.isfinite(v).all():
                raise ValueError(f"Nonfinite native {key} in planes {first}:{stop}")
            squared += v * v
        fast = np.sqrt(squared) * UNIT_VELOCITY_CMS / 1e5 >= 100.0
        for key, interval in slices.items():
            subset = fast[:, interval, :]
            masks[key][first:stop] = np.any(subset, axis=1)
            counts[key] += int(np.count_nonzero(subset))
    if np.any(masks["slab10"] & ~masks["slab30"]) or np.any(masks["slab30"] & ~masks["full"]):
        raise ValueError("Velocity projections fail slab nesting")
    return masks, counts


def run(stage, case, index, output):
    if case not in ("C-HI", "C-LO", "G-HI", "G-LO") or index not in (10, 20, 30, 40, 50) or (case, index) == ("G-HI", 50):
        raise ValueError("Expected an evolved selected-age snapshot")
    frozen = json.loads(checked_bytes(stage / "registration.json", REGISTRATION_SHA))["cases"][case]
    request_dir = stage / "requests" / case
    request = json.loads(checked_bytes(request_dir / "request.json", frozen["input_request_sha256"]))
    axes_sha = frozen["static_sha256"]["axes.npz"]
    bound_axes = checked_bytes(request_dir / "axes.npz", axes_sha)
    record, snapshot = request["history"][index], frozen["snapshots"][index]
    if (request["case"] != case or record["index"] != index or snapshot["index"] != index
            or record["age_myr"] != snapshot["age_myr"] or record["native"]["sha256"] != snapshot["native_sha256"]
            or record["fixed_receipt_sha256"] != snapshot["fixed_sha256"]):
        raise ValueError("Native stage binding differs from registration")
    native = record["native"]
    path = Path(native["resolved_path"])
    check_identity(path, native)
    with np.load(io.BytesIO(bound_axes), allow_pickle=False) as axes, h5py.File(path, "r") as h5:
        variables, grid = fields(h5, record, axes)
        masks, counts = project(variables, grid.y_edges, len(grid.z), len(grid.x))
        axes_out = dict(horizontal_axis_kpc=grid.x, horizontal_edges_kpc=grid.x_edges,
                        z_axis_kpc=grid.z, z_edges_kpc=grid.z_edges)
    check_identity(path, native)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        result = Path(temp) / "unit"
        result.mkdir()
        np.savez_compressed(result / "masks.npz", **masks, **axes_out)
        receipt = dict(case=case, index=index, actual_age_myr=record["age_myr"],
                       native_sha256=native["sha256"], registration_sha256=REGISTRATION_SHA,
                       axes_sha256=axes_sha, input_request_sha256=frozen["input_request_sha256"],
                       reader_sha256=sha(Path(__file__)), masks_sha256=sha(result / "masks.npz"),
                       unit_velocity_cm_s=UNIT_VELOCITY_CMS, fast_cells=counts,
                       selected_sky_pixels={key: int(mask.sum()) for key, mask in masks.items()})
        (result / "receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
        if output.exists():
            if (sha(output / "receipt.json") != sha(result / "receipt.json")
                    or sha(output / "masks.npz") != receipt["masks_sha256"]):
                raise FileExistsError(f"A different result already exists at {output}")
        else:
            result.rename(output)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, required=True)
    parser.add_argument("--case", required=True)
    parser.add_argument("--index", type=int, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.stage, args.case, args.index, args.output_dir), sort_keys=True))
