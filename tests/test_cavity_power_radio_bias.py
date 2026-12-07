import math
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from cavity_power_radio_bias import COORDINATES, bind_radio, cavagnolo_comparison, matched_contrasts, native_powers


def test_clock_and_enthalpy_change_the_same_slope_in_opposite_directions():
    rows = [row for row in native_powers() if row["case"].startswith("C-") and row["index"] == 20]
    for row in rows:
        for name, col in COORDINATES.items():
            row[col] = 10.0 if row["case"] == "C-HI" and name == "eq4_relative_150MHz" else 1.0
    results = matched_contrasts(rows, compare_power=True)
    power_law = [r for r in results if r["luminosity_arm"] == "eq4_relative_150MHz"]
    assert len(power_law) == 2
    for row in power_law:
        assert row["delta_log10_lnu"] == 1.0
        assert row["m_h_true_age"] < row["m_true"] < row["m_buoyant_rise"]
        assert row["clock_change_in_slope_buoyant_rise"] == pytest.approx(0.2603, abs=0.0001)
        assert row["m_buoyant_rise"] == pytest.approx(
            row["m_true"] + row["enthalpy_change_in_slope"] + row["clock_change_in_slope_buoyant_rise"]
        )
    assert power_law[0]["m_h_true_age"] == pytest.approx(power_law[1]["m_h_true_age"])
    for row in results:
        if row["delta_log10_lnu"] == 0.0:
            assert row["m_true"] is None and row["m_h_over_m_true"] is None


def test_radio_join_rejects_duplicated_or_missing_snapshots():
    native = [{"case": "C-HI", "index": 10}]
    radio = {"case": "C-HI", "index": 10, "frequency_hz": 150e6}
    with pytest.raises(ValueError, match="Duplicate"):
        bind_radio(native, [radio, radio])
    with pytest.raises(ValueError, match="identical case-ages"):
        bind_radio(native, [])


def test_cavagnolo_uses_nu_lnu_in_erg_per_second_at_each_rest_frequency():
    row = dict(case="G-HI", index=30, true_age_myr=30.0, lobe_in_outer_50kpc=False,
               q_buoyant_rise_4pv_erg_s=1e44, praise2_full_loss_rest1p4ghz_lnu_w_hz=1e33 / 1.4e9,
               praise2_full_loss_rest327mhz_lnu_w_hz=1e33 / 327e6)
    high, low = cavagnolo_comparison([row])
    for result, intercept in ((high, 1.91), (low, 1.54)):
        assert result["nu_lnu_erg_s"] == pytest.approx(1e40)
        assert math.log10(result["q_cavagnolo_erg_s"] / 1e42) == pytest.approx(intercept)
        assert result["log10_native_over_cavagnolo"] == pytest.approx(2.0 - intercept)
