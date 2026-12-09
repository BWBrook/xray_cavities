import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import five_kpc_head_profiles as disks
import score_head_tracer_pressure as scorer


def mixed_disks():
    edges = np.arange(-14., 15.)
    z = (edges[1:] + edges[:-1]) / 2
    areas = np.array([10., 20., 30.])
    shape = len(areas), len(z)
    pressure = np.ones(shape)
    maxima = np.full(shape, 0.6)
    fractions = np.broadcast_to(np.array([0, 0.02, 0.05, 0.1, 0.8])[None, :, None],
                                (3, 5, len(z))).copy()
    for centre, p in ((10.5, 1000), (9.5, 40), (8.5, 20), (5.5, 20), (4.5, 30), (1.5, 1000)):
        pressure[:, abs(z) == centre] = p
    fractions[:, :4, abs(z) == 9.5] *= 0.5
    maxima[:, abs(z) == 4.5] = 0.1
    fractions[:, 3:, abs(z) == 4.5] = 1
    cut_area = areas[:, None, None] * fractions
    weak_pressure = np.where(fractions == 1, 1, 0.8) * pressure[:, None, :]
    return dict(z=z, z_edges=edges, radius_kpc=np.array(disks.RADII), tracer_cuts=np.array(disks.TRACER_CUTS),
                patch_area_kpc2=areas, xy_cells=np.array([12, 25, 37]), prs=pressure, rho=np.ones(shape),
                uout=np.zeros(shape), max_tr1=maxima, frac_lobe=1 - fractions[:, 0],
                cut_area_kpc2=cut_area, cut_pressure_area_code_kpc2=weak_pressure * cut_area,
                cut_density_area_code_kpc2=cut_area.copy(), ambient_area_kpc2=cut_area[:, 0],
                ambient_pressure_area_code_kpc2=(weak_pressure * cut_area)[:, 0])


@pytest.mark.parametrize("side,sign", [("positive_z", 1), ("negative_z", -1)])
def test_first_maximum_among_eligible_planes_at_both_frozen_faces(side, sign):
    profile = mixed_disks()
    row = scorer.score_side(profile, side, 10.)
    assert [p["outward_centre_kpc"] for p in row["search_planes"]] == list(np.arange(9.5, 2, -1))
    assert [p["eligible"] for p in row["search_planes"]] == [False, True, True, True, True, False, True, True]
    assert row["all_gas_crest"]["outward_centre_kpc"] == 9.5
    selected = row["chosen_plane"]
    assert profile["z"][selected["native_z_index"]] == sign * 8.5
    assert selected["weak_area_fraction"] == 0.1
    assert (selected["outward_inner_kpc"], selected["outward_outer_kpc"]) == (8, 9)
    assert row["chosen_is_all_gas_crest"] is False and row["chosen_over_crest_pressure"] == 0.5
    assert row["weak_over_all_pressure"] == 0.8 and row["verdict"] == "supported"
    parts = row["chosen_plane_partitions"]
    assert [(p["disk_kpc"], p["tracer_cut"]) for p in parts] == [(r, c) for r in disks.RADII for c in disks.TRACER_CUTS]
    primary = next(p for p in parts if p["disk_kpc"] == 2 and p["tracer_cut"] == 0.1)
    assert (primary["weak_area_kpc2"], primary["above_cut_area_kpc2"]) == (1, 9)
    assert row["weak_over_above_cut_pressure"] == pytest.approx(16 / ((200 - 16) / 9))
    assert primary["above_cut_density_code"] == primary["weak_density_code"] == 1
    assert parts[0]["weak_pressure_code"] is None


@pytest.mark.parametrize("ratio,verdict", [(0.49, "contradicted"), (0.50, "inconclusive"),
                                          (0.74, "inconclusive"), (0.75, "supported"),
                                          (1.25, "supported"), (1.26, "inconclusive")])
def test_preregistered_ratio_boundaries(ratio, verdict):
    assert scorer.pressure_verdict(ratio) == verdict


def test_inconclusive_empty_search_is_distinct_from_missing_axial_data():
    profile = mixed_disks()
    profile["max_tr1"][:] = 0.1
    empty = scorer.score_side(profile, "positive_z", 10)
    assert empty["verdict"] == "inconclusive" and empty["reason"] == "no_qualifying_plane"
    assert empty["eligible_planes"] == 0 and empty["chosen_plane"] is None
    assert empty["all_gas_crest"]["native_z_index"] is not None and empty["weak_over_all_pressure"] is None
    for missing_face in (7, 10.1):
        with pytest.raises(ValueError, match="complete eight-plane window"):
            scorer.score_side(profile, "positive_z", missing_face)


def test_scoring_requires_bound_control_returns_and_matching_frozen_bands(tmp_path, monkeypatch):
    profile = mixed_disks()
    controls = []
    for case, indices in disks.INDICES.items():
        for index in indices:
            path = tmp_path / f"{case}_{index:04d}.npz"
            np.savez_compressed(path, **profile)
            row = dict(case=case, index=index, actual_age_myr=index, native_sha256="1" * 64,
                       axes_sha256="2" * 64, request_sha256="3" * 64, fixed_receipt_sha256="4" * 64,
                       profile_sha256="5" * 64)
            controls.append(row)
            meta = dict(row, age_myr=index, radii_kpc=disks.RADII, tracer_cuts=disks.TRACER_CUTS,
                        historical_profile_sha256=row["profile_sha256"], profile_sha256=disks.sha(path),
                        reader_sha256=disks.sha(Path(disks.__file__)), registration_sha256=disks.REGISTRATION_SHA)
            path.with_suffix(".json").write_text(json.dumps(meta))
    receipts = tmp_path / "receipts.csv"
    with receipts.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(controls[0]))
        writer.writeheader()
        writer.writerows(controls)
    monkeypatch.setattr(disks, "RECEIPTS_SHA", disks.sha(receipts))
    windows = tmp_path / "windows.csv.gz"
    rows = [dict(case=case, index=index, side=side, anchor="pressure_face", band="peak3", disk_kpc=2,
                 selected="True", band_status="compressive", face_kpc=10., up_inner_kpc=11., up_outer_kpc=13.,
                 down_inner_kpc=6., down_outer_kpc=8., p_up_code=1., rho_up_code=1., p_down_code=1., rho_down_code=1.)
            for case, index, side in scorer.SIDES]
    def bind_windows():
        with gzip.open(windows, "wt", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        monkeypatch.setattr(scorer, "WINDOWS_SHA", disks.sha(windows))
    bind_windows()
    result = scorer.score_return(tmp_path, receipts, windows)
    assert result["bound_snapshot_count"] == 12 and len(result["sides"]) == 3
    assert [r["verdict"] for r in result["sides"]] == ["supported"] * 3
    json.dumps(result, allow_nan=False)
    rows[0]["p_up_code"] = 0.5
    bind_windows()
    with pytest.raises(ValueError, match="differs from frozen pressure"):
        scorer.score_return(tmp_path, receipts, windows)
    (tmp_path / "C-LO_0000.npz").unlink()
    with pytest.raises(FileNotFoundError):
        scorer.score_return(tmp_path, receipts, windows)
    windows.write_bytes(windows.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="digest differs"):
        scorer.score_return(tmp_path, receipts, windows)
