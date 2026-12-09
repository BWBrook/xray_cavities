"""Plot the fraction of delivered power recovered with each native lobe clock."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "docs/science/assets/dynamical_ages_by_case_2026-12-01/case_age.csv"
FIGURE = ROOT / "manuscript/figures/native_clock_power.png"
PANELS = (
    ("C-HI", "Cluster, high power"), ("C-LO", "Cluster, low power"),
    ("G-HI", "Group, high power"), ("G-LO", "Group, low power"),
)
SERIES = (
    ("enthalpy_over_delivery", "True age", "#292929", "D", "--"),
    ("sound_crossing_power_over_delivery", "Sound crossing", "#17648c", "o", "-"),
    ("buoyant_rise_power_over_delivery", "Buoyant rise", "#af4824", "s", "-"),
    ("refill_power_over_delivery", "Refill", "#71609a", "^", "-"),
)


def main():
    with TABLE.open(newline="") as table:
        samples = list(csv.DictReader(table))
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 4.7), sharex=True, sharey=True)
    for ax, (case, label) in zip(axes.flat, PANELS, strict=True):
        rows = sorted((r for r in samples if r["case"] == case),
                      key=lambda r: float(r["true_age_myr"]))
        ages = [float(row["true_age_myr"]) for row in rows]
        for column, name, color, marker, style in SERIES:
            powers = [100 * float(row[column]) for row in rows]
            ax.plot(ages, powers, label=name, color=color, ls=style, marker=marker,
                    lw=1.55, ms=4.4, markerfacecolor="white", markeredgewidth=1.0)
        ax.set_title(f"{case}   {label}", loc="left", fontsize=10.2)
        ax.set_yscale("log")
        ticks = (2, 5, 10, 20, 50, 100)
        ax.set_yticks(ticks, labels=[str(tick) for tick in ticks])
        ax.set_ylim(1.8, 115)
        ax.set_xticks((10, 20, 30, 40, 50))
        ax.set_xlim(7.5, 52.5)
        ax.minorticks_off()
        ax.tick_params(labelsize=9, length=3)
        ax.grid(axis="y", color="0.88", linewidth=0.55)
        ax.set_axisbelow(True)
        ax.spines[["right", "top"]].set_visible(False)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=4, loc="upper center", frameon=False, fontsize=10)
    fig.supxlabel("True source age (Myr)", y=0.022, fontsize=11)
    fig.supylabel("Inferred power / mean delivered power (%)", x=0.012, fontsize=11)
    fig.subplots_adjust(left=0.10, right=0.985, top=0.86, bottom=0.12,
                        hspace=0.34, wspace=0.12)
    fig.savefig(FIGURE, dpi=250)
    plt.close(fig)


if __name__ == "__main__":
    main()
