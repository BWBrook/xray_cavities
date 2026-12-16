"""Regenerate both brief figures from public, checked tables."""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from plot_native_component_comparison import load_points

ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "manuscript/figures"
SCORES = ROOT / "docs/science/assets/peak_ellipse_scores_2026-12-16/primary.csv"
INK, BLUE, GREY = "#153044", "#006D98", "#DBE5EB"
NAMES = {"C-HI": "Cluster, high power", "C-LO": "Cluster, low power",
         "G-HI": "Group, high power", "G-LO": "Group, low power"}
METHODS = {"seed_grow": "Seed-and-grow", "radial": "Radial deficit", "image_tip": "Rim ellipse"}


def canvas(height):
    fig, ax = plt.subplots(figsize=(8.4, height))
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, labelsize=11, labelcolor=INK, pad=8)
    return fig, ax


def energy_plot(path):
    data = {r["case"]: r for r in load_points() if r["index"] == 30}
    fig, ax = canvas(2.85)
    ax.set(xlim=(0, 125), ylim=(-.58, 3.95), xticks=range(0, 101, 20),
           xticklabels=[f"{v}%" for v in range(0, 101, 20)], yticks=[3, 2, 1, 0],
           yticklabels=list(NAMES.values()))
    for x in range(0, 101, 20):
        ax.vlines(x, -.52, 3.45, color="#789BAD" if x == 100 else GREY, linewidth=1)
    ax.text(0, 3.69, "Share of jet energy recovered at 30 Myr", fontsize=11.5, weight="bold", color=INK)
    ax.text(115, 3.69, "At 0.1%", ha="center", fontsize=11, weight="bold", color=INK)
    ax.axhline(1.5, color=GREY, lw=1)
    for i, k in enumerate(NAMES):
        y = 3-i
        lo, mid, hi = (100*data[k][key] for key in ("lower", "primary", "upper"))
        ax.plot([lo, hi], [y, y], color=BLUE, lw=2.4, marker="|", ms=11, mew=2)
        ax.scatter(mid, y, s=115, color=BLUE, edgecolor="white", zorder=4, lw=1.25)
        ax.text(115, y, f"{mid:.1f}%", va="center", ha="center", color=BLUE, fontsize=12, weight="bold")
    fig.subplots_adjust(left=.262, right=.991, top=.962, bottom=.157)
    fig.savefig(path, dpi=225)
    plt.close(fig)


def counts():
    with SCORES.open() as fp:
        scores = [r for r in csv.DictReader(fp) if r["kind"] == "science"]
    arms = {}
    cohort = None
    for key in METHODS:
        rows = [r for r in scores if r["arm"] == key]
        sides = {(r["unit_id"], r["hemisphere"]) for r in rows}
        if (len(sides) != 72 or len(rows) != 72 or (cohort is not None and cohort != sides)
                or any(float(r["cut"]) != .001 for r in rows)):
            raise ValueError("Expected the matched 72 primary views of lobe sides")
        cohort = sides
        within = sum(.5 <= float(r["volume_ratio"]) <= 2 for r in rows)
        empty = sum(r["nondetection"] == "True" for r in rows)
        arms[key] = (within, len(rows)-within-empty, empty)
    return arms


def scores_plot(path):
    fig, ax = canvas(2.38)
    colours = [BLUE, "#E8A154", GREY]
    labels = ["Within a factor of two", "Off by more than twofold", "No outline"]
    ax.set(xlim=(0, 72), ylim=(-.5, 2.5), xticks=[], yticks=[2, 1, 0], yticklabels=list(METHODS.values()))
    for i, sizes in enumerate(counts().values()):
        start = 0
        for j, n in enumerate(sizes):
            if not n:
                continue
            ax.barh(2-i, n, .69, left=start, color=colours[j], edgecolor="white", lw=1.3)
            ax.text(start+n/2, 2-i, str(n), ha="center", va="center",
                    color="white" if j == 0 else INK, fontsize=13, weight="bold")
            start += n
    fig.legend([Patch(color=c) for c in colours], labels, labelcolor=INK, fontsize=11,
               loc="upper center", ncols=3, columnspacing=1.65, frameon=False, handlelength=1.25)
    fig.subplots_adjust(left=.211, right=.992, top=.757, bottom=.02)
    fig.savefig(path, dpi=225)
    plt.close(fig)


if __name__ == "__main__":
    energy_plot(FIGURES/"brief_tracer_edge.png")
    scores_plot(FIGURES/"brief_volume_scores.png")
