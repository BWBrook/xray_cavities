"""Measure native lobe enthalpy and projected footprints at Patrick's registered tracer cuts."""
import argparse
import csv
import gzip
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import h5py
import numpy as np

from build_q032_source_emission import build_projection
from capture_injector_states import check_identity
from measure_q031_fluxes import read_grid
from pluto_h5_level3_ambient_extract import UNIT_ENERGY_ERG
from snapshot_energy import sha256_file


ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
SWEEP = (1e-6, 3.16e-6, 1e-5, 3.16e-5, 1e-4, 3.16e-4, 1e-3, 3.16e-3, 1e-2, 3.16e-2, 0.1)
CUTS = np.array(sorted((*SWEEP, 0.005)))
SIDES = ("negative_z", "positive_z")
ANGLES = (0, 45, 90)
FACES = ("x_min", "x_max", "y_min", "y_max", "z_min", "z_max")
CLOCK_SHA = "4167bf854780352f3b0d915e13f184f850d2b1ed6a9a0055afce70a55278c8d3"
SUPPORT_TABLE_SHA = "be95b6d601aeae042e5db3c40f1ac5325a2834ad671827943afc1d63792254a7"


def verify(path, expected):
    if sha256_file(path) != expected:
        raise ValueError(f"Digest differs for {path.name}")
    return path


def measure(variables, grid, axes):
    shape = (len(grid.z), len(grid.y), len(grid.x))
    if any(variables[key].shape != shape for key in ("tr1", "prs")):
        raise ValueError("Native tracer and pressure must share the registered grid")
    area = np.outer(grid.dy, grid.dx)
    bins = len(CUTS) + 1
    counts = np.zeros((2, bins), dtype=np.int64)
    volumes = np.zeros((2, bins))
    pv = np.zeros((2, bins))
    face_rank = np.zeros((2, len(FACES)), dtype=np.uint8)
    maps, columns = {}, {}
    for angle in ANGLES:
        sky = axes[angle]
        edges, operator, _, _ = build_projection(grid, angle, sky["horizontal_axis_kpc"])
        if not all(np.array_equal(a, b) for a, b in (
                (edges, sky["horizontal_edges_kpc"]), (grid.z, sky["z_axis_kpc"]),
                (grid.z_edges, sky["z_edges_kpc"]))):
            raise ValueError(f"Sky edges or native z differ at {angle} degrees")
        maps[angle] = np.zeros((len(grid.z), len(edges) - 1), dtype=np.uint8)
        if operator is not None:
            csc = operator.tocsc()
            if np.any(csc.data <= 0):
                raise ValueError("Nonpositive projection overlap")
            occupied = np.flatnonzero(np.diff(csc.indptr))
            columns[angle] = (occupied, csc.indices, csc.indptr[occupied])

    for iz, dz in enumerate(grid.dz):
        tr = np.asarray(variables["tr1"][iz], dtype=np.float64)
        if not (tr.min() >= 0 and tr.max() <= 1):
            raise ValueError(f"Invalid tracer at plane {iz}")
        # The rank is the number of cuts strictly below the stored cell value.
        rank = np.searchsorted(CUTS, tr, side="left").astype(np.uint8)
        selected = rank > 0
        if not selected.any():
            continue
        p = np.asarray(variables["prs"][iz][selected], dtype=np.float64)
        if not np.isfinite(p).all() or np.any(p <= 0):
            raise ValueError(f"Invalid selected-cell pressure at plane {iz}")
        side = int(grid.z[iz] >= 0)
        ranks = rank[selected]
        dv = area[selected] * dz
        counts[side] += np.bincount(ranks, minlength=bins)
        volumes[side] += np.bincount(ranks, weights=dv, minlength=bins)
        pv[side] += np.bincount(ranks, weights=dv * p, minlength=bins)
        wall = [rank[:, 0].max(), rank[:, -1].max(), rank[0].max(), rank[-1].max(),
                rank.max() if iz == 0 else 0, rank.max() if iz == shape[0] - 1 else 0]
        face_rank[side] = np.maximum(face_rank[side], wall)
        maps[0][iz] = rank.max(axis=0)
        for angle, (occupied, cells, starts) in columns.items():
            if len(occupied):
                maps[angle][iz, occupied] = np.maximum.reduceat(rank.ravel()[cells], starts)

    result = {"cuts": CUTS, "sweep_cuts": np.array(SWEEP), "sides": np.array(SIDES),
              "faces": np.array(FACES), "wall_rank": face_rank}
    for key, values in (("cell_count", counts), ("volume_kpc3", volumes),
                        ("enthalpy_2p5pv_erg", pv * (2.5 * UNIT_ENERGY_ERG))):
        result[key] = values[:, :0:-1].cumsum(axis=1)[:, ::-1]
    for angle, rank_map in maps.items():
        result[f"rank_{angle}"] = rank_map
        for name, values in axes[angle].items():
            result[f"{name}_{angle}"] = values
    return result


def check_sums(result, clock, old_rows):
    primary = CUTS.tolist().index(0.001)
    for side, name in enumerate(SIDES):
        ref = clock["sides"][name]
        for key, old in (("cell_count", "cell_count"), ("volume_kpc3", "volume_kpc3"),
                         ("enthalpy_2p5pv_erg", "enthalpy_2p5pV_erg")):
            if not np.isclose(result[key][side, primary], ref[old], rtol=0 if key == "cell_count" else 1e-10, atol=0):
                raise ValueError(f"Primary native clock {key} differs on {name}")
        for cut in ("1e-3", "5e-3", "1e-2"):
            j = CUTS.tolist().index(float(cut))
            row = old_rows[name, f"binary_threshold_{cut}"]
            if result["cell_count"][side, j] != float(row["lobe_cell_equivalent"]):
                raise ValueError(f"Historical cell count differs on {name} at {cut}")
            for key, old in (("volume_kpc3", "lobe_volume_kpc3"), ("enthalpy_2p5pv_erg", "lobe_enthalpy_2p5pv_erg")):
                if not np.isclose(result[key][side, j], float(row[old]), rtol=2e-4, atol=0):
                    raise ValueError(f"Historical {key} differs on {name} at {cut}")


def extract(case, index, support_root, native_path, assets):
    uid = f"{case}_{index:04d}"
    with ZipFile(verify(assets / "native_clocks_2026-11-28/native_receipts.zip", CLOCK_SHA)) as archive:
        clock = json.loads(archive.read(uid + ".json"))
    table = verify(assets / "source_excluded_backgrounds_2026-11-25/input_receipts.csv.gz", SUPPORT_TABLE_SHA)
    with gzip.open(table, "rt") as stream:
        refs = {int(r["angle"]): r for r in csv.DictReader(stream) if r["case"] == case and int(r["index"]) == index}
    if set(refs) != set(ANGLES) or (clock["case"], clock["index"]) != (case, index):
        raise ValueError("Missing or inconsistent registered case, output or angle")
    directory = support_root / uid
    receipt = json.loads(verify(directory / "completion.json", refs[0]["projection_receipt_sha256"]).read_bytes())
    native = receipt["native_inputs"]["current_h5"]
    if ((receipt["case"], receipt["snapshot_index"]) != (case, index)
            or any(r["current_h5_sha256"] != native["sha256"] for r in refs.values())
            or clock["native_sha256"] != native["sha256"]):
        raise ValueError("Native source differs between clock and projection receipts")
    path = native_path or Path(native["resolved_path"])
    before = path.stat()
    try:
        check_identity(path, native)
    except ValueError:
        verify(path, native["sha256"])
    axes, footprints = {}, {}
    for angle, ref in refs.items():
        filename = f"{uid}_{angle}deg.npz"
        with np.load(verify(directory / filename, ref["projection_file_sha256"]), allow_pickle=False) as data:
            axes[angle] = {k: data[k] for k in ("horizontal_axis_kpc", "horizontal_edges_kpc", "z_axis_kpc", "z_edges_kpc")}
            footprints[angle] = data["tracer_footprint"]
    with h5py.File(path, "r") as h5:
        step = h5[clock["timestep"]]
        shape = tuple(clock["shape_zyx"])
        variables = step["vars"]
        if (float(step.attrs["Time"]) != clock["time_code"] or any(
                variables[k].shape != shape or variables[k].dtype != np.dtype("<f4") for k in ("tr1", "prs"))):
            raise ValueError("Native time, shape or precision differs from the registered snapshot")
        result = measure(variables, read_grid(h5, shape), axes)
    after = path.stat()
    if (before.st_dev, before.st_ino, before.st_size, before.st_ctime_ns, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_ctime_ns, after.st_mtime_ns):
        raise ValueError("Native input changed during measurement")
    primary = CUTS.tolist().index(0.001)
    for angle in ANGLES:
        if not np.array_equal(result[f"rank_{angle}"] > primary, footprints[angle]):
            raise ValueError(f"Primary tracer footprint differs at {angle} degrees")
    old = assets / "q029_binary_native_refresh_2026-09-06/remote_analysis" / case / "native_energy_selected_age.csv"
    with old.open() as stream:
        rows = {(r["side"], r["partition_method"]): r for r in csv.DictReader(stream) if int(r["snapshot_index"]) == index}
    check_sums(result, clock, rows)
    result["receipt"] = json.dumps({
        "case": case, "snapshot_index": index, "age_myr": clock["actual_age_myr"],
        "native_sha256": native["sha256"], "reader_sha256": sha256_file(Path(__file__)),
        "clock_archive_sha256": CLOCK_SHA, "projection_receipt_sha256": refs[0]["projection_receipt_sha256"],
        "historical_table_sha256": sha256_file(old),
    }, sort_keys=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("C-HI", "C-LO", "G-HI", "G-LO"), required=True)
    parser.add_argument("--index", type=int, choices=(10, 20, 30, 40, 50), required=True)
    parser.add_argument("--support-root", type=Path, required=True, help="November per-output source-exclusion projections")
    parser.add_argument("--assets", type=Path, default=ASSETS, help="Public science assets directory")
    parser.add_argument("--native", type=Path, help="Relocated copy of the registered snapshot")
    parser.add_argument("--output", type=Path, required=True, help="Private result NPZ, published after the checks")
    args = parser.parse_args()
    if (args.case, args.index) == ("G-HI", 50):
        parser.error("G-HI ends at 40 Myr in the selected-age sample")
    result = extract(args.case, args.index, args.support_root, args.native, args.assets)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        product = Path(tmp) / "sweep.npz"
        np.savez_compressed(product, **result)
        try:
            os.link(product, args.output)
        except FileExistsError:
            verify(args.output, sha256_file(product))
