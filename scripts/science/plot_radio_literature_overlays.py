"""Overlay published calibrations on the archived full-loss PRAiSE2 tracks."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from radio_luminosity_reference import (
    ASSETS, FREQUENCIES, LOSSES, RADIO, RADIO_CASES, VIEWS, Z, read_rows, write_rows,
)


OUTPUT = ASSETS / "cavity_power_radio_literature_2026-12-08"
TRACKS = ASSETS / "cavity_power_radio_bias_2026-12-07/staged_tracks.csv"
REFERENCE = ASSETS / "cavity_power_radio_bias_2026-12-07/cavagnolo_comparison.csv"
CASES = tuple(RADIO_CASES)
COLORS = {"C-HI": "#1d5a90", "C-LO": "#008275", "G-HI": "#c25a22", "G-LO": "#96518a"}
METHODS = ("delivered", "true_age", "sound_crossing", "buoyant_rise", "refill")
TITLES = ("Measured delivery", "Enthalpy / true age", "Sound crossing", "Buoyant rise", "Refill")
AGES = (10, 20, 30, 40, 50)
MARKERS = dict(zip(AGES, ("o", "^", "s", "D", "X")))
REST_FREQUENCIES = (("151mhz", 151e6, "151 MHz"), ("1p4ghz", 1.4e9, "1.4 GHz"))


def positive(value, label):
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("{} must be finite and positive".format(label))
    return value


def convert_lnu(lnu, source_hz, target_hz, alpha):
    return positive(lnu, "Lnu") * (target_hz / source_hz) ** (-alpha)


def cavagnolo_power(lnu_1p4_w_hz):
    radio_erg_s = 1.4e9 * positive(lnu_1p4_w_hz, "L1.4") * 1e7
    return 1e42 * 10 ** (0.75 * math.log10(radio_erg_s / 1e40) + 1.91)


def willott_power(lnu_151_isotropic_w_hz, f_factor):
    per_sr = positive(lnu_151_isotropic_w_hz, "L151") / (4 * math.pi)
    return 3e45 * positive(f_factor, "Willott f") ** 1.5 * (per_sr / 1e28) ** (6 / 7)


def sample_spectrum(spectrum, rest_hz, allow_low_extrapolation=False):
    """Use a local power law, with only the explicit 151-MHz edge extension allowed."""
    frequencies = [f * 1e9 * (1 + Z) for f in FREQUENCIES]
    values = [positive(spectrum[f], "spectral luminosity") for f in FREQUENCIES]
    if rest_hz < frequencies[0]:
        if not allow_low_extrapolation or not math.isclose(rest_hz, 151e6):
            raise ValueError("Unapproved low-frequency extrapolation")
        left = 0
    elif rest_hz > frequencies[-1]:
        raise ValueError("High-frequency extrapolation is not allowed")
    else:
        left = next((j for j in range(len(frequencies) - 1)
                     if frequencies[j] <= rest_hz <= frequencies[j + 1]), len(frequencies) - 2)
    fraction = math.log(rest_hz / frequencies[left]) / math.log(frequencies[left + 1] / frequencies[left])
    return math.exp(math.log(values[left]) + fraction * math.log(values[left + 1] / values[left]))


def archived_spectra():
    spectra, coverage, paths = {}, {}, [TRACKS, REFERENCE]
    expected = {(view, loss, f) for view in VIEWS for loss in LOSSES for f in FREQUENCIES}
    for case, folder in RADIO_CASES.items():
        path = RADIO / folder / "radio_view_luminosity.csv"
        paths.append(path)
        epochs = {}
        for row in read_rows(path):
            index = int(row["snapshot_index"])
            key = (row["view"], row["loss_model"], float(row["frequency_ghz"]))
            if row["case"] != case or key not in expected:
                raise ValueError("Unexpected spectrum identity")
            block = epochs.setdefault(index, {})
            if key in block:
                raise ValueError("Duplicate radio measurement")
            positive(row["luminosity_w_hz"], "archived luminosity")
            block[key] = row
        if any(set(block) != expected for block in epochs.values()):
            raise ValueError("Incomplete frequency/loss/view coverage")
        coverage[case] = dict(raw_snapshot_indices=sorted(epochs),
                              raw_rows=sum(len(block) for block in epochs.values()))
        spectra[case] = epochs
    return spectra, coverage, paths


def build_tracks():
    spectra, coverage, paths = archived_spectra()
    expected = {(case, index) for case in CASES for index in AGES if (case, index) != ("G-HI", 50)}
    source = read_rows(TRACKS)
    keys = [(row["case"], int(row["index"])) for row in source]
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise ValueError("Powers must match the 19 retained case-ages")
    reference = {(row["case"], int(row["index"])): row for row in read_rows(REFERENCE)
                 if float(row["rest_frequency_hz"]) == 1.4e9}
    results = []
    for row in source:
        case, index = row["case"], int(row["index"])
        block = spectra[case][index]
        for measurement in block.values():
            if not math.isclose(float(measurement["fluid_time_myr"]), float(row["true_age_myr"]),
                                rel_tol=0, abs_tol=1e-9):
                raise ValueError("Radio and power ages differ")
        result = dict(case=case, index=index, true_age_myr=float(row["true_age_myr"]),
                      lobe_in_outer_50kpc=row["lobe_in_outer_50kpc"], native_sha256=row["native_sha256"])
        for key, value in row.items():
            if key.startswith("q_") and key.endswith("_erg_s"):
                result[key] = positive(value, key)
        for loss in LOSSES:
            spectrum = {f: float(block["45deg", loss, f]["luminosity_w_hz"]) for f in FREQUENCIES}
            for label, frequency, _ in REST_FREQUENCIES:
                result["{}_{}_lnu_w_hz".format(loss, label)] = sample_spectrum(
                    spectrum, frequency, allow_low_extrapolation=label == "151mhz")
        full = result["full_loss_1p4ghz_lnu_w_hz"]
        if not math.isclose(full, float(row["praise2_full_loss_rest1p4ghz_lnu_w_hz"]), rel_tol=1e-12):
            raise ValueError("Rest-frame spectrum does not reproduce the published track")
        result["q_cavagnolo_erg_s"] = cavagnolo_power(full)
        if not math.isclose(result["q_cavagnolo_erg_s"], float(reference[case, index]["q_cavagnolo_erg_s"]),
                            rel_tol=1e-12):
            raise ValueError("Cavagnolo normalisation does not match the published comparison")
        low = result["full_loss_151mhz_lnu_w_hz"]
        result["full_loss_alpha_151mhz_to_1p4ghz"] = -math.log(full / low) / math.log(1.4e9 / 151e6)
        for factor in (1, 10, 20):
            result["q_willott_f{}_erg_s".format(factor)] = willott_power(low, factor)
        results.append(result)
    for case in CASES:
        coverage[case]["retained_snapshot_indices"] = sorted(row["index"] for row in results if row["case"] == case)
    return results, coverage, paths


def matched_slopes(tracks):
    lookup = {(row["case"], row["index"]): row for row in tracks}
    results = []
    for environment in ("C", "G"):
        for age in AGES:
            if (environment + "-HI", age) not in lookup:
                continue
            high, low = lookup[environment + "-HI", age], lookup[environment + "-LO", age]
            for label, _, _ in REST_FREQUENCIES:
                column = "full_loss_{}_lnu_w_hz".format(label)
                delta_lnu = math.log10(high[column] / low[column])
                if delta_lnu <= 0:
                    raise ValueError("Matched high-power source is not radio brighter")
                row = dict(environment=environment, index=age, radio_coordinate=label,
                           delta_log10_lnu=delta_lnu)
                for method in METHODS:
                    if method == "delivered":
                        columns = ("q_true_erg_s",)
                    else:
                        columns = ("q_{}_2p5pv_erg_s".format(method), "q_{}_4pv_erg_s".format(method))
                    for power in columns:
                        row[power.replace("q_", "slope_", 1).replace("_erg_s", "")] = (
                            math.log10(high[power] / low[power]) / delta_lnu)
                results.append(row)
    return results


def plot(tracks, target, alpha, cross_frequency=True):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    fig, axes = plt.subplots(2, 5, figsize=(18, 9), sharey=True)
    for i, (label, frequency, title) in enumerate(REST_FREQUENCIES):
        coordinate = "full_loss_{}_lnu_w_hz".format(label)
        x_values = [math.log10(row[coordinate]) for row in tracks]
        lower, upper = min(x_values) - 0.15, max(x_values) + 0.15
        grid = [lower + (upper - lower) * j / 199 for j in range(200)]
        for ax, method, heading in zip(axes[i], METHODS, TITLES):
            ax.set_title(heading if i == 0 else "", fontsize=12)
            lnu151 = [convert_lnu(10 ** x, frequency, 151e6, alpha) for x in grid]
            lnu1400 = [convert_lnu(10 ** x, frequency, 1.4e9, alpha) for x in grid]
            if label == "151mhz" or cross_frequency:
                y1 = [math.log10(willott_power(value, 1)) for value in lnu151]
                y20 = [math.log10(willott_power(value, 20)) for value in lnu151]
                ax.fill_between(grid, y1, y20, color="#727272", alpha=0.10, zorder=0)
                for factor, style, width in ((1, ":", 0.9), (10, "-", 1.1), (20, ":", 0.9)):
                    ax.plot(grid, [math.log10(willott_power(value, factor)) for value in lnu151],
                            style, color="#686868", lw=width, zorder=1)
            if label == "1p4ghz" or cross_frequency:
                ax.plot(grid, [math.log10(cavagnolo_power(value)) for value in lnu1400],
                        "-.", color="#141414", lw=1.6, zorder=2)
            power = "q_true_erg_s" if method == "delivered" else "q_{}_2p5pv_erg_s".format(method)
            for environment, color in (("C", "#57849a"), ("G", "#ab7856")):
                pair = [row for row in tracks if row["case"].startswith(environment) and row["index"] == 30]
                ax.plot([math.log10(row[coordinate]) for row in pair],
                        [math.log10(row[power]) for row in pair], ":", color=color, lw=1.2)
            for case in CASES:
                sample = sorted((row for row in tracks if row["case"] == case), key=lambda row: row["index"])
                x = [math.log10(row[coordinate]) for row in sample]
                y = [math.log10(row[power]) for row in sample]
                ax.plot(x, y, color=COLORS[case], lw=1.4)
                for xx, yy, row in zip(x, y, sample):
                    ax.scatter(xx, yy, marker=MARKERS[row["index"]], color=COLORS[case],
                               edgecolor="white", linewidth=0.4, s=37, zorder=4)
                if method != "delivered":
                    ax.plot(x, [math.log10(row["q_{}_4pv_erg_s".format(method)]) for row in sample],
                            "--", color=COLORS[case], lw=1.1)
            ax.set_xlim(lower, upper)
            ax.set_ylim(41.0, 47.2)
            ax.set_yticks((41, 42, 43, 44, 45, 46, 47))
            ax.grid(alpha=0.20, linewidth=0.5)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            ax.tick_params(labelsize=10)
        axes[i, 0].set_ylabel("log$_{10}$ bipolar power (erg s$^{-1}$)", fontsize=11)
        axes[i, 2].set_xlabel("log$_{10}$ full-loss $L_\\nu$ (W Hz$^{-1}$), rest-frame " + title, fontsize=11)
    fig.suptitle("Full-loss PRAiSE2 radio tracks and published power calibrations", fontsize=15, y=0.98)
    handles = [Line2D([], [], color=COLORS[case], lw=2.2, label=case) for case in CASES]
    handles += [Line2D([], [], color="#141414", ls="-.", lw=1.6, label="Cavagnolo 1.4-GHz mean"),
                Patch(facecolor="#727272", alpha=0.15, label="Willott f = 1-20 (not a confidence band)"),
                Line2D([], [], color="#686868", lw=1.1, label="Willott f = 10")]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.105),
               ncol=7, frameon=False, fontsize=10, columnspacing=1.1)
    detail = [Line2D([], [], color="#555555", ls=style, label=text)
              for style, text in (("-", "2.5pV"), ("--", "4pV"), (":", "HI/LO at 30 Myr"))]
    detail += [Line2D([], [], marker=MARKERS[age], color="#555555", ls="none", label="{} Myr".format(age))
               for age in AGES]
    fig.legend(handles=detail, loc="lower center", bbox_to_anchor=(0.5, 0.065),
               ncol=8, frameon=False, fontsize=10, columnspacing=1.0)
    caption = ("Cross-frequency literature curves assume Lnu proportional to nu^(-{:.1f}); "
               "the simulated full-loss spectra are not forced to that index.".format(alpha)
               if cross_frequency else "Literature curves shown only at their native frequencies: "
               "Willott at 151 MHz; Cavagnolo at 1.4 GHz.")
    fig.text(0.5, 0.028, caption, ha="center", fontsize=10)
    fig.text(0.5, 0.007, "45-degree side-on view; 19 case-ages. 151-MHz points use a 4.1% frequency extrapolation; G-HI/50 excluded.",
             ha="center", fontsize=9)
    fig.subplots_adjust(left=0.055, right=0.99, bottom=0.23, top=0.92, wspace=0.13, hspace=0.40)
    fig.savefig(str(target) + ".png", dpi=170, bbox_inches="tight")
    fig.savefig(str(target) + ".pdf", bbox_inches="tight")
    plt.close(fig)


def build(output, alpha=0.8):
    tracks, coverage, paths = build_tracks()
    slopes = matched_slopes(tracks)
    output.mkdir(parents=True, exist_ok=True)
    write_rows(output / "full_loss_tracks.csv", tracks)
    write_rows(output / "matched_slopes.csv", slopes)
    summary = dict(retained_case_ages=len(tracks), coverage=coverage, view="45deg", redshift=Z,
                   cross_frequency_alpha=alpha, willott_f_values=[1, 10, 20],
                   willott_f_range_is_confidence_interval=False,
                   spectral_index_range=[min(row["full_loss_alpha_151mhz_to_1p4ghz"] for row in tracks),
                                         max(row["full_loss_alpha_151mhz_to_1p4ghz"] for row in tracks)],
                   input_sha256={str(path.relative_to(ASSETS)): hashlib.sha256(path.read_bytes()).hexdigest()
                                 for path in paths})
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    plot(tracks, output / "full_loss_radio_literature_tracks", alpha)
    plot(tracks, output / "native_frequency_radio_literature_tracks", alpha, cross_frequency=False)
    print(json.dumps(dict(case_ages=len(tracks), alpha=alpha, output=str(output)), sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--alpha", type=float, default=0.8,
                        help="Spectral index for cross-frequency literature curves only")
    args = parser.parse_args()
    if not math.isfinite(args.alpha):
        parser.error("alpha must be finite")
    build(args.output, args.alpha)
