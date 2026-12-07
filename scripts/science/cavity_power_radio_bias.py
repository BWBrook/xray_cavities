"""Compare native bipolar powers on matched simulated and predicted radio coordinates."""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from build_four_case_cavity_age_method_comparison import (
    AGES, ASSET_ROOT, CASES, CASE_POWER_ERG_S, SECONDS_PER_MYR, SIDES, read_rows, write_rows,
)
from native_cavity_clocks import ASSETS as CLOCK_ASSETS, CLOCKS, SELECTION, by_key


OUTPUT = ASSET_ROOT / "cavity_power_radio_bias_2026-12-07"
RADIO = ASSET_ROOT / "radio_luminosity_reference_2026-12-07/luminosities.csv"
ENERGY = ASSET_ROOT / "four_case_energy_partition_2026-11-26/snapshots.csv"
COORDINATES = {
    "eq4_relative_150MHz": "eq4_relative_lnu",
    "praise2_lossless_150MHz": "praise2_lossless_lnu_w_hz",
    "praise2_full_150MHz": "praise2_full_loss_lnu_w_hz",
    "praise2_full_rest1p4GHz": "praise2_full_loss_rest1p4ghz_lnu_w_hz",
}
CONVENTIONS = ("2p5", "4")
LABELS = {"true_age": "Enthalpy / true age", "sound_crossing": "Sound crossing",
          "buoyant_rise": "Buoyant rise", "refill": "Refill"}
COLORS = {"C-HI": "#1d5a90", "C-LO": "#008275", "G-HI": "#c25a22", "G-LO": "#96518a"}


def check_equal(actual, expected, context):
    if not math.isclose(float(actual), float(expected), rel_tol=2e-10, abs_tol=2e-13):
        raise ValueError(f"{context}: {actual} vs {expected}")


def native_powers():
    stocks = by_key(read_rows(ENERGY), ("case", "snapshot_index"))
    sides = by_key(read_rows(CLOCK_ASSETS / "side_clocks.csv"), ("case", "snapshot_index", "side"))
    published = by_key(read_rows(CLOCK_ASSETS / "bipolar_powers.csv"), ("case", "snapshot_index", "clock"))
    expected_sides = {(case, str(index), side) for case, index in SELECTION for side in SIDES}
    expected_clocks = {(case, str(index), method) for case, index in SELECTION for method in CLOCKS}
    if set(sides) != expected_sides or set(published) != expected_clocks:
        raise ValueError("Native clocks must contain exactly the matched 19 case-ages")

    rows = []
    for case, index in SELECTION:
        key = (case, str(index))
        snapshot = stocks[key]
        age = float(snapshot["actual_age_myr"])
        seconds = age * SECONDS_PER_MYR
        delivery = float(snapshot["cumulative_net_gas_delivery_erg"])
        clearance = float(snapshot["cocoon_clearance_kpc"])
        pair = [sides[(*key, side)] for side in SIDES]
        q_true = delivery / seconds
        row = dict(case=case, index=index, true_age_myr=age,
                   labelled_kinetic_power_erg_s=CASE_POWER_ERG_S[case],
                   cumulative_net_gas_delivery_erg=delivery, q_true_erg_s=q_true,
                   lobe_clearance_kpc=clearance, lobe_in_outer_50kpc=clearance <= 50,
                   lobe_contacts_domain=snapshot["cocoon_contacts_domain"],
                   native_sha256=snapshot["current_h5_sha256"])
        for side in pair:
            check_equal(side["true_age_myr"], age, key)
        for c in CONVENTIONS:
            h = [float(side[f"enthalpy_{c}pv_erg"]) for side in pair]
            total_h = sum(h)
            check_equal(total_h, snapshot[f"native_lobe_{c}pV_erg"], key)
            f_h = total_h / delivery
            row[f"h_{c}pv_erg"] = total_h
            row[f"f_h_{c}pv"] = f_h
            row[f"q_true_age_{c}pv_erg_s"] = total_h / seconds
            for method in CLOCKS:
                ages = [float(side[f"{method}_myr"]) for side in pair]
                q = sum(energy / (tau * SECONDS_PER_MYR) for energy, tau in zip(h, ages, strict=True))
                tau_eff = total_h / (q * SECONDS_PER_MYR)
                b_age = age / tau_eff
                check_equal(q / q_true, f_h * b_age, (key, c, method))
                source = published[(*key, method)]
                check_equal(q_true, source["mean_delivered_power_erg_s"], key)
                check_equal(q, source[f"power_{c}pv_erg_s"], (key, c, method))
                check_equal(tau_eff, source["effective_age_myr"], (key, method))
                row[f"q_{method}_{c}pv_erg_s"] = q
                row[f"{method}_effective_age_myr"] = tau_eff
                row[f"{method}_b_age"] = b_age
        for method in ("true_age", *CLOCKS):
            check_equal(row[f"q_{method}_4pv_erg_s"] / row[f"q_{method}_2p5pv_erg_s"],
                        1.6, (key, method))
        rows.append(row)
    return rows


def bind_radio(native, radio_rows):
    by_case = by_key(radio_rows, ("case", "index"))
    if set(by_case) != {(r["case"], str(r["index"])) for r in native}:
        raise ValueError("Radio coordinates and native powers must cover identical case-ages")
    tracks = []
    for row in native:
        entry = by_case[row["case"], str(row["index"])]
        check_equal(entry["frequency_hz"], 150e6, (row["case"], row["index"]))
        check_equal(entry["emitted_frequency_hz"], 157.5e6, (row["case"], row["index"]))
        for own, other in (("true_age_myr", "actual_age_myr"), ("q_true_erg_s", "mean_delivered_power_erg_s"),
                           ("lobe_clearance_kpc", "face_clearance_kpc")):
            check_equal(row[own], entry[other], (row["case"], row["index"], own))
        if entry["native_sha256"] != row["native_sha256"]:
            raise ValueError(f"Different native snapshot for {row['case']}/{row['index']}")
        radio_columns = (*COORDINATES.values(), "praise2_full_loss_rest327mhz_lnu_w_hz")
        data = {col: float(entry[col]) for col in radio_columns}
        if not all(math.isfinite(v) and v > 0 for v in data.values()):
            raise ValueError(f"Invalid radio coordinate for {row['case']}/{row['index']}")
        tracks.append({**row, "observing_frequency_hz": float(entry["frequency_hz"]), **data})
    return tracks


def log_ratio(high, low):
    return math.log10(high / low)


def matched_contrasts(tracks, *, compare_power):
    pairs = {(r["case"], r["index"]): r for r in tracks}
    if compare_power:
        comparisons = (("C-HI", "C-LO"), ("G-HI", "G-LO"))
    else:
        comparisons = (("C-HI", "G-HI"), ("C-LO", "G-LO"))
    results = []
    for left, right in comparisons:
        ages = sorted(index for case, index in pairs if case == left and (right, index) in pairs)
        for index in ages:
            a, b = pairs[left, index], pairs[right, index]
            for arm, col in COORDINATES.items():
                d_l = log_ratio(a[col], b[col])
                d_q = log_ratio(a["q_true_erg_s"], b["q_true_erg_s"])
                for convention in CONVENTIONS:
                    f_col = f"f_h_{convention}pv"
                    d_h = log_ratio(a[f_col], b[f_col])
                    q_col = f"q_true_age_{convention}pv_erg_s"
                    d_qh = log_ratio(a[q_col], b[q_col])
                    check_equal(d_q + d_h, d_qh, (left, right, index, arm))
                    row = dict(left_case=left, right_case=right, index=index,
                               left_true_age_myr=a["true_age_myr"], right_true_age_myr=b["true_age_myr"],
                               left_lobe_in_outer_50kpc=a["lobe_in_outer_50kpc"],
                               right_lobe_in_outer_50kpc=b["lobe_in_outer_50kpc"],
                               luminosity_arm=arm, convention_pv=2.5 if convention == "2p5" else 4.0,
                               delta_log10_lnu=d_l, delta_log10_q_true=d_q, delta_log10_f_h=d_h,
                               delta_log10_q_true_age=d_qh)
                    if compare_power:
                        row["hi_brighter"] = d_l > 0
                        row["m_true"] = d_q / d_l if d_l else None
                        row["m_h_true_age"] = d_qh / d_l if d_l else None
                        row["enthalpy_change_in_slope"] = d_h / d_l if d_l else None
                        row["m_h_over_m_true"] = d_qh / d_q if d_q and d_l else None
                    for method in CLOCKS:
                        age_col = f"{method}_b_age"
                        d_age = log_ratio(a[age_col], b[age_col])
                        q_col = f"q_{method}_{convention}pv_erg_s"
                        d_cav = log_ratio(a[q_col], b[q_col])
                        check_equal(d_qh + d_age, d_cav, (left, right, method))
                        row[f"delta_log10_b_age_{method}"] = d_age
                        row[f"delta_log10_q_{method}"] = d_cav
                        if compare_power:
                            row[f"m_{method}"] = d_cav / d_l if d_l else None
                            row[f"clock_change_in_slope_{method}"] = d_age / d_l if d_l else None
                    results.append(row)
    return results


def cavagnolo_comparison(tracks):
    fits = (
        ("Eq. 1, 1.4 GHz", 1.4e9, "praise2_full_loss_rest1p4ghz_lnu_w_hz", 0.75, 1.91),
        ("Eq. 2, 200–400 MHz", 327e6, "praise2_full_loss_rest327mhz_lnu_w_hz", 0.64, 1.54),
    )
    rows = []
    for track in tracks:
        q = track["q_buoyant_rise_4pv_erg_s"]
        for relation, nu, coordinate, exponent, intercept in fits:
            lnu = track[coordinate]
            radio = nu * lnu * 1e7
            fit = exponent * math.log10(radio / 1e40) + intercept
            rows.append(dict(case=track["case"], index=track["index"], true_age_myr=track["true_age_myr"],
                             lobe_in_outer_50kpc=track["lobe_in_outer_50kpc"], relation=relation,
                             rest_frequency_hz=nu, lnu_w_hz=lnu, nu_lnu_erg_s=radio,
                             q_native_4pv_buoyant_erg_s=q, q_cavagnolo_erg_s=10 ** fit * 1e42,
                             log10_native_over_cavagnolo=math.log10(q / 1e42) - fit))
    return rows


def plot(tracks, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import MaxNLocator

    methods = ("delivered", "true_age", *CLOCKS)
    panels = (("eq4_relative_lnu", "Equation 4, relative to C-LO at 10 Myr"),
              ("praise2_lossless_lnu_w_hz", "PRAiSE2, lossless (W Hz$^{-1}$)"))
    fig, axes = plt.subplots(2, 5, figsize=(13.0, 6.25), sharey=True)
    age_markers = dict(zip(AGES, ("o", "^", "s", "D", "X"), strict=True))
    for i, (coordinate, xlabel) in enumerate(panels):
        all_x = [math.log10(r[coordinate]) for r in tracks]
        pad = (max(all_x) - min(all_x)) * 0.08
        for ax, method in zip(axes[i], methods, strict=True):
            ax.set_xlim(min(all_x) - pad, max(all_x) + pad)
            if i == 0:
                ax.set_title("Measured delivery" if method == "delivered" else LABELS[method], fontsize=11)
            y_col = "q_true_erg_s" if method == "delivered" else f"q_{method}_2p5pv_erg_s"
            for env, color in (("C", "#57849a"), ("G", "#ab7856")):
                matched = [r for r in tracks if r["case"].startswith(env) and r["index"] == 30]
                ax.plot([math.log10(r[coordinate]) for r in matched],
                        [math.log10(r[y_col]) for r in matched],
                        ":", lw=1.15, color=color, zorder=1)
            for case in CASES:
                sampled = [r for r in tracks if r["case"] == case]
                x = [math.log10(r[coordinate]) for r in sampled]
                y = [math.log10(r[y_col]) for r in sampled]
                ax.plot(x, y, "-", color=COLORS[case], lw=1.15)
                for xi, yi, row in zip(x, y, sampled, strict=True):
                    ax.scatter(xi, yi, marker=age_markers[row["index"]], color=COLORS[case],
                               edgecolor="white", linewidth=0.35, s=32, zorder=3)
                if method != "delivered":
                    y4 = [math.log10(r[f"q_{method}_4pv_erg_s"]) for r in sampled]
                    ax.plot(x, y4, "--", color=COLORS[case], lw=0.95)
            ax.xaxis.set_major_locator(MaxNLocator(nbins=4, integer=True))
            ax.set_yticks((42, 43, 44, 45))
            ax.set_ylim(41.45, 45.65)
            ax.grid(alpha=0.21, lw=0.5)
            ax.spines[["top", "right"]].set_visible(False)
            ax.tick_params(labelsize=9)
        axes[i, 0].set_ylabel("log$_{10}$ power (erg s$^{-1}$)", fontsize=10)
        axes[i, 2].set_xlabel("log$_{10}$ spectral luminosity · " + xlabel
                              + " · 150 MHz observed (157.5 MHz emitted)", fontsize=10)
    cases = [Line2D([], [], color=COLORS[case], lw=2.5, label=case) for case in CASES]
    stages = [Line2D([], [], color="#353535", ls=style, label=label)
              for style, label in (("-", "2.5pV"), ("--", "4pV"), (":", "HI/LO at 30 Myr"))]
    ages = [Line2D([], [], marker=marker, ls="none", color="#555555", ms=5.5, label=str(age))
            for age, marker in age_markers.items()]
    fig.legend(handles=cases + stages, loc="lower center", bbox_to_anchor=(0.32, 0.012),
               frameon=False, ncol=7, fontsize=9, handlelength=1.8, columnspacing=1.1)
    fig.legend(handles=ages, title="Source age (Myr)", loc="lower center", bbox_to_anchor=(0.78, 0.003),
               frameon=False, ncol=5, fontsize=9, title_fontsize=9, handlelength=1.0, columnspacing=0.8)
    fig.subplots_adjust(left=0.06, right=0.992, top=0.93, bottom=0.18, wspace=0.16, hspace=0.42)
    fig.savefig(target, dpi=160, bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--radio", type=Path, default=RADIO)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    tracks = bind_radio(native_powers(), read_rows(args.radio))
    slopes = matched_contrasts(tracks, compare_power=True)
    offsets = matched_contrasts(tracks, compare_power=False)
    observed = cavagnolo_comparison(tracks)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in (("staged_tracks", tracks), ("matched_slopes", slopes),
                       ("environment_offsets", offsets), ("cavagnolo_comparison", observed)):
        write_rows(args.output / f"{name}.csv", data)
    plot(tracks, args.output / "cavity_power_radio_tracks.png")


if __name__ == "__main__":
    main()
