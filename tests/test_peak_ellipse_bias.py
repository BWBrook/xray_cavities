import csv
import gzip
import math
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import report_peak_ellipse_bias as bias


def test_registered_public_baselines_and_repeat_direction():
    report = bias.build_report()
    full = report["samples"]["primary_all"]
    enclosed = report["samples"]["secondary_unclipped"]
    assert report["common_initial_controls"] == {m: {"sides": 24, "detections": 0} for m in ("radial", "seed_grow")}
    assert (full["minimum_additional_within_factor_two"], enclosed["minimum_additional_within_factor_two"]) == (8, 5)
    radial, seed = (full["methods"][m] for m in ("radial", "seed_grow"))
    assert (radial["within_factor_two"], seed["within_factor_two"]) == (26, 19)
    assert (radial["detections"], seed["detections"]) == (60, 50)
    assert (radial["lobe_sides_unanimous_across_azimuths"], seed["lobe_sides_unanimous_across_azimuths"]) == (16, 19)
    assert radial["detected_log10_median"] == pytest.approx(-.2742310579)
    assert seed["detected_log10_p84_minus_p16"] == pytest.approx(1.1064583892)
    for r in enclosed["methods"].values():
        assert (r["within_factor_two"], r["sides"], r["lobe_sides"]) == (6, 48, 16)


def test_constant_overestimate_can_meet_relative_conditions_without_being_centred():
    angles = ("0", "45", "90")
    cohort = {(f"synthetic_{a}", "negative_z"): {"role": "science", "azimuth_deg": a} for a in angles}
    template = dict(truth_area_kpc2=10., recovered_area_kpc2=6., intersection_area_kpc2=6.,
                    native_volume_kpc3=100., truth_fraction_inside_candidate_aperture=1.0,
                    revolution_volume_kpc3=25., nondetection=False, aperture_contact=False)
    baseline_rows = [dict(unit_id=k[0], hemisphere=k[1], **template) for k in cohort]
    candidate_rows = [dict(r, revolution_volume_kpc3=150.) for r in baseline_rows]
    baseline = bias.bind_rows(baseline_rows, cohort)
    candidate = bias.bind_rows(candidate_rows, cohort, baseline)
    groups = {("synthetic", "10", "negative_z"): list(cohort)}
    result = bias.compare(candidate, baseline, list(cohort), groups, margin=1, controls_empty=True)
    assert result["meets_proposed_conditions"]
    assert result["by_lobe_side"]["synthetic/10/negative_z"]["within_factor_two_change_at_0_45_90"] == [1, 1, 1]
    stats = bias.method_summary(candidate, list(cohort), groups)
    assert stats["detected_log10_median"] == pytest.approx(math.log10(1.5))
    assert stats["detected_log10_p84_minus_p16"] == 0
    assert not bias.compare(candidate, baseline, list(cohort), groups, margin=1, controls_empty=False)["meets_proposed_conditions"]
    with pytest.raises(ValueError, match="Missing .*side rows"):
        bias.bind_rows(candidate_rows[:-1], cohort, baseline)
    with pytest.raises(ValueError, match="Missing or invalid"):
        bias.bind_rows([dict(candidate_rows[0], revolution_volume_kpc3=""), *candidate_rows[1:]], cohort, baseline)
    assert bias.signed_volume([0., 0.])["detected_log10_median"] is None
    assert bias.signed_volume([.25, 0., 0.])["median_ratio_all"] == 0


def test_same_baseline_used_as_identity_fixture_never_improves_on_itself(tmp_path):
    # Only public compact scores enter this fixture. Relabelling supplies a known numerical identity.
    with (bias.ASSETS / "ellipse_registration_review_2026-12-07/baseline_sides.csv").open() as fp:
        science = [r for r in csv.DictReader(fp) if r["baseline"] == "radial"]
    with gzip.open(bias.ASSETS / "heldout_xray_2026-11-24/scores.csv.gz", "rt") as fp:
        nulls = [r for r in csv.DictReader(fp) if r["kind"] == "initial_null" and r["primary"] == "True"
                 and r["key"] == "observer_refit__deficit_threshold_observer_radial_0.05__retained_linear__v0"]
    path = tmp_path / "identity_fixture.csv"
    keys = ("unit_id", "hemisphere", "kind", "recovered_area_kpc2", "truth_area_kpc2", "intersection_area_kpc2",
            "truth_fraction_inside_candidate_aperture", "revolution_volume_kpc3", "nondetection", "aperture_contact")
    with path.open("w") as fp:
        w = csv.DictWriter(fp, [*keys, "arm"])
        w.writeheader()
        for r in reversed(science + nulls):
            w.writerow({**{k: r[k] for k in keys}, "arm": "image_tip"})
    samples = bias.build_report(path)["samples"]
    assert samples["descriptive_clipped"]["methods"]["image_tip"]["within_factor_two"] == 20
    assert "meets_proposed_conditions_vs_both" not in samples["descriptive_clipped"]
    for sample in (samples["primary_all"], samples["secondary_unclipped"]):
        r = sample["image_tip_vs_baselines"]["radial"]
        assert not sample["meets_proposed_conditions_vs_both"]
        assert r["additional_within_factor_two"] == r["additional_failed_sides"] == 0
        assert set(r["median_paired"].values()) == set(r["median_of_lobe_median_paired"].values()) == {0}
        assert r["all_control_sides_empty"]
