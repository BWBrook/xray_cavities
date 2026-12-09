"""Figure for the article from the public G-HI/20 pilot and detector tables."""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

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
VOLUME_TABLES = ASSETS / "draft_revision_2026-12-09/volume"
TEAL = "#007b75"
ORANGE = "#ae4c16"
METHODS = {"seed_grow_goal045": ("Seed/grow", TEAL),
           "deficit_threshold_observer_radial_0.05": ("Radial deficit", ORANGE)}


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


def volume_results():
    volumes = {}
    with ZipFile(ASSETS / "native_clocks_2026-11-28/native_receipts.zip") as source:
        for filename in source.namelist():
            receipt = json.loads(source.read(filename))
            for side, fields in receipt["sides"].items():
                key = receipt["case"], receipt["index"], side
                volume = fields["volume_kpc3"]
                if key in volumes or volume <= 0:
                    raise ValueError(f"Duplicate or non-positive native volume at {key}")
                volumes[key] = volume
    expected = {(case, age, side, view) for case, age, side in volumes if (case, age) != ("G-HI", 20)
                for view in (0, 45, 90)}
    seen = {method: set() for method in METHODS}
    rows = []
    path = ASSETS / "heldout_xray_2026-11-24/scores.csv.gz"
    with gzip.open(path, "rt") as source:
        for r in csv.DictReader(source):
            if r["kind"] != "science" or r["mode"] != "observer_refit" or r["correction"] != "retained_linear":
                continue
            case, age, side, view = r["case"], int(r["snapshot_index"]), r["hemisphere"], int(r["view_deg"])
            key = case, age, side, view
            method = r["method"]
            if key in seen[method]:
                raise ValueError(f"Duplicate test side for {method} at {key}")
            seen[method].add(key)
            native = volumes[case, age, side]
            outline = float(r["revolution_volume_kpc3"])
            fraction = float(r["truth_fraction_inside_candidate_aperture"])
            if not 0 < fraction <= 1 or (outline == 0) != (r["nondetection"] == "True"):
                raise ValueError(f"Invalid target fraction or empty outline at {key}")
            rows.append(dict(method=method, case=case, snapshot_index=age, view_deg=view, side=side,
                             target_fraction_inside_120_kpc=fraction,
                             aperture_group="enclosed" if fraction == 1 else "extends",
                             outline_contacts_aperture=r["aperture_contact"] == "True",
                             det05_side_passes=r["generalization_criterion_passed"] == "True",
                             native_volume_kpc3=native, outline_volume_kpc3=outline,
                             outline_over_native=outline / native))
    if len(expected) != 108 or any(keys != expected for keys in seen.values()):
        raise ValueError("Expected both methods on 108 held-out sides, excluding the G-HI/20 pilot")
    summaries = []
    for method in METHODS:
        for group in ("all", "enclosed", "extends"):
            subset = [r for r in rows if r["method"] == method and (group == "all" or r["aperture_group"] == group)]
            values = np.array([r["outline_over_native"] for r in subset])
            summaries.append(dict(method=method, aperture_group=group, sides=len(subset),
                                  case_ages=len({(r["case"], r["snapshot_index"]) for r in subset}),
                                  median=np.median(values), minimum=values.min(), maximum=values.max(),
                                  empty=np.count_nonzero(values == 0),
                                  within_factor_two=np.count_nonzero((values >= 0.5) & (values <= 2)),
                                  above_unity=np.count_nonzero(values > 1), above_two=np.count_nonzero(values > 2),
                                  outlines_touching_aperture=sum(r["outline_contacts_aperture"] for r in subset),
                                  passing_det05=sum(r["det05_side_passes"] for r in subset)))
    VOLUME_TABLES.mkdir(parents=True, exist_ok=True)
    for filename, table in (("side_volume_ratios.csv", rows), ("aperture_summary.csv", summaries)):
        with (VOLUME_TABLES / filename).open("w", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=table[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    return rows, summaries


def enthalpy_panel(ax, rows, summaries):
    ax.axvline(1, ymax=0.87, lw=0.8, ls="--", color="#505050")
    labels = []
    for i, (group, middle) in enumerate((("enclosed", 2.05), ("extends", 0.65))):
        for j, (method, (name, color)) in enumerate(METHODS.items()):
            summary, = [r for r in summaries if r["method"] == method and r["aperture_group"] == group]
            values = [r["outline_over_native"] for r in rows if r["method"] == method and r["aperture_group"] == group]
            y = middle + (0.29 if j == 0 else -0.29)
            ax.plot(values, np.full(len(values), y), ls="none", marker="|", ms=6, alpha=0.43, color=color)
            median = summary["median"]
            ax.plot(median, y, marker="o", ls="none", ms=5.6, color=color, mec="white", mew=0.45,
                    label=name if i == 0 else None)
            ax.annotate(f"{median:.2f}", (median, y), xytext=(0, 5), textcoords="offset points",
                        ha="center", color=color, fontsize=7.5, weight="bold")
            if j == 0:
                labels.append(f"{group.capitalize()}\n({summary['sides']} sides)")
    ax.set_xscale("symlog", linthresh=0.1, linscale=0.7)
    ax.set(xlim=(-0.006, 16), xticks=[0, 0.1, 0.3, 1, 3, 10], xticklabels=["0", "0.1", "0.3", "1", "3", "10"],
           ylim=(-0.08, 3.07), yticks=[2.05, 0.65], yticklabels=labels,
           xlabel=r"Inferred / native ratio, $H_\mathrm{X}/H = V_\mathrm{X}/V$")
    ax.legend(frameon=False, loc="upper left", ncols=2, columnspacing=1.0, handlelength=0.8, borderpad=0.1)
    ax.set_title("(d) At supplied native lobe pressure", loc="left")


def main():
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
                         "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8})
    fig = plt.figure(figsize=(7.1, 5.55), layout="constrained")
    top, bottom = fig.subplots(2, 2, gridspec_kw={"height_ratios": [1.18, 0.92]})
    brightness_panels(fig, list(top))
    dimming_panel(bottom[0])
    rows, summaries = volume_results()
    enthalpy_panel(bottom[1], rows, summaries)
    for ax in bottom:
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUTPUT, dpi=240)
    plt.close(fig)


if __name__ == "__main__":
    main()
