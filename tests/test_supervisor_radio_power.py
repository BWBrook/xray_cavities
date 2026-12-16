import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from plot_supervisor_radio_power import prepare


class RadioPowerExplanationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.points, cls.slopes, cls.pressures = prepare()
        cls.lookup = {(r["case"], r["index"]): r for r in cls.points}

    def test_no_boundary_contact_endpoint(self):
        self.assertEqual(len(self.points), 19)
        self.assertNotIn(("G-HI", 50), self.lookup)

    def test_full_loss_radio_units(self):
        for row in self.points:
            self.assertTrue(math.isclose(row["nu_lnu_1p4_erg_s"] / row["full_loss_1p4ghz_lnu_w_hz"], 1.4e16, rel_tol=1e-12))
            self.assertNotEqual(row["full_loss_1p4ghz_lnu_w_hz"], row["lossless_1p4ghz_lnu_w_hz"])

    def test_primary_fraction_matches_independent_tracer_read(self):
        for row in self.points:
            self.assertTrue(math.isclose(row["true_age_recovery_cut_primary"], row["recovered_true_age"], rel_tol=1e-10))

    def test_c_lo_50_threshold_effect(self):
        row = self.lookup["C-LO", 50]
        self.assertAlmostEqual(row["true_age_recovery_cut_loose"], 1.127, places=3)
        self.assertAlmostEqual(row["true_age_recovery_cut_primary"], 0.986, places=3)
        self.assertAlmostEqual(row["true_age_recovery_cut_strict"], 0.765, places=3)

    def test_strict_cut_does_not_increase_enthalpy(self):
        for row in self.points:
            self.assertGreater(row["true_age_recovery_cut_loose"], row["true_age_recovery_cut_primary"])
            self.assertGreater(row["true_age_recovery_cut_primary"], row["true_age_recovery_cut_strict"])

    def test_clock_only_compounds_primary_energy_shortfall(self):
        for row in self.points:
            for method in ("sound_crossing", "buoyant_rise", "refill"):
                self.assertLess(row["recovered_" + method], row["recovered_true_age"])

    def test_30_myr_pair_slopes(self):
        rows = {r["environment"]: r for r in self.slopes if r["index"] == 30 and r["radio_coordinate"] == "1p4ghz"}
        self.assertAlmostEqual(rows["C"]["slope_true"], 0.9333640085495937)
        self.assertAlmostEqual(rows["C"]["slope_true_age_2p5pv"], 0.8099415413323294)
        self.assertAlmostEqual(rows["G"]["slope_buoyant_rise_2p5pv"], 0.6935412817435662)

    def test_pressure_experiment_is_separate_from_volume(self):
        self.assertTrue(0.09 < self.pressures["G-HI"][0] < 0.11)
        self.assertTrue(0.14 < self.pressures["G-HI"][1] < 0.16)
        self.assertTrue(0.95 < self.pressures["C-LO"][0] < 1)
        self.assertTrue(1 < self.pressures["C-LO"][1] < 1.06)


if __name__ == "__main__":
    unittest.main()
