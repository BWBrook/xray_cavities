"""Keep both reader-facing energy charts and the matched volume chart on the registered rows."""
from collections import Counter
import csv
import math
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
import plot_cavity_brief as brief


def test_same_age_threshold_ranges_with_measured_delivery():
    rows = brief.load_points()
    assert Counter(r["case"] for r in rows) == {"C-HI": 5, "C-LO": 5, "G-HI": 4, "G-LO": 5}
    assert all(0 < r["lower"] < r["primary"] < r["upper"] for r in rows)
    assert all((r["index"] == 30) == ("ambient" in r) for r in rows)
    cluster, = [r for r in rows if r["case"] == "C-LO" and r["index"] == 50]
    assert [cluster[k] for k in ("lower", "primary", "upper")] == pytest.approx(
        [.765066, .986366, 1.126922], abs=1e-6)
    assert {r["case"]: round(100*r["primary"], 1) for r in rows if r["index"] == 30} == {
        "G-HI": 40.4, "G-LO": 66.7, "C-HI": 47.1, "C-LO": 87.1}


def test_paired_counts_do_not_pool_cohorts_or_drop_empty_sides():
    assert brief.counts() == {
        "seed_grow": (19, 31, 22),
        "radial": (26, 34, 12),
        "image_tip": (23, 0, 49),
    }


def test_supplement_radio_tracks_recover_the_side_power_sums():
    def rows(path):
        with (brief.ROOT / "docs/science/assets" / path).open() as stream:
            return list(csv.DictReader(stream))

    sides = rows("native_clocks_2026-11-28/side_clocks.csv")
    reference = {(r["case"], r["index"]): r
                 for r in rows("radio_bias_review_2026-12-07/case_ages.csv")}
    plotted = {(r["case"], r["index"]): r
               for r in rows("supervisor_radio_power_2026-12-16/plotted_points.csv")}
    assert len(plotted) == 19 and set(plotted) == set(reference)
    powers = {}
    for key, point in plotted.items():
        pair = [r for r in sides if (r["case"], r["snapshot_index"]) == key]
        assert len(pair) == 2
        lnu = float(reference[key]["lnu_full_rest1400"])
        assert float(point["full_loss_1p4ghz_lnu_w_hz"]) == pytest.approx(lnu, rel=1e-11)
        assert float(point["nu_lnu_1p4_erg_s"]) == pytest.approx(lnu*1.4e16, rel=1e-11)
        powers[key] = {"slope_true": float(reference[key]["q_true"])}
        for clock in ("true_age", "sound_crossing", "buoyant_rise", "refill"):
            for h in ("2p5pv", "4pv"):
                q = sum(float(r[f"enthalpy_{h}_erg"])/float(r[f"{clock}_myr"]) for r in pair) / 3.15576e13
                assert float(point[f"q_{clock}_{h}_erg_s"]) == pytest.approx(q, rel=1e-11)
                powers[key][f"slope_{clock}_{h}"] = q
    slopes = rows("supervisor_radio_power_2026-12-16/matched_slopes.csv")
    assert len(slopes) == 18
    for row in slopes:
        hi, lo = [(row["environment"]+"-"+p, row["index"]) for p in ("HI", "LO")]
        field = "full_loss_"+row["radio_coordinate"]+"_lnu_w_hz"
        dl = math.log10(float(plotted[hi][field])/float(plotted[lo][field]))
        for label, power in powers[hi].items():
            assert float(row[label]) == pytest.approx(math.log10(power/powers[lo][label])/dl, rel=1e-11)
