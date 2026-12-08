import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from plot_radio_literature_overlays import (
    FREQUENCIES, Z, build_tracks, cavagnolo_power, convert_lnu, matched_slopes,
    sample_spectrum, willott_power,
)


class LiteratureConversionsTest(unittest.TestCase):
    def test_cavagnolo_uses_nu_lnu_not_lnu(self):
        lnu = 1e40 / (1.4e9 * 1e7)
        self.assertAlmostEqual(math.log10(cavagnolo_power(lnu)), 43.91, places=12)

    def test_willott_requires_per_steradian_and_converts_watts(self):
        isotropic = 4 * math.pi * 1e28
        self.assertAlmostEqual(willott_power(isotropic, 1) / 3e45, 1, places=13)
        self.assertAlmostEqual(willott_power(isotropic, 10) / willott_power(isotropic, 1), 10 ** 1.5)
        self.assertAlmostEqual(willott_power(isotropic, 20) / willott_power(isotropic, 1), 20 ** 1.5)

    def test_power_law_interpolation_and_explicit_151mhz_extension(self):
        alpha = 0.73
        spectrum = {f: 1e26 * (f * (1 + Z)) ** (-alpha) for f in FREQUENCIES}
        for target in (151e6, 327e6, 1.4e9):
            actual = sample_spectrum(spectrum, target, allow_low_extrapolation=target == 151e6)
            self.assertAlmostEqual(actual / (1e26 * (target / 1e9) ** (-alpha)), 1, places=13)
        with self.assertRaises(ValueError):
            sample_spectrum(spectrum, 151e6)
        with self.assertRaises(ValueError):
            sample_spectrum(spectrum, 100e6, allow_low_extrapolation=True)
        with self.assertRaises(ValueError):
            sample_spectrum(spectrum, 100e9)

    def test_common_frequency_conversion_preserves_slopes(self):
        low, high, alpha = 1e25, 1e27, 0.8
        low_151 = convert_lnu(low, 1.4e9, 151e6, alpha)
        high_151 = convert_lnu(high, 1.4e9, 151e6, alpha)
        self.assertAlmostEqual(math.log10(high_151 / low_151), 2)
        self.assertAlmostEqual(math.log10(willott_power(high_151, 10) / willott_power(low_151, 10)) / 2,
                               6 / 7)
        self.assertAlmostEqual(math.log10(cavagnolo_power(high) / cavagnolo_power(low)) / 2, 0.75)

    def test_nonpositive_and_nonfinite_luminosities_fail(self):
        for value in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                cavagnolo_power(value)
            with self.assertRaises(ValueError):
                willott_power(value, 10)


class MatchedArchiveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tracks, cls.coverage, _ = build_tracks()

    def test_exact_coverage_and_excluded_endpoint(self):
        self.assertEqual(len(self.tracks), 19)
        self.assertEqual(sum(row["raw_rows"] for row in self.coverage.values()), 600)
        for case, row in self.coverage.items():
            self.assertEqual(row["raw_snapshot_indices"], [10, 20, 30, 40, 50])
            self.assertEqual(row["retained_snapshot_indices"], [10, 20, 30, 40] if case == "G-HI"
                             else [10, 20, 30, 40, 50])

    def test_full_loss_really_differs_from_lossless(self):
        self.assertTrue(all(row["full_loss_1p4ghz_lnu_w_hz"] != row["lossless_1p4ghz_lnu_w_hz"]
                            for row in self.tracks))

    def test_enthalpy_convention_changes_intercept_not_pair_slope(self):
        rows = matched_slopes(self.tracks)
        self.assertEqual(len(rows), 18)
        for row in rows:
            for method in ("true_age", "sound_crossing", "buoyant_rise", "refill"):
                self.assertAlmostEqual(row["slope_{}_2p5pv".format(method)],
                                       row["slope_{}_4pv".format(method)], places=12)


if __name__ == "__main__":
    unittest.main()
