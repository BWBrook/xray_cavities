import numpy as np
import pytest

from scripts.science import radio_luminosity_reference as radio


def test_eq4_power_size_and_density_exponents():
    fit = {"beta": 1.5, "rho100_code": 0.01}
    base = radio.luminosity_scale(100, 1e44, fit)
    assert radio.luminosity_scale(100, 2e44, fit) / base == pytest.approx(2**1.2)
    assert radio.luminosity_scale(200, 1e44, fit) / base == pytest.approx(2**(-0.3))
    assert radio.luminosity_scale(100, 1e44, dict(fit, rho100_code=.02)) / base == pytest.approx(2**.6)
    assert radio.pressure_factor(1.5, 4/3) == pytest.approx(0.1244881094)


def test_atmosphere_fit_uses_one_common_pivot_and_no_extrapolated_samples():
    r = np.geomspace(10, 200, 30)
    profile = list(zip(r, 0.01 * (r / 100)**(-1.2), strict=True))
    for lower, upper in [(12, 190), (25, 50)]:
        fit = radio.density_fit(profile, lower, upper)
        assert (fit["rho100_code"], fit["beta"]) == pytest.approx((0.01, 1.2))
        assert fit["max_fractional_residual"] < 1e-12
    with pytest.raises(ValueError):
        radio.density_fit(profile, 1, 50)


def test_rest_luminosity_uses_emitted_frequency():
    spec = {("45deg", "lossless", f): ((1 + radio.Z)*f)**(-.6)
            for f in radio.FREQUENCIES}
    assert radio.rest_luminosity(spec, "lossless", 1.4) == pytest.approx(1.4**(-.6))
    assert radio.rest_luminosity(spec, "lossless", .327) == pytest.approx(.327**(-.6))
    with pytest.raises(ValueError):
        radio.rest_luminosity(spec, "lossless", .15)
