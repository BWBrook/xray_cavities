"""Rank the three native clocks at each epoch by their error in elapsed age."""
import argparse
import math
from pathlib import Path

from native_cavity_clocks import ASSETS, CLOCKS, SELECTION, SIDES
from build_four_case_cavity_age_method_comparison import read_rows, write_rows


DEST = ASSETS.parent / "dynamical_ages_by_case_2026-12-01"
COLORS = {"sound_crossing": "#17648c", "buoyant_rise": "#af4824", "refill": "#71609a"}
LABELS = {"sound_crossing": "Sound crossing", "buoyant_rise": "Buoyant rise", "refill": "Refill"}


def closest(age_ratios):
    return min(CLOCKS, key=lambda method: abs(math.log(age_ratios[method])))


def build():
    pairs = {(r["case"], int(r["snapshot_index"]), r["clock"]): r
             for r in read_rows(ASSETS / "bipolar_powers.csv")}
    sides = {(r["case"], int(r["snapshot_index"]), r["side"]): r
             for r in read_rows(ASSETS / "side_clocks.csv")}
    if (set(pairs) != {(*key, m) for key in SELECTION for m in CLOCKS}
            or set(sides) != {(*key, s) for key in SELECTION for s in SIDES}):
        raise ValueError("Bipolar and side tables must cover the same 19 case-ages")
    output = []
    for case, index in SELECTION:
        key = (case, index)
        sample = {m: pairs[(*key, m)] for m in CLOCKS}
        reference = sample["sound_crossing"]
        age = float(reference["true_age_myr"])
        by_side = [sides[(*key, s)] for s in SIDES]
        h = [float(r["enthalpy_2p5pv_erg"]) for r in by_side]
        ratios = {m: float(r["effective_age_over_true"]) for m, r in sample.items()}
        for clock in CLOCKS:
            direct = sum(h) / sum(w / float(r[f"{clock}_myr"]) for w, r in zip(h, by_side, strict=True))
            if not math.isclose(direct / age, ratios[clock], rel_tol=2e-12):
                raise ValueError(f"Side-weighted ages disagree at {key}, {clock}")
        union = sum(h) / sum(w / float(r["buoyant_union_myr"]) for w, r in zip(h, by_side, strict=True)) / age
        best = closest(ratios)
        row = dict(case=case, index=index, true_age_myr=age,
                   closest_by_age=best, closest_age_over_true=ratios[best],
                   closest_with_union_area=closest(ratios | {"buoyant_rise": union}),
                   union_buoyant_age_over_true=union,
                   enthalpy_over_delivery=float(reference["true_age_power_over_delivery"]),
                   mean_delivered_power_erg_s=float(reference["mean_delivered_power_erg_s"]))
        for side, r in zip(SIDES, by_side, strict=True):
            row[f"{side}_closest"] = closest({m: float(r[f"{m}_over_true_age"]) for m in CLOCKS})
            row[f"{side}_formal_buoyant_speed_over_sound"] = float(r["buoyant_speed_km_s"])/float(r["sound_speed_km_s"])
        for method, r in sample.items():
            row[f"{method}_age_over_true"] = ratios[method]
            row[f"{method}_power_over_delivery"] = float(r["power_over_mean_delivery"])
        output.append(row)
    return output


def plot(rows, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(8.2, 5.5), sharex=True, sharey=True)
    for ax, case in zip(axes.flat, ("C-HI", "C-LO", "G-HI", "G-LO"), strict=True):
        selected = [r for r in rows if r["case"] == case]
        for clock, marker in zip(CLOCKS, ("o", "s", "^"), strict=True):
            ax.plot([r["true_age_myr"] for r in selected],
                    [r[clock + "_age_over_true"] for r in selected], marker=marker, ms=4,
                    lw=1.6, label=LABELS[clock], color=COLORS[clock])
        ax.axhline(1, color="0.35", lw=0.9, ls="--")
        ax.set_title(case, loc="left", fontsize=11)
        ax.set_yscale("log")
        ax.set_yticks([1, 2, 4, 8, 16], labels=["1", "2", "4", "8", "16"])
        ax.set_ylim(0.85, 21)
        ax.set_xticks([10, 20, 30, 40, 50])
        ax.grid(axis="y", which="major", lw=0.4, alpha=0.35)
        ax.spines[["top", "right"]].set_visible(False)
    fig.supxlabel("Elapsed source age (Myr)", fontsize=11, y=0.02)
    fig.supylabel("Estimated age / elapsed age", fontsize=11, x=0.025)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False)
    fig.subplots_adjust(top=0.87, bottom=0.12, left=0.11, right=0.98, hspace=0.34, wspace=0.15)
    fig.savefig(target, dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEST)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    data = build()
    write_rows(output / "case_age.csv", data)
    plot(data, output / "clock_bias.png")
