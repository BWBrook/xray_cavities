"""Match a bipolar energy and radio contrast to the two axial pressure jumps."""

import argparse
import csv
import math
from pathlib import Path


ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
HEADS = ASSETS / "axial_head_tracks_2026-12-01/annual_sides.csv"
RADIO = ASSETS / "four_case_scientific_synthesis_2026-08-26/radio_power_inference.csv"
OUT = ASSETS / "cavity_power_radio_bias_2026-12-07/pressure_matches.csv"
SIDES = ("negative_z", "positive_z")


def pressure_mach(row):
    if row["spatially_qualified"] != "True":
        return None
    jump = float(row["pressure_jump"])
    if not math.isfinite(jump) or jump <= 1:
        raise ValueError("Located head has no compressive pressure jump")
    return math.sqrt((4 * jump + 1) / 5)


def matched_rows():
    with HEADS.open() as stream:
        heads = {(r["case"], int(r["index"]), r["side"]): r for r in csv.DictReader(stream)}
    with RADIO.open() as stream:
        radio = {(r["case"], int(r["snapshot_index"])): r for r in csv.DictReader(stream)
                 if r["loss_model"] == "lossless" and r["view"] == "45deg"
                 and float(r["frequency_ghz"]) == 0.15}
    pairs = []
    for case, index in sorted(radio):
        if not case.endswith("-HI"):
            continue
        partner = case.replace("-HI", "-LO")
        entry = {"environment": case.split("-")[0], "index": index}
        rates, recoveries, luminosities = [], [], []
        for name, run in (("hi", case), ("lo", partner)):
            left, right = (heads[run, index, side] for side in SIDES)
            for field in ("age_myr", "cumulative_delivery_erg", "bipolar_2p5pV_erg", "native_sha256"):
                if left[field] != right[field]:
                    raise ValueError(f"{run}/{index}: side receipts differ in {field}")
            age = float(left["age_myr"])
            spectrum = radio[run, index]
            if not math.isclose(age, float(spectrum["actual_time_myr"]), abs_tol=1e-9, rel_tol=0):
                raise ValueError(f"{run}/{index}: radio and native ages differ")
            delivery = float(left["cumulative_delivery_erg"])
            fraction = float(left["bipolar_2p5pV_erg"]) / delivery
            entry[f"{name}_age_myr"] = age
            entry[f"{name}_enthalpy_over_delivery"] = fraction
            rates.append(delivery / age)
            recoveries.append(fraction)
            luminosities.append(float(spectrum["luminosity_w_hz"]))
            for side, head in zip(SIDES, (left, right), strict=True):
                entry[f"{name}_{side}_mach"] = pressure_mach(head)
                entry[f"{name}_{side}_location"] = (
                    "qualified" if head["spatially_qualified"] == "True" else head["track_status"]
                )
        span = math.log10(luminosities[0] / luminosities[1])
        true_power_span = math.log10(rates[0] / rates[1])
        log_recovery_contrast = math.log10(recoveries[0] / recoveries[1])
        entry.update(delta_log10_lnu_lossless=span, delta_log10_true_power=true_power_span,
                     delta_log10_enthalpy_fraction=log_recovery_contrast,
                     true_power_slope=true_power_span / span,
                     enthalpy_true_age_slope=(true_power_span + log_recovery_contrast) / span)
        for side in SIDES:
            hi, lo = (entry[f"{name}_{side}_mach"] for name in ("hi", "lo"))
            entry[f"{side}_mach_hi_minus_lo"] = hi - lo if hi is not None and lo is not None else None
        pairs.append(entry)
    return pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    output = parser.parse_args().output
    rows = matched_rows()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
