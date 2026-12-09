import csv
import gzip
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import five_kpc_head_profiles as five
import measure_axial_head_profiles as historical
from measure_q031_fluxes import Grid


def fixture_grid():
    x = np.array([-6., -4.2, -3., -1.3, -.5, 0., .5, 1.3, 3., 4.2, 6.])
    y = np.array([-6., -4., -2.8, -1.2, -.4, 0., .4, 1.2, 2.8, 4., 6.])
    z = np.array([-11., -8., -6., -3., -1., 0., 1., 3., 6., 8., 11.])
    edges = x, y, z
    return Grid(*[(v[:-1] + v[1:]) / 2 for v in edges], *[np.diff(v) for v in edges], *edges)


def fields(grid, index):
    z, y, x = np.meshgrid(grid.z, grid.y, grid.x, indexing="ij")
    annulus = np.hypot(x, y) > 4
    downstream = abs(z) < 6
    def f(value):
        return value.astype("<f4")
    return dict(prs=f(1 + index * downstream * (1 + 3 * annulus)), rho=f(1 + 0.03 * x),
                vx1=f(0 * x), vx2=f(0 * y), vx3=f(index * np.sign(z) * (1 + y / 8) * downstream),
                tr1=f(np.where(downstream & annulus, index * 0.75, 0.)))


def test_disk_means_and_ambient_pressure_match_direct_three_dimensional_integration():
    g = fixture_grid()
    v = fields(g, 1)
    data = five.disk_profiles(v, g, stripe=3)
    five.validate_controls(data, historical.profiles(v, g, stripe=2))
    for radius_index, radius in enumerate(five.RADII):
        for side, sign in (("positive_z", 1), ("negative_z", -1)):
            weights, pressure, velocity, marked = [], [], [], []
            for k, z in enumerate(g.z):
                for j, y in enumerate(g.y):
                    for i, x in enumerate(g.x):
                        if 1 < sign * z < 6 and x * x + y * y <= radius * radius:
                            weights.append(g.dx[i] * g.dy[j] * g.dz[k])
                            pressure.append(v["prs"][k, j, i])
                            velocity.append(sign * v["vx3"][k, j, i])
                            marked.append(v["tr1"][k, j, i] > 0.001)
            w, p, marked = np.array(weights), np.array(pressure), np.array(marked)
            summary = five.band_summary(data, radius_index, side, 1, 6)
            assert summary["p_code"] == pytest.approx(np.average(p, weights=w))
            assert summary["uout_code"] == pytest.approx(np.average(velocity, weights=w))
            assert summary["p_ambient_code"] == pytest.approx(np.average(p[~marked], weights=w[~marked]))
            assert summary["ambient_volume_fraction"] == pytest.approx(w[~marked].sum() / w.sum())
    assert five.band_summary(data, 2, "positive_z", 1, 6)["p_code"] > 2
    assert five.band_summary(data, 2, "positive_z", 1, 6)["p_ambient_code"] == pytest.approx(2)
    with pytest.raises(ValueError, match="complete native cell faces"):
        five.band_summary(data, 2, "positive_z", 1.1, 6)
    with pytest.raises(ValueError, match="archived prs"):
        bad = dict(prs=data["prs"] + 0.1)
        five.validate_controls({**data, **bad}, historical.profiles(v, g))


def test_bound_extraction_and_fixed_geometry_comparison(tmp_path, monkeypatch):
    g, case = fixture_grid(), "G-HI"
    stage = tmp_path / "stage"
    runs = stage / "requests" / case
    runs.mkdir(parents=True)
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    axes = {name: getattr(g, name) for name in ("x", "x_edges", "y", "y_edges", "z", "z_edges")}
    np.savez(runs / "axes.npz", **axes)
    axes_sha = five.sha(runs / "axes.npz")
    history, registered, controls = [], [], []
    for i in (0, 1):
        v = fields(g, i)
        old = legacy / f"{case}_{i:04d}.npz"
        np.savez_compressed(old, **historical.profiles(v, g))
        path = tmp_path / f"native_{i}.h5"
        with h5py.File(path, "w") as handle:
            for name in "xyz":
                handle[f"cell_coords/{name.upper()}"] = axes[name]
                handle[f"node_coords/{name.upper()}"] = axes[name + "_edges"]
            handle.create_group(f"Timestep_{i}").attrs["Time"] = i
            for k, data in v.items():
                handle[f"Timestep_{i}/vars/{k}"] = data
        stat = path.stat()
        native = dict(resolved_path=str(path.resolve()), size_bytes=stat.st_size, mtime_ns=stat.st_mtime_ns,
                      ctime_ns=stat.st_ctime_ns, inode=stat.st_ino, sha256=five.sha(path))
        history.append(dict(index=i, age_myr=i, shape=list(v["prs"].shape), timestep=f"Timestep_{i}",
                            time_code=i, native=native, fixed_receipt_sha256="a" * 64))
        registered.append(dict(index=i, age_myr=i, native_sha256=native["sha256"], fixed_sha256="a" * 64))
        controls.append(dict(case=case, index=i, native_sha256=native["sha256"], fixed_receipt_sha256="a" * 64,
                             axes_sha256=axes_sha, profile_sha256=five.sha(old)))
    request = runs / "request.json"
    request.write_text(json.dumps(dict(case=case, history=history)))
    req_sha = five.sha(request)
    binding = dict(input_request_sha256=req_sha, static_sha256={"axes.npz": axes_sha}, snapshots=registered)
    reg = stage / "registration.json"
    reg.write_text(json.dumps({"cases": {case: binding}}))
    for row in controls:
        row["request_sha256"] = req_sha
    receipts = tmp_path / "receipts.csv"
    with receipts.open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=controls[0])
        writer.writeheader()
        writer.writerows(controls)
    monkeypatch.setattr(five, "INDICES", {case: (0, 1)})
    monkeypatch.setattr(five, "REGISTRATION_SHA", five.sha(reg))
    monkeypatch.setattr(five, "RECEIPTS_SHA", five.sha(receipts))
    output = tmp_path / "returned"
    args = SimpleNamespace(case=case, stage=stage, output=output, receipts=receipts, legacy_profiles=legacy)
    five.extract(args)
    five.extract(args)
    row = dict(case=case, index=1, side="negative_z", disk_kpc=2, anchor="legacy_face", group_id=1,
               band="registered", face_kpc=6, down_inner_kpc=1, down_outer_kpc=6, up_inner_kpc=6,
               up_outer_kpc=8, p_down_code=2, p_up_code=1)
    windows = tmp_path / "frozen.csv.gz"
    with gzip.open(windows, "wt", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=row)
        writer.writeheader()
        writer.writerows([row, {**row, "band": "peak3", "down_inner_kpc": ""}])
    args = SimpleNamespace(profiles=output, receipts=receipts, windows=windows, window_sha256=five.sha(windows), archived_controls=False,
                           output=tmp_path / "comparison.csv")
    five.compare(args)
    with args.output.open() as handle:
        rows = list(csv.DictReader(handle))
    missing = [r for r in rows if r["status"] == "missing_frozen_geometry"]
    complete = [r for r in rows if r["status"] == "complete"]
    assert len(complete) == len(missing) == 3
    assert [r["face_kpc"] for r in complete] == ["6"] * 3
    assert float(complete[-1]["pressure_jump"]) > 2 and float(complete[-1]["ambient_only_pressure_jump"]) == pytest.approx(2)
    assert float(complete[-1]["mach_pressure"]) == pytest.approx(five.mach(float(complete[-1]["pressure_jump"])))
    assert float(complete[-1]["ambient_only_mach_pressure"]) == pytest.approx(five.mach(2))
    args.archived_controls, args.profiles = True, legacy
    five.compare(args)
    with args.output.open() as stream:
        old_rows = [r for r in csv.DictReader(stream) if r["status"] == "complete"]
    assert [r["mach_pressure"] for r in old_rows] == [r["mach_pressure"] for r in complete[:2]]
    assert "ambient_only_mach_pressure" not in old_rows[0]
