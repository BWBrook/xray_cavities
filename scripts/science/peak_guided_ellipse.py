"""Development candidate for an axis-aligned cavity ellipse on a current X-ray image."""
import argparse
import json
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

from run_background_refit_blind import AXES, validate_axes
from xray_cavity_method_ladder import _rois, recovery


BRIGHTNESS = "brightness_current_retained_linear_whole"
RADIUS = recovery.CANDIDATE_RADIUS_KPC
STEP = 0.5
SMOOTH = 1.0
FRACTIONS = (1 / 3, 2 / 3)
SIGNS = {"negative_z": -1, "positive_z": 1}


class ObserverImage:
    def __init__(self, brightness, axes):
        self.image = np.asarray(brightness, dtype=float)
        self.u, _, self.z, _ = validate_axes(axes, self.image.shape)
        if not np.isfinite(self.image).all() or self.image.min() < 0:
            raise ValueError("The current X-ray brightness must be finite and nonnegative")
        if any(a[0] > -RADIUS or a[-1] < RADIUS for a in (self.u, self.z)):
            raise ValueError("Image does not cover the search aperture")
        self.axes = axes
        self.interpolate = RegularGridInterpolator((self.z, self.u), self.image)

    @classmethod
    def load(cls, path: Path):
        with np.load(path, allow_pickle=False) as data:
            if set(data.files) != set(AXES) | {BRIGHTNESS}:
                raise ValueError("Predictor input requires only sky coordinates and current whole-image brightness")
            return cls(data[BRIGHTNESS], {k: data[k] for k in AXES})

    def sample(self, z, u):
        z, u = np.broadcast_arrays(z, u)
        return self.interpolate(np.stack((z, u), axis=-1))


def distances(limit):
    return np.arange(1 + int(np.floor(limit / STEP))) * STEP


def smooth(values):
    return gaussian_filter1d(values, SMOOTH / STEP, mode="nearest")


def image_tip(sky, side):
    offsets = np.arange(-3., 3. + STEP, STEP)
    radii = distances(RADIUS)
    angles = np.deg2rad([-12, -6, 0, 6, 12, 168, 174, 180, 186, 192])
    equator = np.median(sky.sample(radii[:, None] * np.sin(angles), radii[:, None] * np.cos(angles)), axis=1)
    axial = distances(math.sqrt(RADIUS**2 - offsets[-1]**2))
    reference = np.interp(np.hypot(axial[:, None], offsets), radii, equator)
    details = {"cap_candidates": []}
    if np.any(reference <= 0):
        return None, "undefined_equatorial_reference", details
    strip = sky.sample(SIGNS[side] * axial[:, None], offsets[None, :])
    contrast = smooth(np.median(strip / reference, axis=1))
    peaks, props = find_peaks(np.log(np.maximum(contrast, np.finfo(float).tiny)),
                              height=math.log(1.1), prominence=math.log(1.1))
    low = (axial >= 3.) & (contrast <= .95)
    # Seven consecutive 0.5-kpc samples span a 3-kpc interior deficit.
    run_ends = np.flatnonzero(np.convolve(low, np.ones(7, int), mode="valid") == 7) + 6
    for k, prominence in zip(peaks, props["prominences"], strict=True):
        if np.any(run_ends < k):
            details["cap_candidates"].append({"kpc": float(axial[k]), "contrast": float(contrast[k]),
                                              "log_prominence": float(prominence)})
    candidates = sorted(details["cap_candidates"], key=lambda p: -p["log_prominence"])
    if not candidates:
        return None, "no_cap_after_deficit", details
    if len(candidates) > 1 and candidates[1]["log_prominence"] >= .8 * candidates[0]["log_prominence"]:
        return None, "competing_axial_caps", details
    return candidates[0]["kpc"], "ok", details


def rim_measurements(sky, side, tip):
    cuts = []
    for frac in FRACTIONS:
        where = frac * tip
        z = SIGNS[side] * (where + np.arange(-1., 1. + STEP, STEP))
        if np.max(np.abs(z)) >= RADIUS:
            return cuts, "cut_outside_aperture"
        width = distances(math.sqrt(RADIUS**2 - np.max(np.abs(z))**2))
        for flank in (-1, 1):
            profile = smooth(sky.sample(z[:, None], flank * width[None, :]).mean(axis=0))
            log_profile = np.log(np.maximum(profile, np.finfo(float).tiny))
            peak, props = find_peaks(log_profile, height=log_profile[0] + math.log(1.05),
                                     prominence=math.log(1.1), distance=2 * SMOOTH / STEP)
            candidates = [{"kpc": float(width[k]), "log_prominence": float(prom)}
                          for k, prom in zip(peak, props["prominences"], strict=True)]
            cuts.append({"fraction": frac, "outward_z_kpc": where, "flank": flank, "peaks": candidates,
                         "width_kpc": candidates[-1]["kpc"] if candidates else None})
    if any(c["width_kpc"] is None for c in cuts):
        return cuts, "missing_transverse_peak"
    return cuts, "ok"


def fit_side(sky, side, *, tracer_tip=None):
    arm = "image_tip" if tracer_tip is None else "tracer_tip"
    fit = {"arm": arm, "hemisphere": side, "status": "ok", "flags": [], "cuts": [], "tip_kpc": None,
           "semiaxis_kpc": None, "cut_width_difference_fraction": None, "analytic_volume_kpc3": None}
    empty = np.zeros(sky.image.shape, dtype=bool)
    if tracer_tip is None:
        tip, status, details = image_tip(sky, side)
        fit.update(details)
        if len(details["cap_candidates"]) > 1:
            fit["flags"].append("multiple_caps")
        if tip is None:
            fit["status"] = status
            return fit, empty
    else:
        tip = float(tracer_tip)
        if not np.isfinite(tip) or tip <= 0:
            raise ValueError("Diagnostic tracer tip must be a finite, positive length")
    fit["tip_kpc"] = tip
    cuts, status = rim_measurements(sky, side, tip)
    fit.update(cuts=cuts, status=status)
    if any(len(c["peaks"]) > 1 for c in cuts):
        fit["flags"].append("multiple_transverse_peaks")
    if status != "ok":
        return fit, empty
    widths = np.array([c["width_kpc"] / math.sqrt(4*c["fraction"]*(1-c["fraction"])) for c in cuts])
    lower, upper = widths.reshape(2, 2).mean(axis=1)
    b = float(widths.mean())
    fit["cut_width_difference_fraction"] = float(abs(upper - lower) / b)
    if widths.max() / widths.min() > 1.5:
        fit["status"] = "inconsistent_flank_widths"
        return fit, empty
    fit.update(semiaxis_kpc=b, analytic_volume_kpc3=2 * math.pi / 3 * tip * b**2)
    outward = SIGNS[side] * sky.z[:, None]
    mask = ((outward - tip/2) / (tip/2))**2 + (sky.u[None, :] / b)**2 <= 1
    _, aperture = _rois(sky.u, sky.z)
    return fit, mask & (outward > 0) & aperture


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True, help="NPZ with just the four sky axes and current brightness")
    parser.add_argument("--output", type=Path, required=True, help="New NPZ for both image-only fits and masks")
    args = parser.parse_args()
    sky = ObserverImage.load(args.image)
    fits, masks = [], {}
    for side in SIGNS:
        fit, masks[side] = fit_side(sky, side)
        fits.append(fit)
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        product = Path(tmp) / "fits.npz"
        np.savez_compressed(product, fit_json=json.dumps(fits, allow_nan=False), **masks)
        os.link(product, args.output)
