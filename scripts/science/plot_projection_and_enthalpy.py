"""Figure for the article from the public G-HI/20 pilot and detector tables."""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
from pathlib import Path

import matplotlib
import numpy as np
from PIL import Image

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LogNorm


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
PILOT = ASSETS / "ghi20_midplane_slabs_2026-11-25"
OUTPUT = ROOT / "manuscript/figures/xray_projection_and_enthalpy.png"
TEAL = "#007b75"
ORANGE = "#ae4c16"


def brightness_panels(fig, axes):
    source = PILOT / "maps.png"
    receipt = json.loads((PILOT / "score_receipt.json").read_text())
    # These are the two axes interiors in the specific published PNG.
    raster_hash = "48c8e7a3a72bbecae3acfb04e70b1dddb401e024050602ab90bf525a8db94551"
    if hashlib.sha256(source.read_bytes()).hexdigest() != raster_hash:
        raise ValueError("The published map layout has changed")
    extent = receipt["figure"]["display_extent_xz_kpc"]
    titles = ("(a) Full depth (±200 kpc)", "(b) Central slab (±10 kpc)")
    with Image.open(source) as image:
        for ax, left, title in zip(axes, [98, 878], titles, strict=True):
            pixels = image.crop((left, 66, left + 338, 404))
            ax.imshow(pixels, origin="upper", extent=extent, interpolation="nearest")
            ax.set(xticks=[-100, 0, 100], yticks=[-100, 0, 100], xlabel="Transverse position $x$ (kpc)")
            ax.set_title(title, loc="left")
    axes[0].set_ylabel("Jet-axis position $z$ (kpc)")
    limits = receipt["figure"]["shared_log_brightness_limits_mjy_sr"]
    scale = ScalarMappable(norm=LogNorm(*limits), cmap="Greys")
    bar = fig.colorbar(scale, ax=axes, fraction=0.045, pad=0.025, extend="both", ticks=[0.1, 1, 10, 100])
    bar.set_label("1-keV brightness (mJy sr$^{-1}$)")


def dimming_panel(ax):
    path = ASSETS / "four_case_midplane_slabs_2026-11-26/case_age_depth.csv"
    by_epoch = {}
    with path.open() as source:
        for row in csv.DictReader(source):
            age = row["case"], row["snapshot_index"]
            fractions = by_epoch.setdefault(age, {})
            fractions[row["depth"]] = 100 * float(row["dimmed_on_lobe_kpc2"]) / float(row["lobe_kpc2"])
    depths = ["full", "slab30", "slab10"]
    curves = np.array([[group[key] for key in depths] for group in by_epoch.values()])
    ax.plot(range(3), curves.T, color="#bfc4c7", linewidth=0.8, alpha=0.9)
    medians = np.median(curves, axis=0)
    ax.plot(range(3), medians, marker="o", color=TEAL, lw=2)
    for x, value in enumerate(medians):
        ax.annotate(f"{value:.0f}%", (x, value), xytext=(0, -13), textcoords="offset points",
                    ha="center", color=TEAL, weight="bold", bbox=dict(fc="white", ec="none", pad=0.25))
    ax.set(xticks=range(3), xticklabels=["±200", "±30", "±10"], xlim=(-0.18, 2.18),
           ylim=(-2, 102), yticks=[0, 25, 50, 75, 100], xlabel="Emitting depth about midplane (kpc)",
           ylabel="Share of projected lobe area (%)")
    ax.set_title("(c) Area dimmed by more than 5%", loc="left")


def enthalpy_panel(ax):
    path = ASSETS / "native_clocks_2026-11-28/side_clocks.csv"
    with path.open() as source:
        volumes = {(r["case"], r["snapshot_index"], r["side"]): float(r["volume_kpc3"])
                   for r in csv.DictReader(source)}
    methods = {"seed_grow_goal045": ("Seed/grow", TEAL),
               "deficit_threshold_observer_radial_0.05": ("Radial deficit", ORANGE)}
    ratios = {key: [] for key in methods}
    path = ASSETS / "heldout_xray_2026-11-24/scores.csv.gz"
    with gzip.open(path, "rt") as source:
        for r in csv.DictReader(source):
            if r["kind"] == "initial_null" or r["mode"] != "observer_refit" or r["correction"] != "retained_linear":
                continue
            volume = volumes[r["case"], r["snapshot_index"], r["hemisphere"]]
            ratios[r["method"]].append(float(r["revolution_volume_kpc3"]) / volume)
    ax.axvline(1, lw=0.8, ls="--", color="#333333")
    for method, (label, color) in methods.items():
        values = np.sort(ratios[method])
        fractions = np.arange(1, len(values) + 1) * 100 / len(values)
        ax.step(np.r_[0, values, 16], np.r_[0, fractions, 100], where="post", lw=1.7,
                label=label, color=color)
        ax.plot(np.median(values), 50, marker="o", color=color, markersize=4)
    ticks = [0, 0.1, 0.3, 1, 3, 10]
    ax.set_xscale("symlog", linthresh=0.1, linscale=0.7)
    ax.set(xlim=(-0.004, 16), xticks=ticks, xticklabels=["0", "0.1", "0.3", "1", "3", "10"],
           ylim=(-2, 102), yticks=[0, 25, 50, 75, 100], xlabel="Inferred / native enthalpy at known pressure",
           ylabel="Cumulative share of lobe sides (%)")
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("(d) Lobe enthalpy on 108 sides", loc="left")


def main():
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8})
    fig = plt.figure(figsize=(7.1, 5.55), layout="constrained")
    top, bottom = fig.subplots(2, 2, gridspec_kw={"height_ratios": [1.18, 0.92]})
    brightness_panels(fig, list(top))
    dimming_panel(bottom[0])
    enthalpy_panel(bottom[1])
    for ax in bottom:
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUTPUT, dpi=240)
    plt.close(fig)


if __name__ == "__main__":
    main()
