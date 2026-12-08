import json
import math
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from buoyant_gravity_bias import (
    INPUTS, aggregate, buoyant_time, clock_slope_effects, describe, harmonic_age, literature_sources,
    native_sides, observed_cavities, sigma_equivalent, source_side_predictions,
    stellar_gravity, summaries, size_and_projection_checks,
)


class GravityFormulaTest(unittest.TestCase):
    def test_equivalent_dispersion_inverts_isothermal_gravity(self):
        for radius in (1, 20, 60, 150):
            for sigma in (222, 295, 341):
                self.assertAlmostEqual(sigma_equivalent(radius, stellar_gravity(radius, sigma)), sigma, places=11)

    def test_age_ratio_separates_gravity_and_clock(self):
        radius, volume, area, gravity = 50, 20000, 1000, 1e-8
        native = buoyant_time(radius, volume, area, gravity)
        for sigma in (222, 280, 295, 341):
            proxy = buoyant_time(radius, volume, area, stellar_gravity(radius, sigma))
            self.assertAlmostEqual(proxy / native, sigma_equivalent(radius, gravity) / sigma, places=13)

    def test_age_is_inverse_in_adopted_dispersion(self):
        a = buoyant_time(40, 20000, 1000, stellar_gravity(40, 200))
        b = buoyant_time(40, 20000, 1000, stellar_gravity(40, 400))
        self.assertAlmostEqual(a / b, 2, places=13)

    def test_prolate_age_is_independent_of_transverse_axis(self):
        a, radius, sigma = 12, 25, 295
        ages = [buoyant_time(radius, 4 * math.pi * a * b * b / 3, math.pi * b * b,
                             stellar_gravity(radius, sigma)) for b in (2, 5, 10)]
        self.assertAlmostEqual(max(ages) / min(ages), 1, places=13)

    def test_bipolar_age_uses_enthalpy_weighted_harmonic_mean(self):
        self.assertEqual(harmonic_age([1, 3], [10, 20]), 16)
        with self.assertRaises(ValueError):
            harmonic_age([1], [10, 20])

    def test_nonphysical_inputs_fail(self):
        for sigma in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                stellar_gravity(40, sigma)
        with self.assertRaises(ValueError):
            describe([])


class InputProvenanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(INPUTS.read_text())
        cls.sources = literature_sources(cls.data)
        cls.sides = native_sides()
        cls.predictions = source_side_predictions(cls.sides, cls.sources)
        cls.epochs, cls.source_epochs = aggregate(cls.sides, cls.predictions)

    def test_named_union_and_measured_assumed_unknown_classes(self):
        from collections import Counter
        self.assertEqual(len(self.sources), 44)
        self.assertEqual(sum(row["source"] == "M84" for row in self.sources), 1)
        self.assertEqual(Counter(row["sigma_status"] for row in self.sources),
                         {"measured_parent": 11, "assumed_parent": 13, "scaled_sound": 5, "undocumented": 15})
        self.assertTrue(all(not row["c10_updated_sigma_confirmed"] for row in self.sources))
        table = [row for row in self.sources if row["in_c10_table"]]
        self.assertEqual(len(table), 21)
        self.assertTrue(all(row["c10_table_pcav_1e42_erg_s"] > 0 for row in table))

    def test_defaults_do_not_acquire_fabricated_error_bars(self):
        assumed = [row for row in self.sources if row["sigma_status"] == "assumed_parent"]
        self.assertTrue(all(row["sigma_input_km_s"] == 295 and row["sigma_error_km_s"] == "" for row in assumed))
        missing = [row for row in self.sources if row["sigma_status"] == "undocumented"]
        self.assertTrue(all(row["sigma_input_km_s"] == "" for row in missing))

    def test_unpublished_predictions_remain_missing(self):
        missing = [row for row in self.predictions if row["sigma_status"] == "undocumented"]
        self.assertEqual(len(missing), 15 * 38)
        self.assertTrue(all(row["proxy_age_myr"] == "" for row in missing))

    def test_scaled_sound_is_not_mislabeled_as_measured_dispersion(self):
        selected = [row for row in self.predictions if row["sigma_status"] == "scaled_sound"]
        self.assertEqual(len(selected), 5 * 38)
        self.assertTrue(all(row["sigma_input_km_s"] == "" and row["proxy_gravity_cm_s2"] == "" for row in selected))

    def test_native_age_coverage_and_required_sigma_diagnostic(self):
        self.assertEqual(len(self.sides), 38)
        self.assertEqual(len(self.epochs), 19)
        self.assertNotIn(("G-HI", 50), {(row["case"], row["index"]) for row in self.sides})
        for row in self.sides:
            age = buoyant_time(row["centroid_radius_kpc"], row["volume_kpc3"], row["drag_area_kpc2"],
                                stellar_gravity(row["centroid_radius_kpc"], row["sigma_required_for_true_age_km_s"]))
            self.assertAlmostEqual(age / row["true_age_myr"], 1, places=12)

    def test_projected_area_variation_keeps_the_gravity_identity(self):
        for row in self.sides:
            sky = buoyant_time(row["centroid_radius_kpc"], row["volume_kpc3"], row["sky_area_0deg_kpc2"],
                               row["gravity_cm_s2"])
            self.assertAlmostEqual(sky / row["native_sky_buoyant_myr"], 1, places=12)
            self.assertAlmostEqual(row["sigma295_sky_buoyant_myr"] / sky,
                                   row["sigma_equivalent_km_s"] / 295, places=12)

    def test_all_views_and_scaled_sound_identity(self):
        for row in self.sides:
            self.assertTrue(all(row["sky_area_{}deg_kpc2".format(view)] > 0 for view in (0, 45, 90)))
            crossing = row["centroid_radius_kpc"] * 3.085677581491367e21 / (
                row["sound_speed_km_s"] * 1e5 * 31557600000000.0)
            self.assertAlmostEqual(row["scaled_sound_myr"] / crossing, 1 / 0.65, places=13)

    def test_repeated_defaults_have_zero_input_scatter_not_zero_uncertainty(self):
        _, fixed, _ = summaries(self.epochs, self.source_epochs)
        sigma_values = [row["sigma_input_km_s"] for row in self.sources if row["sigma_status"] == "measured_parent"]
        for row in fixed:
            if row["sigma_status"] == "assumed_parent":
                self.assertAlmostEqual(row["std_log10_ratio"], 0, places=14)
            elif row["sigma_status"] == "measured_parent":
                self.assertAlmostEqual(row["std_log10_ratio"], float(np.std(np.log10(sigma_values))), places=13)

    def test_parent_ages_are_not_observed_true_ages(self):
        rows = observed_cavities(self.data, self.sources)
        self.assertEqual(len(rows), 49)
        self.assertTrue(all(row["true_dynamical_age_myr"] == "" for row in rows))
        self.assertEqual({row["source"] for row in rows},
                         {row["source"] for row in self.sources if row["in_b08_parent"]})

    def test_matched_slope_decomposition_and_selection(self):
        rows = clock_slope_effects(self.epochs)
        self.assertEqual(len(rows), 9 * 2 * 6)
        self.assertFalse(any(row["environment"] == "G" and row["index"] == 50 for row in rows))
        for row in rows:
            self.assertAlmostEqual(row["slope_enthalpy_clock"],
                                   row["slope_enthalpy_true_age"] + row["clock_only_slope_change"], places=13)
            self.assertEqual(row["clock_effect"] == "flattening", row["high_over_low_age_bias"] > 1)

    def test_native_cluster_and_group_clock_effects_differ_at_30myr(self):
        rows = [row for row in clock_slope_effects(self.epochs) if row["index"] == 30 and
                row["method"] == "native" and row["radio_coordinate"] == "1p4ghz"]
        self.assertEqual({row["environment"]: row["clock_effect"] for row in rows},
                         {"C": "steepening", "G": "flattening"})

    def test_common_constant_sigma_changes_normalisation_not_matched_slope(self):
        rows = clock_slope_effects(self.epochs)
        lookup = {(row["environment"], row["index"], row["radio_coordinate"], row["method"]): row for row in rows}
        for row in rows:
            if row["method"] == "sigma295":
                other = lookup[row["environment"], row["index"], row["radio_coordinate"], "sigma280"]
                self.assertAlmostEqual(row["clock_only_slope_change"], other["clock_only_slope_change"], places=13)

    def test_cluster_size_audit_keeps_cavity_and_source_counts_separate(self):
        distributions, matches, _ = size_and_projection_checks(self.sides, observed_cavities(self.data, self.sources))
        cluster = next(row for row in distributions if row["sample"] == "cluster_parent")
        self.assertEqual((cluster["cavities"], cluster["sources"]), (45, 22))
        self.assertEqual(cluster["centroid_radius_kpc_median"], 23)
        self.assertEqual(cluster["published_age_ge_50myr_cavities"], 21)
        self.assertEqual(cluster["published_age_ge_50myr_sources_any_cavity"], 11)
        self.assertEqual(cluster["centroid_ge_50kpc_cavities"], 7)
        self.assertEqual(len(matches), 10)

    def test_sky_projections_are_three_side_on_azimuths_not_inclinations(self):
        _, _, views = size_and_projection_checks(self.sides, observed_cavities(self.data, self.sources))
        self.assertEqual(len(views), 57)
        self.assertEqual({row["side_on_azimuth_deg"] for row in views}, {0, 45, 90})
        zero = {(row["case"], row["index"]): row for row in views if row["side_on_azimuth_deg"] == 0}
        for row in self.epochs:
            self.assertAlmostEqual(zero[row["case"], row["index"]]["native_sky_effective_myr"] /
                                   row["native_sky_effective_myr"], 1, places=12)


if __name__ == "__main__":
    unittest.main()
