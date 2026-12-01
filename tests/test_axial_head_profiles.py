import math
import json
from pathlib import Path
import sys

import h5py
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import measure_axial_head_profiles as reader
from measure_axial_head_profiles import GAMMA_GAS, PATCHES, profiles
from measure_q031_fluxes import Grid


def test_area_profiles_keep_outward_sign_cell_mach_and_unstretched_central_four():
    xe = np.array([-6.0, -3.0, -1.0, -0.5, 0.0, 0.5, 1.0, 3.0, 6.0])
    ye = np.array([-5.0, -2.8, -1.4, -0.4, 0.0, 0.4, 1.4, 2.8, 5.0])
    ze = np.array([-8.0, -4.0, -2.0, 0.0, 2.0, 4.0, 8.0])
    edges = xe, ye, ze
    g = Grid(*[(e[:-1] + e[1:]) / 2 for e in edges], *[np.diff(e) for e in edges], *edges)
    z, y, x = np.meshgrid(g.z, g.y, g.x, indexing="ij")
    vars = dict(
        rho=2 + 0.1 * x,
        prs=1 + 0.02 * y,
        vx1=0.17 * x + 0.9,
        vx2=0.2 * y - 0.6,
        vx3=0.9 + 0.15 * x + 0.04 * z,
        tr1=np.where(x > 0.7, 0.1, 0.0007),
    )
    raw = profiles(vars, g, stripe=2)
    for h, name in enumerate(PATCHES):
        coords = [
            (j, i)
            for j in range(len(g.y))
            for i in range(len(g.x))
            if (
                abs(g.x[i]) == 0.25 and abs(g.y[j]) == 0.2
                if h == 0
                else math.hypot(g.x[i], g.y[j]) <= int(name[-1])
            )
        ]
        da = np.array([g.dy[j] * g.dx[i] for j, i in coords])
        assert raw["patch_area_kpc2"][h] == pytest.approx(sum(da))
        assert raw["xy_cells"][h] == len(coords)
        for k in range(len(g.z)):
            sample = lambda key: np.array([vars[key][k, j, i] for j, i in coords])
            u = np.sign(g.z[k]) * sample("vx3")
            cs = np.sqrt(GAMMA_GAS * sample("prs") / sample("rho"))
            v = np.sqrt(sample("vx1") ** 2 + sample("vx2") ** 2 + u * u)
            tq = sample("tr1")
            for field, expected in dict(
                uout=u,
                mach_out=u / cs,
                mach_3d=v / cs,
                frac_lobe=tq > 0.001,
                frac_sup_ambient=(tq <= 0.001) & (u > cs),
            ).items():
                assert raw[field][h, k] == pytest.approx(np.average(expected, weights=da))
            ii = int(np.argmax(u / cs))
            assert raw["max_mach_out"][h, k] == pytest.approx((u / cs)[ii])
            assert raw["tr1_at_max_mach"][h, k] == tq[ii]
            assert raw["mach_3d_at_max_mach"][h, k] == pytest.approx((v / cs)[ii])


def test_bound_site_hdf_emits_deterministic_archive_with_changed_native_rejected(tmp_path, monkeypatch):
    case = "G-HI"
    directory = tmp_path / "requests" / case
    directory.mkdir(parents=True)
    axes = {}
    e = np.arange(-6.0, 7.0)
    for key in "xyz":
        axes[key], axes[key + "_edges"] = (e[:-1] + e[1:]) / 2, e
    np.savez(directory / "axes.npz", **axes)
    native = tmp_path / "data.0000.flt.h5"
    shape = (12, 12, 12)
    with h5py.File(native, "w") as h5:
        for key in "xyz":
            h5[f"cell_coords/{key.upper()}"] = axes[key]
            h5[f"node_coords/{key.upper()}"] = e
        h5.create_group("Timestep_0").attrs["Time"] = 0.0
        for key in ("prs", "rho", "vx1", "vx2", "vx3", "tr1"):
            h5[f"Timestep_0/vars/{key}"] = np.full(shape, 1.0 if key in ("prs", "rho") else 0.0, dtype="<f4")
    st = native.stat()
    binding = dict(
        resolved_path=str(native.resolve()),
        size_bytes=st.st_size,
        mtime_ns=st.st_mtime_ns,
        ctime_ns=st.st_ctime_ns,
        inode=st.st_ino,
        sha256=reader.sha(native),
    )
    r = dict(
        index=0,
        age_myr=0.0,
        shape=list(shape),
        timestep="Timestep_0",
        time_code=0.0,
        native=binding,
        fixed_receipt_sha256="a" * 64,
    )
    request = directory / "request.json"
    request.write_text(json.dumps(dict(case=case, history=[r])))
    s = dict(index=0, age_myr=0.0, native_sha256=binding["sha256"], fixed_sha256="a" * 64)
    reg = tmp_path / "registration.json"
    reg.write_text(
        json.dumps(
            {
                "cases": {
                    case: dict(
                        input_request_sha256=reader.sha(request),
                        static_sha256={"axes.npz": reader.sha(directory / "axes.npz")},
                        snapshots=[s],
                    )
                }
            }
        )
    )
    monkeypatch.setattr(reader, "REGISTRATION_SHA", reader.sha(reg))
    out = tmp_path / "out"
    reader.extract(tmp_path, case, [0], out)
    receipt = json.loads((out / "G-HI_0000.json").read_text())
    assert (
        receipt["profile_sha256"] == reader.sha(out / "G-HI_0000.npz")
        and receipt["native_sha256"] == binding["sha256"]
    )
    reader.extract(tmp_path, case, [0], out)
    with h5py.File(native, "r+") as h5:
        h5["Timestep_0/vars/tr1"][0, 0, 0] = 0.5
    with pytest.raises(ValueError, match="identity changed"):
        reader.extract(tmp_path, case, [0], out)
