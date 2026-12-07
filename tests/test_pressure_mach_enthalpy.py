import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from pressure_mach_enthalpy import ARCHIVE, OUTPUT, band_measurements, read


def test_unequal_width_bands_keep_current_jump_separate_from_initial_gradient():
    edges = np.array([0.0, 1.0, 4.0, 5.0, 6.0, 7.0, 9.0])
    view = dict(
        lo=edges[:-1],
        hi=edges[1:],
        dz=np.diff(edges),
        max_tr1=np.zeros(6),
        prs=np.array([4.0, 8.0, 50.0, 40.0, 1.0, 4.0]),
        rho=np.array([2.0, 2.0, 4.0, 5.0, 1.0, 1.0]),
    )
    initial = {**view, "prs": np.array([2.0, 2.0, 2.0, 2.0, 1.0, 1.0]), "rho": np.ones(6)}
    row = dict(
        downstream_inner_kpc="0",
        downstream_outer_kpc="4",
        upstream_inner_kpc="6",
        upstream_outer_kpc="9",
        band_planes="2",
        pressure_jump=str(7 / 3),
        gradient_corrected_pressure_jump=str(7 / 6),
        density_jump="2",
        gradient_corrected_density_jump="2",
    )
    bands = band_measurements(view, initial, row)
    assert bands["prs_jump_current"] == pytest.approx(7 / 3)
    assert bands["prs_jump_initial"] == 2
    mixed = {**view, "max_tr1": np.array([0.01, 0, 0, 0, 0, 0])}
    with pytest.raises(ValueError, match="local lobe"):
        band_measurements(mixed, initial, row)


def test_pressure_tracks_match_all_spatial_heads_independent_of_timing_and_jump_agreement():
    key = lambda r: (r["case"], r["index"], r["side"])
    frozen = {key(r): r for r in read(ARCHIVE / "annual_sides.csv")}
    current = {key(r): r for r in read(OUTPUT / "annual_sides.csv")}
    assert current.keys() == frozen.keys()
    no_time, density_mismatch = 0, 0
    for k, r in current.items():
        s = frozen[k]
        eligible = int(r["index"]) > 0 and s["spatially_qualified"] == "True"
        assert bool(r["mach_pressure"]) == eligible
        assert (r["pressure_status"] == "measured") == eligible
        if eligible:
            pressure_ratio = float(r["prs_downstream_current"]) / float(r["prs_upstream_current"])
            assert float(r["mach_pressure"]) == pytest.approx(math.sqrt((4 * pressure_ratio + 1) / 5))
            assert float(r["mach_pressure"]) == pytest.approx(float(s["mach_pressure"]))
            assert float(r["deficit_4"]) == pytest.approx(1.6 * float(r["deficit_2p5"]) - 0.6)
            no_time += not bool(s["mach_propagation"])
            mp, md = float(r["mach_pressure"]), float(r["mach_density"])
            density_mismatch += max(mp, md) > 1.5 * min(mp, md)
    assert no_time == 45 and density_mismatch == 84


def test_density_audit_accounts_for_individual_eligible_faces_without_promoting_a_head():
    gates = read(OUTPUT / "candidate_faces.csv.gz")
    sides = {(r["case"], r["index"], r["side"]): r for r in read(OUTPUT / "annual_sides.csv")}
    counts = Counter()
    for f in gates:
        key = (f["case"], f["index"], f["side"])
        failed = (
            float(f["density_jump"]) <= 1.05
            or float(f["density_jump"]) >= 4
            or float(f["gradient_corrected_density_jump"]) <= 1.05
        )
        assert (f["density_veto"] == "True") == failed
        counts[key, failed] += 1
    for k, r in sides.items():
        assert counts[k, True] == int(r["density_veto_faces"] or 0)
        assert counts[k, False] == int(r["all_cuts_faces"] or 0)
        if counts[k, True] and not counts[k, False]:
            assert not r["mach_pressure"]
