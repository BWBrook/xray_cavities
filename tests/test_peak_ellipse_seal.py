import json
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from check_ghi20_rim_peaks import match_peaks
import seal_peak_ellipse as seal


def test_pair_requires_separation_and_a_dip_relative_to_weaker_peak():
    u = np.arange(5) * .5
    y = np.array([1., 2., 1.81, 3., 1.])
    peaks, info = match_peaks(u, y, 1.5)
    assert info["gap_kpc"] == 1.
    assert info["dip_below_weaker"] == pytest.approx(.095)
    assert peaks == dict(outer=1.5, separation=.5, separation_dip=1.5)
    y[2] = 1.6
    assert match_peaks(u, y, 1.5)[0]["separation_dip"] == .5
    assert match_peaks(u, y, 1.5, 1.5)[1]["status"] == "too_close"


def test_ambiguous_or_inconsistent_peaks_keep_outer():
    many = np.array([1., 2., 1., 3., 1., 2., 1.])
    for profile, outer in [(many, 5.), (many[:5], 1.), (many[:3], 1.)]:
        selected, _ = match_peaks(np.arange(len(profile)), profile, outer)
        assert set(selected.values()) == {outer}


def test_comparison_excludes_pilot_and_binds_code():
    rows = seal.registered()
    assert sum(r["role"] == "initial_null" for r in rows) == 12
    assert sum(r["role"] == "science" for r in rows) == 36
    assert not any("0020" in row["unit_id"] for row in rows)
    for module, sha in seal.CODE.items():
        assert seal.digest(seal.HERE / module) == sha


def test_wrong_side_outside_aperture_or_nonempty_failure_rejected(tmp_path):
    axes = {"horizontal_axis_kpc": np.array([-130., 0., 130.]), "z_axis_kpc":np.array([-1., 1.])}
    data = dict(fit_json=json.dumps([dict(hemisphere=s, arm="image_tip", status="ok" if i else "no_cap_after_deficit")
                                     for i, s in enumerate(seal.SIGNS)]),
                positive_z=np.zeros((2,3), bool), negative_z=np.zeros((2,3), bool))
    path = tmp_path/"test.npz"
    data["positive_z"][1,1] = True
    np.savez(path, **data)
    assert set(seal.inspect_masks(path, axes)) == set(seal.SIGNS)
    for side, idx in (("positive_z",(0,1)),("positive_z",(1,2)),("negative_z",(0,1)),("positive_z",(1,1))):
        data[side][idx] ^= True
        np.savez(path, **data)
        with pytest.raises(ValueError, match="Invalid image-only prediction"):
            seal.inspect_masks(path, axes)
        data[side][idx] ^= True
