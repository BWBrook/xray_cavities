"""Public numerical replay, including the release boundary."""
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import release_peak_ellipse_scores as release


def test_score_only_replay_covers_all_three_methods_and_control_sides():
    decision = release.run()
    assert not decision["meets_proposed_conditions_vs_both"]
    assert decision["minimum_additional_within_factor_two"] == 8
    methods = decision["methods"]
    assert {m: row["within_factor_two"] for m, row in methods.items()} == {
        "image_tip": 23, "radial": 26, "seed_grow": 19}
    assert methods["image_tip"]["detections"] == 23
    assert all(row["det05_passing_sides"] == 0 for row in methods.values())
    assert methods["image_tip"]["detected_log10_median"] == pytest.approx(.15375369)


def test_release_has_only_registered_labels_and_numerical_scores():
    rows = release.read_scores(release.OUT)
    assert len(rows) == 3*(72*11+24)+72
    assert sum(r["kind"] == "initial_null" and r["nondetection"] for r in rows) == 72
    diagnostic = [r for r in rows if r["arm"] == "tracer_tip"]
    assert len(diagnostic) == 72 and all(r["cut"] == .001 for r in diagnostic)
    with release.VIEWS.open() as fp:
        cohort = {r["unit_id"]: r for r in csv.DictReader(fp) if r["role"] != "development"}
    with (release.OUT/"image_tip.csv").open() as fp:
        reader = csv.DictReader(fp)
        assert tuple(reader.fieldnames) == release.FIELDS
        raw = next(r for r in reader if r["kind"] == "science" and r["nondetection"] == "False")
    extras = dict.fromkeys(("tip_kpc", "semiaxis_kpc", "flags", "fit_status", "analytic_volume_kpc3",
                           "cut_width_difference_fraction", "path", "comment"), "private")
    safe = release.score_row({**raw, **extras}, cohort)
    assert not set(safe).intersection(extras)
    for bad in ({"arm":"private"}, {"volume_ratio":"nan"}, {"unit_id":"missing"}, {"nondetection":"1"}):
        with pytest.raises((KeyError, ValueError)):
            release.score_row({**raw, **bad}, cohort)
    with pytest.raises(ValueError, match="duplicated"):
        release.check(rows + [safe], cohort)
    next(r for r in rows if r["kind"] == "science")["volume_ratio"] = 99
    with pytest.raises(ValueError, match="Inconsistent score"):
        release.check(rows, cohort)


def test_secondary_subset_and_strict_screen_are_separate_from_adoption():
    rows = release.read_scores(release.OUT)
    primary = [r for r in rows if r["arm"] == "image_tip" and r["cut"] == .001]
    enclosed = [r for r in primary if r["truth_fraction_inside_candidate_aperture"] == 1]
    detected = [r for r in primary if not r["nondetection"]]
    assert len(enclosed) == 48 and len(detected) == 23
    assert all(r in enclosed and 1 < r["volume_ratio"] <= 2 for r in detected)
    assert all(r["completeness"] >= .75 and not r["aperture_contact"] and r["purity"] < .95
               for r in detected)
    assert all(not r["generalization_criterion_passed"] for r in primary)
    assert sum(r["generalization_criterion_passed"] for r in rows
               if r["arm"] == "image_tip" and r["cut"] == 1e-6) == 6
