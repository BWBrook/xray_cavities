"""Score the sealed ellipse and both saved DET-05 masks at the native tracer cuts.

All comparison outputs are for private review. The tracer-tip diagnostic is
evaluated only at the registered reference cut and never enters adoption.
"""
import argparse
from collections import defaultdict
import csv
import gzip
import io
import json
import math
from pathlib import Path
import tarfile

import numpy as np

from measure_lobe_tracer_sweep import ASSETS, CUTS, SIDES, SWEEP
import peak_guided_ellipse as ellipse
from report_peak_ellipse_bias import BASELINES, build_report, signed_volume
from run_background_refit_blind import AXES, load_config, side_score, validate_axes
import seal_peak_ellipse as seal
from source_excluded_inputs import (TARGET_CUSTODY_SHA, TRACER_PATH, check_metrics, read_fields,
                                    verified_member, DET05_SEAL_SHA)
from summarise_heldout_xray import CUSTODY, read_scores, verify_archive
from summarise_lobe_tracer_sweep import (PRIMARY, axes_at, check_seal, jobs, load_output, native_rows,
                                         write_csv, write_json)


METHODS = {value: f"observer_refit__{name}__retained_linear__v0" for name, value in BASELINES.items()}
ARMS = (*METHODS, "image_tip")
TIPS = ASSETS / "axial_head_tracks_2026-12-01/whole_lobe_tip_faces.csv"
TIP_SHA = "11b20035cf6b3762a9f97c9535337c51d3e53a5e4da8946f6fd89ec7147ba5c9"


def validate_seal(folder):
    record = check_seal(folder)
    if (record["predictor_sources"] != seal.CODE or record["view_manifest_sha256"] != seal.VIEW_SHA
            or record["det05_seal_sha256"] != DET05_SEAL_SHA
            or record["sealer_sha256"] != seal.digest(Path(seal.__file__))):
        raise ValueError("Algorithm or cohort differs from the seal")
    for name, sha in seal.CODE.items():
        verify_archive(seal.HERE / name, sha)
    for row, u in zip(seal.registered(), record["units"], strict=True):
        if any(u[k] != v for k,v in row.items()):
            raise ValueError("Unexpected comparison view")
        file = u["unit_id"]+".npz"
        with np.load(folder/"images"/file, allow_pickle=False) as axes:
            if set(axes.files) != set(record["channels"]) or seal.inspect_masks(folder/"masks"/file, axes) != u["sides"]:
                raise ValueError(f"Mask, channels or fit differs for {file}")
    return record["units"]


def bind_inputs(archive, truth, sealed):
    units = validate_seal(sealed)
    verify_archive(archive, seal.ARCHIVE_SHA)
    custody_file = CUSTODY / "private_scoring_custody.json"
    verify_archive(custody_file, TARGET_CUSTODY_SHA)
    custody = json.loads(custody_file.read_bytes())
    verify_archive(truth, custody["release"]["archive_sha256"])
    with tarfile.open(archive, "r:") as src, tarfile.open(truth, "r:") as released:
        original = json.loads(verified_member(src, "seal.json", DET05_SEAL_SHA))
        commitment = original["scoring_manifest_commitment_sha256"]
        manifest = json.loads(verified_member(released, "scoring_truth_manifest.json", commitment))
        targets = {u["unit_id"]: u for u in manifest["units"]}
        scores = {(r["unit_id"], r["hemisphere"], r["key"]): r for r in read_scores(original, custody)}
        config = ASSETS.parents[2] / "configs/background_refit_blind_2026-11-11.json"
        verify_archive(config, original["protocol_config_sha256"])
        criteria = load_config(config)["criteria"]
        for u in units:
            uid = u["unit_id"]
            file = uid+".npz"
            target = targets[uid]
            if (u["role"], u["case"], int(u["snapshot_index"]), int(u["azimuth_deg"])) != tuple(
                    target[k] for k in ("kind", "case", "snapshot_index", "view_deg")):
                raise ValueError(f"{uid} wrong release record")
            baseline = read_fields(src, "predictions/"+file, u["det05_mask_package_sha256"], *METHODS.values())
            current = read_fields(src, "map_inputs/"+file, u["map_package_sha256"], ellipse.BRIGHTNESS)
            ref = read_fields(released, f"truth/{uid}.truth.npz", target["truth"]["sha256"], TRACER_PATH)
            sky = ellipse.ObserverImage.load(sealed/"images"/file)
            if (not np.array_equal(sky.image, current[ellipse.BRIGHTNESS])
                    or any(not np.array_equal(sky.axes[k], part[k])
                           for part in (baseline, current, ref) for k in AXES)):
                raise ValueError(f"{uid} different sky or input")
            masks = {name: baseline[k] for name,k in METHODS.items()}
            with np.load(sealed/"masks"/file, allow_pickle=False) as data:
                masks["image_tip"] = data[SIDES[0]] | data[SIDES[1]]
            path = ref[TRACER_PATH]
            if path.min() < 0 or not np.isfinite(path).all() or path.shape != sky.image.shape:
                raise ValueError("Invalid historical depth")
            if any(m.shape != path.shape or m.dtype != bool for m in masks.values()):
                raise ValueError("Invalid mask package")
            yield u, sky, masks, path, criteria, scores


def aperture_and_weights(axes, shape):
    """Independent area, face contact and exact revolution weights for cross-checks."""
    u, ue, z, ze = validate_axes(axes, shape)
    area = np.outer(np.diff(ze), np.diff(ue))
    volume = np.outer(np.diff(ze), np.diff(ue*np.abs(ue))) * (np.pi/2)
    aperture = (u[None,:]/120.)**2 + (z[:,None]/120.)**2 <= 1
    inner = np.zeros(shape, bool)
    inner[1:-1,1:-1] = (aperture[1:-1,1:-1] & aperture[1:-1,2:] & aperture[1:-1,:-2]
                          & aperture[2:,1:-1] & aperture[:-2,1:-1])
    return area, volume, aperture, inner


def same(value, ref):
    if isinstance(value, (float, np.floating)):
        return math.isclose(value, ref, rel_tol=5e-11, abs_tol=1e-12)
    return value == ref


def score_side(mask, path, rank, sky, weights, side, kind, criteria, native):
    """Reuse each outline exactly. Recompute only the rank-dependent truth quantities."""
    half = (sky.z * ellipse.SIGNS[side] > 0)[:, None]
    selected = mask & half
    area, vol, aperture, inner = weights
    if np.any(selected & ~aperture):
        raise ValueError("Selection outside the search aperture")
    found = float(area[selected].sum())
    volume = float(vol[selected].sum())
    contact = bool((selected & ~inner).any())
    original = side_score(mask, path > 0, sky.axes, side, kind, criteria)
    if kind == "initial_null":
        yield None, original
        return
    path_volume = float(np.sum(area[half[:,0]] * path[half[:,0]]))
    if not math.isclose(path_volume, native[PRIMARY]["volume_kpc3"], rel_tol=2e-10):
        raise ValueError("Historical depth disagrees with native volume")
    for cut, row in native.items():
        truth = (rank > CUTS.tolist().index(cut)) & half
        true = float(area[truth].sum())
        overlap = float(area[truth & selected].sum())
        coverage = overlap / true
        purity = overlap / found if found else None
        passes = (found > 0 and not contact and coverage >= criteria["minimum_completeness"]
                  and purity >= criteria["minimum_purity"])
        result = dict(hemisphere=side, recovered_area_kpc2=found, truth_area_kpc2=true,
                      intersection_area_kpc2=overlap, completeness=coverage, purity=purity, nondetection=found == 0,
                      aperture_contact=contact, truth_fraction_inside_candidate_aperture=float(area[truth & aperture].sum())/true,
                      revolution_volume_kpc3=volume, generalization_criterion_passed=passes)
        if cut == PRIMARY:
            if not all(same(result[k], v) for k,v in original.items()):
                raise ValueError("Direct side sums differ from DET-05 at the primary cut")
        yield cut, result


def enrich(unit, arm, fit, scores, cut, native):
    """Supply mean native pressure separately for each cut and physical lobe."""
    found, true, intersect = (scores[k+"_area_kpc2"] for k in ("recovered","truth","intersection"))
    volume = scores["revolution_volume_kpc3"]
    row = dict(unit_id=unit["unit_id"], case=unit["case"], snapshot_index=int(unit["snapshot_index"]),
               view_deg=int(unit["azimuth_deg"]), kind=unit["role"], arm=arm, cut=cut, **scores)
    row.update(false_area_kpc2=found-intersect, iou=intersect/(found+true-intersect) if true else None,
               fit_status=fit.get("status"), flags=" ".join(fit.get("flags", [])), tip_kpc=fit.get("tip_kpc"),
               semiaxis_kpc=fit.get("semiaxis_kpc"), analytic_volume_kpc3=fit.get("analytic_volume_kpc3"),
               cut_width_difference_fraction=fit.get("cut_width_difference_fraction"))
    if native:
        if not same(true, native[f"area_{row['view_deg']}_kpc2"]):
            raise ValueError("Inconsistent sky footprint area")
        v = native["volume_kpc3"]
        h = native["enthalpy_2p5pv_erg"]
        ratio = volume/v
        row.update(native_volume_kpc3=v, native_enthalpy_erg=h, volume_ratio=ratio, common_pressure_enthalpy_erg=h*ratio,
                   mean_pressure_erg_cm3=native["mean_pressure_erg_cm3"], bounded_error=abs(volume-v)/(volume+v),
                   within_factor_two=.5 <= ratio <= 2.)
    else:
        row.update(dict.fromkeys(("native_volume_kpc3", "native_enthalpy_erg", "volume_ratio",
                                  "common_pressure_enthalpy_erg", "mean_pressure_erg_cm3", "bounded_error",
                                  "within_factor_two")))
    return row


def measure(archive, truth, sealed, folder):
    roster = jobs()
    verify_archive(TIPS, TIP_SHA)
    with TIPS.open() as fp:
        tips = {(r["case"],int(r["index"])):r for r in csv.DictReader(fp)}
    rows, diagnostic = [], []
    cache_uid = None
    checked = 0
    for u, sky, masks, path, criteria, scores in bind_inputs(archive, truth, sealed):
        uid, kind = u["unit_id"], u["role"]
        angle, index = int(u["azimuth_deg"]), int(u["snapshot_index"])
        weights = aperture_and_weights(sky.axes, sky.image.shape)
        tag = f"{u['case']}_{index:04d}"
        rank = None
        if kind == "science":
            if tag != cache_uid:
                data = load_output(folder,tag,roster[tag])
                cache_uid = tag
                receipt = json.loads(data["receipt"].item())
                if (receipt["case"],receipt["snapshot_index"]) != (u["case"],index):
                    raise ValueError("Wrong sweep package")
                table = {side:{r["cut"]:r for r in native_rows(data,receipt,i)}
                         for i,side in enumerate(SIDES)}
            rank = data[f"rank_{angle}"]
            if (not np.array_equal(rank > CUTS.tolist().index(PRIMARY), path > 0)
                    or any(not np.array_equal(sky.axes[k],v) for k,v in axes_at(data,angle).items())):
                raise ValueError(f"{uid} historical scoring truth differs from native projection")
        for side in SIDES:
            native = table[side] if kind == "science" else None
            for arm, mask in masks.items():
                fit = u["sides"][side]["fit"] if arm == "image_tip" else {}
                for cut, result in score_side(mask, path, rank, sky, weights, side, kind, criteria, native):
                    if arm in METHODS and cut in (None, PRIMARY):
                        check_metrics(uid, scores[uid,side,METHODS[arm]], result)
                        checked += 1
                    rows.append(enrich(u, arm, fit, result, cut, native[cut] if native else None))
            if kind == "science":
                tip = tips[u["case"],index]
                if tip["native_sha256"] != receipt["native_sha256"]:
                    raise ValueError(f"{tag} different tracer-tip source")
                zrows = np.flatnonzero((path > 0).any(axis=1) & (sky.z * ellipse.SIGNS[side] > 0))
                edge = zrows[0] if side == "negative_z" else zrows[-1]+1
                length = float(tip[side+"_kpc"])
                if not same(abs(sky.axes["z_edges_kpc"][edge]), length):
                    raise ValueError(f"{uid} wrong tracer tip")
                fit, mask = ellipse.fit_side(sky, side, tracer_tip=length)
                result = side_score(mask, path > 0, sky.axes, side, kind, criteria)
                diagnostic.append(enrich(u, "tracer_tip", fit, result, PRIMARY, native[PRIMARY]))
    if (len(rows),len(diagnostic),checked) != (72*3*len(SWEEP)+24*3,72,192):
        raise ValueError("Incomplete score set")
    return rows, diagnostic


def pair_lobes(rows):
    grouped = defaultdict(dict)
    for row in rows:
        if row["kind"] == "science":
            key = (row["unit_id"], row["arm"], row["cut"])
            if row["hemisphere"] in grouped[key]:
                raise ValueError("Duplicate side")
            grouped[key][row["hemisphere"]] = row
    result = []
    for (uid, arm, cut), pair in grouped.items():
        left,right = (pair[s] for s in SIDES)
        h = left["native_enthalpy_erg"] + right["native_enthalpy_erg"]
        inferred = left["common_pressure_enthalpy_erg"] + right["common_pressure_enthalpy_erg"]
        result.append(dict(unit_id=uid, case=left["case"], snapshot_index=left["snapshot_index"], view_deg=left["view_deg"],
                           arm=arm, cut=cut, native_enthalpy_erg=h, common_pressure_enthalpy_erg=inferred,
                           enthalpy_ratio=inferred/h, both_pass=all(r["generalization_criterion_passed"] for r in pair.values())))
    return result


def describe(rows):
    return dict(**signed_volume([r["volume_ratio"] for r in rows]),
                within_factor_two=sum(r["within_factor_two"] for r in rows),
                passes=sum(r["generalization_criterion_passed"] for r in rows),
                median_bounded_error=float(np.median([r["bounded_error"] for r in rows])),
                median_completeness=float(np.median([r["completeness"] for r in rows])),
                median_iou=float(np.median([r["iou"] for r in rows])))


def paired(candidate, baseline):
    def key(r):
        return r["unit_id"], r["hemisphere"]
    pairs = {key(r):r for r in baseline}
    if {key(r) for r in candidate} != set(pairs) or len(candidate) != len(baseline) or len(candidate) != len(pairs):
        raise ValueError("Inconsistent paired sides")
    changes = [int(r["within_factor_two"])-int(pairs[key(r)]["within_factor_two"]) for r in candidate]
    result = dict(sides=len(candidate), gained=changes.count(1), lost=changes.count(-1),
                  additional_within_factor_two=sum(changes),
                  additional_nondetections=sum(int(r["nondetection"])-int(pairs[key(r)]["nondetection"]) for r in candidate),
                  bracketed=sum(min(r["volume_ratio"],pairs[key(r)]["volume_ratio"]) <= 1 <=
                                max(r["volume_ratio"],pairs[key(r)]["volume_ratio"]) for r in candidate))
    for metric,sign in (("bounded_error",-1),("completeness",1),("iou",1)):
        delta = [sign*(r[metric]-pairs[key(r)][metric]) for r in candidate]
        result["median_gain_"+metric] = float(np.median(delta))
    return result


def tabulate(rows, diagnostic):
    summaries, contrasts = [], []
    groups = defaultdict(lambda:defaultdict(list))
    for r in rows+diagnostic:
        if r["kind"] == "science":
            groupings = [("all","all"), *[(f, r[f]) for f in ("case","snapshot_index","view_deg")],
                         ("output", r["unit_id"].rsplit("_",1)[0])]
            for scope,value in groupings:
                groups[r["cut"],scope,value][r["arm"]].append(r)
    for (cut,scope,value),arms in sorted(groups.items()):
        for arm,items in arms.items():
            key = dict(cut=cut,scope=scope,group=value,arm=arm)
            summaries.append(dict(**key, **describe(items)))
            if arm not in METHODS:
                for other in METHODS:
                    contrasts.append(dict(**key,baseline=other,**paired(items,arms[other])))
    return summaries,contrasts


def run(archive, truth, sealed, folder, output):
    if ASSETS.parents[2] in output.resolve().parents and ASSETS.parents[2]/"private_archive" not in output.resolve().parents:
        raise ValueError("Use private_archive for comparison records inside this checkout")
    rows, diagnostic = measure(archive, truth, sealed, folder)
    output.mkdir(parents=True,exist_ok=True)
    primary = [r for r in rows if r["cut"] in (PRIMARY,None)]
    image = output/"image_tip.csv"
    write_csv(image,[r for r in primary if r["arm"] == "image_tip"])
    decision = build_report(image)
    write_json(output/"decision.json",decision)
    write_csv(output/"primary.csv",primary)
    write_csv(output/"diagnostic_tracer_tip.csv",diagnostic)
    write_csv(output/"bipolar.csv",pair_lobes(rows+diagnostic))
    summaries, contrasts = tabulate(rows, diagnostic)
    write_csv(output/"summary.csv",summaries)
    write_csv(output/"paired.csv",contrasts)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (output/"sides.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(),mtime=0))
    print("Reproduced 192 original DET-05 scores, 36 comparison targets and all primary depth integrals.")
    print("Adoption", decision["samples"]["primary_all"]["meets_proposed_conditions_vs_both"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("archive","truth","sealed","folder","output"):
        parser.add_argument("--"+field,type=Path,required=True)
    run(**vars(parser.parse_args()))
