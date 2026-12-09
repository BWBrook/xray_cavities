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


def test_five_cut_integrals_match_cell_oracle_at_ties_and_empty_planes():
    g = fixture_grid()
    v = fields(g, 1)
    iz, iy, ix = np.indices(v["prs"].shape)
    boundary_values = [value for cut in five.TRACER_CUTS for value in (cut, np.nextafter(cut, np.inf))]
    near_cuts = np.array([0., *boundary_values, 1.])
    v["tr1"] = near_cuts[(ix + 3 * iy + 2 * iz) % len(near_cuts)]
    v["tr1"][0], v["tr1"][-1] = 1., 0.
    v["prs"] = 0.3 + ix**2 / 7 + iz / 5
    v["rho"] = 0.1 + 0.5 * v["tr1"] + (iy + 1) / (ix + 1)
    result = five.disk_profiles(v, g, stripe=3)
    for disk, radius in enumerate(five.RADII):
        for k in range(len(g.z)):
            samples = [(g.dx[x] * g.dy[y], v["tr1"][k, y, x], v["prs"][k, y, x], v["rho"][k, y, x])
                       for x in range(len(g.x)) for y in range(len(g.y)) if g.x[x]**2 + g.y[y]**2 <= radius**2]
            for cut_index, cut in enumerate(five.TRACER_CUTS):
                selected = [(area, pressure, density) for area, tracer, pressure, density in samples if tracer <= cut]
                expected = [sum(a for a, _, _ in selected), sum(a * p for a, p, _ in selected),
                            sum(a * rho for a, _, rho in selected)]
                measured = [result[name][disk, cut_index, k] for name in five.CUT_FIELDS]
                np.testing.assert_allclose(measured, expected, rtol=1e-14, atol=0)
        positive = five.band_summary(result, disk, "positive_z", 8, 11)
        negative = five.band_summary(result, disk, "negative_z", 8, 11)
        for cut in five.TRACER_CUTS:
            assert positive[f"tracer_le_{cut:g}_p_code"] == pytest.approx(positive["p_code"])
            assert positive[f"tracer_le_{cut:g}_rho_code"] == pytest.approx(positive["rho_code"])
            assert negative[f"tracer_le_{cut:g}_volume_fraction"] == 0.
            assert negative[f"tracer_le_{cut:g}_p_code"] is None
            assert negative[f"tracer_le_{cut:g}_rho_code"] is None
            for side, sign in (("negative_z", -1), ("positive_z", 1)):
                ids = [(k, y, x) for k, z in enumerate(g.z) for y, pos_y in enumerate(g.y)
                       for x, pos_x in enumerate(g.x) if 1 < sign * z < 6 and pos_x**2 + pos_y**2 <= radius**2
                       and v["tr1"][k, y, x] <= cut]
                weights = [g.dx[x] * g.dy[y] * g.dz[k] for k, y, x in ids]
                band = five.band_summary(result, disk, side, 1, 6)
                assert band[f"tracer_le_{cut:g}_p_code"] == pytest.approx(np.average([v["prs"][idx] for idx in ids], weights=weights))
                assert band[f"tracer_le_{cut:g}_rho_code"] == pytest.approx(np.average([v["rho"][idx] for idx in ids], weights=weights))
    invalid = result["cut_density_area_code_kpc2"].copy()
    invalid[:, 0, 0] = 1.
    with pytest.raises(ValueError, match="integral"):
        five.validate_cut_sums({**result, "cut_density_area_code_kpc2": invalid})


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
        controls.append(dict(case=case, index=i, actual_age_myr=i, native_sha256=native["sha256"], fixed_receipt_sha256="a" * 64,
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
    assert float(complete[-1]["tracer_le_0.1_p_code_down"]) == pytest.approx(2)
    assert float(complete[-1]["tracer_le_0.5_rho_code_down"]) > 0
    returned = five.load_returned_profiles(output, receipts)
    np.testing.assert_array_equal(returned[case, 1]["tracer_cuts"], five.TRACER_CUTS)
    receipt = output / f"{case}_0001.json"
    receipt.write_text(json.dumps({**json.loads(receipt.read_text()), "tracer_cuts": [0.001]}))
    with pytest.raises(ValueError, match="Unbound returned"):
        five.load_returned_profiles(output, receipts)
    args.archived_controls, args.profiles = True, legacy
    five.compare(args)
    with args.output.open() as stream:
        old_rows = [r for r in csv.DictReader(stream) if r["status"] == "complete"]
    assert [r["mach_pressure"] for r in old_rows] == [r["mach_pressure"] for r in complete[:2]]
    assert "ambient_only_mach_pressure" not in old_rows[0]
