"""Cross-check the estimands in the December manuscript against independent receipt reductions."""
import csv
import math
from pathlib import Path
from statistics import median


ASSETS = Path(__file__).resolve().parents[1] / "docs/science/assets"
REVIEW = ASSETS / "manuscript_draft_review_2026-12-09"
RESULT = ASSETS / "draft_revision_2026-12-09"


def keyed(path, *columns):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    index = {tuple(row[c] for c in columns): row for row in rows}
    assert len(index) == len(rows)
    return index


def test_side_and_whole_lobe_pressure_references():
    columns = ("case", "snapshot_index")
    native = keyed(RESULT / "pressure/centroid_pressures.csv", *columns, "side")
    review = keyed(REVIEW / "pressure_condition.csv", *columns, "side")
    assert native.keys() == review.keys() and len(native) == 38
    for key, row in native.items():
        assert math.isclose(float(row["initial_over_lobe_pressure"]),
                            float(review[key]["initial_over_lobe_pressure"]), rel_tol=5e-6)
    native = keyed(RESULT / "pressure/whole_lobes.csv", *columns)
    older = keyed(ASSETS / "native_delivery_review_2026-11-21/threshold_and_lobe_state.csv", *columns)
    assert native.keys() == older.keys() and len(native) == 19
    for key, row in native.items():
        assert math.isclose(float(row["lobe_over_initial_same_cells"]),
                            float(older[key]["lobe_thermal_over_initial_same_cells"]), rel_tol=2e-6)


def test_volume_split_keeps_empty_sides_and_uses_native_target():
    rows = keyed(RESULT / "volume/side_volume_ratios.csv", "method", "case", "snapshot_index", "side", "view_deg")
    review = keyed(REVIEW / "heldout_volume_by_case_age.csv", "method", "case", "snapshot_index")
    assert len(rows) == 216 and len(review) == 36
    for (method, case, age), target in review.items():
        name = {"radial": "deficit_threshold_observer_radial_0.05", "seed_grow": "seed_grow_goal045"}[method]
        subset = [r for (m, c, i, _, _), r in rows.items() if (m, c, i) == (name, case, age)]
        ratios = [float(r["outline_volume_kpc3"]) / float(r["native_volume_kpc3"]) for r in subset]
        assert len(ratios) == 6
        assert ratios.count(0) == int(target["nondetections"])
        assert sum(r["aperture_group"] == "enclosed" for r in subset) == int(target["enclosed_sides"])
        assert abs(median(ratios) - float(target["median_volume_ratio"])) <= 5.1e-5


def test_radio_offsets_are_paired_at_identical_luminosity():
    rows = keyed(RESULT / "radio/epochs.csv", "case", "index")
    review = keyed(REVIEW / "cavagnolo_offsets_recomputed.csv", "case", "index")
    assert rows.keys() == review.keys() and len(rows) == 19
    for key, row in rows.items():
        q_ref = float(row["cavagnolo_erg_s"])
        offset_true = math.log10(q_ref / float(row["true_power"]))
        offset_buoyant = math.log10(q_ref / float(row["native_4pv_buoyant"]))
        assert abs(offset_true - float(review[key]["delivered"])) <= 5.1e-5
        assert abs(offset_buoyant - float(review[key]["buoyant_4pv"])) <= 5.1e-5
        assert offset_buoyant > offset_true


def test_power_assignments_keep_same_catalogue_hosts():
    rows = keyed(RESULT / "radio/sources.csv", "source")
    review = keyed(REVIEW / "source_matching_recomputed.csv", "source")
    with_mass = {k for k, r in rows.items() if r["association"] in ("direct", "shared")}
    assert len(rows) == 44 and len(with_mass) == 36
    for key in with_mass:
        row = rows[key]
        assert row["environment"] == review[key]["environment"]
        for factor in (1, 5, 10, 15, 20):
            power = float(row["willott_f10_erg_s"]) * (factor / 10) ** 1.5
            label = row["environment"] + ("-HI" if power > 2e44 else "-LO")
            assert label == review[key][f"case_willott_f{factor}"]
