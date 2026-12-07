"""Develop the peak-guided ellipse on the three registered G-HI/20 views only."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import Normalize
import numpy as np

import peak_guided_ellipse as ellipse
from run_background_refit_blind import AXES, emission, observer_masks, side_score
from snapshot_energy import sha256_file


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
VIEWS = ASSETS / "peak_ellipse_protocol_2026-12-07/views.csv"
CLOCKS = ASSETS / "native_clocks_2026-11-28/side_clocks.csv"
TIPS = ASSETS / "axial_head_tracks_2026-12-01/whole_lobe_tip_faces.csv"
ANGLES = (0, 45, 90)


def development_rows(path):
    with path.open() as f:
        return [r for r in csv.DictReader(f) if r["case"] == "G-HI"
                and (r.get("snapshot_index") or r.get("index")) == "20"]


def write_csv(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def cut_scores(fit, sky, truth):
    rows = []
    sign = ellipse.SIGNS[fit["hemisphere"]]
    edges = sky.axes["horizontal_edges_kpc"]
    for cut in fit["cuts"]:
        k = int(np.argmin(np.abs(sky.z - sign * cut["outward_z_kpc"])))
        marked = np.flatnonzero(truth[k])
        span = None
        if len(marked):
            span = -edges[marked[0]] if cut["flank"] < 0 else edges[marked[-1] + 1]
        rows.append(dict(fraction=cut["fraction"], flank=cut["flank"], sample_outward_kpc=cut["outward_z_kpc"],
                         tracer_row_outward_kpc=sign*sky.z[k], candidates=len(cut["peaks"]),
                         peak_kpc=cut["width_kpc"], tracer_outer_edge_kpc=span,
                         peak_over_tracer_edge=(cut["width_kpc"] / span if span and span > 0 and cut["width_kpc"] is not None else None)))
    return rows


def develop(maps, stage, work):
    manifest = sorted(development_rows(VIEWS), key=lambda r: int(r["azimuth_deg"]))
    if ([int(r["azimuth_deg"]) for r in manifest] != list(ANGLES)
            or any(r["role"] != "development" or r["unit_id"] != f"G-HI_0020_{r['azimuth_deg']}deg" for r in manifest)):
        raise ValueError("Unexpected development cohort")
    tip, = development_rows(TIPS)
    clocks = {r["side"]: r for r in development_rows(CLOCKS)}
    if set(clocks) != set(ellipse.SIGNS):
        raise ValueError("Missing native side clock")
    cfg = ROOT / "configs/background_refit_blind_2026-11-11.json"
    criteria = json.loads(cfg.read_text())["criteria"]
    source = json.loads((maps / "completion.json").read_text())
    native, = [v for v in source["provenance"]["native_inputs"] if v["role"] == "current_h5"]
    age = source["actual_time_myr"]
    if ((source["case"], source["snapshot_index"], native["sha256"]) != ("G-HI", 20, tip["native_sha256"])
            or any(float(c["true_age_myr"]) != age for c in clocks.values())):
        raise ValueError("Development maps, tips and native side stocks differ in source or time")

    sources, diagnostics, mask_hashes, geometry = {}, {}, {}, {}
    rows, cuts = [], []
    fig, panels = plt.subplots(1, 3, figsize=(10.2, 5.35), sharex=True, sharey=True)
    for row, panel in zip(manifest, panels, strict=True):
        angle, uid = int(row["azimuth_deg"]), row["unit_id"]
        p = maps / (uid + ".npz")
        if sha256_file(p) != row["map_package_sha256"]:
            raise ValueError(f"Source digest differs for {uid}")
        sources[uid] = row["map_package_sha256"]
        image = work / (uid + ".npz")
        with np.load(p, allow_pickle=False) as data:
            np.savez_compressed(image, **{key: data[key] for key in (*AXES, ellipse.BRIGHTNESS)})
        sky = ellipse.ObserverImage.load(image)
        fits = {"tracer_tip": {side: ellipse.fit_side(sky, side, tracer_tip=float(tip[side + "_kpc"]))
                               for side in ellipse.SIGNS}}
        prediction = work / (uid + "_image_fits.npz")
        subprocess.run([sys.executable, str(Path(ellipse.__file__)), "--image", str(image),
                        "--output", str(prediction)], cwd=work, check=True)
        with np.load(prediction, allow_pickle=False) as result:
            fits["image_tip"] = {f["hemisphere"]: (f, result[f["hemisphere"]])
                                 for f in json.loads(result["fit_json"].item())}
        with np.load(p, allow_pickle=False) as data:
            path = data["path_C_kpc"]
            truth = path > 0
            replay = observer_masks(sky.image, sky.u, sky.z)
            for method, short in zip(emission.METHODS, ("seed_grow", "radial"), strict=True):
                published = data[f"mask_retained_linear_v100_{method}_exact_projection_refit"]
                if not np.array_equal(replay[method], published):
                    raise ValueError(f"Development comparator differs from its saved exact-image mask: {uid}/{method}")
                fits[short] = {side: (None, published & (ellipse.SIGNS[side]*sky.z > 0)[:, None])
                               for side in ellipse.SIGNS}
        area = np.outer(np.diff(sky.axes["z_edges_kpc"]), np.diff(sky.axes["horizontal_edges_kpc"]))
        diagnostics[uid], mask_hashes[uid], geometry[uid] = {}, {}, {}
        for side, sign in ellipse.SIGNS.items():
            native_v = float(clocks[side]["volume_kpc3"])
            half = (sign * sky.z > 0)[:, None]
            v_path = float(np.sum(path * area * half))
            if not np.isclose(v_path, native_v, rtol=2e-10, atol=0):
                raise ValueError("Integrated tracer depths disagree with the native side volume")
            solved = emission.native.exact_abs_u_moments(truth & half, sky.axes["horizontal_edges_kpc"],
                                                         sky.axes["z_edges_kpc"])["symmetrized_revolution_kpc3"]
            geometry[uid][side] = dict(path_integral_kpc3=v_path, tracer_outline_revolution_over_native=solved/native_v)
        for arm, sides in fits.items():
            diagnostics[uid][arm], mask_hashes[uid][arm] = {}, {}
            for side, (fit, mask) in sides.items():
                score = side_score(mask, truth, sky.axes, side, "science", criteria)
                native_v = float(clocks[side]["volume_kpc3"])
                native_h = float(clocks[side]["enthalpy_2p5pv_erg"])
                vratio = score["revolution_volume_kpc3"] / native_v
                false_area = score["recovered_area_kpc2"] - score["intersection_area_kpc2"]
                union = score["truth_area_kpc2"] + false_area
                mask_hashes[uid][arm][side] = hashlib.sha256(np.ascontiguousarray(mask).tobytes()).hexdigest()
                rows.append(dict(unit_id=uid, azimuth_deg=angle, arm=arm, **score, false_area_kpc2=false_area,
                                 intersection_over_union=score["intersection_area_kpc2"]/union,
                                 status=fit["status"] if fit else ("empty" if score["nondetection"] else "ok"),
                                 flags=",".join(fit["flags"]) if fit else "", tip_kpc=fit["tip_kpc"] if fit else None,
                                 semiaxis_kpc=fit["semiaxis_kpc"] if fit else None, native_volume_kpc3=native_v,
                                 volume_ratio=vratio, native_enthalpy_erg=native_h, common_pressure_enthalpy_erg=native_h*vratio))
                if fit:
                    diagnostics[uid][arm][side] = fit
                    measured_cuts = cut_scores(fit, sky, truth)
                    cuts.extend(dict(unit_id=uid, azimuth_deg=angle, arm=arm, hemisphere=side, **c) for c in measured_cuts)
                    if arm == "tracer_tip" and len(measured_cuts) == 4 and all(c["tracer_outer_edge_kpc"] for c in measured_cuts):
                        b = np.mean([c["tracer_outer_edge_kpc"]/np.sqrt(4*c["fraction"]*(1-c["fraction"]))
                                     for c in measured_cuts])
                        geometry[uid][side]["spheroid_from_tracer_tip_and_spans_over_native"] = (
                            2*np.pi/3 * fit["tip_kpc"] * b**2 / native_v)
        draw_panel(panel, sky, truth, fits["image_tip"], angle)

    fig.subplots_adjust(left=.073, right=.982, bottom=.175, top=.92, wspace=.05)
    panels[0].set_ylabel("Along jet (kpc)")
    panels[1].set_xlabel("Transverse distance (kpc)")
    handles = [Line2D([], [], color="#94ffbc", lw=1.6, label="Projected tracer edge"),
               Line2D([], [], color="#f69e37", lw=1.9, label="Image-tip ellipse"),
               Line2D([], [], color="#7ae4fe", marker="o", linestyle="none", markersize=4, label="X-ray rim peaks")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False)
    fig.savefig(stage / "ghi20_peak_ellipses.png", dpi=150, facecolor="white")
    plt.close(fig)
    write_csv(stage / "side_scores.csv", rows)
    write_csv(stage / "transverse_cuts.csv", cuts)
    receipt = dict(case="G-HI", snapshot_index=20, age_myr=age, status="development_only_unsealed",
                   view_packages=sources, view_manifest_sha256=sha256_file(VIEWS), native_sha256=native["sha256"],
                   tip_table_sha256=sha256_file(TIPS), side_clock_table_sha256=sha256_file(CLOCKS),
                   criteria_sha256=sha256_file(cfg), predictor_sha256=sha256_file(Path(ellipse.__file__)),
                   driver_sha256=sha256_file(Path(__file__)), image_predictor_fields=[*AXES, ellipse.BRIGHTNESS],
                   boolean_mask_sha256=mask_hashes, fits=diagnostics, geometry=geometry)
    (stage / "development.json").write_text(json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False) + "\n")


def draw_panel(ax, sky, truth, fits, angle):
    # The shared grey scale is the current brightness divided by the equatorial median at the same radius.
    u = np.arange(-61, 62); z = np.arange(-111, 112)
    xx, zz = np.meshgrid(u, z)
    r = np.arange(0, 130.)
    rays = np.deg2rad([-12, -6, 0, 6, 12, 168, 174, 180, 186, 192])
    equator = np.median(sky.sample(r[:, None]*np.sin(rays), r[:, None]*np.cos(rays)), axis=1)
    bg = np.interp(np.hypot(xx, zz), r, equator)
    ax.pcolormesh(u, z, np.log10(sky.sample(zz, xx) / bg), shading="nearest", cmap="Greys_r",
                  norm=Normalize(-.45, .42))
    ax.contour(sky.u, sky.z, truth.astype(int), [.5], colors=["#94ffbc"], linewidths=1.15)
    for side, (fit, mask) in fits.items():
        if mask.any():
            ax.contour(sky.u, sky.z, mask.astype(int), [.5], colors=["#f69e37"], linewidths=1.35)
        for c in fit["cuts"]:
            if c["width_kpc"] is not None:
                ax.plot(c["flank"] * c["width_kpc"], ellipse.SIGNS[side]*c["outward_z_kpc"],
                        "o", color="#7ae4fe", markeredgecolor="#153847", markersize=4, markeredgewidth=.4)
    ax.set(aspect="equal", xlim=(-60, 60), ylim=(-110, 110), title=f"{angle}° azimuth",
           xticks=[-50, 0, 50], yticks=[-100, -50, 0, 50, 100])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maps", type=Path, required=True, help="Directory containing the three G-HI/20 packages")
    parser.add_argument("--output", type=Path, required=True, help="New directory for compact development results")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as tmp:
        work = Path(tmp).resolve()
        stage = work / "results"
        stage.mkdir()
        develop(args.maps, stage, work)
        os.rename(stage, args.output)
