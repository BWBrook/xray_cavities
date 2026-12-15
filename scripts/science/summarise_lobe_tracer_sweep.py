"""Validate the native tracer receipts and tabulate the registered decade tests."""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from measure_lobe_tracer_sweep import ANGLES, ASSETS, CLOCK_SHA, CUTS, FACES, SIDES, SUPPORT_TABLE_SHA, SWEEP
from pluto_h5_level3_ambient_extract import UNIT_LENGTH_CM
from run_background_refit_blind import AXES, validate_axes
from seal_peak_ellipse import digest
from summarise_heldout_xray import verify_archive


HERE = Path(__file__).resolve().parent
PRODUCTS = ASSETS / "lobe_tracer_sweep_2026-12-15"
RUN_SHA = "4b83516a031a1b35dacfe44f2e816b95a7163f5ad72b02dc2b1b9603bd9bfa37"
STAGE_SHA = "5cde32fa465ad8fc913b64308c2075193f6e13ccf152d36b8469f0ea106f8165"
DELIVERY = ASSETS / "native_delivery_restatement_2026-11-21/primary_selected_ages.csv"
DELIVERY_SHA = "dfaebebf21b1fcbb147a1c7d7a5f85e91c6440f4da2b5afda83ab3aaa5bda473"
SEAL_SHA = "fada3b932e31eebff204bb127984ceb1501cfba036644c11c18a1964b581fcc5"
SEAL_DIR = ASSETS / "peak_ellipse_seal_2026-12-15"
CASES = ("C-HI", "C-LO", "G-HI", "G-LO")
UNITS = tuple(f"{c}_{a:04d}" for c in CASES for a in (10, 20, 30, 40, 50) if (c, a) != ("G-HI", 50))
PRIMARY = .001
METRICS = ("volume_kpc3", "enthalpy_2p5pv_erg", *(f"area_{a}_kpc2" for a in ANGLES))


def write_csv(path, rows):
    with path.open("w", newline="") as fp:
        writer = csv.DictWriter(fp, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")


def check_seal(sealed):
    if (SEAL_DIR / "seal.sha256").read_text().split() != [SEAL_SHA, "seal.json"]:
        raise ValueError("Missing or changed pre-scoring commitment")
    verify_archive(sealed / "seal.json", SEAL_SHA)
    record = json.loads((sealed / "seal.json").read_bytes())
    for u in record["units"]:
        name = u["unit_id"] + ".npz"
        verify_archive(sealed / "images" / name, u["image_sha256"])
        verify_archive(sealed / "masks" / name, u["mask_package_sha256"])
    return record


def jobs():
    verify_archive(PRODUCTS / "native_run.json", RUN_SHA)
    run = json.loads((PRODUCTS / "native_run.json").read_bytes())
    verify_archive(PRODUCTS / "stage.sha256", STAGE_SHA)
    verify_archive(PRODUCTS / "repeatability.json", run["repeatability_sha256"])
    if set(run["jobs"]) != set(UNITS) or run["stage_sha256"] != STAGE_SHA:
        raise ValueError("Wrong stage or incomplete PBS roster")
    return run["jobs"]


def load_output(folder, uid, job):
    path = folder / (uid + ".npz")
    verify_archive(path, job["sha256"])
    with np.load(path, allow_pickle=False) as src:
        data = dict(src)
    for key, expected in (("cuts", CUTS), ("sweep_cuts", SWEEP), ("sides", SIDES), ("faces", FACES)):
        if not np.array_equal(data[key], expected):
            raise ValueError(f"{uid} changed {key}")
    for key in ("cell_count", *METRICS[:2]):
        x = data[key]
        if (x.shape != (2, len(CUTS)) or not np.isfinite(x).all() or x.min() <= 0
                or (x[:, 1:] > x[:, :-1]).any()):
            raise ValueError(f"{uid} invalid or non-nested {key}")
    if data["cell_count"].dtype.kind not in "ui" or data["wall_rank"].shape != (2, len(FACES)):
        raise ValueError(f"{uid} invalid count or face array")
    for key in ("wall_rank", *(f"rank_{a}" for a in ANGLES)):
        if data[key].dtype != np.uint8 or data[key].max() > len(CUTS):
            raise ValueError(f"{uid} invalid threshold rank")
    return data


def axes_at(data, angle):
    return {k: data[f"{k}_{angle}"] for k in AXES}


def check_footprint(uid, angle, folder, ref, data):
    path = folder / uid / f"{uid}_{angle}deg.npz"
    verify_archive(path, ref["projection_file_sha256"])
    axes = axes_at(data, angle)
    rank = data[f"rank_{angle}"]
    _, _, z, _ = validate_axes(axes, rank.shape)
    if (z == 0).any() or not np.array_equal(z, data["z_axis_kpc_0"]):
        raise ValueError(f"{uid} ambiguous side assignment")
    with np.load(path, allow_pickle=False) as old:
        if (any(not np.array_equal(old[k], axes[k]) for k in axes)
                or not np.array_equal(rank > CUTS.tolist().index(PRIMARY), old["tracer_footprint"])):
            raise ValueError(f"{uid} primary footprint or axes changed at {angle}")


def historical_matches(data, clock, table, uid):
    """Independently compare both sides at the clock cut and three historical cuts."""
    values = []
    for i, side in enumerate(SIDES):
        for name, cut in (("clock", "1e-3"), ("Q029", "1e-3"), ("Q029", "5e-3"), ("Q029", "1e-2")):
            j = CUTS.tolist().index(float(cut))
            if name == "clock":
                ref = clock["sides"][side]
                keys = "cell_count", "volume_kpc3", "enthalpy_2p5pV_erg"
                tol = 1e-10
            else:
                ref = table[side, "binary_threshold_" + cut]
                keys = "lobe_cell_equivalent", "lobe_volume_kpc3", "lobe_enthalpy_2p5pv_erg"
                tol = 2e-4
            count, v, h = (float(ref[k]) for k in keys)
            dv = float(data["volume_kpc3"][i, j] / v - 1.)
            dh = float(data["enthalpy_2p5pv_erg"][i, j] / h - 1.)
            if count != data["cell_count"][i, j] or not (abs(dv) <= tol and abs(dh) <= tol):
                raise ValueError(f"{uid}/{side} lost agreement with {name} at {cut}")
            values.append(dict(output=uid, hemisphere=side, reference=name, cut=float(cut),
                               cell_count=int(count), relative_volume_difference=dv, relative_enthalpy_difference=dh))
    return values


def native_rows(data, receipt, i):
    """Clip the side in z only. The internal equatorial split is never a sky boundary."""
    areas, edge_rank = {}, {}
    for a in ANGLES:
        axes = axes_at(data, a)
        rank = data[f"rank_{a}"]
        _, he, z, ze = validate_axes(axes, rank.shape)
        half = z > 0 if i else z < 0
        pixels = rank[half]
        weights = np.outer(np.diff(ze)[half], np.diff(he))
        hist = np.bincount(pixels.ravel(), weights.ravel(), minlength=len(CUTS)+1)
        areas[a] = hist[:0:-1].cumsum()[::-1]
        edge_rank[a] = max(pixels[:, 0].max(), pixels[:, -1].max(), pixels[-1 if i else 0].max())
    rows = []
    for cut in SWEEP:
        k = CUTS.tolist().index(cut)
        v, h = (float(data[key][i,k]) for key in METRICS[:2])
        row = dict(case=receipt["case"], snapshot_index=receipt["snapshot_index"], age_myr=receipt["age_myr"],
                   hemisphere=SIDES[i], cut=cut, cell_count=int(data["cell_count"][i,k]), volume_kpc3=v,
                   enthalpy_2p5pv_erg=h, mean_pressure_erg_cm3=h/(2.5*v*UNIT_LENGTH_CM**3))
        row.update({f"area_{a}_kpc2": float(areas[a][k]) for a in ANGLES})
        row["wall_faces"] = " ".join(f for f, r in zip(FACES, data["wall_rank"][i], strict=True) if r > k)
        row["sky_edge_angles"] = " ".join(str(a) for a in ANGLES if edge_rank[a] > k)
        if any(row[key] <= 0 or not math.isfinite(row[key]) for key in METRICS):
            raise ValueError("Invalid side measurements")
        rows.append(row)
    return rows


def decades(rows):
    if [r["cut"] for r in rows] != list(SWEEP):
        raise ValueError("Use all eleven levels in order, excluding the validation cut")
    checks = []
    identity = ("case", "snapshot_index", "hemisphere")
    for first, mid, last in zip(rows[:-2], rows[1:-1], rows[2:], strict=True):
        row = {k: first[k] for k in identity}
        if any(first[k] != mid[k] or first[k] != last[k] for k in identity):
            raise ValueError("Decade spans different lobes")
        ratios = [last[k]/first[k] for k in METRICS]
        if not all(0 < r <= 1 for r in ratios):
            raise ValueError("Invalid or non-nested decade")
        row.update(lo=first["cut"], centre=mid["cut"], hi=last["cut"])
        row.update({f"retained_{k}": v for k, v in zip(("volume","enthalpy","area_0","area_45","area_90"),
                                                        ratios, strict=True)})
        row.update(stable_volume=ratios[0] >= .95, stable_projections=min(ratios[2:]) >= .95,
                   stable_geometry=min(ratios[0], *ratios[2:]) >= .95, stable_enthalpy=ratios[1] >= .95,
                   wall_faces=first["wall_faces"], sky_edge_angles=first["sky_edge_angles"])
        checks.append(row)
    return checks


def interval_table(checks):
    rows = []
    for j, centre in enumerate(SWEEP[1:-1]):
        selected = [x for x in checks if x["centre"] == centre]
        row = dict(lo=SWEEP[j], centre=centre, hi=SWEEP[j+2], sides=len(selected))
        for key in ("volume", "enthalpy", "projections", "geometry"):
            row[f"stable_{key}"] = sum(x[f"stable_{key}"] for x in selected)
        for metric in ("volume", "enthalpy", "area_0", "area_45", "area_90"):
            losses = [1-x["retained_" + metric] for x in selected]
            row[f"min_loss_{metric}"], row[f"max_loss_{metric}"] = min(losses), max(losses)
        rows.append(row)
    return rows


def analyse(folder, support, sealed, output):
    check_seal(sealed)
    roster = jobs()
    for line in (PRODUCTS / "stage.sha256").read_text().splitlines():
        sha, path = line.split("  ", 1)
        if path.endswith((".csv", ".zip", ".gz", "measure_lobe_tracer_sweep.py")):
            verify_archive(HERE.parents[1] / path, sha)
    archive = ASSETS / "native_clocks_2026-11-28/native_receipts.zip"
    verify_archive(archive, CLOCK_SHA)
    support_table = ASSETS / "source_excluded_backgrounds_2026-11-25/input_receipts.csv.gz"
    verify_archive(support_table, SUPPORT_TABLE_SHA)
    with gzip.open(support_table, "rt") as fp:
        refs = {(r["case"], int(r["index"]), int(r["angle"])): r for r in csv.DictReader(fp)}
    verify_archive(DELIVERY, DELIVERY_SHA)
    with DELIVERY.open() as fp:
        deliveries = {(r["case"], int(r["snapshot_index"])): r for r in csv.DictReader(fp)}
    curves, matches, bipolar, tests, sides = [], [], [], [], []
    for uid in UNITS:
        case, number = uid.split("_")
        index = int(number)
        data = load_output(folder, uid, roster[uid])
        receipt = json.loads(data["receipt"].item())
        with ZipFile(archive) as z:
            clock = json.loads(z.read(uid+".json"))
        old = ASSETS / "q029_binary_native_refresh_2026-09-06/remote_analysis" / case / "native_energy_selected_age.csv"
        expected = dict(case=case, snapshot_index=index, age_myr=clock["actual_age_myr"],
                        native_sha256=clock["native_sha256"], reader_sha256=digest(HERE/"measure_lobe_tracer_sweep.py"),
                        clock_archive_sha256=CLOCK_SHA, historical_table_sha256=digest(old),
                        projection_receipt_sha256=refs[case,index,0]["projection_receipt_sha256"])
        if receipt != expected or (clock["case"], clock["index"]) != (case, index):
            raise ValueError(f"{uid} unexpected provenance")
        verify_archive(support/uid/"completion.json", expected["projection_receipt_sha256"])
        for angle in ANGLES:
            ref = refs[case, index, angle]
            if (ref["current_h5_sha256"] != clock["native_sha256"]
                    or ref["projection_receipt_sha256"] != receipt["projection_receipt_sha256"]):
                raise ValueError("Different native inputs")
            check_footprint(uid, angle, support, ref, data)
        with old.open() as fp:
            table = {(r["side"],r["partition_method"]): r for r in csv.DictReader(fp)
                     if int(r["snapshot_index"]) == index}
        matches.extend(historical_matches(data, clock, table, uid))
        pair = [native_rows(data, receipt, i) for i in range(2)]
        for rows in pair:
            checks = decades(rows)
            curves.extend(rows)
            tests.extend(checks)
            line = {k: rows[0][k] for k in ("case", "snapshot_index", "hemisphere")}
            for metric in ("geometry", "enthalpy"):
                good = [r for r in checks if r["stable_"+metric]]
                line[metric+"_intervals"] = " ".join(f"{r['lo']}-{r['hi']}" for r in good)
                for target in (.0001, .001):
                    line[f"{metric}_includes_{target}"] = any(r["lo"] <= target <= r["hi"] for r in good)
                    line[f"{metric}_centred_{target}"] = any(r["centre"] == target for r in good)
            sides.append(line)
        reference = deliveries[case,index]
        delivery = float(reference["cumulative_net_gas_delivery_erg"])
        for left, right in zip(*pair, strict=True):
            h = left["enthalpy_2p5pv_erg"] + right["enthalpy_2p5pv_erg"]
            if (left["cut"] == PRIMARY
                    and not math.isclose(h, float(reference["native_enthalpy_2p5pv_erg"]), rel_tol=1e-10)):
                raise ValueError(f"{uid} bipolar enthalpy differs from published delivery table")
            bipolar.append(dict(case=case, snapshot_index=index, age_myr=receipt["age_myr"], cut=left["cut"],
                                volume_kpc3=left["volume_kpc3"]+right["volume_kpc3"], enthalpy_2p5pv_erg=h,
                                delivery_erg=delivery, enthalpy_over_delivery=h/delivery))
    windows = interval_table(tests)
    summary = dict(outputs=len(UNITS), lobe_sides=len(sides), cuts=SWEEP, side_measurements=len(curves),
                   decade_tests=len(tests), matching_primary_footprints=len(UNITS)*len(ANGLES),
                   wall_contacts=sum(bool(r["wall_faces"]) for r in curves),
                   sky_contacts=sum(bool(r["sky_edge_angles"]) for r in curves),
                   common_geometry_intervals=[[r["lo"], r["hi"]] for r in windows if r["stable_geometry"] == len(sides)],
                   stable={m:sum(r["stable_"+m] for r in tests) for m in ("volume","enthalpy","geometry","projections")},
                   delivery_table_sha256=DELIVERY_SHA, run_receipt_sha256=RUN_SHA, pre_scoring_sha256=SEAL_SHA)
    for source in ("clock", "Q029"):
        rows = [r for r in matches if r["reference"] == source]
        summary[source] = dict(exact_counts=len(rows), **{
            "max_abs_relative_"+k: max(abs(r[f"relative_{k}_difference"]) for r in rows)
            for k in ("volume", "enthalpy")})
    output.mkdir(parents=True, exist_ok=True)
    for name, rows in (("curves",curves), ("bipolar",bipolar), ("historical_checks",matches),
                       ("intervals",tests), ("by_side",sides), ("by_decade",windows)):
        write_csv(output/(name+".csv"),rows)
    write_json(output/"summary.json",summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("folder","support","sealed","output"):
        parser.add_argument("--"+field, type=Path, required=True)
    analyse(**vars(parser.parse_args()))
