"""Check and summarise the matched full-depth and finite-slab scores."""

import argparse
import csv
import gzip
import json
import statistics
import zipfile
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from compare_compressive_front import HASH, write_rows
from measure_slab_velocity import ASSETS, DEPTHS, HALVES, WORK


FULL = ASSETS / "source_excluded_backgrounds_2026-11-25/scores.csv.gz"
PHYSICAL = ASSETS / "four_case_midplane_slabs_2026-11-26"


def read(path):
    with (gzip.open(path, "rt") if path.suffix == ".gz" else path.open()) as f:
        return list(csv.DictReader(f))


def key(row):
    return row["case"], int(row["snapshot_index"]), row["depth"], row["fit"], row["hemisphere"]


def close(a, b):
    if not np.isclose(float(a), float(b), rtol=5e-13, atol=1e-8):
        raise ValueError(f"Area check failed: {a} versus {b}")


def verify_native_delivery(directory, parent):
    jobs = json.loads((parent / "pbs.json").read_text())
    hashes = json.loads((parent / "result_hashes.json").read_text())
    if (len(jobs["jobs"]) != 19 or jobs["parent_state"] != "F" or not jobs["abort_end_mail"]
            or sorted(q["slot"] for q in jobs["jobs"]) != list(range(19))
            or any(q["state"] != "F" or q["exit_status"] != 0 for q in jobs["jobs"])):
        raise ValueError("Returned native velocity array did not finish cleanly")
    if len(hashes) != 38:
        raise ValueError("Need 19 complete native mask/receipt pairs")
    for name, digest in hashes.items():
        if HASH(parent / "masks" / name) != digest:
            raise ValueError(f"Remote/local hash mismatch for {name}")
    def seconds(value):
        h, m, s = map(int, value.split(":"))
        return 3600 * h + 60 * m + s
    record = {"array": jobs["array_number"], "completed_slots": len(jobs["jobs"]),
              "reserved_core_seconds": sum(q["ncpus"] * seconds(q["walltime"]) for q in jobs["jobs"]),
              "worker_cpu_seconds": sum(seconds(q["cput"]) for q in jobs["jobs"]),
              "checked_returned_files": len(hashes), "all_exit_zero": True,
              "end_and_abort_email_configured": jobs["abort_end_mail"],
              "returned_hash_manifest_sha256": HASH(parent / "result_hashes.json"),
              "pbs_accounting_sha256": HASH(parent / "pbs.json")}
    (directory / "native_accounting.json").write_text(json.dumps(record, indent=2) + "\n")


def summarize(directory, figure_dir):
    receipt = json.loads((directory / "receipts.json").read_text())
    if receipt["pending_slabs"]:
        raise ValueError("Full-cohort summary needs every native velocity exclusion")
    for name, digest in receipt["tables"].items():
        if HASH(directory / name) != digest:
            raise ValueError(f"Authoritative measurement table changed: {name}")
    r = read(directory / "areas.csv")
    nulls = read(directory / "initial_controls.csv")
    support = read(directory / "fit_support.csv")
    by = {key(a): a for a in r}
    if len(r) != 19 * 2 * 2 * 3 or len(by) != len(r) or len(nulls) != 19 * 2 * 3 * 3:
        raise ValueError("Incomplete three-side slab score or control coverage")
    units = sorted({k[:2] for k in by})
    for case, idx in units:
        for d in DEPTHS:
            for arm in ("old", "velocity"):
                neg, pos, both = [by[case, idx, d, arm, h] for h in HALVES]
                for k in ("full_lobe_kpc2", "slab_lobe_kpc2", "lobe_outside_aperture_kpc2", "true_area_physically_dimmed_kpc2",
                          "selected_kpc2", "overlap_kpc2", "missed_kpc2", "false_exterior_kpc2",
                          "lobe_lost_vs_old_kpc2", "lobe_gained_vs_old_kpc2", "exterior_lost_vs_old_kpc2", "exterior_gained_vs_old_kpc2"):
                    if both[k] != "":
                        close(float(neg[k]) + float(pos[k]), both[k])
                for item in (neg, pos, both):
                    if item["status"] == "ok":
                        close(float(item["overlap_kpc2"]) + float(item["false_exterior_kpc2"]), item["selected_kpc2"])
                        close(float(item["overlap_kpc2"]) + float(item["missed_kpc2"]), item["full_lobe_kpc2"])
                        if arm == "velocity":
                            old = by[case, idx, d, "old", item["hemisphere"]]
                            for prefix, field in (("lobe", "overlap_kpc2"), ("exterior", "false_exterior_kpc2")):
                                close(float(old[field]) + float(item[prefix + "_gained_vs_old_kpc2"])
                                      - float(item[prefix + "_lost_vs_old_kpc2"]), item[field])
    for path in ("case_age_depth.csv", "pilot_case_age_depth.csv"):
        for a in read(PHYSICAL / path):
            if a["depth"] not in DEPTHS:
                continue
            measured = by[a["case"], int(a["snapshot_index"]), a["depth"], "old", "both"]
            close(a["dimmed_on_lobe_kpc2"], measured["true_area_physically_dimmed_kpc2"])
            close(a["dimmed_off_lobe_in_search_kpc2"], measured["dimmed_exterior_in_search_kpc2"])
    full = {}
    for a in read(FULL):
        if a["angle"] != "0" or a["kind"] == "initial_null":
            continue
        arm = {("original", "flat"): "old", ("speed_100", "log_slope"): "velocity"}.get((a["arm"], a["continuation"]))
        if arm:
            full[a["case"], int(a["index"]), arm, a["side"]] = a
    bipolar = [a for a in r if a["hemisphere"] == "both"]
    summary = []
    for cohort in ("remaining_18", "exposed_pilot", "C-HI", "C-LO", "G-HI", "G-LO"):
        scope = [a for a in bipolar if a["cohort"] == cohort or a["case"] == cohort]
        for d in DEPTHS:
            for arm in ("old", "velocity"):
                rows = [a for a in scope if a["depth"] == d and a["fit"] == arm]
                defined = [a for a in rows if a["status"] == "ok"]
                matched = [(a, full[a["case"], int(a["snapshot_index"]), arm, "both"]) for a in defined]
                if any(b["status"] != "ok" for a, b in matched):
                    raise ValueError("Matched full-depth fit unavailable")
                def total(k):
                    return sum(float(a[k]) for a in defined)
                def median(k):
                    vals = [float(a[k]) for a in defined if a[k] != ""]
                    return statistics.median(vals) if vals else None
                velocities = [a for a in rows if a["fit"] == "velocity"]
                source = [a for a in support if a["depth"] == d and a["fit"] == arm and
                          (a["cohort"] == cohort or a["case"] == cohort)]
                full_cov = [float(b["completeness"]) for _, b in matched]
                summary.append({"cohort": cohort, "depth": d, "fit": arm, "case_ages": len(rows),
                                "defined": len(defined), "undefined": len(rows) - len(defined),
                                "empty": sum(a["empty"] == "True" for a in defined),
                                "aperture_touch": sum(a["selection_touches_aperture"] == "True" for a in defined),
                                "outside_aperture": sum(float(a["lobe_outside_aperture_kpc2"]) > 0 for a in rows),
                                "source_hits_native_face": sum(a["native_tracer_face_contact"] == "True" for a in rows),
                                "source_extends_beyond_exclusion_in_fit": sum(a["exclusion_covers_full_lobe_in_fit"] == "False" for a in source) if velocities else None,
                                "cases_gap_at_centre": sum(float(a["central_gap_kpc"] or 0) > 0 for a in source),
                                "max_gap_kpc": max((float(a["central_gap_kpc"] or 0) for a in source), default=None),
                                "median_completeness": median("completeness"), "median_nonempty_purity": median("purity"),
                                "matched_full_depth_median_completeness": statistics.median(full_cov) if full_cov else None,
                                "beats_matched_full_depth_coverage": sum(float(a["completeness"]) > float(b["completeness"]) for a, b in matched),
                                "median_direct_dimming_fraction": median("fraction_of_lobe_dimmed"),
                                "summed_lobe_kpc2": total("full_lobe_kpc2"), "summed_overlap_kpc2": total("overlap_kpc2"),
                                "summed_false_exterior_kpc2": total("false_exterior_kpc2"),
                                **{k: total(k) for k in ("lobe_lost_vs_old_kpc2", "lobe_gained_vs_old_kpc2",
                                                         "exterior_lost_vs_old_kpc2", "exterior_gained_vs_old_kpc2")}})
    write_rows(directory / "cohort_summary.csv", summary)
    csummary = []
    for cohort in ("remaining_18", "exposed_pilot"):
        for d in DEPTHS:
            for arm in ("old_initial", "true_initial_velocity", "initial_evolved_velocity"):
                n = [a for a in nulls if a["hemisphere"] == "both" and a["cohort"] == cohort and a["depth"] == d and a["fit"] == arm]
                s = Counter(a["status"] for a in n)
                areas = [float(a["false_area_kpc2"]) for a in n if a["false_area_kpc2"]]
                csummary.append({"cohort": cohort, "depth": d, "fit": arm, "images": len(n),
                                 "distinct_image_mask_pairs": len({(a["initial_image_sha256"], a["initial_exclusion_sha256"]) for a in n}),
                                 "empty": s["empty"], "false_outline": s["false_outline"], "undefined": s["undefined"],
                                 "incomplete_support": s["incomplete_support"],
                                 "false_area_min_kpc2": min(areas, default=None), "false_area_max_kpc2": max(areas, default=None)})
    write_rows(directory / "control_summary.csv", csummary)
    plot(summary, directory / "slab_comparison.png")
    if figure_dir is not None:
        titles = [f"{c}_{i:04d}" for c, i in units]
        if not all((figure_dir / (u + ".png")).is_file() for u in titles):
            raise ValueError("A two-depth comparison figure is missing")
        html = ['<!doctype html><meta charset="utf-8"><title>Slab velocity fits</title>',
                '<style>body{font:16px sans-serif;margin:auto;max-width:1080px} img{width:100%}</style>',
                '<h1>Midplane slab fits at 1 keV</h1><p>Both depths are shown for each case. G-HI/20 is the exposed pilot.</p>']
        html.extend(f'<section><h2>{u}</h2><a href="{u}.png"><img loading="lazy" src="{u}.png" alt="Deficit maps, fixed outlines, velocity exclusion and radial fits for {u}"></a></section>' for u in titles)
        (figure_dir / "index.html").write_text("\n".join(html) + "\n")
        panel_archive = figure_dir.parent / "slab_velocity_panels.zip"
        with zipfile.ZipFile(panel_archive, "w") as z:
            for name in ["index.html", *(u + ".png" for u in titles)]:
                z.writestr(zipfile.ZipInfo(name), (figure_dir / name).read_bytes())
        (directory / "figure_receipt.json").write_text(json.dumps({
            "sheets": len(titles), "archive_sha256": HASH(panel_archive),
            "archive_bytes": panel_archive.stat().st_size,
            "plotter_sha256": HASH(Path(__file__).with_name("plot_slab_velocity.py")),
            "cohort_figure_sha256": HASH(directory / "slab_comparison.png"),
        }, indent=2) + "\n")


def plot(rows, path):
    fig, axes = plt.subplots(1, 2, figsize=(8.3, 3.6), layout="constrained")
    for dep, color in zip(DEPTHS, ("#d06431", "#117d84"), strict=True):
        data = [r for r in rows if r["cohort"] == "remaining_18" and r["depth"] == dep]
        lab = f"±{dep[4:]} kpc"
        axes[0].plot([0, 1], [100 * r["median_completeness"] for r in data], color=color, marker="o", lw=2, label=lab)
        axes[1].plot([0, 1], [r["summed_false_exterior_kpc2"] / 1000 for r in data], color=color, marker="o", lw=2, label=lab)
    axes[0].set_ylabel("Median lobe coverage (%)")
    axes[0].set_ylim(0, 100)
    axes[1].set_ylabel("Total false exterior area (10³ kpc²)")
    axes[1].set_ylim(bottom=0)
    for ax in axes:
        ax.set_xticks([0, 1], ["Unmasked", "Velocity-excluded"])
        ax.set_xlim(-.22, 1.22)
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", alpha=.18)
    axes[1].legend(frameon=False)
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory", type=Path, required=True)
    p.add_argument("--figures", type=Path)
    p.add_argument("--native-return", type=Path, default=WORK)
    args = p.parse_args()
    summarize(args.directory, args.figures)
    verify_native_delivery(args.directory, args.native_return)
