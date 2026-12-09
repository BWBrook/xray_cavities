"""Draw the two face choices and their fixed and peak-guided pressure bands."""
import argparse
import csv
import gzip
from collections import defaultdict
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator, FuncFormatter, MaxNLocator, NullLocator

from pluto_h5_level3_ambient_extract import UNIT_DENSITY_CGS, UNIT_VELOCITY_CMS


ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
DATA = ASSETS / "adaptive_head_sampling_2026-12-09"
VETOES = ASSETS / "pressure_mach_enthalpy_2026-12-07/candidate_faces.csv.gz"
P_UNIT = UNIT_DENSITY_CGS * UNIT_VELOCITY_CMS**2
MAIN = (("C-HI", 32, "negative_z"), ("C-HI", 30, "positive_z"),
        ("G-HI", 40, "negative_z"), ("C-LO", 30, "negative_z"))
OTHER = (("G-HI", 30, "negative_z"), ("G-LO", 30, "negative_z"),
         ("C-LO", 36, "positive_z"), ("G-HI", 9, "positive_z"))
CURRENT, INITIAL, TRACER = "#252e39", "#767c83", "#885785"
FIXED, PEAK, UPSTREAM = "#ae6519", "#ac3446", "#007d79"
OTHER_FACE = "#606060"


def by_side(path):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else path.open()) as stream:
        groups = defaultdict(list)
        for row in csv.DictReader(stream):
            groups[row["case"], int(row["index"]), row["side"]].append(row)
    return groups


def flag(value):
    return value in ("True", "true", "1")


def fraction_label(value):
    if value == 0:
        return "0%"
    if value < 0.001:
        return "<0.1%"
    if value > 0.999 and value < 1:
        return ">99.9%"
    return f"{100 * value:.1f}%"


def trace_arrays(rows):
    ordered = sorted(rows, key=lambda r: float(r["inner_kpc"]))
    fields = ("inner_kpc", "outer_kpc", "center_kpc", "p_code", "p0_code", "frac_lobe")
    trace = {key: np.array([float(r[key]) for r in ordered]) for key in fields}
    if not np.allclose(trace["outer_kpc"][:-1], trace["inner_kpc"][1:], rtol=0, atol=1e-8):
        raise ValueError("Nonconsecutive native planes in a diagnostic profile")
    if (np.any(trace["p_code"] <= 0) or np.any(trace["p0_code"] <= 0)
            or np.any((trace["frac_lobe"] < -1e-12) | (trace["frac_lobe"] > 1 + 1e-12))):
        raise ValueError("Invalid pressure or tracer area in a diagnostic profile")
    trace["edges"] = np.r_[trace["inner_kpc"], trace["outer_kpc"][-1]]
    return trace


def face_bands(rows, anchor):
    groups = defaultdict(dict)
    selected = set()
    for row in rows:
        if row["anchor"] != anchor or float(row["disk_kpc"]) != 2 or not row["face_kpc"]:
            continue
        group = int(row["group_id"])
        if row["band"] in groups[group]:
            raise ValueError("Duplicate band at the same face")
        groups[group][row["band"]] = row
        if flag(row["selected"]):
            selected.add(group)
    faces = {g: float(next(iter(b.values()))["face_kpc"]) for g, b in groups.items()}
    if anchor == "legacy_face":
        if len(groups) > 1:
            raise ValueError("Multiple legacy face records for one side")
        return next(iter(groups.values()), {}), faces
    if len(selected) > 1 or (selected and len(groups) != 1):
        raise ValueError("Ambiguous face marked as selected")
    return groups[next(iter(selected))] if selected else {}, faces


def extent(trace, samples, sites, vetoes, tip):
    positions = [tip, *sites, *vetoes]
    for bands in samples:
        for name in ("registered", "peak3"):
            row = bands.get(name, {})
            positions.extend(float(row[k]) for k in (
                "down_inner_kpc", "down_outer_kpc", "up_inner_kpc", "up_outer_kpc"
            ) if row.get(k))
    m = np.argmin(abs(trace["center_kpc"] - tip))
    dz = trace["outer_kpc"][m] - trace["inner_kpc"][m]
    margin = max(3 * dz, 0.10 * (max(positions) - min(positions)))
    return (max(trace["edges"][0], min(positions) - margin),
            min(trace["edges"][-1], max(positions) + margin))


def band_mean(ax, trace, band, part, color, style, scale):
    if not band or not band.get("p_" + part + "_code"):
        return
    lo, hi = (float(band[f"{part}_{side}_kpc"]) for side in ("inner", "outer"))
    edges = trace["edges"]
    left, right = (int(np.argmin(abs(edges - x))) for x in (lo, hi))
    if not np.allclose(edges[[left, right]], (lo, hi), rtol=0, atol=1e-8) or left >= right:
        raise ValueError(f"Published {part} band falls outside the plotted native cells")
    widths = np.diff(edges[left:right+1])
    mean = np.average(trace["p_code"][left:right], weights=widths)
    if not np.isclose(mean, float(band["p_" + part + "_code"]), rtol=2e-9, atol=0):
        raise ValueError("Published band pressure does not match the plotted native cells")
    if part == "down" and band["down_lobe_fraction"]:
        fraction = np.average(trace["frac_lobe"][left:right], weights=widths)
        if not np.isclose(fraction, float(band["down_lobe_fraction"]), rtol=2e-9, atol=1e-12):
            raise ValueError("Published downstream lobe fraction does not match the plotted disk")
    ax.axvspan(lo, hi, ymin=0.08, color=color, alpha=0.085, lw=0, zorder=0.4)
    ax.plot([lo, hi], [mean * scale] * 2, color=color, lw=3.1, ls=style,
            marker="|", ms=7, mew=1.1, solid_capstyle="butt", zorder=5)


def mach_summary(bands):
    if not bands:
        return ""
    fixed, peak = bands.get("registered", {}), bands.get("peak3", {})
    def estimate(row):
        return f"{float(row['mach_pressure']):.2f}" if row.get("mach_pressure") else "–"
    widths = [bands.get(f"peak{i}", {}).get("mach_pressure") for i in (2, 3, 5)]
    sensitivity = ""
    if all(widths):
        values = [float(v) for v in widths]
        sensitivity = f"  [{min(values):.2f}–{max(values):.2f}]"
    edge = "*" if flag(peak.get("crest_at_search_edge")) else ""
    tracer = ""
    if peak.get("down_lobe_fraction"):
        tracer = "  ·  peak lobe " + fraction_label(float(peak["down_lobe_fraction"]))
    return f"$M_p$ fixed {estimate(fixed)}  ·  peak {estimate(peak)}{edge}{sensitivity}{tracer}"


def y_range(trace, xlim, tip):
    near = np.argmin(abs(trace["center_kpc"] - tip))
    exponent = int(np.floor(np.log10(P_UNIT * trace["p0_code"][near])))
    scale = P_UNIT * 10.**(-exponent)
    use = (trace["outer_kpc"] > xlim[0]) & (trace["inner_kpc"] < xlim[1])
    values = np.r_[trace["p_code"][use], trace["p0_code"][use]] * scale
    low, high = float(values.min()), float(values.max())
    span = max(high-low, 0.08 * high)
    return exponent, scale, low, high, span


def plot_one(ax, trace, info, extent_kpc, pressure, bands, faces, previous, vetoes):
    exponent, scale, low, high, span = pressure
    edges = trace["edges"]
    ax.stairs(trace["p_code"] * scale, edges, baseline=None, color=CURRENT, lw=1.6, zorder=3)
    ax.stairs(trace["p0_code"] * scale, edges, baseline=None, color=INITIAL, lw=1.2,
              ls="--", zorder=2)
    transform = ax.get_xaxis_transform()
    ax.fill_between(extent_kpc, 0, 0.075, transform=transform, color="#f1eaf1", lw=0, zorder=0.1)
    ax.stairs(0.075 * trace["frac_lobe"], edges, baseline=0, fill=True, color=TRACER,
              lw=0, alpha=0.8, zorder=0.8, transform=transform)
    tip = float(info["tip_kpc"])
    for x in faces.values():
        ax.axvline(x, color=OTHER_FACE, lw=1.5, alpha=0.9, zorder=1)
    # A broken tracer line lets a coincident candidate face show through.
    ax.axvline(tip, color=TRACER, lw=1.5, ls=(0, (1, 2)), zorder=3)
    if previous:
        for x in vetoes:
            ax.axvline(x, color=OTHER_FACE, lw=1.2, ls=(0, (4, 2, 1, 2)), zorder=1)
    original = bands.get("registered", {})
    band_mean(ax, trace, original, "up", UPSTREAM, "-", scale)
    band_mean(ax, trace, original, "down", FIXED, "--", scale)
    band_mean(ax, trace, bands.get("peak3"), "down", PEAK, "-", scale)
    ax.set_xlim(extent_kpc)
    if high/low > 4:
        ax.set_yscale("log")
        ymin, ymax = low / (high/low)**0.18, high*(high/low)**0.11
        ticks = [v*10.**e for e in range(-4, 6) for v in (1, 2, 5) if ymin <= v*10.**e <= ymax]
        ax.set_ylim(ymin, ymax)
        ax.yaxis.set_major_locator(FixedLocator(ticks))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda val, _: f"{val:g}"))
        ax.yaxis.set_minor_locator(NullLocator())
    else:
        ax.set_ylim(max(0,low - 0.22*span), high + 0.12*span)
        ax.yaxis.set_major_locator(MaxNLocator(4))
    ax.xaxis.set_major_locator(MaxNLocator(6, min_n_ticks=3))
    ax.grid(axis="y", color="#dce1e4", lw=0.5, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#878e95")
    ax.tick_params(labelsize=8.1, color="#878e95", length=3)
    if previous:
        ax.set_ylabel(rf"$p$ ($10^{{{exponent}}}$ erg cm$^{{-3}}$)", fontsize=9)


def render_sheet(keys, dest, profiles, measures, sides, rejected):
    fig, axes = plt.subplots(len(keys), 2, figsize=(10.0, 10.65))
    fig.subplots_adjust(left=0.092, right=0.983, top=0.926, bottom=0.142,
                        wspace=0.15, hspace=0.85)
    for col, title in enumerate(("December 7 face", "Pressure-led search near the tracer tip")):
        b = axes[0, col].get_position()
        fig.text(b.x0, 0.977, title, fontsize=13, fontweight="semibold", ha="left", va="top")
    for pair, key in zip(axes, keys, strict=True):
        case, index, side = key
        trace = trace_arrays(profiles[key])
        info, = sides[key]
        tip = float(info["tip_kpc"])
        old, old_faces = face_bands(measures[key], "legacy_face")
        new, new_faces = face_bands(measures[key], "pressure_face")
        vetoes = [float(r["face_kpc"]) for r in rejected[key] if flag(r["density_veto"])]
        sites = [*old_faces.values(), *new_faces.values()]
        xlim = extent(trace, (old, new), sites, vetoes, tip)
        scale = y_range(trace, xlim, tip)
        label = f"{case}   ·   {index} Myr   ·   {'−z' if side == 'negative_z' else '+z'}"
        for prev, ax, b, faces in zip((True, False), pair, (old, new), (old_faces, new_faces), strict=True):
            plot_one(ax, trace, info, xlim, scale, b, faces, prev, vetoes)
            if b and faces:
                x, = faces.values()
                face_text = f"{x:.1f} kpc"
                if prev and not flag(info["old_qualified"]):
                    face_text += " (unqualified)"
                if not prev:
                    face_text += f"   ·   Δtip {x-tip:+.1f} kpc"
            elif faces:
                face_text = f"{len(faces)} candidates"
            else:
                face_text = "no face returned"
            ax.set_title(label if prev else face_text, loc="left", fontsize=10, fontweight="semibold", pad=6)
            if prev:
                ax.set_title(face_text, loc="right", fontsize=8.5, pad=6)
            elif flag(info["search_reaches_wall"]):
                ax.set_title("search reaches grid edge", loc="right", fontsize=8.3, pad=6)
            if b:
                note = mach_summary(b)
            elif prev and vetoes:
                note = "Former density veto at " + ", ".join(f"{v:.1f}" for v in vetoes) + " kpc"
            elif faces:
                note = "Multiple groups   ·   " + ", ".join(f"{x:.1f}" for x in faces.values()) + " kpc"
            else:
                note = "No sampling band"
            ax.text(0, -0.24, note, ha="left", va="top", fontsize=8.15, transform=ax.transAxes)
    fig.text(0.535, 0.086, "Outward axial distance (kpc)", ha="center", fontsize=10)
    legend = [
        Line2D([], [], color=CURRENT, label="Current pressure"),
        Line2D([], [], color=INITIAL, ls="--", label="Initial pressure"),
        Line2D([], [], color=OTHER_FACE, label="Candidate face"),
        Line2D([], [], color=TRACER, ls=":", label="Local tracer tip"),
        Line2D([], [], color=FIXED, ls="--", lw=3, label="Fixed downstream (2 planes)"),
        Line2D([], [], color=PEAK, lw=3, label="Peak downstream (3 planes)"),
        Line2D([], [], color=UPSTREAM, lw=3, label="Upstream (2 planes)"),
        Patch(facecolor=TRACER, label="Lobe area (tracer > 0.001)"),
    ]
    fig.legend(handles=legend, loc="lower center", bbox_to_anchor=(0.5, 0.035), ncol=4,
               fontsize=8.5, frameon=False, handlelength=2.3, columnspacing=1.8)
    fig.text(0.5, 0.023, "Bars span the sampled cells at their volume-weighted mean pressure. "
             "The lower strip gives 0–100% tracer-defined lobe area.", ha="center", fontsize=8.1)
    fig.text(0.5, 0.007, "$M_p$ is the Mach number inferred from a pressure jump. Brackets give "
             "its 2-, 3- and 5-plane range. * marks a crest at the search limit.", ha="center", fontsize=8.1)
    fig.savefig(dest, dpi=175)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    args = parser.parse_args()
    profiles = by_side(args.data / "review_profiles.csv.gz")
    measures = by_side(args.data / "measurements.csv.gz")
    sides = by_side(args.data / "sides.csv")
    vetoes = by_side(VETOES)
    for keys, name in ((MAIN, "patrick_review_profiles"), (OTHER, "additional_review_profiles")):
        render_sheet(keys, args.data / (name + ".png"), profiles, measures, sides, vetoes)


if __name__ == "__main__":
    main()
