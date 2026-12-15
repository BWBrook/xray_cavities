"""Cross-checks for native threshold and fixed-mask reporting."""
import csv
import json
import math
from pathlib import Path
from types import SimpleNamespace
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import summarise_lobe_tracer_sweep as sweep
import score_peak_ellipse_sweep as score
from run_background_refit_blind import side_score


def test_decades_use_all_areas_and_exclude_validation_level():
    rows = [dict(case="test", snapshot_index=1, hemisphere="positive_z", cut=cut,
                 wall_faces="", sky_edge_angles="", **dict.fromkeys(sweep.METRICS, 100.))
            for cut in sweep.SWEEP]
    for row in rows[2:]:
        row.update(volume_kpc3=95., area_45_kpc2=95., enthalpy_2p5pv_erg=94.)
    checks = sweep.decades(rows)
    assert len(checks) == 9
    assert checks[0]["stable_geometry"] and not checks[0]["stable_enthalpy"]
    assert checks[5]["centre"] == .001 and checks[5]["hi"] == .00316
    for row in rows[2:]:
        row["area_90_kpc2"] = 94.99
    assert not sweep.decades(rows)[0]["stable_geometry"]
    with pytest.raises(ValueError, match="validation"):
        sweep.decades(rows[:8]+[dict(rows[8],cut=.005)]+rows[8:])


def test_native_footprints_use_physical_pixel_areas_and_external_edges_only():
    a = np.array([-5.,-2.,0.,1.,3.])
    pixels = np.zeros((4,4),dtype=np.uint8)
    pixels[1,1] = len(sweep.CUTS)
    pixels[2,2] = len(sweep.CUTS)
    pixels[3,3] = 1
    sample = {k:np.ones((2,12)) for k in ("volume_kpc3","cell_count","enthalpy_2p5pv_erg")}
    sample["wall_rank"] = np.zeros((2,6),dtype=np.uint8)
    sample["wall_rank"][1,5] = 1
    for angle in sweep.ANGLES:
        sample[f"rank_{angle}"] = pixels
        for k in ("horizontal","z"):
            sample[f"{k}_axis_kpc_{angle}"] = (a[:-1]+a[1:])/2
            sample[f"{k}_edges_kpc_{angle}"] = a
    receipt = dict(case="test",snapshot_index=1,age_myr=1.)
    left,right = (sweep.native_rows(sample,receipt,i) for i in range(2))
    assert left[0]["area_45_kpc2"] == 4 and left[0]["sky_edge_angles"] == ""
    assert right[0]["area_0_kpc2"] == 5 and right[0]["sky_edge_angles"] == "0 45 90"
    assert right[1]["area_90_kpc2"] == 1 and right[1]["sky_edge_angles"] == ""
    assert right[0]["wall_faces"] == "z_max" and right[1]["wall_faces"] == ""


def test_scores_on_nonuniform_grid_match_original_scoring_at_all_cuts():
    ue = np.array([-150.,-114.,-4.,3.,89.,125.,140.])
    ze = np.array([-130.,-10.,0.,5.,120.,135.])
    u,z = (ue[1:]+ue[:-1])/2,(ze[1:]+ze[:-1])/2
    axes = dict(horizontal_axis_kpc=u,z_axis_kpc=z,horizontal_edges_kpc=ue,z_edges_kpc=ze)
    sky = SimpleNamespace(axes=axes,z=z)
    rank = np.zeros((5,6),np.uint8)
    rank[2,2:5] = [12,7,3]
    rank[3,1] = 9
    rank[1,2] = 12
    path = (rank > 6)*2.
    weights = score.aperture_and_weights(axes,rank.shape)
    v = np.sum(path[z>0]*weights[0][z>0])
    native = {t:{"volume_kpc3":v} for t in sweep.SWEEP}
    criteria = dict(minimum_purity=.95,minimum_completeness=.75)
    for cols in ([],[2],[2,3,4]):
        mask = np.zeros_like(rank,bool)
        mask[2,cols] = True
        for cut,row in score.score_side(mask,path,rank,sky,weights,"positive_z","science",criteria,native):
            expected = side_score(mask, rank > sweep.CUTS.tolist().index(cut), axes, "positive_z", "science", criteria)
            assert all(score.same(row[k],v) for k,v in expected.items())
            if cols == [2]:
                assert math.isclose(row["revolution_volume_kpc3"],math.pi*5*(4**2+3**2)/2)
            if cols == []:
                assert row["purity"] is None and row["completeness"] == 0


def test_bipolar_ratios_sum_energies_before_dividing():
    unit = dict(unit_id="unit",case="case",snapshot_index="10",azimuth_deg="0",role="science")
    rows = []
    for side,h,vol in zip(sweep.SIDES,[1.,3.],[2.,0.],strict=True):
        row = dict(hemisphere=side,recovered_area_kpc2=vol,truth_area_kpc2=3.,intersection_area_kpc2=vol,
                   revolution_volume_kpc3=vol,generalization_criterion_passed=False)
        native = dict(area_0_kpc2=3.,volume_kpc3=1.,enthalpy_2p5pv_erg=h,mean_pressure_erg_cm3=h/2.5)
        rows.append(score.enrich(unit,"image_tip",{},row,.001,native))
    assert score.pair_lobes(rows)[0]["enthalpy_ratio"] == .5
    assert rows[1]["bounded_error"] == 1. and not rows[1]["within_factor_two"]
    with pytest.raises(ValueError,match="Duplicate side"):
        score.pair_lobes(rows+rows)


def test_published_native_tables_close_independently():
    def read(name):
        with (sweep.PRODUCTS/(name+".csv")).open() as stream:
            return list(csv.DictReader(stream))
    raw = read("curves")
    ratios = read("bipolar")
    intervals = read("intervals")
    assert len(raw) == 418 and len(ratios) == 209 and len(intervals) == 342
    lookup = {(r["case"], r["snapshot_index"], r["hemisphere"], float(r["cut"])):r for r in raw}
    assert len(lookup) == len(raw) and set(k[-1] for k in lookup) == set(sweep.SWEEP)
    for r in ratios:
        energy = sum(float(lookup[r["case"],r["snapshot_index"],side,float(r["cut"])]["enthalpy_2p5pv_erg"])
                     for side in sweep.SIDES)
        assert math.isclose(energy/float(r["delivery_erg"]),float(r["enthalpy_over_delivery"]),rel_tol=1e-14)
    sky_pass = 0
    for r in intervals:
        key = (r["case"],r["snapshot_index"],r["hemisphere"])
        lo,hi = (lookup[key+(float(r[k]),)] for k in ("lo","hi"))
        assert math.isclose(float(r["hi"])/float(r["lo"]),10.)
        ratio = [float(hi[k])/float(lo[k]) for k in sweep.METRICS]
        assert ratio[0] < .95 and ratio[1] < .95
        assert (min(ratio[2:]) >= .95) == (r["stable_projections"]=="True")
        sky_pass += min(ratio[2:]) >= .95
    summary = json.loads((sweep.PRODUCTS/"summary.json").read_bytes())
    assert sky_pass == 196 == summary["stable"]["projections"]
    assert summary["wall_contacts"] == summary["sky_contacts"] == 0
    assert len(sweep.jobs()) == 19
