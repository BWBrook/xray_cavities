from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import peak_guided_ellipse as ellipse


def sky_fixture(*, cavity=True, omit_flank=False, double_cap=False):
    h = np.arange(-130., 131.)
    edges = np.arange(-130.5, 131.)
    axes = dict(horizontal_axis_kpc=h, horizontal_edges_kpc=edges, z_axis_kpc=h, z_edges_kpc=edges)
    u, z = np.meshgrid(h, h)
    atmosphere = 1 / (1 + (u*u + z*z)/1200.)
    value = np.ones_like(atmosphere)
    if cavity:
        value -= .46 * np.exp(-.5 * (u/11)**4) * np.exp(-.5 * ((z-36)/21)**4)
        for frac in ellipse.FRACTIONS:
            span = 22 * np.sqrt(4*frac*(1-frac))
            for flank in (-1, 1):
                if omit_flank and frac == ellipse.FRACTIONS[1] and flank == -1:
                    continue
                value += .85*np.exp(-.5*((u - flank*span)/1.6)**2 - .5*((z - frac*80)/4)**2)
        for cap in ((67, 80) if double_cap else (80,)):
            value += .9 * np.exp(-.5*((z-cap)/2)**2 - .5*(u/4)**2)
        if omit_flank:
            value[(u <= 2) & (np.abs(z - 160/3) <= 3)] = 1.
    return ellipse.ObserverImage(atmosphere * value, axes)


def test_image_fits_planted_tip_and_four_peaks():
    sky = sky_fixture()
    fit, mask = ellipse.fit_side(sky, "positive_z")
    assert fit["status"] == "ok"
    assert fit["tip_kpc"] == pytest.approx(80., abs=1.)
    assert fit["semiaxis_kpc"] == pytest.approx(22., abs=1.)
    assert len(fit["cuts"]) == 4
    measured = np.pi * np.sum(mask * np.abs(sky.u)[None, :])
    assert measured == pytest.approx(fit["analytic_volume_kpc3"], rel=.015)
    scaled = ellipse.ObserverImage(sky.image * .017, sky.axes)
    other, repeat = ellipse.fit_side(scaled, "positive_z")
    np.testing.assert_array_equal(repeat, mask)
    assert other["tip_kpc"] == fit["tip_kpc"]


def test_no_peaks_and_competing_caps_remain_failed_sides():
    null = sky_fixture(cavity=False)
    for side in ellipse.SIGNS:
        fit, mask = ellipse.fit_side(null, side)
        assert fit["status"] == "no_cap_after_deficit" and not mask.any()
    arm, mask = ellipse.fit_side(sky_fixture(omit_flank=True), "positive_z", tracer_tip=80)
    assert arm["status"] == "missing_transverse_peak" and not mask.any()
    ambiguous, mask = ellipse.fit_side(sky_fixture(double_cap=True), "positive_z")
    assert ambiguous["status"] == "competing_axial_caps" and not mask.any()


def test_image_loader_excludes_simulation_channels(tmp_path):
    sky = sky_fixture()
    p = tmp_path / "pack.npz"
    fields = {**sky.axes, ellipse.BRIGHTNESS: sky.image}
    np.savez(p, **fields)
    np.testing.assert_array_equal(ellipse.ObserverImage.load(p).image, sky.image)
    np.savez(p, **fields, path_C_kpc=sky.image)
    with pytest.raises(ValueError, match="only sky coordinates"):
        ellipse.ObserverImage.load(p)
