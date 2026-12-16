"""Rebuild the fixed-field illustrations without the plotting code or its input table."""
import csv
from collections import defaultdict
from math import log, log10
from pathlib import Path

import pytest


ASSETS = Path(__file__).resolve().parents[1] / "docs/science/assets"
DATA = ASSETS / "radio_composition_effect_2026-12-16"
MYR_S = 365.25 * 86400 * 1e6


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def index(table, *fields):
    result = {tuple(row[name] for name in fields): row for row in table}
    assert len(result) == len(table)
    return result


def rest_luminosity(spectrum):
    # The archived channels are observer frequencies in GHz. Interpolate in log space.
    w = log(1.4 / (1.05 * 0.5)) / log(1.4 / 0.5)
    return spectrum[0.5] ** (1 - w) * spectrum[1.4] ** w


def test_group_reference_already_includes_tracer_weighting():
    spectra = defaultdict(dict)
    for row in rows(ASSETS / "radio_tracer_weight_check_2026-11-23/spectra.csv"):
        if row["loss_model"] == "full_loss":
            spectra[row["arm"]][float(row["frequency_ghz"])] = float(row["luminosity_w_hz"])
    weighted = rest_luminosity(spectra["weighted"])
    control = rest_luminosity(spectra["unit_tracer"])
    assert control / weighted == pytest.approx(4.8200762, rel=1e-7)
    group = [row for row in rows(DATA / "illustrative_points.csv")
             if row["case"] == "G-HI" and row["index"] == "20"]
    assert len(group) == 3
    for row in group:
        assert float(row["illustrative_lnu_w_hz"]) == pytest.approx(weighted, rel=1e-11)


def test_composition_against_spectra_delivery_and_both_lobes():
    spectra = defaultdict(dict)
    for path in (ASSETS / "four_case_selected_age_observables_2026-08-26").glob(
        "*/*/radio_view_luminosity.csv"
    ):
        for row in rows(path):
            if row["view"] == "45deg" and row["loss_model"] == "full_loss":
                band = spectra[row["case"], row["snapshot_index"]]
                frequency = float(row["frequency_ghz"])
                assert frequency not in band
                band[frequency] = float(row["luminosity_w_hz"])

    stock = index([r for r in rows(ASSETS / "lobe_tracer_sweep_2026-12-15/bipolar.csv")
                   if float(r["cut"]) == 0.001], "case", "snapshot_index")
    sides = index(rows(ASSETS / "native_clocks_2026-11-28/side_clocks.csv"),
                  "case", "snapshot_index", "side")
    published = index(rows(DATA / "illustrative_points.csv"), "scenario", "case", "index")
    slopes = index(rows(DATA / "paired_slopes.csv"), "scenario", "environment", "index")
    assert set(stock) == {(case, str(age)) for case in ("C-HI", "C-LO", "G-HI", "G-LO")
                          for age in range(10, 51, 10)} - {("G-HI", "50")}
    assert len(published) == 57 and len(slopes) == 27

    powers = {}
    for key, row in stock.items():
        age = float(row["age_myr"])
        lobes = [sides[*key, side] for side in ("positive_z", "negative_z")]
        powers[key] = {
            "delivered": float(row["delivery_erg"]) / (MYR_S * age),
            "enthalpy_true_age": sum(float(s["enthalpy_2p5pv_erg"]) for s in lobes) / (MYR_S * age),
            "enthalpy_buoyant": sum(float(s["enthalpy_4pv_erg"]) / float(s["buoyant_rise_myr"])
                                     for s in lobes) / MYR_S,
        }

    columns = {"delivered": "q_true_erg_s", "enthalpy_true_age": "q_true_age_2p5pv_erg_s",
               "enthalpy_buoyant": "q_buoyant_rise_4pv_erg_s"}
    for scenario, chi in (("original", 0), ("chi_3p4_fixed_B", 3.4), ("chi_6p8_fixed_B", 6.8)):
        light = {}
        for key in stock:
            point = published[scenario, *key]
            factor = 1 / (1 + chi) if key[0] == "C-LO" else 1
            lnu = rest_luminosity(spectra[key])
            light[key] = lnu * factor * 1e7 * 1.4e9  # nu L_nu in erg/s
            cav = 10**43.91 * (light[key] / 1e40)**0.75  # Cavagnolo et al. (2010), eq. 1
            expected = dict(true_age_myr=float(stock[key]["age_myr"]), radio_factor=factor,
                            original_lnu_w_hz=lnu, illustrative_lnu_w_hz=lnu * factor,
                            nu_lnu_erg_s=light[key], cavagnolo_prediction_erg_s=cav)
            for name, q in powers[key].items():
                expected[columns[name]] = q
                expected[name + "_over_cavagnolo"] = q / cav
            assert {k: float(point[k]) for k in expected} == pytest.approx(expected, rel=1e-11)

        for case, age in stock:
            if not case.endswith("-HI"):
                continue
            hi, lo = (case, age), (case[0] + "-LO", age)
            pair = slopes[scenario, case[0], age]
            for name in columns:
                b = log10(powers[hi][name] / powers[lo][name]) / log10(light[hi] / light[lo])
                assert float(pair[name + "_slope"]) == pytest.approx(b, rel=1e-11)
            reference = slopes["original", case[0], age]
            ratio = float(pair["enthalpy_true_age_slope"]) / float(pair["delivered_slope"])
            assert ratio == pytest.approx(float(reference["enthalpy_true_age_slope"])
                                          / float(reference["delivered_slope"]), rel=1e-11)
