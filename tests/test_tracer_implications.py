"""Guard the sign, weighting and scope of the clock perturbation."""
import math
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import check_tracer_implications as check


def test_age_divides_power_and_lobe_powers_add_before_taking_logs():
    equal = [(1., 1., 1.), (1., 1., 1.)]
    high = [(3., 2., 1.), (1., 1., 1.)]
    # High-power pair returns 2.5/4, while the low-power pair returns 2/2.
    assert check.clock_term(high, equal, 2) == pytest.approx(math.log10(2.5/4)/2)
    assert check.clock_term(equal, high, 2) == pytest.approx(-math.log10(2.5/4)/2)
    assert check.clock_term(high, high, 2) == 0


def test_distinct_area_and_gravity_dependencies():
    assert check.age_factor("native", 4, 1) == 2
    assert check.age_factor("scaled_sound", 4, 1, 2, 5) == 2
    assert check.age_factor("native", 4, 1, 2, 5) == 10
    assert check.age_factor("sigma295", 4, 1, 2, 5) == pytest.approx(5*2**1.5)
    assert check.age_factor("sigma295_sky", 4, 1, 2, 5) == pytest.approx(2*2**1.5)


def test_public_replay_and_sensitive_pair(tmp_path):
    check.main(tmp_path)
    clocks = check.read(tmp_path/"clock_checks.csv")
    assert len(clocks) == 108 and all(r["fixed_sign_change"] == "False" for r in clocks)
    assert [(r["environment"], r["index"], r["method"], r["cut"])
            for r in clocks if r["stress_sign_change"] == "True"] == [
                ("C", "50", "sigma280", "0.01"), ("C", "50", "sigma295", "0.01")]
    assert check.true_age_slopes() == 98
    data = check.read(tmp_path/"volume_distributions.csv")
    row, = [r for r in data if r["cut"] == "0.1" and r["method"] == "radial"]
    assert (row["below_half"], row["above_twice"]) == ("27", "33")
    assert float(row["median"]) == pytest.approx(.958918832)
    for name in ("clock_checks.csv", "volume_distributions.csv"):
        actual, expected = check.read(tmp_path/name), check.read(check.OUTPUT/name)
        for a, b in zip(actual, expected, strict=True):
            for key in a:
                if a[key] != b[key]:
                    assert float(a[key]) == pytest.approx(float(b[key]), abs=1e-12)
