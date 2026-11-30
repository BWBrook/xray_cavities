"""Measure same-cell drift outside twice the production tracer radius on native grids."""
import argparse
import json
import math
import os
from pathlib import Path

import h5py
import numpy as np

from measure_q031_fluxes import read_grid
from pluto_h5_level3_ambient_extract import GAMMA_GAS, UNIT_DENSITY_CGS, UNIT_ENERGY_ERG, UNIT_LENGTH_CM, UNIT_VELOCITY_CMS
from select_common_age_hdf5 import inspect_file
from snapshot_energy import load_environment, sha256_file


BUFFERS = (0, 40, 50)
RULES = ("centre", "whole_cell", "intersects")
ENERGIES = ("thermal_erg", "kinetic_erg", "gravitational_erg", "total_energy_erg")


def axes_for_rule(axes, buffer, rule):
    result = []
    for centre, edge in axes:
        low, high = edge[0] + buffer, edge[-1] - buffer
        if rule == "centre":
            inside = (centre >= low) & (centre <= high)
            coordinate = abs(centre)
        elif rule == "whole_cell":
            inside = (edge[:-1] >= low) & (edge[1:] <= high)
            coordinate = np.maximum(0., np.maximum(edge[:-1], -edge[1:]))
        elif rule == "intersects":
            left, right = np.maximum(edge[:-1], low), np.minimum(edge[1:], high)
            inside = left < right
            coordinate = np.maximum(abs(left), abs(right))
        else:
            raise ValueError(rule)
        result.append((inside, coordinate**2, np.diff(edge)))
    return result


def geometry(axes, radius, buffer, rule):
    parts = axes_for_rule(axes, buffer, rule)
    (xr, dx), (yr, dy), (zr, dz) = [(r[m], d[m]) for m, r, d in parts]
    order = np.argsort(xr)
    # For each y,z the remaining suffix of sorted x has r > R. Weighted suffix sums give its true volume.
    start = np.searchsorted(xr[order], radius**2 - (zr[:, None] + yr[None, :]), side="right")
    remaining = np.r_[np.cumsum(dx[order][::-1])[::-1], 0.]
    volume = float(np.sum(remaining[start] * dy[None, :] * dz[:, None]))
    inset = float(dx.sum() * dy.sum() * dz.sum())
    return dict(buffer_kpc=buffer, membership=rule, cell_count=int(np.sum(len(xr)-start)),
                volume_kpc3=volume, inset_volume_kpc3=inset, fraction_of_inset_box=volume/inset)


def plane_primitive(data, iz, selected):
    rho, pressure, vx, vy, vz = (np.asarray(data[k][iz], dtype=np.float64)[selected]
                                 for k in ("rho", "prs", "vx1", "vx2", "vx3"))
    if not (np.isfinite(rho).all() and np.isfinite(pressure).all() and (rho > 0).all() and (pressure > 0).all()):
        raise ValueError("Invalid native density or pressure")
    v2 = vx*vx + vy*vy + vz*vz
    if not np.isfinite(v2).all():
        raise ValueError("Invalid native velocity")
    return rho, pressure, v2


def values(now, zero, volume, potential):
    rho, p, v2 = now
    rho0, p0, v20 = zero
    mass_unit = volume * (UNIT_DENSITY_CGS * UNIT_LENGTH_CM**3)
    energy_unit = volume * UNIT_ENERGY_ERG
    m0, dm = rho0 * mass_unit, (rho-rho0) * mass_unit
    th0, dth = p0 * energy_unit / (GAMMA_GAS-1), (p-p0) * energy_unit / (GAMMA_GAS-1)
    ki0, dki = .5*energy_unit*rho0*v20, .5*energy_unit*(rho*v2-rho0*v20)
    gr0, dgr = m0*potential, dm*potential
    arrays = {}
    for key, initial, delta in zip(("mass_g", *ENERGIES), (m0, th0, ki0, gr0, th0+ki0+gr0),
                                   (dm, dth, dki, dgr, dth+dki+dgr)):
        arrays["initial_"+key] = initial
        arrays["signed_"+key] = delta
        arrays["absolute_"+key] = abs(delta)
    speed = np.sqrt(v2)*UNIT_VELOCITY_CMS/1e5
    mach = np.sqrt(v2*rho/(GAMMA_GAS*p))
    for name, field in (("speed_km_s", speed), ("mach", mach), ("pressure_fraction", (p-p0)/p0),
                        ("density_fraction", (rho-rho0)/rho0)):
        arrays["weighted_"+name] = volume*field
        arrays["weighted_square_"+name] = volume*field**2
    arrays["volume_above_mach_005_kpc3"] = volume*(mach > .05)
    return arrays, speed, mach


def measure(axes, current, initial, environment, radius, regions):
    x, y, z = [c for c, e in axes]
    dx, dy, dz = [np.diff(e) for c, e in axes]
    area = dx[None, :]*dy[:, None]
    xy2 = x[None, :]**2 + y[:, None]**2
    edge_x, edge_y, edge_z = [e for c, e in axes]
    per = []
    for item in regions:
        spec = axes_for_rule(axes, item["buffer_kpc"], item["membership"])
        (ix, rx, _), (iy, ry, _), (iz, rz, _) = spec
        per.append((ix[None, :] & iy[:, None], rx[None, :] + ry[:, None], iz, rz))
    accum = [dict(sums={}, observed_cells=0, observed_volume=0., maxima={}) for item in regions]
    for iz, zz in enumerate(z):
        masks = [(inside & (rr + rz[iz] > radius**2)) if use_z[iz] else None
                 for inside, rr, use_z, rz in per]
        valid = [m for m in masks if m is not None and m.any()]
        if not valid:
            continue
        union = np.logical_or.reduce(valid)
        yy, xx = np.nonzero(union)
        volume = area[union]*dz[iz]
        potential = environment.potential_at_radius(np.sqrt(xy2[union] + zz**2)*UNIT_LENGTH_CM)
        arrays, speed, mach = values(plane_primitive(current, iz, union), plane_primitive(initial, iz, union),
                                     volume, potential)
        for mask, store in zip(masks, accum):
            if mask is None:
                continue
            hit = mask[union]
            n = int(hit.sum())
            if not n:
                continue
            store["observed_cells"] += n
            store["observed_volume"] += float(np.sum(volume[hit]))
            sums = store["sums"]
            for name, field in arrays.items():
                sums[name] = sums.get(name, 0.) + float(np.sum(field[hit]))
            indices = np.flatnonzero(hit)
            for name, field in (("speed_km_s", speed), ("mach", mach)):
                idx = indices[np.argmax(field[indices])]
                peak = float(field[idx])
                if name not in store["maxima"] or peak > store["maxima"][name]["value"]:
                    xyz = [float(x[xx[idx]]), float(y[yy[idx]]), float(zz)]
                    distance = min(min(v-e[0], e[-1]-v) for v,e in zip(xyz,(edge_x,edge_y,edge_z)))
                    store["maxima"][name] = dict(value=peak, xyz_kpc=xyz, nearest_face_kpc=float(distance))
    outputs = []
    for item, data in zip(regions, accum):
        count, vol = data["observed_cells"], data["observed_volume"]
        if count != item["cell_count"] or not math.isclose(vol, item["volume_kpc3"], rel_tol=2e-12):
            raise ValueError(f"Slice counts disagree with independent axis geometry at {item}")
        row = dict(item, metrics=None, maxima=None)
        if count:
            sums = data["sums"]
            for name in ("mass_g", *ENERGIES):
                sums["current_"+name] = sums["initial_"+name] + sums["signed_"+name]
                if abs(sums["signed_"+name]) > sums["absolute_"+name] * (1 + 1e-12):
                    raise ValueError(f"Signed change exceeds the cellwise absolute change for {name}")
            for name in ("speed_km_s", "mach", "pressure_fraction", "density_fraction"):
                sums["mean_"+name] = sums.pop("weighted_"+name)/vol
                sums["rms_"+name] = math.sqrt(sums.pop("weighted_square_"+name)/vol)
            sums["volume_fraction_above_mach_005"] = sums.pop("volume_above_mach_005_kpc3")/vol
            row.update(metrics=sums, maxima=data["maxima"])
        outputs.append(row)
    return outputs


def checked_file(source):
    path = Path(source["path"])
    stat = path.stat()
    stamp = (stat.st_size, stat.st_ino, stat.st_mtime_ns, stat.st_ctime_ns)
    if stat.st_size != source["size_bytes"]:
        raise ValueError(f"Wrong native size: {path.name}")
    historical = tuple(source.get(k) for k in ("size_bytes", "inode", "mtime_ns", "ctime_ns"))
    if stamp != historical and sha256_file(path) != source["sha256"]:
        raise ValueError(f"Native digest changed: {path.name}")
    return stamp


def execute(inputs, task_id):
    data = json.loads((inputs / "site_inputs.json").read_text())
    task = data["tasks"][task_id]
    case, age, arm = task["case"], task["age"], task["arm"]
    records = task["states"]
    initial, current = (Path(r["path"]) for r in records)
    stamps = [checked_file(r) for r in records]
    snapshots = [inspect_file(p, output_index=r["index"]) for p, r in zip((initial, current), records)]
    for info, record in zip(snapshots, records):
        if (len(info) != 1 or info[0].timestep != record["timestep"] or tuple(info[0].shape) != tuple(record["shape"])
                or not math.isclose(info[0].actual_time_myr, record["time_myr"], rel_tol=2e-10, abs_tol=1e-10)):
            raise ValueError("Snapshot identity differs from the archived state")
    atm = load_environment(inputs / task["atmosphere_file"])
    if atm.source_sha256 != task["atmosphere_sha256"]:
        raise ValueError("Wrong atmosphere")
    with h5py.File(initial) as zero, h5py.File(current) as now:
        grids = [read_grid(file, s[0].shape) for file, s in zip((zero, now), snapshots)]
        axes = [(getattr(grids[0], k), getattr(grids[0], k+"_edges")) for k in "xyz"]
        if any(not np.array_equal(val, getattr(grids[1], name)) for k, (c,e) in zip("xyz", axes)
                for name,val in ((k,c), (k+"_edges",e))):
            raise ValueError("Initial and evolved cells differ")
        radius = task["exclude_radius_kpc"]
        centres = [geometry(axes, radius, b, "centre") for b in BUFFERS]
        regions = centres + [geometry(axes, radius, row["buffer_kpc"], rule) for row in centres
                              if 0 < row["fraction_of_inset_box"] < .10 for rule in RULES[1:]]
        reduced = measure(axes, now[records[1]["timestep"]+"/vars"], zero[records[0]["timestep"]+"/vars"],
                          atm, radius, regions)
    if stamps != [checked_file(r) for r in records]:
        raise ValueError("A snapshot changed during measurement")
    return dict(case=case, age=age, arm=arm, source_time_myr=records[1]["time_myr"], regions=reduced,
                input_sha256=[r["sha256"] for r in records], registration_sha256=data["registration_sha256"],
                reader_sha256=sha256_file(Path(__file__)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--task", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    answer = json.dumps(execute(args.inputs, args.task), allow_nan=False, sort_keys=True) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temp = args.output.with_name(f"{args.output.name}.{os.getpid()}.tmp")
    temp.write_text(answer)
    try:
        os.link(temp, args.output)
    except FileExistsError:
        if args.output.read_text() != answer:
            raise ValueError("An existing drift receipt disagrees")
    finally:
        temp.unlink()
