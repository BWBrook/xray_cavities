"""Consistency checks for the compact science brief and its archived joins."""

import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("brief", ROOT / "scripts/science/build_cavity_feedback_brief.py")
brief = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(brief)


class BriefTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = brief.make_summary()

    def test_no_duplicate_case_ages(self):
        with self.assertRaises(ValueError):
            brief.keyed([dict(case="C-HI", index="10")] * 2)

    def test_coverage(self):
        self.assertEqual(self.summary["source_count"], 44)
        self.assertEqual(self.summary["catalogue_associated"], 36)
        self.assertEqual(self.summary["retained_epochs"], 19)

    def test_regime_counts(self):
        self.assertEqual(self.summary["environment_counts"], {"C": 29, "G": 7})
        self.assertEqual(self.summary["willott_f10_counts"], {"C-LO": 23, "C-HI": 6, "G-LO": 6, "G-HI": 1})

    def test_actual_delivery_not_labelled_power(self):
        chi = self.summary["at_30_myr"]["C-HI"]
        self.assertAlmostEqual(chi["enthalpy_fraction"], 0.47137505476880415)
        self.assertAlmostEqual(chi["buoyant_age_myr"], 55.610952725401155)

    def test_all_enthalpy_pairs_flatten(self):
        minimum, maximum = self.summary["fractional_slope_reduction_range"]
        self.assertGreater(minimum, 0.04)
        self.assertLess(maximum, 0.17)

    def test_clock_sign_is_not_universal(self):
        slopes = self.summary["full_loss_rest1p4ghz_slopes_30_myr"]
        self.assertGreater(slopes["C"]["slope_buoyant_rise_2p5pv"], slopes["C"]["slope_true_age_2p5pv"])
        self.assertLess(slopes["G"]["slope_buoyant_rise_2p5pv"], slopes["G"]["slope_true_age_2p5pv"])

    def test_early_and_late_biases(self):
        stages = self.summary["stage_comparison"]
        self.assertAlmostEqual(stages["early_native_bias_range"][0], 4.366313550508789)
        self.assertAlmostEqual(stages["early_native_bias_range"][1], 5.505699018072774)
        self.assertGreater(stages["latest_native_bias_range"][0], 1)
        self.assertLess(stages["latest_native_bias_range"][1], 3)
        self.assertAlmostEqual(stages["latest_true_age_myr"]["G-HI"], 40, places=2)

    def test_gravity_bias_has_opposite_sign_in_group(self):
        values = self.summary["at_30_myr"]
        for case in ("C-HI", "C-LO"):
            self.assertGreater(values[case]["sigma295_frontal_age_myr"], values[case]["buoyant_age_myr"])
        for case in ("G-HI", "G-LO"):
            self.assertLess(values[case]["sigma295_frontal_age_myr"], values[case]["buoyant_age_myr"])

    def test_area_comparison_holds_gravity_fixed(self):
        for values in self.summary["at_30_myr"].values():
            self.assertGreater(values["sigma295_sky_age_myr"], values["sigma295_frontal_age_myr"])
        replay = self.summary["parent_area_replay_median"]
        self.assertAlmostEqual(replay["frontal"], 0.8304942014794947)
        self.assertAlmostEqual(replay["sky"], 1.0054918120195078)

    def test_observed_sizes_do_not_supply_true_ages(self):
        observed = self.summary["observed_cluster_cavities"]
        self.assertEqual(observed["count"], 45)
        self.assertEqual(observed["projected_centroid_ge_50kpc"], 7)
        self.assertEqual(observed["median_projected_centroid_kpc"], 23)
        self.assertEqual(observed["median_published_buoyant_age_myr"], 42)
        self.assertGreater(min(self.summary["c_hi_50_centroid_range_kpc"]), 100)
        self.assertGreater(min(self.summary["c_lo_50_centroid_range_kpc"]), 50)

    def test_parent_stellar_dispersion_provenance(self):
        self.assertEqual(self.summary["parent_sigma_provenance"], {"measured_parent": 11, "assumed_parent": 13})


if __name__ == "__main__":
    unittest.main()
