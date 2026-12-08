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


if __name__ == "__main__":
    unittest.main()
