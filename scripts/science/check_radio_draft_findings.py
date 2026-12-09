"""Reconstruct the source matches and matched radio powers for the revised article."""

import argparse
import csv
import gzip
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median
from urllib.request import urlopen

from scipy.integrate import quad


ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
SOURCE = ASSETS / "source_simulation_matching_2026-12-08"
GRAVITY = ASSETS / "buoyant_gravity_bias_2026-12-08"
OUTPUT = ASSETS / "draft_revision_2026-12-09/radio"
SPECTRA = ASSETS / "four_case_selected_age_observables_2026-08-26"
KPC_CM = 3.085677581491367e21
MYR_S = 31557600000000.0
CLOCKS = ("native_frontal", "sigma295_frontal", "native_sky", "sigma295_sky")
WILLOTT_F = (1, 5, 10, 15, 20)
SHIFTS = (0, 0.5, 1, 1.5, 2)
POWER_DIVIDER = 2e44


def rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def write_table(path, table):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)


def write_json(path, result):
    path.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")


def cavagnolo(l1400):
    radio = 1.4e9 * 1e7 * l1400
    return 10 ** (42 + 1.91 + 0.75 * math.log10(radio / 1e40))


def willott(l151, factor):
    return 3e45 * factor**1.5 * (l151 / (4 * math.pi * 1e28)) ** (6 / 7)


def expansion(z):
    return math.sqrt(0.3 * (1 + z) ** 3 + 0.7)


def rest_lnu(flux_jy, z, alpha):
    distance_mpc = 299792.458 / 70 * (1 + z) * quad(lambda x: 1 / expansion(x), 0, z)[0]
    return 4 * math.pi * (distance_mpc * 1000 * KPC_CM) ** 2 * flux_jy * 1e-30 * (1 + z) ** (alpha - 1)


def calibrated_sources(inputs, catalogue, cavity_data):
    b08 = {r[0]: dict(zip(inputs["b08_columns"], r, strict=True)) for r in inputs["b08"]}
    c10 = {r[0]: dict(zip(inputs["c10_columns"], r, strict=True)) for r in inputs["c10"]}
    pcav = {r["source"]: r["pcav_1e42_erg_s"] * 1e42 for r in cavity_data["c10_new_sources"]}
    if b08.keys() & c10.keys() != {"M84"}:
        raise ValueError("Expected exactly one duplicate across the two published samples")
    anchors = inputs["halo_reference_mass_msun"]
    divider = inputs["assumed_m500_to_reference_halo_mass"] * math.sqrt(anchors["C"] * anchors["G"])
    result = []
    for name in sorted(b08.keys() | c10.keys()):
        if name in c10:
            data = c10[name]
            l1400 = data["p1400_1e39erg_s"] * 1e32 / 1.4e9
            low_power = inputs["c10_p200_400_nu_lnu_1e39erg_s"].get(name)
            if low_power is None:
                low_mhz, low_lnu = 1400, l1400
            else:
                low_mhz, low_lnu = 300, low_power * 1e32 / 3e8
        else:
            data = b08[name]
            alpha, z = data["alpha"], data["redshift"]
            low_mhz = 327
            low_lnu = rest_lnu(data["total_s327_jy"], z, alpha)
            flux = data["total_s1400_jy"]
            l1400 = rest_lnu(flux, z, alpha) if flux is not None else low_lnu * (1400 / 327) ** -alpha
        halo_id = data["mcxc_id"]
        association = "direct"
        if not halo_id:
            parent = inputs["parent_halo_bindings"].get(name)
            halo_id = parent[0] if parent else ""
            association = "shared" if parent else "unassigned"
        mass, environment = None, ""
        if halo_id:
            halo = catalogue[halo_id]
            scaled_lx = float(halo["lx_500"]) / 1e44 / expansion(float(halo["redshift"])) ** (7 / 3)
            mass = 3e14 * (scaled_lx / 10**0.274) ** (1 / 1.64)
            environment = "C" if mass > divider else "G"
        l151 = low_lnu * (151 / low_mhz) ** -0.8
        cav = cavagnolo(l1400)
        result.append(dict(source=name, mcxc_id=halo_id, association=association,
                           mass_msun=mass, environment=environment, l1400_w_hz=l1400,
                           l151_w_hz=l151, cavagnolo_erg_s=cav,
                           willott_f10_erg_s=willott(l151, 10), published_pcav_erg_s=pcav.get(name)))
    return result, divider


def sample_luminosities(paths):
    spectra = defaultdict(dict)
    for path in paths:
        for r in rows(path):
            if r["loss_model"] == "full_loss" and r["view"] == "45deg":
                key = r["case"], int(r["snapshot_index"])
                freq = float(r["frequency_ghz"])
                if freq in spectra[key]:
                    raise ValueError(f"Duplicate spectrum entry {key}, {freq}")
                spectra[key][freq] = float(r["luminosity_w_hz"])
    result = {}
    for key, spectrum in spectra.items():
        def sample(rest_ghz, obs_left, obs_right):
            exponent = math.log(spectrum[obs_right] / spectrum[obs_left]) / math.log(obs_right / obs_left)
            return spectrum[obs_left] * (rest_ghz / (1.05 * obs_left)) ** exponent

        result[key] = sample(1.4, 0.5, 1.4), sample(0.151, 0.15, 0.5)
    return result


def simulation_epochs(paths):
    luminosities = sample_luminosities(paths["spectra"])
    stocks = {(r["case"], int(r["snapshot_index"])): r for r in rows(paths["stocks"])}
    sky = {(r["case"], int(r["index"]), r["side"]): float(r["sky_area_0deg_kpc2"])
           for r in rows(paths["areas"])}
    by_epoch = defaultdict(list)
    for side in rows(paths["sides"]):
        by_epoch[side["case"], int(side["snapshot_index"])].append(side)
    result = []
    for (case, index), sides in sorted(by_epoch.items()):
        if {s["side"] for s in sides} != {"negative_z", "positive_z"} or len(sides) != 2:
            raise ValueError(f"Missing or duplicated side in {case}/{index}")
        stock = stocks[case, index]
        age = float(stock["actual_age_myr"]) * MYR_S
        qtrue = float(stock["cumulative_net_gas_delivery_erg"]) / age
        h = sum(float(s["enthalpy_2p5pv_erg"]) for s in sides)
        if not math.isclose(h, float(stock["native_lobe_2p5pV_erg"]), rel_tol=1e-10):
            raise ValueError(f"Side enthalpies disagree with native stock in {case}/{index}")
        power = dict.fromkeys(CLOCKS, 0.0)
        for side in sides:
            radius = float(side["centroid_radius_kpc"]) * KPC_CM
            volume = float(side["volume_kpc3"]) * KPC_CM**3
            g = float(side["gravity_cm_s2"])
            frontal = float(side["axial_max_section_kpc2"])
            sky_area = sky[case, index, side["side"]]
            for method in CLOCKS:
                area = sky_area if method.endswith("_sky") else frontal
                gravity = 2 * (295e5) ** 2 / radius if method.startswith("sigma") else g
                time = radius * math.sqrt(0.75 * area * KPC_CM**2 / (2 * gravity * volume))
                power[method] += float(side["enthalpy_2p5pv_erg"]) / time
        l1400, l151 = luminosities[case, index]
        qcav, qw = cavagnolo(l1400), willott(l151, 10)
        q4 = power["native_frontal"] * 4 / 2.5
        result.append(dict(case=case, index=index, full_loss_l1400_w_hz=l1400, full_loss_l151_w_hz=l151,
                           true_power=qtrue, enthalpy_over_true_age=h / age, **power,
                           native_4pv_buoyant=q4, cavagnolo_erg_s=qcav, willott_f10_erg_s=qw,
                           true_minus_cavagnolo_dex=math.log10(qtrue / qcav),
                           buoyant2p5_minus_cavagnolo_dex=math.log10(power["native_frontal"] / qcav),
                           buoyant4_minus_cavagnolo_dex=math.log10(q4 / qcav),
                           buoyant4_minus_true_dex=math.log10(q4 / qtrue),
                           cavagnolo_class="HI" if qcav > POWER_DIVIDER else "LO",
                           willott_f10_class="HI" if qw > POWER_DIVIDER else "LO"))
    return result


def slope_rows(epochs):
    by_case = {(r["case"], r["index"]): r for r in epochs}
    result = []
    for (case, index), high in by_case.items():
        if not case.endswith("HI"):
            continue
        env = case[0]
        low = by_case[env + "-LO", index]
        dl = math.log10(high["full_loss_l1400_w_hz"] / low["full_loss_l1400_w_hz"])
        fields = ("true_power", "enthalpy_over_true_age", *CLOCKS)
        slopes = {m: math.log10(high[m] / low[m]) / dl for m in fields}
        result.append(dict(environment=env, index=index, delta_log_l1400=dl, **slopes))
    return result


def summarise(sources, epochs, slopes, divider):
    linked = [r for r in sources if r["mcxc_id"]]
    cluster = [r for r in linked if r["environment"] == "C"]
    direct = [r for r in sources if r["association"] == "direct"]
    case_luminosity = defaultdict(list)
    for r in epochs:
        case_luminosity[r["case"]].append(math.log10(r["full_loss_l1400_w_hz"]))
    dividers = {env: (mean(case_luminosity[env + "-LO"]) + mean(case_luminosity[env + "-HI"])) / 2
                for env in ("C", "G")}
    observed = []
    for source in linked:
        name, lobs = source["source"], math.log10(source["l1400_w_hz"])
        env = source["environment"]
        assignments = {f"track_down_{shift:g}_dex": env + ("-HI" if lobs >= dividers[env] - shift else "-LO")
                       for shift in SHIFTS}
        minimum = min(case_luminosity[env + "-LO"] + case_luminosity[env + "-HI"])
        observed.append(dict(source=name, below_all_at_its_mass=lobs < minimum, **assignments))
    proxy_difference = [math.log10(r["cavagnolo_erg_s"] / r["willott_f10_erg_s"]) for r in linked]
    switches = sorted(10 * (POWER_DIVIDER / r["willott_f10_erg_s"]) ** (2 / 3) for r in cluster)
    cavagnolo_high = sum(r["cavagnolo_erg_s"] >= POWER_DIVIDER for r in cluster)
    counts = {
        "mass_label_by_source": dict(Counter(r["environment"] for r in linked)),
        "direct_only_mass_label": dict(Counter(r["environment"] for r in direct)),
        "by_association": dict(Counter(r["association"] for r in sources)),
        "cluster_low_cavagnolo": len(cluster) - cavagnolo_high,
        "cluster_low_willott_by_f": {f: sum(willott(r["l151_w_hz"], f) < POWER_DIVIDER for r in cluster)
                                      for f in WILLOTT_F},
        "cluster_low_downshifted_sim_radio_dex": {shift: sum(r[f"track_down_{shift:g}_dex"] == "C-LO" for r in observed)
                                                   for shift in SHIFTS},
        "below_all_same_environment_tracks": sum(r["below_all_at_its_mass"] for r in observed),
        "sample_with_pcav_and_mass": dict(Counter(r["environment"] + ("-LO" if r["published_pcav_erg_s"] < POWER_DIVIDER else "-HI")
                                                  for r in linked if r["published_pcav_erg_s"] is not None)),
    }
    keys = ("true_minus_cavagnolo_dex", "buoyant2p5_minus_cavagnolo_dex", "buoyant4_minus_cavagnolo_dex",
            "buoyant4_minus_true_dex")

    def bounds(values):
        return [min(values), max(values)]

    res = dict(mass_divider_msun=divider, power_divider_erg_s=POWER_DIVIDER, counts=counts,
               spectrum="Full-loss 45-degree spectra at rest 1.4 GHz (interpolated) and 151 MHz (extrapolated from 157.5 MHz).",
               power_units="erg/s; epoch powers use the two side enthalpies divided by their own clock ages.",
               sign="Residuals are log10(measured or estimated power / fitted power). Clock-only changes compare H/t_buoyant to H/t_true.",
               rule_for_direct_radio_match="Midpoint in log luminosity between the two same-environment case means in log rest 1.4-GHz luminosity.",
               luminosity_dividers_w_hz={env: 10**val for env, val in dividers.items()},
               cavagnolo_minus_willott_f10_dex=dict(min=min(proxy_difference), median=median(proxy_difference), max=max(proxy_difference)),
               f_equal_median_log_power_ratio=10 * 10 ** (median(proxy_difference) / 1.5),
               f_interval_for_same_cluster_low_count=[switches[cavagnolo_high - 1], switches[cavagnolo_high]],
               simulation_label_disagreements={
                   method: [f"{r['case']}/{r['index']}" for r in epochs if r[method] != r["case"].split("-")[1]]
                   for method in ("cavagnolo_class", "willott_f10_class")},
               paired_cavagnolo_residuals={k: bounds([r[k] for r in epochs]) for k in keys},
               epochs_with_extra_shortfall=sum(r["buoyant4_minus_true_dex"] < 0 for r in epochs),
               matched_1p4ghz_slopes={k: bounds([r[k] for r in slopes]) for k in ("true_power", "enthalpy_over_true_age", *CLOCKS)},
               enthalpy_reduction_of_delivered_slope_percent=bounds(
                   [100 * (1 - r["enthalpy_over_true_age"] / r["true_power"]) for r in slopes]),
               cluster_low_inferred_cavagnolo_erg_s=bounds([r["cavagnolo_erg_s"] for r in epochs if r["case"] == "C-LO"]),
               clock_only_steepening={m: [f"{r['environment']}/{r['index']}" for r in slopes
                                           if r[m] > r["enthalpy_over_true_age"]] for m in CLOCKS})
    return observed, res


def verify_mcxc(catalogue):
    receipt = json.loads((SOURCE / "mcxc_download_receipt.json").read_text())
    with urlopen(receipt["url"], timeout=30) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != receipt["full_download_sha256"]:
        raise ValueError("Live HEASARC download differs from the registered bytes")
    lines = gzip.decompress(data).decode().splitlines()
    columns = next(line.split("=", 1)[1].split() for line in lines if line.startswith("line[1] ="))
    body = lines[lines.index("<DATA>") + 1:lines.index("<END>")]
    full = {}
    for line in body:
        fields = dict(zip(columns, line.split("|")))
        if fields["name"] in full:
            raise ValueError(f"Duplicate MCXC key {fields['name']}")
        full[fields["name"]] = fields
    comparisons = sum(1 for row in catalogue.values() for col, value in row.items() if full[row["name"]][col] == value)
    if comparisons != sum(map(len, catalogue.values())) or len(full) != receipt["full_catalogue_rows"]:
        raise ValueError("MCXC catalogue field mismatch or unexpected release size")
    return dict(url=receipt["url"], compressed_sha256=digest, catalogue_rows=len(full),
                matched_rows=len(catalogue), exact_string_field_comparisons=comparisons,
                scope="Checks archived fields and previously chosen MCXC identifiers; source-to-halo associations are inputs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-mcxc", action="store_true", help="refetch the public HEASARC catalogue and compare all fields")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    paths = dict(sides=ASSETS / "native_clocks_2026-11-28/side_clocks.csv",
                 stocks=ASSETS / "four_case_energy_partition_2026-11-26/snapshots.csv",
                 areas=GRAVITY / "simulation_sides.csv", spectra=sorted(SPECTRA.glob("*/*/radio_view_luminosity.csv")))
    config = SOURCE / "literature_inputs.json"
    cavity_inputs = GRAVITY / "literature_inputs.json"
    mcxc = SOURCE / "mcxc_input_rows.csv"
    catalogue = {r["name"]: r for r in rows(mcxc)}
    sources, divider = calibrated_sources(json.loads(config.read_text()), catalogue, json.loads(cavity_inputs.read_text()))
    epochs = simulation_epochs(paths)
    slopes = slope_rows(epochs)
    observed, summary = summarise(sources, epochs, slopes, divider)
    if (len(sources), len(observed), len(epochs), len(slopes)) != (44, 36, 19, 9):
        raise ValueError("Unexpected comparison coverage")
    summary["input_sha256"] = {str(p.relative_to(ASSETS)): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in (config, cavity_inputs, mcxc, paths["sides"], paths["stocks"], paths["areas"], *paths["spectra"])}
    args.output.mkdir(parents=True, exist_ok=True)
    if args.verify_mcxc:
        write_json(args.output / "mcxc_crosscheck.json", verify_mcxc(catalogue))
    by_name = {r["source"]: r for r in observed}
    source_records = [{**r, **by_name.get(r["source"], {})} for r in sources]
    write_table(args.output / "sources.csv", source_records)
    write_table(args.output / "epochs.csv", epochs)
    write_table(args.output / "matched_slopes.csv", slopes)
    write_json(args.output / "summary.json", summary)


if __name__ == "__main__":
    main()
