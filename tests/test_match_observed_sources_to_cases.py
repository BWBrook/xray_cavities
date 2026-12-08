import json
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from match_observed_sources_to_cases import (
    CATALOGUE, INPUTS, counts, environment, expansion, luminosity_distance,
    mass_from_lx, measurements, nearest, power_class, radio_lnu_from_flux,
)
from radio_luminosity_reference import read_rows


class ProxyFormulaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(INPUTS.read_text())

    def test_luminosity_distance_and_low_redshift_limit(self):
        self.assertEqual(luminosity_distance(0), 0)
        self.assertAlmostEqual(luminosity_distance(0.1), 460.2999363904782, places=7)
        self.assertAlmostEqual(luminosity_distance(1e-7) / (299792.458 / 70 * 1e-7), 1, places=6)

    def test_invalid_physical_inputs_rejected(self):
        for z in (-0.1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                expansion(z)
        for luminosity in (0, -1, float("nan")):
            with self.assertRaises(ValueError):
                mass_from_lx(luminosity, 0.1)

    def test_mass_relation_pivot_and_redshift_scaling(self):
        self.assertAlmostEqual(mass_from_lx(1e44 * 10 ** 0.274, 0) / 3e14, 1, places=14)
        self.assertAlmostEqual(mass_from_lx(1e44, 0.3) / mass_from_lx(1e44, 0),
                               expansion(0.3) ** (-7 / (3 * 1.64)), places=14)

    def test_radio_flux_units_and_quadratic_distance(self):
        a = radio_lnu_from_flux(1, 0.1, 0.8)
        b = radio_lnu_from_flux(2, 0.1, 0.8)
        self.assertAlmostEqual(b / a, 2, places=14)
        expected = 4 * math.pi * (luminosity_distance(0.1) * 3.085677581491367e24) ** 2 * 1e-30 * 1.1 ** -0.2
        self.assertAlmostEqual(a / expected, 1, places=14)

    def test_matching_is_logarithmic_and_bipolar(self):
        self.assertEqual(power_class(1.9e44, self.config), "LO")
        self.assertEqual(power_class(2.1e44, self.config), "HI")
        self.assertEqual(environment(1.9e13 * 0.7, self.config), "G")
        self.assertEqual(environment(2e14 * 0.7, self.config), "C")
        self.assertEqual(nearest(1e44, {"LO": 2e43, "HI": 2e45}), "LO")


class SourceMatchingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(INPUTS.read_text())
        cls.rows, cls.mass_trials, cls.radio_trials = measurements(cls.config)
        cls.lookup = {row["source"]: row for row in cls.rows}

    def test_complete_unique_source_cohort(self):
        self.assertEqual(len(self.rows), 44)
        self.assertEqual(sum(row["parent_member"] for row in self.rows), 24)
        self.assertEqual(sum(row["source"] == "M84" for row in self.rows), 1)
        self.assertEqual(sum(row["xray_input_status"] == "catalogue_direct" for row in self.rows), 32)
        self.assertEqual(sum(row["xray_input_status"] == "catalogue_parent" for row in self.rows), 4)

    def test_unconfirmed_xray_units_never_become_preferred_masses(self):
        missing = [row for row in self.rows if row["xray_input_status"] == "conditional_unit_and_aperture"]
        self.assertEqual(len(missing), 8)
        for row in missing:
            self.assertEqual(row["m500_rexcess_msun"], "")
            self.assertEqual(row["closest_case_cavagnolo"], "")
            self.assertGreater(row["conditional_m500_max_msun"], row["conditional_m500_min_msun"])
            self.assertTrue(row["conditional_cases_cavagnolo"])
        self.assertEqual({row["lx_unit_assumption"] for row in self.mass_trials
                          if row["input_status"] == "conditional_unit_and_aperture"}, {1e39, 1e40})

    def test_m84_uses_c10_radio_update_once(self):
        row = self.lookup["M84"]
        self.assertEqual(row["p1400_nu_lnu_erg_s"], 3.47e39)
        self.assertAlmostEqual(row["lnu1400_w_hz"] * 1e7 * 1.4e9 / 3.47e39, 1, places=14)
        self.assertTrue(row["halo_association"].startswith("Virgo"))

    def test_shared_halos_are_not_galaxy_corona_masses(self):
        virgo = [self.lookup[source] for source in ("M84", "M87", "NGC 4472", "NGC 4552")]
        self.assertEqual(len({row["mcxc_id"] for row in virgo}), 1)
        self.assertEqual(sum(bool(row["halo_association"]) for row in virgo), 3)
        self.assertIn("Leo II", self.lookup["NGC 3608"]["halo_association"])

    def test_measured_low_frequency_preferred_when_present(self):
        self.assertEqual(sum(row["willott_reference_frequency_hz"] < 1.4e9 for row in self.rows), 40)
        self.assertEqual(self.lookup["MS 0735.6+7421"]["willott_reference_frequency_hz"], 327e6)
        self.assertEqual(self.lookup["NGC 1600"]["willott_reference_frequency_hz"], 1.4e9)
        self.assertGreater(self.lookup["MKW 3S"]["q_willott_f10_erg_s"],
                           self.lookup["MKW 3S"]["q_willott_from1p4_f10_erg_s"])

    def test_radio_upper_limit_kept_separate_from_low_frequency_detection(self):
        row = self.lookup["NGC 3608"]
        self.assertTrue(row["radio_upper_limit"])
        self.assertFalse(row["willott_is_upper_limit"])

    def test_willott_normalisation_scaling(self):
        for row in self.rows:
            self.assertAlmostEqual(row["q_willott_f20_erg_s"] / row["q_willott_f10_erg_s"], 2 ** 1.5, places=13)
            self.assertAlmostEqual(row["q_willott_f10_erg_s"] / row["q_willott_f1_erg_s"], 10 ** 1.5, places=13)

    def test_low_frequency_band_endpoints_are_scenarios(self):
        trials = [row for row in self.radio_trials if row["source"] == "NGC 193"]
        self.assertEqual({row["reference_frequency_hz"] for row in trials}, {200e6, 300e6, 400e6})
        self.assertEqual(len(trials), 27)

    def test_mass_relation_reproduces_typical_mcxc_values(self):
        for source in ("A133", "A1795", "HCG 62", "NGC 5044"):
            row = self.lookup[source]
            self.assertAlmostEqual(row["m500_rexcess_msun"] / row["mcxc_catalogue_m500_msun"], 1, delta=1e-4)

    def test_catalogue_bindings_are_unique_and_complete(self):
        catalogue = read_rows(CATALOGUE)
        self.assertEqual(len(catalogue), len({row["name"] for row in catalogue}))
        self.assertEqual({row["mcxc_id"] for row in self.rows if row["mcxc_id"]}, {row["name"] for row in catalogue})

    def test_counts_partition_all_objects_without_promoting_conditional_masses(self):
        for method in ("cavagnolo", "willott_f1", "willott_f10", "willott_f20", "willott_from1p4_f10"):
            selected = [row for row in counts(self.rows) if row["cohort"] == "all" and row["method"] == method]
            self.assertEqual(sum(row["sources"] for row in selected), 44)
            self.assertEqual(sum(row["sources"] for row in selected if row["closest_case"] == "unassigned_mass"), 8)


if __name__ == "__main__":
    unittest.main()
