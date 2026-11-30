"""Paired old and velocity-excluded fits on the archived 0° slab images."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np

import score_four_case_midplane_slabs as archive
from compare_compressive_front import AXES, HASH, write_rows
from fit_source_excluded_background import prepare_radial_fit
from score_ghi20_midplane_slabs import HALVES, ladder, sides


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
PRIVATE = ROOT / "private_archive"
PUBLIC = ASSETS / "slab_velocity_2026-12-01"
WORK = PRIVATE / "stas_2026-12-01/slab"
OLD = ASSETS / "four_case_midplane_slabs_2026-11-26/tables.zip"
VELOCITY = ASSETS / "source_excluded_backgrounds_2026-11-25/input_receipts.csv.gz"
SUPPORT = PRIVATE / "turn30_source_excluded_2026-11-25/native_outputs"
SUPERVISOR = ROOT / "docs/exchange/logs/2026-11-30-velocity-excluded-slab-background-request.md"
NATIVE_READER = ROOT / "scripts/science/project_slab_velocity_masks.py"
DEPTHS = ("slab30", "slab10")


def refs(bundle):
    data = json.loads(bundle.read("manifest.json"))
    return data["units"] + [data["pilot"]]


def content(bundle, name, expected):
    raw = bundle.read(name)
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Invalid archived digest at {name}")
    return raw


def check_sky_axes(data, grid):
    # G-HI/20 used the historical text x-centres. All sky edges, which
    # determine the identity of each Boolean mask pixel, agree exactly.
    if (any(not np.array_equal(data[k], v) for k, v in (
            ("horizontal_edges_kpc", grid.ue), ("z_edges_kpc", grid.ze), ("z_axis_kpc", grid.z)))
            or not np.allclose(data["horizontal_axis_kpc"], grid.u, rtol=0, atol=5e-8)):
        raise ValueError("Native speed and slab brightness use different sky pixels")


def velocities(references, case, index, grid, native_sha):
    uid = f"{case}_{index:04d}"
    directory = SUPPORT / uid
    physical, outermost = None, None
    for angle in (0, 90):
        entry = references[uid + f"_{angle}deg"]
        receipt_path = directory / "completion.json"
        if HASH(receipt_path) != entry["projection_receipt_sha256"]:
            raise ValueError(f"Full-depth speed producer differs at {uid}")
        rec = json.loads(receipt_path.read_text())
        if (rec["native_inputs"]["current_h5"]["sha256"] != native_sha
                or rec["case"] != case or rec["snapshot_index"] != index):
            raise ValueError(f"Native speed input differs from the slab input at {uid}")
        path = directory / (entry["unit_id"] + ".npz")
        if HASH(path) != entry["projection_file_sha256"]:
            raise ValueError(f"Full-depth velocity hash mismatch at {path.name}")
        with np.load(path, allow_pickle=False) as f:
            mask = f["speed_ge_100"]
            if mask.dtype != bool or not np.array_equal(f["z_edges_kpc"], grid.ze):
                raise ValueError("Archived velocity projection grid or type mismatch")
            if angle == 0:
                check_sky_axes(f, grid)
                physical = mask
            else:
                # u=-y. Partially covered outer native cells still intersect the
                # 90° raster, and the saved native face counts test those cells directly.
                edges = f["horizontal_edges_kpc"]
                if rec["boundary_face_counts"]["speed_ge_100"]["y_min"] or rec["boundary_face_counts"]["speed_ge_100"]["y_max"]:
                    raise ValueError("Velocity intersects the outer native y faces")
                ix = np.flatnonzero(mask.any(axis=0))
                outermost = max(abs(edges[ix[0]]), abs(edges[ix[-1] + 1])) if ix.size else 0.
    return physical, outermost, rec


def depth_masks(directory, grid, case, index, actual_age, native_sha, previous, extent, expected_cells):
    masks = {d: previous if extent <= float(d[4:]) else None for d in DEPTHS}
    sources = {d: "orthogonal_containment" if mask is not None else "awaiting_native_read"
               for d, mask in masks.items()}
    if not (directory / "receipt.json").is_file():
        return masks, sources, {}
    r = json.loads((directory / "receipt.json").read_text())
    if ((r["case"], r["index"], r["native_sha256"]) != (case, index, native_sha)
            or not np.isclose(r["actual_age_myr"], actual_age, rtol=0, atol=1e-10)
            or r["reader_sha256"] != HASH(NATIVE_READER)
            or r["masks_sha256"] != HASH(directory / "masks.npz")
            or r["fast_cells"]["full"] != expected_cells):
        raise ValueError(f"Velocity, age or count mismatch at {case}/{index}")
    with np.load(directory / "masks.npz", allow_pickle=False) as f:
        check_sky_axes(f, grid)
        if not np.array_equal(f["full"], previous):
            raise ValueError(f"Full native velocity mask differs from DET-06 at {case}/{index}")
        for d in DEPTHS:
            m = f[d]
            if (m.dtype != bool or m.shape != previous.shape or m.sum() != r["selected_sky_pixels"][d]
                    or np.any(m & ~previous) or (masks[d] is not None and not np.array_equal(m, masks[d]))):
                raise ValueError(f"Slab velocity projection differs from physical bounds at {case}/{index}/{d}")
            sources[d] = "native_plus_containment" if masks[d] is not None else "native"
            masks[d] = m
        if np.any(masks["slab10"] & ~masks["slab30"]):
            raise ValueError("Speed tracer slab nesting failed")
    return masks, sources, {"native_velocity_receipt_sha256": HASH(directory / "receipt.json"),
                            "native_velocity_maps_sha256": r["masks_sha256"]}


def outline(image, grid, background):
    return ladder.deficit_threshold(image, grid.u, grid.z, background=background,
                                    background_label="observer_radial", threshold=0.05)


def fitted(model, excluded, image, grid):
    fit = model.fit(excluded)
    bg = fit.backgrounds["log_slope"]
    return fit, outline(image, grid, bg) if bg is not None else None


def check_old(fit, selected, rows, expected):
    if archive.array_sha(selected.mask) != expected or len(fit.rows) != len(rows):
        raise ValueError("Original slab outline or annular support failed its archived comparison")
    for new, old in zip(fit.rows, rows, strict=True):
        if (new["r_center_kpc"] != float(old["r_center_kpc"])
                or new["baseline_profile"] != float(old["smoothed_mjy_sr"])
                or new["full_median"] != (float(old["median_mjy_sr"]) if old["median_mjy_sr"] else None)):
            raise ValueError("Original radial background or median differs from its archived values")


def ratio(n, d):
    return float(n / d) if d else None


def supports(fit, excluded, grid, full, slab):
    direct = [r for r in fit.rows if r["support_class"] == "direct"]
    inner = [r for r in fit.rows if r["support_class"] == "inner_extrapolated"]
    anchors = direct[:3] if inner and len(direct) >= 2 else []
    slope = None
    if anchors:
        x = np.array([r["r_center_kpc"] for r in anchors])
        logb = np.log([r["retained_median"] for r in anchors])
        slope = float(np.dot(x - x.mean(), logb) / np.sum((x - x.mean()) ** 2))
    roi = ladder._rois(grid.u, grid.z)[0]
    return {"fit_status": fit.status["log_slope"], "direct_annuli": len(direct),
            "interpolated_annuli": sum(r["support_class"] == "interpolated" for r in fit.rows),
            "outer_extrapolated_annuli": sum(r["support_class"] == "outer_extrapolated" for r in fit.rows),
            "central_gap_kpc": inner[-1]["r_outer_kpc"] if inner else (0. if direct else None),
            "slope_anchor_radii_kpc": " ".join(str(r["r_center_kpc"]) for r in anchors),
            "inner_log_slope_per_kpc": slope, "excluded_fitting_area_kpc2": float(grid.area[roi & excluded].sum()),
            "exclusion_covers_full_lobe_in_fit": not np.any(roi & full & ~excluded),
            "exclusion_covers_slab_lobe_in_fit": not np.any(roi & slab & ~excluded),
            "full_lobe_fitting_area_unexcluded_kpc2": float(grid.area[roi & full & ~excluded].sum()),
            "slab_lobe_fitting_area_unexcluded_kpc2": float(grid.area[roi & slab & ~excluded].sum())}


def measurements(grid, primary, inside, full_path, path, current, initial, search):
    area = grid.area
    truth, slab = (full_path > 0) & inside, (path > 0) & inside
    physical = (initial > 0) & (current < .95 * initial)
    def total(cells):
        return float(area[cells].sum())
    t, st = total(truth), total(slab)
    row = {"full_lobe_kpc2": t, "slab_lobe_kpc2": st,
           "slab_area_retained": ratio(st, t),
           "slab_volume_retained": ratio(np.sum(area[slab] * path[slab]), np.sum(area[truth] * full_path[truth])),
           "lobe_outside_aperture_kpc2": total(truth & ~search),
           "lobe_touches_sky_edge": bool(truth[[0, -1]].any() or truth[:, [0, -1]].any()),
           "true_area_physically_dimmed_kpc2": total(truth & physical),
           "fraction_of_lobe_dimmed": ratio(total(truth & physical), t),
           "dimmed_exterior_in_search_kpc2": total(inside & search & ~truth & physical)}
    names = ("selected_kpc2", "overlap_kpc2", "missed_kpc2", "false_exterior_kpc2", "completeness", "purity",
             "overlap_slab_kpc2", "slab_completeness", "slab_purity", "false_physically_dimmed_kpc2",
             "empty", "selection_touches_aperture")
    if primary is None:
        return {**row, **dict.fromkeys(names)}
    mask = primary.mask & inside
    sel, ov, sv = total(mask), total(mask & truth), total(mask & slab)
    return {**row, **dict(zip(names, (sel, ov, total(truth & ~mask), total(mask & ~truth), ratio(ov, t), ratio(ov, sel),
                                      sv, ratio(sv, st), ratio(sv, sel), total(mask & ~truth & physical), not mask.any(),
                                      ladder.touches_aperture(mask, grid.u, grid.z)), strict=True))}


def control_measures(grid, result, half, search):
    if result is None:
        return "undefined", None, None
    selected = result.mask & half
    status = "false_outline" if selected.any() else "empty"
    if not np.isfinite(result.deficit[search & half]).all():
        status = "incomplete_support"
    return status, float(grid.area[selected].sum()), ladder.touches_aperture(selected, grid.u, grid.z)


def independent(image, initial, excluded, grid, full_path, selected, fit):
    from review_source_excluded_backgrounds import View
    axes = dict(zip(AXES, (grid.u, grid.ue, grid.z, grid.ze), strict=True))
    checker = View("slab", "science", axes, image, initial, full_path, None, {})
    _, log_profile, _ = checker.profiles(image, excluded)
    if log_profile is None:
        if selected is not None:
            raise ValueError("Independent reader disagrees about missing support")
        return
    registered = [r["log_slope_profile"] for r in fit.rows]
    if (selected is None or not np.allclose(log_profile, registered, rtol=2e-13, atol=0)
            or not np.array_equal(checker.outline(log_profile), selected.mask)):
        raise ValueError("Independent slope profile or outline differs")


def process(unit, bundle, references, mask_root, figures, check_independent):
    case, idx = unit["case"], unit["snapshot_index"]
    uid = f"{case}_{idx:04d}"
    pilot = (case, idx) == ("G-HI", 20)
    path = PRIVATE / ("turn32_midplane_slabs/native" if pilot else "turn34_four_case_slabs/native/" + uid)
    score_ref = unit["score_receipt"]
    sc = json.loads(content(bundle, score_ref["path"], score_ref["sha256"]))
    rec, grid, fields = archive.read_projection(path, sc["projection_receipt_sha256"])
    age = rec["actual_time_myr"]
    ids = {"case": case, "snapshot_index": idx, "actual_age_myr": age, "cohort": "exposed_pilot" if pilot else "remaining_18"}
    prev = []
    for table in ("radial_profiles", "areas"):
        member = str(Path(score_ref["path"]).parent / (table + ".csv"))
        prev.append(list(csv.DictReader(io.StringIO(content(bundle, member, sc["products"][table + ".csv"]).decode()))))
    old_profiles, old_areas = prev
    source = rec["native_inputs_sha256"]
    full_vel, ymax, old_receipt = velocities(references, case, idx, grid, source["current_h5"])
    zero_vel, ymax0, _ = velocities(references, case, 0, grid, source["initial_h5"])
    if ymax0 > 10:
        raise ValueError("Initial speed exclusion lacks complete containment in the narrow slab")
    masks, modes, vr = depth_masks(mask_root / uid, grid, case, idx, age, source["current_h5"], full_vel, ymax,
                                   old_receipt["native_selected_cell_counts"]["speed_ge_100"])
    blank = np.zeros_like(full_vel)
    search = ladder._rois(grid.u, grid.z)[1]
    full_path = fields["full"]["tracer_path"]
    results, nulls, profiles, support, checks, panels = [], [], [], [], [], {}
    for depth in DEPTHS:
        field = fields[depth]
        current, initial, trace = (field[k] for k in ("current", "initial", "tracer_path"))
        cur, zero = (prepare_radial_fit(im, grid.u, grid.z, grid.ue, grid.ze) for im in (current, initial))
        old_fit, orig = fitted(cur, blank, current, grid)
        old_null_fit, old_null = fitted(zero, blank, initial, grid)
        zero_fit, true_null = fitted(zero, zero_vel, initial, grid)
        for epoch, f, m, expected in (("current", old_fit, orig, sc["candidate_mask_sha256"]),
                                       ("initial", old_null_fit, old_null, sc["time_zero_mask_sha256"])):
            check_old(f, m, [r for r in old_profiles if r["depth"] == depth and r["epoch"] == epoch], expected[depth])
        fits = {"old": (old_fit, orig, blank), "old_initial": (old_null_fit, old_null, blank),
                "true_initial_velocity": (zero_fit, true_null, zero_vel)}
        if masks[depth] is not None:
            vel = masks[depth]
            fits["velocity"] = (*fitted(cur, vel, current, grid), vel)
            fits["initial_evolved_velocity"] = (*fitted(zero, vel, initial, grid), vel)
        base = {**ids, "depth": depth}
        for arm, (f, selected, ex) in fits.items():
            support.append({**base, "fit": arm, **supports(f, ex, grid, full_path > 0, trace > 0)})
            for a in f.rows:
                profiles.append({**base, "fit": arm, **{k: a[k] for k in (
                    "bin_index", "r_center_kpc", "r_inner_kpc", "r_outer_kpc", "retained_pixels", "retained_sectors",
                    "valid_pixels", "valid_sectors", "retained_area_kpc2", "required_pixels", "required_sectors",
                    "full_median", "retained_median", "support_class", "log_slope_unsmoothed", "log_slope_profile")}})
            if check_independent:
                independent(current if arm in ("old", "velocity") else initial, initial, ex, grid, full_path, selected, f)
            checks.append({**base, "fit": arm, "exclusion_sha256": archive.array_sha(ex),
                           "outline_sha256": archive.array_sha(selected.mask) if selected is not None else None,
                           "independent_profile_and_outline_checked": check_independent})
        for side, hz in zip(HALVES, sides(grid), strict=True):
            half = hz[:, None]
            for arm in ("old_initial", "true_initial_velocity", "initial_evolved_velocity"):
                f = fits.get(arm)
                status, area, touch = control_measures(grid, f[1] if f else None, half, search)
                ctrl = f[1].mask if f and f[1] is not None else None
                truth = half & (full_path > 0)
                nulls.append({**base, "hemisphere": side, "fit": arm,
                              "initial_image_sha256": archive.array_sha(initial),
                              "initial_exclusion_sha256": archive.array_sha(f[2]) if f else None,
                              "status": status if f else "awaiting_native_read", "false_area_kpc2": area,
                              "evolved_lobe_kpc2": float(grid.area[truth].sum()),
                              "evolved_lobe_in_control_kpc2": float(grid.area[truth & ctrl].sum()) if ctrl is not None else None,
                              "selection_touches_aperture": touch})
            for arm, null_arm in (("old", "old_initial"), ("velocity", "true_initial_velocity")):
                f = fits.get(arm)
                row = measurements(grid, f[1] if f else None, half, full_path, trace, current, initial, search)
                selection = f[1].mask if f and f[1] is not None else None
                for label, target in (("lobe", full_path > 0), ("exterior", full_path == 0)):
                    row[f"{label}_lost_vs_old_kpc2"] = (float(grid.area[half & target & orig.mask & ~selection].sum())
                                                        if selection is not None else None)
                    row[f"{label}_gained_vs_old_kpc2"] = (float(grid.area[half & target & selection & ~orig.mask].sum())
                                                          if selection is not None else None)
                if arm == "old":
                    hist = next(r for r in old_areas if r["depth"] == depth and r["hemisphere"] == side and r["target"] == "full_lobe")
                    for key, old in (("overlap_kpc2", "overlap_kpc2"), ("false_exterior_kpc2", "false_kpc2"),
                                     ("selected_kpc2", "selected_kpc2"), ("missed_kpc2", "missed_kpc2")):
                        if not np.isclose(row[key], float(hist[old]), rtol=1e-13, atol=1e-10):
                            raise ValueError(f"Old science areas do not reproduce for {uid}/{depth}/{side}")
                nstatus, narea, _ = control_measures(grid, fits[null_arm][1], half, search)
                results.append({**base, "hemisphere": side, "fit": arm,
                                "status": f[0].status["log_slope"] if f else "awaiting_native_read",
                                "mask_source": modes[depth] if arm == "velocity" else "none",
                                "native_tracer_face_contact": any(rec["tracer_boundary_face_cells"].values()),
                                "initial_control_status": nstatus, "initial_control_false_area_kpc2": narea, **row})
        panels[depth] = (grid, full_path, trace, fits, masks[depth])
    if figures:
        from plot_slab_velocity import plot_unit
        figures.mkdir(parents=True, exist_ok=True)
        plot_unit(ids, panels, figures / (uid + ".png"))
    receipt = {**ids, "historical_score_sha256": score_ref["sha256"],
               "emission_receipt_sha256": sc["projection_receipt_sha256"], "emission_maps_sha256": sc["projection_file_sha256"],
               "native_velocity_input_sha256": source["current_h5"], "initial_velocity_input_sha256": source["initial_h5"],
               "evolved_speed_y_enclosing_kpc": ymax, "initial_speed_y_enclosing_kpc": ymax0,
               **vr, "maps": checks}
    return results, nulls, profiles, support, receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--speed-inputs", type=Path, default=WORK / "masks")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--figures", type=Path)
    p.add_argument("--check-independent", action="store_true")
    p.add_argument("--allow-pending", action="store_true", help="Write distinct provisional outputs when some slab masks are unavailable")
    args = p.parse_args()
    with gzip.open(VELOCITY, "rt") as stream:
        refs_by_id = {r["unit_id"]: r for r in csv.DictReader(stream)}
    parts = [[], [], [], [], []]
    with zipfile.ZipFile(OLD) as bundle:
        for unit in refs(bundle):
            outputs = process(unit, bundle, refs_by_id, args.speed_inputs, args.figures, args.check_independent)
            for dest, new in zip(parts[:4], outputs[:4], strict=True):
                dest.extend(new)
            parts[-1].append(outputs[-1])
            print(f"{unit['case']} {unit['snapshot_index']} scored", flush=True)
    pending = [r for r in parts[0] if r["status"] == "awaiting_native_read" and r["hemisphere"] == "both"]
    if pending and not args.allow_pending:
        raise ValueError(f"{len(pending)} evolved slab fits still need native velocity masks")
    args.output.mkdir(parents=True, exist_ok=True)
    for name, rows in zip(("areas.csv", "initial_controls.csv", "annuli.csv.gz", "fit_support.csv"), parts[:4], strict=True):
        write_rows(args.output / name, rows)
    evidence = {"request_sha256": HASH(SUPERVISOR), "archive_scores_sha256": HASH(OLD), "speed_archive_index_sha256": HASH(VELOCITY),
                "measurement_code_sha256": HASH(Path(__file__)), "pending_slabs": len(pending),
                "tables": {n: HASH(args.output / n) for n in ("areas.csv", "initial_controls.csv", "annuli.csv.gz", "fit_support.csv")},
                "units": parts[4]}
    (args.output / "receipts.json").write_text(json.dumps(evidence, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
