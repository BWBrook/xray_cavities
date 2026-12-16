"""Plot whole-lobe enthalpy and regional energy changes per measured injector delivery."""
import argparse
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from four_case_energy_partition import PUBLISHED, checked, csv_rows
from restate_native_delivery import CASES, ROOT


AGES = (10, 20, 30, 40, 50)
OUTPUT = ROOT / "manuscript/figures/native_delivered_energy_partition.png"
ENERGY_RECEIPT = "e0ea49059f1dbb85089d342d35a958e56d86f333231d77795507293043e48593"
SWEEP = ROOT / "docs/science/assets/lobe_tracer_sweep_2026-12-15/bipolar.csv"
SWEEP_SHA = "3575614ebc187013d745e0bcddf5f278b6ea8c4a78fae9e2cd9a9e6c029f795f"


def load_points():
    energy = json.loads(checked(PUBLISHED / "verification.json", ENERGY_RECEIPT))

    def table(name, **selection):
        data = csv_rows(checked(PUBLISHED / name, energy["products_sha256"][name]))
        selected = {}
        for row in data:
            if all(row[field] == value for field, value in selection.items()):
                key = row["case"], int(row["snapshot_index"])
                if key in selected:
                    raise ValueError(f"Duplicate {name} row at {key}")
                selected[key] = row
        return selected

    snapshots = table("snapshots.csv")
    cocoon = table("box_components.csv", aperture="whole_grid", region="cocoon")
    ambient = table("selected_age_components.csv", aperture="R100", region="ambient", snapshot_index="30")
    selected = [(c, i) for c, last in CASES.items() for i in AGES if i <= last]
    limits = {}
    for r in csv_rows(checked(SWEEP, SWEEP_SHA)):
        cut = float(r["cut"])
        if cut in (.0001, .001, .01):
            key = r["case"], int(r["snapshot_index"]), cut
            if key in limits:
                raise ValueError("Duplicate threshold")
            limits[key] = float(r["enthalpy_over_delivery"])
    if set(limits) != {(c, i, cut) for c, i in selected for cut in (.0001, .001, .01)}:
        raise ValueError("Expected three thresholds for every plotted age")
    if set(ambient) != {(case, 30) for case in CASES}:
        raise ValueError("Expected an ambient thermal measurement in each case at 30 Myr")

    points = []
    for case, i in selected:
        snap, region = snapshots[case, i], cocoon[case, i]
        age = float(snap["actual_age_myr"])
        gas = float(snap["cumulative_net_gas_delivery_erg"])
        row = {"case": case, "index": i, "age": age}
        quantities = [
            ("primary", snap, "native_lobe_2p5pV_erg", "native_lobe_2p5pV_over_delivery"),
            ("comparison", snap, "native_lobe_4pV_erg", "native_lobe_4pV_over_delivery"),
            ("cocoon", region, "total_delta_erg", "total_over_delivery"),
        ]
        if i == 30:
            quantities.append(("ambient", ambient[case, i], "thermal_delta_erg", "thermal_over_delivery"))
        for key, r, erg, ratio in quantities:
            if gas <= 0 or float(r["cumulative_net_gas_delivery_erg"]) != gas or float(r["actual_age_myr"]) != age:
                raise ValueError(f"Invalid supply or unmatched output time at {case}/{i}")
            row[key] = float(r[erg]) / gas
            if not math.isclose(row[key], float(r[ratio]), rel_tol=2e-11, abs_tol=2e-11):
                raise ValueError(f"Published ratio differs at {case}/{i}: {ratio}")
        if not math.isclose(row["comparison"], 1.6 * row["primary"], rel_tol=2e-11):
            raise ValueError(f"Enthalpy convention differs at {case}/{i}")
        row["lower"], central, row["upper"] = [limits[case, i, cut] for cut in (.01, .001, .0001)]
        if not (row["lower"] < central < row["upper"] and math.isclose(central, row["primary"], rel_tol=2e-11)):
            raise ValueError(f"Threshold comparison differs at {case}/{i}")
        points.append(row)
    return points


def build(path):
    points = load_points()
    fig, axes = plt.subplots(2, 2, figsize=(10.2, 7.2), sharex=True, sharey=True)
    colors = ("#0072B2", "#B45309", "#008260", "#8B4781")
    for ax, case in zip(axes.flat, CASES, strict=True):
        rows = [r for r in points if r["case"] == case]
        ages = [r["age"] for r in rows]
        ax.fill_between(ages, [r["lower"] for r in rows], [r["upper"] for r in rows],
                        color="#BCDEF3", lw=0, zorder=1, label="2.5pV at 0.01% to 1% jet mass cuts")
        for key, name, color, marker, line, width in (
            ("primary", "Lobe 2.5pV at 0.1%", colors[0], "o", "-", 2.2),
            ("comparison", "Lobe 4pV at 0.1%", colors[1], "s", "--", 1.25),
            ("cocoon", "Lobe ΔE", colors[2], "^", "-", 1.55),
        ):
            ax.plot(ages, [r[key] for r in rows], color=color, marker=marker, markersize=5.2,
                    markerfacecolor="white" if key == "comparison" else color, linewidth=width, ls=line,
                    zorder=3 if key == "primary" else 2, label=name)
        ambient, = [r for r in rows if "ambient" in r]
        ax.plot(ambient["age"], ambient["ambient"], linestyle="none", marker="D", markersize=9,
                markeredgewidth=1.5, markeredgecolor=colors[3], markerfacecolor="none", zorder=4,
                label=r"Ambient $\Delta E_{\rm thermal}$ in R100 (30 Myr)")
        ax.set(title=case, xlim=(7.5, 52.5), ylim=(-.25, 1.75), xticks=AGES, yticks=(-.25, 0, .5, 1, 1.5))
        ax.axhline(1, color=".38", ls=":", lw=1.0, zorder=0)
        ax.axhline(0, color=".6", lw=.7, zorder=0)
        ax.grid(axis="y", color=".90", lw=.65)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.supylabel("Energy / net injector gas delivery $D(t)$", x=.018, y=.57, fontsize=11)
    fig.supxlabel("Actual simulation age (Myr)", y=.107, fontsize=11)
    order = (1, 0, 2, 3, 4)
    fig.legend([handles[i] for i in order], [labels[i] for i in order], loc="lower center",
               bbox_to_anchor=(.5, .012), ncols=3, frameon=False, fontsize=9, columnspacing=1.4)
    fig.subplots_adjust(left=.09, right=.985, top=.95, bottom=.185, wspace=.085, hspace=.22)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=215, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUTPUT)
    build(parser.parse_args().out)
