"""Measure physical dimming in the lobe area added or lost where both controls are empty."""

import csv
import gzip
import json
from collections import defaultdict

import numpy as np

from compare_compressive_front import HASH, write_rows
from measure_slab_velocity import PRIVATE, PUBLIC, archive, outline


def compare():
    receipt = json.loads((PUBLIC / "receipts.json").read_text())
    for name in ("initial_controls.csv", "annuli.csv.gz", "areas.csv"):
        if HASH(PUBLIC / name) != receipt["tables"][name]:
            raise ValueError(f"Archived slab table differs: {name}")

    def key(row):
        return row["case"], int(row["snapshot_index"]), row["depth"]

    controls = defaultdict(dict)
    with (PUBLIC / "initial_controls.csv").open() as stream:
        for row in csv.DictReader(stream):
            if row["cohort"] == "remaining_18" and row["hemisphere"] == "both":
                controls[key(row)][row["fit"]] = row["status"]
    clean = {k for k, fits in controls.items()
             if fits["old_initial"] == fits["initial_evolved_velocity"] == "empty"}
    arms = ("old", "velocity", "old_initial", "initial_evolved_velocity")
    profiles = defaultdict(list)
    with gzip.open(PUBLIC / "annuli.csv.gz", "rt") as stream:
        for row in csv.DictReader(stream):
            k = key(row)
            if k in clean and row["fit"] in arms:
                profiles[k, row["fit"]].append((float(row["r_center_kpc"]), float(row["log_slope_profile"])))
    with (PUBLIC / "areas.csv").open() as stream:
        scores = {key(r): r for r in csv.DictReader(stream)
                  if key(r) in clean and r["hemisphere"] == "both" and r["fit"] == "velocity"}

    rows = []
    for unit in receipt["units"]:
        case, index = unit["case"], unit["snapshot_index"]
        depths = sorted(depth for c, i, depth in clean if (c, i) == (case, index))
        if not depths:
            continue
        directory = PRIVATE / "turn34_four_case_slabs/native" / f"{case}_{index:04d}"
        _, grid, fields = archive.read_projection(directory, unit["emission_receipt_sha256"])
        lobe = fields["full"]["tracer_path"] > 0
        radius = np.hypot(grid.u[None, :], grid.z[:, None])
        digests = {(r["depth"], r["fit"]): r["outline_sha256"] for r in unit["maps"]}
        for depth in depths:
            k = case, index, depth
            current, initial = fields[depth]["current"], fields[depth]["initial"]
            dimmed = (initial > 0) & (current < 0.95 * initial)
            masks = {}
            for arm in arms:
                centres, values = np.array(sorted(profiles[k, arm])).T
                background = np.interp(radius, centres, values)
                image = current if arm in ("old", "velocity") else initial
                mask = outline(image, grid, background).mask
                if archive.array_sha(mask) != digests[depth, arm]:
                    raise ValueError(f"Outline differs at {k} {arm}")
                masks[arm] = mask
            if masks["old_initial"].any() or masks["initial_evolved_velocity"].any():
                raise ValueError(f"Nonempty control at {k}")
            gained = lobe & masks["velocity"] & ~masks["old"]
            lost = lobe & masks["old"] & ~masks["velocity"]
            row = {"case": case, "snapshot_index": index, "depth": depth}
            for name, pixels in (("full_lobe", lobe), ("dimmed_lobe", lobe & dimmed),
                                 ("gained", gained), ("gained_dimmed", gained & dimmed),
                                 ("lost", lost), ("lost_dimmed", lost & dimmed)):
                row[name + "_kpc2"] = float(grid.area[pixels].sum())
            for field, original in (("gained", "lobe_gained_vs_old"), ("lost", "lobe_lost_vs_old"),
                                    ("dimmed_lobe", "true_area_physically_dimmed"), ("full_lobe", "full_lobe")):
                if not np.isclose(row[field + "_kpc2"], float(scores[k][original + "_kpc2"]), rtol=1e-12, atol=1e-10):
                    raise ValueError(f"Published {field} area differs at {k}")
            rows.append(row)
    if {key(r) for r in rows} != clean:
        raise ValueError("Missing a case-age or depth with empty controls")
    return rows


if __name__ == "__main__":
    write_rows(PUBLIC / "clean_control_overlap.csv", compare())
