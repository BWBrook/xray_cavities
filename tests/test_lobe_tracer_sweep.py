import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import measure_lobe_tracer_sweep as sweep
from measure_q031_fluxes import Grid


def small_snapshot():
    edges = [np.array(a) for a in ([-3., -1., 0., 2.], [-2., -.5, 1., 3.], [-3., -1., 0., 1., 3.])]
    grid = Grid(*[(e[1:] + e[:-1]) / 2 for e in edges], *[np.diff(e) for e in edges], *edges)
    tracer = np.zeros((4, 3, 3), dtype=np.float32)
    tracer[0, 1, 1] = np.nextafter(np.float32(.001), np.float32(0))
    tracer[1, 0, 2] = np.float32(.001)
    tracer[1, 2, 1] = .007
    tracer[3, 0, 0], tracer[3, 2, 1], tracer[3, 1, 2] = .2, 2e-6, .01
    pressure = np.arange(1, tracer.size + 1, dtype=np.float32).reshape(tracer.shape)
    axes = {}
    for angle in sweep.ANGLES:
        horizontal = grid.x if angle == 0 else np.arange(-4.7, 5., 1.1)
        he, _, _, _ = sweep.build_projection(grid, angle, horizontal)
        axes[angle] = dict(horizontal_axis_kpc=horizontal, horizontal_edges_kpc=he,
                           z_axis_kpc=grid.z, z_edges_kpc=grid.z_edges)
    return grid, tracer, pressure, axes


def direct(grid, tracer, pressure, axes, cut):
    selected = tracer.astype(float) > cut
    dv = grid.dz[:, None, None] * grid.dy[None, :, None] * grid.dx[None, None, :]
    sums = [(np.count_nonzero(selected[z]), dv[z][selected[z]].sum(),
             (pressure[z] * dv[z])[selected[z]].sum() * 2.5 * sweep.UNIT_ENERGY_ERG)
            for z in (grid.z < 0, grid.z >= 0)]
    footprints = {angle: np.zeros((len(grid.z), len(a["horizontal_axis_kpc"])), dtype=bool)
                  for angle, a in axes.items()}
    for iz, iy, ix in np.argwhere(selected):
        footprints[0][iz, ix] = True
        for angle in (45, 90):
            theta = math.radians(angle)
            u = [x * math.cos(theta) - y * math.sin(theta)
                 for x in grid.x_edges[ix:ix+2] for y in grid.y_edges[iy:iy+2]]
            edges = axes[angle]["horizontal_edges_kpc"]
            footprints[angle][iz] |= (edges[1:] > min(u)) & (edges[:-1] < max(u))
    return sums, footprints


def test_stretched_cells_and_overlap_of_every_cut():
    grid, tracer, pressure, axes = small_snapshot()
    r = sweep.measure({"tr1": tracer, "prs": pressure}, grid, axes)
    for j, cut in enumerate(sweep.CUTS):
        sums, footprints = direct(grid, tracer, pressure, axes, cut)
        for i, col in enumerate(("cell_count", "volume_kpc3", "enthalpy_2p5pv_erg")):
            np.testing.assert_allclose(r[col][:, j], np.array(sums)[:, i], rtol=1e-14)
        for angle in sweep.ANGLES:
            np.testing.assert_array_equal(r[f"rank_{angle}"] > j, footprints[angle])
    primary = list(sweep.CUTS).index(.001)
    assert r["wall_rank"][0, 4] <= primary and r["wall_rank"][1, 5] > primary


def test_bound_hdf5_read_and_reference_mismatch(tmp_path, monkeypatch):
    grid, tracer, pressure, axes = small_snapshot()
    uid = "C-LO_0010"
    native = tmp_path / "native.h5"
    with h5py.File(native, "w") as h5:
        for name in "xyz":
            h5[f"cell_coords/{name.upper()}"] = getattr(grid, name)
            h5[f"node_coords/{name.upper()}"] = getattr(grid, name + "_edges")
        h5.create_group("Timestep_10").attrs["Time"] = 123.5
        h5["Timestep_10/vars/tr1"], h5["Timestep_10/vars/prs"] = tracer, pressure
    stat = native.stat()
    binding = dict(sha256=sweep.sha256_file(native), resolved_path=str(native.resolve()), size_bytes=stat.st_size,
                   inode=stat.st_ino, mtime_ns=stat.st_mtime_ns, ctime_ns=stat.st_ctime_ns)
    support = tmp_path / uid
    support.mkdir()
    sums, footprints = direct(grid, tracer, pressure, axes, .001)
    cols = ["cell_count", "volume_kpc3", "enthalpy_2p5pV_erg"]
    clock = dict(case="C-LO", index=10, timestep="Timestep_10", actual_age_myr=10., shape_zyx=tracer.shape,
                 native_sha256=binding["sha256"], time_code=123.5,
                 sides={side: dict(zip(cols, values)) for side, values in zip(sweep.SIDES, sums)})
    archive = tmp_path / "native_clocks_2026-11-28/native_receipts.zip"
    archive.parent.mkdir()
    with ZipFile(archive, "w") as z:
        z.writestr(uid + ".json", json.dumps(clock))
    monkeypatch.setattr(sweep, "CLOCK_SHA", sweep.sha256_file(archive))
    completion = support / "completion.json"
    completion.write_text(json.dumps(dict(case="C-LO", snapshot_index=10, native_inputs={"current_h5": binding})))
    table = tmp_path / "source_excluded_backgrounds_2026-11-25/input_receipts.csv.gz"
    table.parent.mkdir()
    with gzip.open(table, "wt") as f:
        w = csv.writer(f)
        w.writerow(("case", "index", "angle", "projection_receipt_sha256", "projection_file_sha256", "current_h5_sha256"))
        for angle, footprint in footprints.items():
            path = support / f"{uid}_{angle}deg.npz"
            np.savez(path, **axes[angle], tracer_footprint=footprint)
            w.writerow(("C-LO", 10, angle, sweep.sha256_file(completion), sweep.sha256_file(path), binding["sha256"]))
    monkeypatch.setattr(sweep, "SUPPORT_TABLE_SHA", sweep.sha256_file(table))
    old = tmp_path / "q029_binary_native_refresh_2026-09-06/remote_analysis/C-LO/native_energy_selected_age.csv"
    old.parent.mkdir(parents=True)
    with old.open("w") as f:
        w = csv.writer(f)
        w.writerow(("snapshot_index", "side", "partition_method", "lobe_cell_equivalent", "lobe_volume_kpc3",
                    "lobe_enthalpy_2p5pv_erg"))
        for cut in ("1e-3", "5e-3", "1e-2"):
            values, _ = direct(grid, tracer, pressure, axes, float(cut))
            for name, row in zip(sweep.SIDES, values):
                w.writerow((10, name, "binary_threshold_" + cut, *row))
    moved = tmp_path / "restored.h5"
    native.rename(moved)
    result = sweep.extract("C-LO", 10, tmp_path, moved, tmp_path)
    assert json.loads(result["receipt"])["native_sha256"] == binding["sha256"]
    path = support / f"{uid}_45deg.npz"
    np.savez(path, **axes[45], tracer_footprint=~footprints[45])
    with pytest.raises(ValueError, match="Digest differs"):
        sweep.extract("C-LO", 10, tmp_path, moved, tmp_path)


def test_registered_views_match_the_original_seals():
    root = sweep.ASSETS
    path = root / "peak_ellipse_protocol_2026-12-07/views.csv"
    rows = list(csv.DictReader(io.StringIO(path.read_text())))
    prior = json.loads((root / "xray_prediction_seal_2026-11-23/seal.json").read_text())
    pilot = json.loads((root / "compressive_front_observer_2026-11-23/observer_inputs.json").read_text())
    by_unit = {r["unit_id"]: r for r in prior["units"]}
    expected = {(r["kind"], r["unit_id"]) for r in prior["units"] if r["snapshot_index"] in (0, 10, 30, 40)}
    expected |= {("development", f"G-HI_0020_{a}deg") for a in sweep.ANGLES}
    assert len(rows) == len(expected) == 51
    assert {(r["role"], r["unit_id"]) for r in rows} == expected
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "9989a4d71fc7d0115f26d4c2576f8e0e2b35acaa8f1bbbe3721d0404835a217b"
    for r in rows:
        if r["role"] == "development":
            assert r["map_package_sha256"] == pilot["view_map_sha256"][r["azimuth_deg"]]
            assert r["det05_mask_package_sha256"] == ""
        else:
            u = by_unit[r["unit_id"]]
            assert (r["map_package_sha256"], r["det05_mask_package_sha256"]) == (u["maps_sha256"], u["prediction_sha256"])
