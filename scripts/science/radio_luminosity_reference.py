"""Match the SG13 lossless reference and archived PRAiSE2 spectra to native ages."""

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
OUTPUT = ASSETS / "radio_luminosity_reference_2026-12-07"
CLOCK = ASSETS / "native_clocks_2026-11-28"
RADIO = ASSETS / "four_case_selected_age_observables_2026-08-26"
RADIO_CASES = {
    "C-HI": "completed_radio_pair_1/C-HI",
    "C-LO": "completed_radio_final/C-LO",
    "G-HI": "completed_radio_pair_1/G-HI",
    "G-LO": "completed_pair_2/G-LO-radio",
}
PRAISE_SHA = "eeee367581829b4dd779992c6b582a1676b796fc792b0bb70b8e9c13ee193895"
MYR_S = 31557600e6
S = 2.2
Z = 0.05
GAMMA = 5.0 / 3.0
AXIAL_RATIO = 2.3
FREQUENCIES = (0.15, 0.5, 1.4, 4.5, 15.0)
VIEWS = ("0deg", "45deg", "90deg")
LOSSES = ("lossless", "full_loss")


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write_rows(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def density_fit(profile, lower, upper):
    radius, density = np.array(profile).T
    if not (radius[0] <= lower < upper <= radius[-1]) or not np.all(np.diff(radius) > 0):
        raise ValueError("Fit must be supported by an ordered native density profile")
    x = np.linspace(math.log(lower / 100), math.log(upper / 100), 256)
    log_density = np.interp(x, np.log(radius / 100), np.log(density))
    slope, intercept = np.polyfit(x, log_density, 1)
    deviation = np.max(np.abs(np.expm1(intercept + slope * x - log_density)))
    return dict(lower_kpc=lower, upper_kpc=upper, beta=-slope, rho100_code=np.exp(intercept),
                max_fractional_residual=deviation)


def pressure_factor(beta, gamma_lobe=GAMMA):
    """SG13 Appendix A1 and A3, with external gamma=5/3 and one common shape."""
    shape2 = AXIAL_RATIO**2
    c1_to_5_minus_beta = (
        shape2**2 * (GAMMA + 1) * (gamma_lobe - 1) * (5 - beta)**3
        / (18 * math.pi * (9 * (gamma_lobe + (gamma_lobe - 1) * shape2 / 2) - 4 - beta))
    )
    return 18 * c1_to_5_minus_beta**(2 / 3) / ((GAMMA + 1) * (5 - beta)**2 * shape2)


def luminosity_scale(size, power, fit, gamma_lobe=GAMMA):
    """Equation 4 in common density, size and power units; one final anchor for all runs."""
    beta = fit["beta"]
    a = (S + 5) / 12
    return ((pressure_factor(beta, gamma_lobe) / (gamma_lobe - 1))**(3*a)
            * (fit["rho100_code"] * (power / 1e44)**2)**a
            * (size / 100)**(3 - (4 + beta)*a))


def radio_at_ages(folder, case, ages):
    metadata = json.loads((folder / "g_lo_snapshot_radio_metadata.json").read_text())
    if not (metadata["case"] == case and metadata["praise2"]["source_sha256"] == PRAISE_SHA
            and metadata["primary_integrated_view_deg"] == 45 and metadata["loss_models"] == list(LOSSES)
            and metadata["frequencies_ghz"] == list(FREQUENCIES)):
        raise ValueError(f"Unmatched radio prescription for {case}")
    views = read_rows(folder / "radio_view_luminosity.csv")
    primary = read_rows(folder / "radio_luminosity_timeseries.csv")
    if primary != [r for r in views if r["view"] == "45deg"]:
        raise ValueError(f"Mismatch in the archived 45-degree primary table for {case}")
    spectra = defaultdict(dict)
    for row in views:
        index = int(row["snapshot_index"])
        if index not in ages:
            continue
        k = (row["view"], row["loss_model"], float(row["frequency_ghz"]))
        lum = float(row["luminosity_w_hz"])
        if (row["case"] != case or float(row["fluid_time_myr"]) != ages[index]
                or k in spectra[index] or not math.isfinite(lum) or lum <= 0):
            raise ValueError(f"Invalid matched radio point for {case}/{index}/{k}")
        spectra[index][k] = lum
    expected = {(v, m, f) for v in VIEWS for m in LOSSES for f in FREQUENCIES}
    if set(spectra) != set(ages) or any(set(s) != expected for s in spectra.values()):
        raise ValueError(f"Incomplete frequency, loss or orientation coverage for {case}")
    return spectra


def rest_luminosity(spectrum, loss, rest_ghz):
    emitted = np.array(FREQUENCIES) * (1 + Z)
    if not emitted[0] <= rest_ghz <= emitted[-1]:
        raise ValueError("Rest-frame frequency requires extrapolation")
    lum = [spectrum["45deg", loss, f] for f in FREQUENCIES]
    return np.exp(np.interp(math.log(rest_ghz), np.log(emitted), np.log(lum)))


def build(output):
    tip_path = ASSETS / "axial_head_tracks_2026-12-01/whole_lobe_tip_faces.csv"
    stock_path = ASSETS / "four_case_energy_partition_2026-11-26/snapshots.csv"
    paths = [tip_path, stock_path, CLOCK / "initial_atmospheres.csv", CLOCK / "side_clocks.csv"]
    tips = {(r["case"], int(r["index"])): r for r in read_rows(tip_path)}
    stocks = {(r["case"], int(r["snapshot_index"])): r for r in read_rows(stock_path)}
    profiles = defaultdict(list)
    for r in read_rows(CLOCK / "initial_atmospheres.csv"):
        profiles[r["environment"]].append((float(r["radius_kpc"]), float(r["density_code"])))
    sides = defaultdict(dict)
    for r in read_rows(CLOCK / "side_clocks.csv"):
        sides[r["case"], int(r["snapshot_index"])][r["side"]] = r
    expected = {(case, i) for case in RADIO_CASES for i in (10, 20, 30, 40, 50)
                if (case, i) != ("G-HI", 50)}
    if set(sides) != expected:
        raise ValueError("Native clock geometry does not match the 19 selected case-ages")
    results, fits, orientation = [], [], []
    for case, subdir in RADIO_CASES.items():
        folder = RADIO / subdir
        paths.extend(folder / n for n in ("g_lo_snapshot_radio_metadata.json",
                                           "radio_view_luminosity.csv", "radio_luminosity_timeseries.csv"))
        ages = {i: float(stocks[case, i]["actual_age_myr"]) for c, i in sorted(expected) if c == case}
        radio = radio_at_ages(folder, case, ages)
        profile = profiles[case[0]]
        broad = density_fit(profile, 35, 220)
        for i, age in ages.items():
            stock = stocks[case, i]
            tip = tips[case, i]
            pair = sides[case, i]
            if (set(pair) != {"negative_z", "positive_z"} or tip["native_sha256"] != stock["current_h5_sha256"]
                    or float(tip["age_myr"]) != age or any(float(s["true_age_myr"]) != age for s in pair.values())):
                raise ValueError(f"Unmatched size, energy or pressure epoch for {case}/{i}")
            size = float(tip["negative_z_kpc"]) + float(tip["positive_z_kpc"])
            head = size / 2
            local = density_fit(profile, head/2, head)
            for method, fit in (("common_head_range", broad), ("outer_half_of_lobe", local)):
                fits.append(dict(case=case, index=i, method=method, **fit))
            volume = sum(float(s["volume_kpc3"]) for s in pair.values())
            cross_section = sum(float(s["axial_max_section_kpc2"]) for s in pair.values()) / 2
            shape = head / (2 * math.sqrt(cross_section / math.pi))
            q = float(stock["cumulative_net_gas_delivery_erg"]) / (age * MYR_S)
            q_label = float(stock["labelled_input_erg"]) / (age * MYR_S)
            primary = luminosity_scale(size, q, broad)
            clearance = float(stock["cocoon_clearance_kpc"])
            row = dict(case=case, index=i, actual_age_myr=age,
                       frequency_hz=150000000, emitted_frequency_hz=157500000,
                       eq4_relative_lnu=primary,
                       eq4_outer_half_fit_relative_lnu=luminosity_scale(size, q, local),
                       eq4_relativistic_lobe_relative_lnu=luminosity_scale(size, q, broad, 4/3),
                       eq4_nominal_power_relative_lnu=luminosity_scale(size, q_label, broad),
                       measured_volume_hybrid_relative_lnu=primary*volume/size**3,
                       mean_delivered_power_erg_s=q, nominal_power_erg_s=q_label,
                       bipolar_axial_size_kpc=size, mean_lobe_length_over_width=shape,
                       native_volume_over_size_cubed=volume/size**3,
                       face_clearance_kpc=clearance, inside_outer_50kpc=clearance < 50,
                       lobe_contacts_domain=stock["cocoon_contacts_domain"], native_sha256=tip["native_sha256"])
            for loss in LOSSES:
                for f, field in ((0.15, "lnu_w_hz"), (1.4, "1p4ghz_lnu_w_hz")):
                    vals = [radio[i][v, loss, f] for v in VIEWS]
                    row[f"praise2_{loss}_{field}"] = vals[1]
                    orientation.append(dict(case=case, index=i, loss_model=loss, frequency_ghz=f,
                                            lnu_0deg_w_hz=vals[0], lnu_45deg_w_hz=vals[1],
                                            lnu_90deg_w_hz=vals[2], max_over_min=max(vals)/min(vals)))
                for f, field in ((1.4, "rest1p4ghz"), (0.327, "rest327mhz")):
                    row[f"praise2_{loss}_{field}_lnu_w_hz"] = rest_luminosity(radio[i], loss, f)
            results.append(row)
    columns = [c for c in results[0] if c.endswith("relative_lnu")]
    anchor = next(r.copy() for r in results if (r["case"], r["index"]) == ("C-LO", 10))
    for row in results:
        for col in columns:
            row[col] /= anchor[col]
    output.mkdir(parents=True, exist_ok=True)
    write_rows(output / "luminosities.csv", results)
    write_rows(output / "atmosphere_fits.csv", fits)
    write_rows(output / "radio_orientations.csv", orientation)
    write_rows(output / "input_hashes.csv", [
        {"path_relative_to_assets": str(p.relative_to(ASSETS)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        for p in paths
    ])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    build(parser.parse_args().output)
