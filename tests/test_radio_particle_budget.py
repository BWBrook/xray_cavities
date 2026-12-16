import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from audit_radio_particle_budget import (
    FRI_SOURCES, FRII_SOURCES, build_audit, electron_energy_integral,
    production_parameters, radio_factors,
)


class RadioParticleBudgetTest(unittest.TestCase):
    def test_production_parameters_and_four_receipts(self):
        result = production_parameters()
        p = result["driver_constants"]
        self.assertEqual(p["GMIN"], 500)
        self.assertEqual(p["GMAX"], 100000)
        self.assertEqual(p["S"], 2.2)
        self.assertEqual(p["ETA"], 0.03)
        self.assertEqual(len(result["case_receipts"]), 4)

    def test_published_samples_have_no_common_names(self):
        self.assertEqual(len(set(FRI_SOURCES)), 27)
        self.assertEqual(len(set(FRII_SOURCES)), 37)
        self.assertFalse(set(FRI_SOURCES) & set(FRII_SOURCES))

    def test_energy_integral_against_log_simpson_quadrature(self):
        lo, hi, s, n = 10.0, 1e5, 2.2, 10000
        step = math.log(hi / lo) / n
        values = []
        for i in range(n + 1):
            gamma = lo * math.exp(i * step)
            weight = 1 if i in (0, n) else (4 if i % 2 else 2)
            values.append(weight * (gamma - 1) * gamma ** (1 - s))
        numerical = step * math.fsum(values) / 3
        self.assertAlmostEqual(electron_energy_integral(lo, hi, s), numerical, places=11)

    def test_index_two_limit(self):
        expected = math.log(100) + 1 / 1000 - 1 / 10
        self.assertAlmostEqual(electron_energy_integral(10, 1000, 2), expected)

    def test_lower_cutoff_reduces_radio_normalisation(self):
        rows = build_audit()["gamma_min_sensitivity"]
        self.assertTrue(0.36 < rows[0]["kinetic_energy_luminosity_factor"] < 0.37)
        self.assertTrue(0.63 < rows[1]["kinetic_energy_luminosity_factor"] < 0.64)
        self.assertEqual(rows[2]["kinetic_energy_luminosity_factor"], 1)
        self.assertGreater(rows[3]["kinetic_energy_luminosity_factor"], 1)

    def test_no_missing_pressure_is_identity(self):
        row = radio_factors(0)
        self.assertEqual(row["fixed_B_luminosity_factor"], 1)
        self.assertEqual(row["fixed_eta_unaged_luminosity_factor"], 1)
        self.assertEqual(row["fixed_eta_B_factor"], 1)

    def test_pressure_ratio_is_not_a_luminosity_factor(self):
        row = radio_factors(9)
        self.assertAlmostEqual(row["fixed_B_luminosity_factor"], 0.1)
        self.assertLess(row["fixed_eta_unaged_luminosity_factor"], 0.02)
        self.assertLess(row["fixed_eta_B_factor"], 1)

    def test_reject_invalid_energy_bounds(self):
        for lo, hi in ((0, 100), (100, 100), (1000, 100), (float("nan"), 100)):
            with self.assertRaises(ValueError):
                electron_energy_integral(lo, hi, 2.2)

    def test_reject_invalid_pressure_partitions(self):
        for chi in (-1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                radio_factors(chi)


if __name__ == "__main__":
    unittest.main()
