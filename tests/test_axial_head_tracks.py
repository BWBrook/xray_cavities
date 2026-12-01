import math
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from build_axial_head_tracks import KPC_MYR, VARIANTS, candidate, motion, spatial, track


def model(tip=5.0, jump=8.0):
    e = np.arange(0.0, 19.0, 0.25)
    r = (e[1:] + e[:-1]) / 2
    rho = np.ones_like(r)
    p = rho * 1e-6
    quiet = np.zeros_like(r)
    zero = dict(
        r=r,
        lo=e[:-1],
        hi=e[1:],
        dz=np.diff(e),
        rho=rho,
        prs=p,
        uout=quiet,
        vx1=quiet,
        vx2=quiet,
        speed=quiet,
        max_tr1=quiet,
    )
    down = r < jump
    v = {k: q.copy() for k, q in zero.items()}
    v["max_tr1"][r < tip] = 0.2
    v["rho"][down] = 16 / 7
    v["prs"][down] = 4.75 * p[down]
    v["uout"][down] = 1.125 * math.sqrt((5 / 3) * 1e-6)
    v["speed"] = abs(v["uout"])
    m = v["uout"] / np.sqrt((5 / 3) * v["prs"] / v["rho"])
    v.update(
        max_mach_out=m,
        mach_out=m,
        mach_3d_at_max_mach=m,
        tr1_at_max_mach=v["max_tr1"],
        frac_sup=(m > 1).astype(float),
        frac_sup_ambient=((m > 1) & (v["max_tr1"] <= 0.001)).astype(float),
    )
    return zero, v


def test_banded_ambient_mach_two_with_subsonic_downstream_and_rejected_internal_jump():
    zero, v = model()
    rows = {name: candidate(v, zero, gap, n) for name, (_, gap, n) in VARIANTS.items()}
    spatial(rows)
    primary = rows["primary"]
    assert primary["spatially_qualified"] and primary["front_kpc"] == 8.0
    assert primary["downstream_outer_kpc"] < 8.0 < primary["upstream_inner_kpc"]
    assert primary["mach_pressure"] == pytest.approx(2) and primary["mach_density"] == pytest.approx(2)
    assert motion(v)["raw_farthest_cell_center_kpc"] is None
    zero, v = model(tip=10)
    assert candidate(v, zero, 1, 2)["candidate_status"] == "no_qualified_jump_in_window"
    assert candidate(zero, zero, 1, 2)["candidate_status"] == "no_local_tracer"


def test_signed_track_rejects_gaps_switches_wall_and_mach_mismatch():
    speed = 2 * 500
    base = dict(
        spatially_qualified=True,
        candidate_status="unique_jump",
        local_tracer_tip_kpc=10.0,
        local_dz_kpc=0.5,
        standoff_kpc=2.0,
        wider_lobe_axial_wall=False,
        u_up_out_kms=0.0,
        cs_up_kms=500.0,
        cs_initial_up_kms=400.0,
        mach_density=2.0,
        mach_pressure=2.0,
    )
    initial = {
        i: dict(base, age_myr=t, front_kpc=12 + speed * t / KPC_MYR) for i, t in enumerate([0.98, 2.1, 2.9])
    }

    def run(rows):
        got = {k: dict(v) for k, v in rows.items()}
        track(got)
        return got[1]

    good = run(initial)
    assert good["jointly_qualified"] and good["mach_propagation"] == pytest.approx(2)
    assert good["half_cell_speed_scale_kms"] == pytest.approx(0.5 * KPC_MYR / 1.92)
    assert good["posthoc_mach_minus_halfcell_exceeds_one"]
    coarse = run({i: dict(r, local_dz_kpc=1.5) for i, r in initial.items()})
    assert coarse["jointly_qualified"] and not coarse["posthoc_mach_minus_halfcell_exceeds_one"]
    assert good["mach_initial_cs"] == pytest.approx(2.5) and good["fit_span_myr"] == pytest.approx(1.92)
    for broken in (
        {0: initial[0], 1: initial[1]},
        {**initial, 2: dict(initial[2], wider_lobe_axial_wall=True)},
        {**initial, 2: dict(initial[2], standoff_kpc=15.0)},
    ):
        assert run(broken).get("front_speed_kms") is None
    recedes = run({i: dict(r, front_kpc=30 - r["front_kpc"]) for i, r in initial.items()})
    assert recedes["front_speed_kms"] == pytest.approx(-1000) and not recedes["jointly_qualified"]
    sensitivity = {i: dict(r, spatially_qualified=False) for i, r in initial.items()}
    track(sensitivity, sensitivity=True)
    assert sensitivity[1]["front_speed_kms"] == pytest.approx(1000)
    assert sensitivity[1]["track_status"] == "sensitivity_track_disagrees_with_primary"
