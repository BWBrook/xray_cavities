import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from plot_radio_composition_effect import METHODS, SCENARIOS, prepare


class CompositionEffectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.points, cls.slopes = prepare()
        cls.lookup = {(r["scenario"], r["case"], r["index"]): r for r in cls.points}

    def test_retained_epochs_and_three_scenarios(self):
        self.assertEqual(len(self.points), 57)
        self.assertTrue(all(not (r["case"] == "G-HI" and r["index"] == 50) for r in self.points))

    def test_only_c_lo_radio_moves(self):
        for row in self.points:
            factor = SCENARIOS[row["scenario"]] if row["case"] == "C-LO" else 1
            self.assertAlmostEqual(row["illustrative_lnu_w_hz"] / row["original_lnu_w_hz"], factor)

    def test_all_mechanical_powers_unchanged(self):
        for row in self.points:
            old = self.lookup["original", row["case"], row["index"]]
            for _, key, _ in METHODS:
                self.assertEqual(row[key], old[key])

    def test_cavagnolo_prediction_shift(self):
        for row in self.points:
            old = self.lookup["original", row["case"], row["index"]]
            ratio = row["cavagnolo_prediction_erg_s"] / old["cavagnolo_prediction_erg_s"]
            self.assertAlmostEqual(ratio, row["radio_factor"] ** 0.75)

    def test_cluster_30_slopes(self):
        rows = {r["scenario"]: r for r in self.slopes if r["environment"] == "C" and r["index"] == 30}
        self.assertAlmostEqual(rows["original"]["delivered_slope"], 0.9333640085495937)
        self.assertAlmostEqual(rows["chi_3p4_fixed_B"]["delivered_slope"], 0.7193103094818204)
        self.assertAlmostEqual(rows["chi_6p8_fixed_B"]["enthalpy_buoyant_slope"], 0.6483154327288398)

    def test_enthalpy_relative_slope_bias_is_unchanged(self):
        old = {(r["environment"], r["index"]): r for r in self.slopes if r["scenario"] == "original"}
        for row in self.slopes:
            baseline = old[row["environment"], row["index"]]
            self.assertAlmostEqual(row["enthalpy_true_age_slope"] / row["delivered_slope"],
                                   baseline["enthalpy_true_age_slope"] / baseline["delivered_slope"])

    def test_no_claim_that_normalization_discrepancy_vanishes(self):
        row = self.lookup["chi_3p4_fixed_B", "C-LO", 30]
        self.assertAlmostEqual(row["delivered_over_cavagnolo"], 0.13066135817743735)
        self.assertAlmostEqual(row["enthalpy_buoyant_over_cavagnolo"], 0.058021400322298675)

    def test_constant_correction_leaves_within_case_track_slope_unchanged(self):
        for scenario in SCENARIOS:
            lo, hi = self.lookup[scenario, "C-LO", 10], self.lookup[scenario, "C-LO", 50]
            original_lo, original_hi = self.lookup["original", "C-LO", 10], self.lookup["original", "C-LO", 50]
            self.assertAlmostEqual(math.log10(hi["nu_lnu_erg_s"] / lo["nu_lnu_erg_s"]),
                                   math.log10(original_hi["nu_lnu_erg_s"] / original_lo["nu_lnu_erg_s"]))


if __name__ == "__main__":
    unittest.main()
