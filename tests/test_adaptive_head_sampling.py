import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from adaptive_head_sampling import CUT, describe_bands, feature_bands, pressure_rows, search_faces


def atmosphere(widths):
    widths = np.asarray(widths, dtype=float)
    edges = np.r_[0., widths.cumsum()]
    return dict(lo=edges[:-1], hi=edges[1:], r=(edges[1:] + edges[:-1]) / 2, dz=widths,
                prs=np.ones_like(widths), rho=np.ones_like(widths), uout=np.zeros_like(widths),
                max_tr1=np.zeros_like(widths), frac_lobe=np.zeros_like(widths))


def test_tip_anchors_both_sides_of_the_search_and_preserves_separated_groups():
    initial = atmosphere(np.ones(54))
    view = {**initial, "prs": initial["prs"].copy(), "max_tr1": initial["max_tr1"].copy()}
    tip = 29
    view["max_tr1"][tip] = 0.1
    view["prs"][[27, 28, 34, 35]] = 1.6
    groups, flags = search_faces(view, initial, tip)
    assert groups == [(28, 28, 28), (35, 35, 35)]
    assert [view["hi"][j] - view["hi"][tip] for j, _, _ in groups] == [-1, 6]
    assert not flags["search_reaches_wall"]
    view["max_tr1"][37] = 2 * CUT
    assert search_faces(view, initial, tip)[0] == [(28, 28, 28)]


def test_matched_stratification_and_truncated_windows():
    base = atmosphere(np.ones(16))
    base["prs"] = np.exp(-0.4 * base["r"])
    assert search_faces(base, base, 4)[0] == []
    late = {**base, "prs": base["prs"].copy()}
    late["prs"][13] *= 4
    groups, flags = search_faces(late, base, 14)
    assert groups == []
    assert flags["search_truncated_upstream"] and flags["search_reaches_wall"]
    small = atmosphere([1, 1, 1])
    assert search_faces(small, small, 1)[1]["search_faces"] == 0
    assert feature_bands(small, small, 1)[0]["registered"] is None


def test_nearest_crest_uses_three_plane_pressure_and_keeps_mixed_gas_visible():
    widths = np.ones(18)
    widths[10] = 2
    base = atmosphere(widths)
    view = {key: value.copy() for key, value in base.items()}
    view["prs"][5:8] = 5
    view["prs"][10:13] = [2, 3, 2]
    view["max_tr1"][5:13] = 0.02
    view["frac_lobe"][10:13] = [0.5, 1, 0]
    rows = pressure_rows(view, base, 12, dict(tip_kpc=view["hi"][12]))
    peak = rows["peak3"]
    assert peak["crest_count"] == 2
    assert peak["crest_center_kpc"] == view["r"][11]
    assert (peak["down_inner_kpc"], peak["down_outer_kpc"]) == (view["lo"][10], view["hi"][12])
    assert peak["p_down_code"] == pytest.approx((2 * 2 + 3 + 2) / 4)
    assert peak["down_lobe_fraction"] == 0.5
    assert rows["ambient3"]["band_status"] == "unavailable"
    assert {r["p_up_code"] for r in rows.values()} == {1.0}
    assert not describe_bands(rows)["peak_ambient"]
