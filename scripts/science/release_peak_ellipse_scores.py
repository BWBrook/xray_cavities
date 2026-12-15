"""Publish numerical scores only. Rebuild the decision from the public columns.

With no arguments, verify the released tables without opening private files.
--source names an archived score directory, never a directory of images or fits.
"""
import argparse
import csv
import gzip
import io
import json
import math
from pathlib import Path
import tempfile

from report_peak_ellipse_bias import ASSETS, SIDES, build_report
from score_peak_ellipse_sweep import ARMS, SWEEP, PRIMARY, pair_lobes, tabulate
from summarise_lobe_tracer_sweep import write_csv, write_json

OUT = ASSETS / "peak_ellipse_scores_2026-12-16"
VIEWS = ASSETS / "peak_ellipse_protocol_2026-12-07/views.csv"
KEYS = ("unit_id", "case", "snapshot_index", "view_deg", "kind", "arm", "hemisphere")
FLAGS = ("nondetection", "aperture_contact", "generalization_criterion_passed", "within_factor_two")
NUMBERS = ("cut", "recovered_area_kpc2", "truth_area_kpc2", "intersection_area_kpc2",
           "false_area_kpc2", "completeness", "purity", "iou", "truth_fraction_inside_candidate_aperture",
           "revolution_volume_kpc3", "native_volume_kpc3", "volume_ratio", "native_enthalpy_erg",
           "common_pressure_enthalpy_erg", "bounded_error")
FIELDS = KEYS + FLAGS + NUMBERS
DIAGNOSTIC = "tracer_tip"


def score_row(raw, cohort):
    """Whitelist numeric scores. The only text comes from the registered design."""
    view = cohort[raw["unit_id"]]
    row = dict(unit_id=view["unit_id"], case=view["case"], snapshot_index=int(view["snapshot_index"]),
               view_deg=int(view["azimuth_deg"]), kind=view["role"], arm=raw["arm"], hemisphere=raw["hemisphere"])
    if (row["arm"] not in (*ARMS, DIAGNOSTIC) or row["hemisphere"] not in SIDES
            or any(str(value) != raw[field] for field, value in row.items())):
        raise ValueError("Side does not match registered comparison")
    for key in FLAGS:
        if raw[key] not in ("True", "False", ""):
            raise ValueError(key)
        row[key] = raw[key] == "True" if raw[key] else None
    for key in NUMBERS:
        value = float(raw[key]) if raw[key] else None
        if value is not None and not math.isfinite(value):
            raise ValueError(key)
        row[key] = value
    return row


def check(rows, cohort):
    expected = {(uid, side, arm, cut)
                for uid, u in cohort.items() for side in SIDES
                for arm in ((*ARMS, DIAGNOSTIC) if u["role"] == "science" else ARMS)
                for cut in ((None,) if u["role"] == "initial_null" else
                            (PRIMARY,) if arm == DIAGNOSTIC else SWEEP)}
    actual = {(r["unit_id"], r["hemisphere"], r["arm"], r["cut"]) for r in rows}
    if len(rows) != len(expected) or actual != expected:
        raise ValueError("Missing, extra or duplicated side scores")
    with (ASSETS / "lobe_tracer_sweep_2026-12-15/curves.csv").open() as fp:
        targets = {(r["case"], int(r["snapshot_index"]), r["hemisphere"], float(r["cut"])): r
                   for r in csv.DictReader(fp)}
    for r in rows:
        area, target, hit = (r[k+"_area_kpc2"] for k in ("recovered", "truth", "intersection"))
        volume = r["revolution_volume_kpc3"]
        if (min(hit, volume) < 0 or hit > min(target, area) or (area == 0) != r["nondetection"]
                or (volume == 0) != r["nondetection"] or r["aperture_contact"] not in (False, True)):
            raise ValueError("Inconsistent support")
        if r["kind"] == "initial_null":
            if (target or hit or r["generalization_criterion_passed"] != r["nondetection"]
                    or any(r[k] is not None for k in ("volume_ratio", "within_factor_two", "purity", "completeness"))):
                raise ValueError("Inconsistent null control")
            continue
        native = targets[r["case"], r["snapshot_index"], r["hemisphere"], r["cut"]]
        v, h = float(native["volume_kpc3"]), float(native["enthalpy_2p5pv_erg"])
        ratio = volume / v
        scores = dict(native_volume_kpc3=v, native_enthalpy_erg=h, volume_ratio=ratio,
                      truth_area_kpc2=float(native[f"area_{r['view_deg']}_kpc2"]),
                      common_pressure_enthalpy_erg=h*ratio, bounded_error=abs(ratio-1)/(ratio+1),
                      false_area_kpc2=area-hit, completeness=hit/target, iou=hit/(area+target-hit))
        if area:
            scores["purity"] = hit/area
        elif r["purity"] is not None:
            raise ValueError("Purity of empty selection must be blank")
        passed = hit/target >= .75 and area > 0 and hit/area >= .95 and not r["aperture_contact"]
        if (passed != r["generalization_criterion_passed"] or (.5 <= ratio <= 2) != r["within_factor_two"]
                or not 0 <= r["truth_fraction_inside_candidate_aperture"] <= 1
                or not all(math.isclose(r[k], value, rel_tol=1e-11, abs_tol=1e-12) for k, value in scores.items())):
            raise ValueError("Inconsistent score or native target")


def read_scores(source, private=False):
    with VIEWS.open() as fp:
        cohort = {r["unit_id"]: r for r in csv.DictReader(fp) if r["role"] != "development"}
    with gzip.open(source/"sides.csv.gz", "rt") as fp:
        stream = csv.DictReader(fp)
        if not private and tuple(stream.fieldnames) != FIELDS:
            raise ValueError("Unexpected public fields")
        rows = [score_row(r, cohort) for r in stream]
    if private:
        with (source/"diagnostic_tracer_tip.csv").open() as fp:
            rows.extend(score_row(r, cohort) for r in csv.DictReader(fp))
    check(rows, cohort)
    return rows


def tables(rows, folder):
    observer = [r for r in rows if r["arm"] != DIAGNOSTIC]
    assisted = [r for r in rows if r["arm"] == DIAGNOSTIC]
    primary = [r for r in observer if r["cut"] in (None, PRIMARY)]
    write_csv(folder/"primary.csv", primary)
    image = folder/"image_tip.csv"
    write_csv(image, [r for r in primary if r["arm"] == "image_tip"])
    write_json(folder/"decision.json", build_report(image))
    summaries, contrasts = tabulate(observer, assisted)
    write_csv(folder/"summary.csv", summaries)
    write_csv(folder/"paired.csv", contrasts)
    write_csv(folder/"bipolar.csv", pair_lobes(rows))


def run(source=None, output=OUT):
    rows = read_scores(source or output, private=source is not None)
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        tables(rows, temp)
        reference = source or output
        for path in temp.iterdir():
            if source and path.name in ("primary.csv", "image_tip.csv"):
                continue  # derived again from the permitted columns
            if path.read_bytes() != (reference/path.name).read_bytes():
                raise ValueError(f"Mismatch in {path.name}")
        if source:
            stream = io.StringIO()
            writer = csv.DictWriter(stream, FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
            (temp/"sides.csv.gz").write_bytes(gzip.compress(stream.getvalue().encode(), mtime=0))
            output.mkdir(parents=True, exist_ok=True)
            for path in temp.iterdir():
                (output/path.name).write_bytes(path.read_bytes())
        return json.loads((temp/"decision.json").read_text())["samples"]["primary_all"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Export from original private score tables")
    args = parser.parse_args()
    decision = run(args.source)
    print("Registered adoption conditions met:", decision["meets_proposed_conditions_vs_both"])
