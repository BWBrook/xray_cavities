"""Compare Patrick's two inner-peak rules with the registered G-HI/20 observer."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

import peak_guided_ellipse as model
from develop_ghi20_peak_ellipse import ASSETS, VIEWS, development_rows, write_csv
from run_background_refit_blind import AXES, emission
from snapshot_energy import sha256_file


PILOT = ASSETS / "ghi20_peak_ellipse_development_2026-12-07/development.json"
FRONT = ASSETS / "ghi20_front_constraint_2026-11-25/receipt.json"
RULES = ("outer", "separation", "separation_dip")


def match_peaks(width, profile, outer, separation=1., dip=.10):
    """Apply the published height and prominence tests without a distance filter."""
    y = np.log(np.maximum(profile, np.finfo(float).tiny))
    peaks, _ = find_peaks(y, height=y[0]+math.log(1.05), prominence=math.log(1.10))
    picked = {rule: outer for rule in RULES}
    status = "single" if len(peaks) == 1 else "ambiguous"
    depth = gap = None
    if len(peaks) == 2 and width[peaks[-1]] == outer:
        left, right = peaks
        gap = float(width[right] - width[left])
        depth = float(1 - profile[left:right+1].min() / min(profile[left], profile[right]))
        status = "too_close"
        if gap >= separation:
            picked["separation"] = float(width[left])
            status = "shallow_dip"
            if depth >= dip:
                picked["separation_dip"] = picked["separation"]
                status = "resolved"
    return picked, dict(qualifying_peaks=len(peaks), status=status, gap_kpc=gap,
                        dip_below_weaker=depth, locations_kpc=" ".join(map(str, width[peaks])))


def analyse_cut(sky, sign, cut):
    z = sign*(cut["outward_z_kpc"] + np.arange(-1., 1.+model.STEP, model.STEP))
    u = model.distances(math.sqrt(model.RADIUS**2 - max(abs(z))**2))
    raw = sky.sample(z[:, None], cut["flank"]*u[None, :]).mean(axis=0)
    profile = model.smooth(raw)
    picked, details = match_peaks(u, profile, cut["width_kpc"])
    checks = []
    for sigma in (.5, .75, 1., 1.25):
        smoothed = gaussian_filter1d(raw, sigma/model.STEP, mode="nearest")
        log = np.log(np.maximum(smoothed, np.finfo(float).tiny))
        # At each diagnostic smoothing compare pairs with its own outermost peak.
        peaks, _ = find_peaks(log, height=log[0]+math.log(1.05), prominence=math.log(1.10))
        for sep in (.5, 1., 1.5, 2.):
            outer = float(u[peaks[-1]]) if len(peaks) else None
            test, info = match_peaks(u, smoothed, outer, sep)
            checks.append(dict(sigma_kpc=sigma, min_sep_kpc=sep, **info,
                               changes_by_separation=test["separation"] != outer,
                               changes_by_dip=test["separation_dip"] != outer,
                               changes_by_dip15=test["separation"] != outer and info["dip_below_weaker"] >= .15))
    return picked, details, checks, (u, raw, profile)


def make_mask(sky, sign, tip, cuts, widths):
    axes = [w/math.sqrt(4*c["fraction"]*(1-c["fraction"])) for c, w in zip(cuts, widths, strict=True)]
    if max(axes)/min(axes) > 1.5:
        return np.zeros(sky.image.shape, bool)
    z = sign*sky.z[:, None]
    _, aperture = model._rois(sky.u, sky.z)
    return (((z-tip/2)/(tip/2))**2 + (sky.u[None, :]/np.mean(axes))**2 <= 1) & (z > 0) & aperture


def overlay(ax, trace, picked, flank, tracer, front):
    u, raw, smooth = trace
    x = flank*u
    ax.plot(x, raw/smooth[0], color="#aab6bf", lw=.8)
    ax.plot(x, smooth/smooth[0], color="#183e59", lw=1.5)
    for edge, color, ls in ((tracer, "#07855e", "--"), (front, "#ac4c87", ":")):
        ax.axvline(edge, color=color, ls=ls, lw=1.6)
    for rule, mark, color in zip(RULES, ("o", "s", "+"), ("#da6700", "#734894", "#17364a")):
        pos = picked[rule]
        ax.scatter(flank*pos, np.interp(pos, u, smooth)/smooth[0], marker=mark, s=54 if rule=="outer" else 21,
                   linewidths=1.25, color=color if mark=="+" else None, zorder=5,
                   **({} if mark=="+" else {"facecolors":"none", "edgecolors":color}))
    ax.set(xlim=(-54, 54), xticks=(-40, 0, 40))
    ax.spines[["right","top"]].set_visible(False)


def run(maps, fronts, output):
    if (sha256_file(FRONT) != "44862deed262a31551df261b96242c6676d7dbc6b20a77ecc3856151d633b489"
            or sha256_file(PILOT) != "a8c4272f0a1beea5bc018f89ab515a93a39415143901a636c930c9c3f0e2c09b"):
        raise ValueError("Pilot or front binding changed")
    pilot, bindings = json.loads(PILOT.read_text()), json.loads(FRONT.read_text())["bindings"]
    if (sha256_file(VIEWS) != pilot["view_manifest_sha256"]
            or sha256_file(Path(model.__file__)) != pilot["predictor_sha256"]):
        raise ValueError("Changed development cohort or predictor")
    fig, panels = plt.subplots(3, 4, figsize=(14, 8), sharex=True)
    curves, checks, scores = [], [], []
    views = development_rows(VIEWS)
    if [r["unit_id"] for r in views] != [f"G-HI_0020_{a}deg" for a in (0,45,90)]:
        raise ValueError("Expected only the three development images")
    for row_idx, row in enumerate(views):
        uid, angle = row["unit_id"], row["azimuth_deg"]
        source, front = maps/(uid+".npz"), fronts/(uid+".npz")
        if (not sha256_file(source) == row["map_package_sha256"] == bindings[uid]["observer_sha256"]
                or sha256_file(front) != bindings[uid]["native_front_sha256"]):
            raise ValueError("Unbound development data")
        with np.load(source, allow_pickle=False) as data:
            sky = model.ObserverImage(data[model.BRIGHTNESS], {key:data[key] for key in AXES})
        # Nothing used to choose a peak below this line depends on tracer or compression.
        observations = {}
        for side, sign in model.SIGNS.items():
            fit, original = model.fit_side(sky, side)
            if (fit["status"] != "ok" or hashlib.sha256(original.tobytes()).hexdigest()
                    != pilot["boolean_mask_sha256"][uid]["image_tip"][side]):
                raise ValueError("Cannot reproduce original pilot mask")
            cuts = [analyse_cut(sky, sign, cut) for cut in fit["cuts"]]
            masks = {rule: make_mask(sky, sign, fit["tip_kpc"], fit["cuts"], [c[0][rule] for c in cuts])
                     for rule in RULES}
            if not np.array_equal(original, masks["outer"]):
                raise ValueError("Geometry changed")
            observations[side] = fit, cuts, masks
        with np.load(source, allow_pickle=False) as data, np.load(front, allow_pickle=False) as native:
            if any(not np.array_equal(sky.axes[k], native[k]) for k in AXES):
                raise ValueError("Front and observer axes differ")
            depth, layer = data["path_C_kpc"], native["front_path_kpc"]
        he, ze = (sky.axes[k] for k in ("horizontal_edges_kpc","z_edges_kpc"))
        area = np.outer(np.diff(ze), np.diff(he))
        for col, (side, sign) in enumerate(model.SIGNS.items()):
            fit, cuts, masks = observations[side]
            for n, (cut, (picked, info, tests, trace)) in enumerate(zip(fit["cuts"], cuts, strict=True)):
                flank = cut["flank"]
                k = np.argmin(abs(sky.z-sign*cut["outward_z_kpc"]))
                key = dict(unit_id=uid, hemisphere=side, fraction=cut["fraction"], flank=flank)
                def edge(path):
                    ids = np.flatnonzero((path[k] > 0) & (flank*sky.u > 0))
                    return he[ids[0]] if flank < 0 else he[ids[-1]+1]
                tracer_edge, layer_edge = edge(depth), edge(layer)
                curves.append(dict(**key, z_kpc=sky.z[k], **info, **picked,
                                   tracer_edge_kpc=abs(tracer_edge), compression_edge_kpc=abs(layer_edge)))
                checks.extend({**key, **test} for test in tests)
                overlay(panels[row_idx,2*col+n//2], trace, picked, flank, tracer_edge, layer_edge)
            truth = (depth > 0) & (sign*sky.z[:,None] > 0)
            volume = (area*depth)[truth].sum()
            for rule, mask in masks.items():
                inferred = emission.native.exact_abs_u_moments(mask,he,ze)["symmetrized_revolution_kpc3"]
                scores.append(dict(unit_id=uid, hemisphere=side, rule=rule, failed=not mask.any(),
                    identical_to_outer=np.array_equal(mask, masks["outer"]), projected_coverage=area[mask & truth].sum()/area[truth].sum(),
                    exterior_kpc2=area[mask & ~truth].sum(), tracer_volume_covered=(area*depth)[mask].sum()/volume,
                    revolved_over_native=inferred/volume, signed_volume_error_fraction=inferred/volume-1))
        panels[row_idx,0].set_ylabel(f"{angle}° view\nRelative brightness")
    for ax, title in zip(panels[0], ("−z · one-third", "−z · two-thirds", "+z · one-third", "+z · two-thirds")):
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    fig.suptitle("G-HI at 20 Myr    |    X-ray brightness across the two lobes", x=.065, ha="left", fontsize=16)
    fig.subplots_adjust(left=.07,right=.98,top=.88,bottom=.16,hspace=.27,wspace=.23)
    fig.supxlabel("Distance across the jet axis (kpc)", y=.082, fontsize=11)
    handles = [Line2D([],[],color=c,ls=ls,lw=1.6,label=t) for c,ls,t in
               (("#aab6bf","-","Raw"),("#183e59","-","Smoothed"),("#07855e","--","Tracer edge"),("#ac4c87",":","Compression edge"))]
    handles.extend(Line2D([],[],color=c,marker=mark,markerfacecolor="none",ls="",label=t)
                   for c,mark,t in (("#da6700","o","Outermost"),("#734894","s","Separation"),("#17364a","+","Separation + dip")))
    fig.legend(handles=handles, loc="lower center", ncol=7, frameon=False)
    output.mkdir(exist_ok=True, parents=True)
    fig.savefig(output/"rim_profiles.png",dpi=150)
    plt.close(fig)
    for filename, rows in (("peaks",curves), ("resolution",checks), ("masks",scores)):
        write_csv(output/f"{filename}.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("maps","fronts","output"):
        parser.add_argument("--"+k, type=Path, required=True)
    run(**vars(parser.parse_args()))
