"""Compare native lobe pressure with two pre-jet references on the 19 paper epochs."""
import bisect
import csv
import gzip
import hashlib
import json
import math
import zipfile
from pathlib import Path


ASSETS = Path(__file__).resolve().parents[2] / "docs/science/assets"
CLOCK = ASSETS / "native_clocks_2026-11-28"
PARTITION = ASSETS / "four_case_energy_partition_2026-11-26"
OUTPUT = ASSETS / "draft_revision_2026-12-09/pressure"


def pressure_at(radius, profile):
    """Interpolate log pressure in log radius between the two enclosing cells."""
    radii, pressures = profile
    if radius == radii[-1]:
        return pressures[-1]
    upper = bisect.bisect_right(radii, radius)
    if not 0 < upper < len(radii):
        raise ValueError(f"Centroid falls outside the initial pressure profile: {radius}")
    lo, hi = radii[upper - 1], radii[upper]
    weight = math.log(radius / lo) / math.log(hi / lo)
    return pressures[upper - 1] * (pressures[upper] / pressures[upper - 1]) ** weight


def write_rows(name, rows):
    with (OUTPUT / name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    run = json.loads((CLOCK / "native_run.json").read_bytes())
    profile_file = CLOCK / "initial_atmospheres.csv"
    if hashlib.sha256(profile_file.read_bytes()).hexdigest() != run["compact_initial_atmospheres_sha256"]:
        raise ValueError("Time-zero atmosphere differs from the clock registration")
    profiles = {}
    with profile_file.open() as stream:
        for row in csv.DictReader(stream):
            radii, pressures = profiles.setdefault(row["environment"], ([], []))
            radius, pressure = float(row["radius_kpc"]), float(row["pressure_code"])
            if pressure <= 0 or (radii and radius <= radii[-1]):
                raise ValueError("Invalid time-zero atmosphere")
            radii.append(radius)
            pressures.append(pressure)
    with gzip.open(PARTITION / "native_fixed_stocks.json.gz") as stream:
        fixed = json.load(stream)
    with (PARTITION / "snapshots.csv").open() as stream:
        delivery = {(row["case"], int(row["snapshot_index"])): row for row in csv.DictReader(stream)}
    hashes = {(job["case"], job["index"]): job["sha256"] for job in run["jobs"]}
    cohort = [(case, age) for case in ("C-HI", "C-LO", "G-HI", "G-LO")
              for age in (10, 20, 30, 40, 50) if (case, age) != ("G-HI", 50)]
    if set(hashes) != set(cohort) or len(run["jobs"]) != len(cohort):
        raise ValueError("Incomplete or duplicate native clock receipts")
    sides, lobes, increments = [], [], []
    with zipfile.ZipFile(CLOCK / "native_receipts.zip") as archive:
        for case, index in cohort:
            data = archive.read(f"{case}_{index:04d}.json")
            clock = json.loads(data)
            snap = fixed["cases"][case]["snapshots"][index]
            source = delivery[case, index]
            if (hashlib.sha256(data).hexdigest() != hashes[case, index]
                    or (clock["case"], clock["index"], snap["index"]) != (case, index, index)
                    or snap["native_input_sha256"]["current_h5"] != clock["native_sha256"]
                    or source["fixed_snapshot_sha256"] != snap["snapshot_sha256"]
                    or set(clock["sides"]) != {"negative_z", "positive_z"}):
                raise ValueError(f"Inconsistent receipt identity for {case}/{index}")
            pair = []
            for side_name, side in sorted(clock["sides"].items()):
                volume, pv = side["volume_kpc3"], side["pv_erg"]
                # Code pressure from erg divided by the energy in one code pressure-volume unit.
                pressure = pv / (volume * clock["quadrature"]["unit_energy_erg"])
                radius = math.hypot(*(side[f"centroid_{axis}_kpc"] for axis in "xyz"))
                p0 = pressure_at(radius, profiles[case[0]])
                sides.append(dict(case=case, snapshot_index=index, side=side_name,
                                  centroid_radius_kpc=radius, mean_lobe_pressure_code=pressure,
                                  initial_centroid_pressure_code=p0, initial_over_lobe_pressure=p0 / pressure))
                pair.append(pv)
            stocks = dict(zip(fixed["stock_columns"], snap["stocks"]["whole_grid"]["cocoon"], strict=True))
            pv = math.fsum(pair)
            if not math.isclose(pv, snap["pi_erg"], rel_tol=1e-9):
                raise ValueError(f"Side integrals do not sum to the independently read lobe in {case}/{index}")
            supplied = float(source["cumulative_net_gas_delivery_erg"])
            # U = 3 pV / 2.  Delta U is measured in the very same cells at both times.
            initial_pv = snap["pi_erg"] - (2 / 3) * stocks["thermal_delta_erg"]
            if initial_pv <= 0 or supplied <= 0:
                raise ValueError(f"Nonpositive initial pressure integral or supplied energy in {case}/{index}")
            current = dict(case=case, snapshot_index=index, enthalpy_erg=2.5 * pv, delivery_erg=supplied,
                           enthalpy_over_delivery=2.5 * pv / supplied,
                           lobe_over_initial_same_cells=pv / initial_pv,
                           same_cell_thermal_gain_over_delivery=stocks["thermal_delta_erg"] / supplied)
            if lobes and lobes[-1]["case"] == case:
                last = lobes[-1]
                gain = current["enthalpy_erg"] - last["enthalpy_erg"]
                increments.append(dict(case=case, from_index=last["snapshot_index"], to_index=index,
                                       enthalpy_gain_over_incremental_delivery=gain / (supplied - last["delivery_erg"])))
            lobes.append(current)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_rows("centroid_pressures.csv", sides)
    write_rows("whole_lobes.csv", lobes)
    write_rows("intervals.csv", increments)


if __name__ == "__main__":
    main()
