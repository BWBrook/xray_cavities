"""Bind the November snapshot inventories, report matched coverage, and stage read-only drift measurements."""
import argparse
import configparser
import csv
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np

from measure_matched_region_drift import BUFFERS, RULES, geometry

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/science/assets"
PUBLIC = ASSETS / "matched_region_drift_2026-12-01"
PRIVATE = ROOT / "private_archive/stas_2026-12-01/drift"
PRODUCTION = ROOT / "private_archive/four_case_energy_transport_2026-11-26/stage_r2"
CONTROLS = ROOT / "private_archive/bnd02_ledgers_2026-11-04_r1"
SPHERES = ROOT / "private_archive/turn15_review_2026-11-11/inputs/stages"
ARMS = ("production", "uniform_outflow", "uniform_reflective")
CASES = ("C-HI", "C-LO", "G-HI", "G-LO")
ENV = {"C": "002003", "G": "002031"}
REFERENCE_SHA = "6d891b93b5905a686d7f6c457cba881bab4e1df6a892cdcc7da39d56cdca3215"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n")


def control_name(case, arm):
    return ("cluster_" if case.startswith("C") else "group_") + ENV[case[0]] + "_" + arm.split("_")[1]


def states(case, age, arm, request):
    if arm == "production":
        history = {r["index"]: r for r in request["history"]}
        return [dict(row["native"], path=row["native"]["resolved_path"], index=i, time_myr=row["age_myr"],
                     shape=row["shape"], timestep=row["timestep"]) for i in (0, age) for row in (history[i],)]
    control = json.loads((CONTROLS/control_name(case, arm)/"output_receipt.json").read_text())
    selected = []
    for i in (0, {30:3, 50:5}[age]):
        record = control["snapshots"][i]
        file = control["input_files"][f"data.{i:04d}.dbl.h5"]
        selected.append(dict(file, path=file["resolved_path"], index=i, time_myr=record["time_myr"],
                             shape=record["shape_nz_ny_nx"], timestep=record["timestep"]))
    return selected


def publish_bindings(public, tasks):
    build=json.loads((ROOT/"private_archive/turn20_tracer_mass/source_review/receipt.json").read_text())
    production = {
        "C-HI":"cluster_full_history_production_2026-08-17/c_hi_completion/remote_logs/flt.h5.out",
        "C-LO":"cluster_full_history_production_2026-08-17/c_lo_completion/remote_logs/flt.h5.out",
        "G-HI":"g_hi_full_history_production_2026-08-20/home_continuation_786326/completion/remote_logs/flt.h5.out",
        "G-LO":"g_lo_matched_full_history_production_2026-08-23/remote_logs/flt.h5.out",
    }
    rows=[]
    for t in tasks:
        case,age,arm=t["case"],t["age"],t["arm"]
        if arm=="production":
            path=ASSETS/production[case]
            steps={int(s[0]): (int(s[3]),float(s[2])) for line in path.read_text().splitlines() if (s:=line.split())}
            binary=build["cases"][case]["binary_sha256"]
            defs=build["effective_case_definitions"]
        else:
            path=CONTROLS/control_name(case,arm)/"paired_nojet_budget.csv"
            receipt=json.loads((path.parent/"output_receipt.json").read_text())
            times=receipt["snapshots"]
            binary=receipt["input_files"]["pluto"]["sha256"]
            defs=receipt["configuration"]["definitions"]
            steps={float(r["time_code"]):(int(r["state_step"]),float(r["interval_dt_code"])) for r in read_csv(path)
                   if r["face"]=="x1_beg"}
        for rec in t["states"]:
            epoch=rec["time_myr"]
            key=rec["index"] if arm=="production" else times[rec["index"]]["time_code"]
            step,dt=steps[key]
            rows.append(dict(case=case,requested_myr=age,arm=arm,file_index=rec["index"],actual_myr=epoch,
                timestep_group=rec["timestep"],source_sha256=rec["sha256"],size_bytes=rec["size_bytes"],
                solver_state_step=step,saved_dt_code=dt,step_source_sha256=digest(path),binary_sha256=binary,
                integrator=defs["TIME_STEPPING"],limiter=defs["LIMITER"],entropy=defs["ENTROPY_SWITCH"]))
    write_csv(public/"native_bindings.csv",rows)


def prepare(public, stage):
    public.mkdir(parents=True, exist_ok=True)
    inputs = stage / "inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    path_axes = ASSETS / "ghi20_compressive_front_native_2026-11-23/native_axes.npz"
    with np.load(path_axes) as source:
        native = [(source[k], source[k+"_edges"]) for k in "xyz"]
    uniform = [(np.arange(-n,n)+.5, np.arange(-n,n+1,dtype=float)) for n in (200,200,250)]
    boundary_table = ASSETS / "four_case_boundary_spectral_field_review_2026-08-28/boundary_audit.csv"
    edge = next(r for r in read_csv(boundary_table) if (r["case"],r["snapshot_index"]) == ("G-HI","50"))
    if edge["boundary_contact"] != "True" or float(edge["tracer_threshold"]) != .001:
        raise ValueError("Boundary tracer receipt has changed")
    delivery_file = ASSETS / "native_delivery_restatement_2026-11-21/primary_selected_ages.csv"
    delivery = {(r["case"], int(r["snapshot_index"])):float(r["cumulative_net_gas_delivery_erg"])
                for r in read_csv(delivery_file)}
    tasks, coverage, registrations, configs = [], [], [], {}
    for case in CASES:
        env_file = f"tabulated_cosmo_{ENV[case[0]]}.csv"
        atmosphere = ASSETS/"q032_synthetic_harness_2026-10-31/inputs"/env_file
        shutil.copyfile(atmosphere, inputs/env_file)
        req_dir = PRODUCTION/"requests"/case
        request = json.loads((req_dir/"request.json").read_text())
        if digest(req_dir/"atmosphere.csv") != digest(atmosphere):
            raise ValueError(f"Atmosphere hash differs for {case}")
        cfg = configparser.ConfigParser(delimiters=(" ", "\t"), strict=False)
        cfg.read(req_dir/"pluto.ini")
        configs[case] = dict(grid="stretched 960x960x1014", solver=cfg["Solver"]["Solver"].strip(),
                             boundary=dict(cfg["Boundary"]), time=dict(cfg["Time"]),
                             entropy="SELECTIVE", build="Archived production executable; historical source-to-binary linkage unverified.",
                             config_sha256=digest(req_dir/"pluto.ini"), atmosphere_sha256=digest(atmosphere))
        for age in (30,50):
            flagged = (case,age) == ("G-HI",50)
            if flagged:
                radius = max(abs(float(edge[k])) for k in ("z_min_kpc","z_max_kpc"))
                source_sha, age_value = digest(boundary_table), float(edge["actual_time_myr"])
            else:
                files = list(SPHERES.glob(f"*/results*/{case}/snapshot_{age:04d}.json"))
                if len(files) != 1:
                    raise ValueError(f"Missing or ambiguous radial receipt: {case}/{age}")
                result = json.loads(files[0].read_text())
                if (result["case"], result["snapshot_index"]) != (case, age) or result["tracer_diagnostics"]["membership"] != (
                        "current stored float64 tr1 > 1e-3; exact complement is ambient"):
                    raise ValueError("Radius receipt uses another case, age or tracer cut")
                current = next(i for i in result["provenance"]["inputs"] if i["role"] == "current_h5")
                if current["sha256"] != request["history"][age]["native"]["sha256"]:
                    raise ValueError("Radius from a different production state")
                radius, age_value = result["cocoon_global"]["maximum_cell_radius_kpc"], result["actual_time_myr"]
                source_sha = digest(files[0])
            row = dict(case=case, age=age, production_time_myr=age_value, tracer_radius_kpc=radius,
                       exclude_radius_kpc=2*radius, radius_kind="native_axial_lower_bound" if flagged else "native_3d_maximum",
                       boundary_contaminated=flagged, radius_source_sha256=source_sha, actual_delivery_erg=delivery.get((case,age)))
            registrations.append(row)
            for arm in ARMS:
                grid = native if arm == "production" else uniform
                geo = [geometry(grid, 2*radius, b, rule) for b in BUFFERS for rule in RULES]
                if flagged and any(g["cell_count"] for g in geo):
                    raise ValueError("The lower bound cannot settle membership")
                if arm != "production":
                    identifier = control_name(case, arm)
                    control = json.loads((CONTROLS/identifier/"output_receipt.json").read_text())
                    inputs_cfg, c = control["input_files"], control["configuration"]
                    if inputs_cfg[env_file]["sha256"] != digest(atmosphere):
                        raise ValueError("Control atmosphere differs")
                    configs[identifier] = dict(grid=c["pluto_ini"]["Grid"], solver=c["pluto_ini"]["Solver"]["Solver"],
                        boundary=c["pluto_ini"]["Boundary"], time=c["pluto_ini"]["Time"],
                        integration=c["definitions"]["TIME_STEPPING"], entropy=c["definitions"]["ENTROPY_SWITCH"],
                        executable_sha256=inputs_cfg["pluto"]["sha256"], config_sha256=inputs_cfg["pluto.ini"]["sha256"],
                        atmosphere_sha256=inputs_cfg[env_file]["sha256"])
                    source_time = control["snapshots"][{30:3,50:5}[age]]["time_myr"]
                else:
                    source_time = age_value
                for g in geo:
                    coverage.append(dict(case=case, age=age, arm=arm, actual_time_myr=source_time, **g))
                if any(g["cell_count"] for g in geo):
                    tasks.append(dict(case=case,age=age,arm=arm,exclude_radius_kpc=2*radius,
                        atmosphere_file=env_file,atmosphere_sha256=digest(atmosphere),states=states(case,age,arm,request)))
    write_csv(public/"coverage.csv", coverage)
    dump(public/"registration.json",dict(cases=registrations, configurations=configs, axes_sha256=digest(path_axes),
         time_zero_delivery_source_sha256=digest(delivery_file), reference_stage_manifest_sha256=REFERENCE_SHA,
         geometry="Native cell centres with r > 2 R_tracer, centre at least b from every domain face. Edge sensitivities count whole cells contained in, or intersecting, this continuous region.",
         sensitivity="For primary volume fractions strictly between zero and 0.10, also measure drift with both edge conventions.",
         shape="Coordinates in kpc; potential fixed to the initial table and zero at the centre."))
    dump(inputs/"site_inputs.json", dict(registration_sha256=digest(public/"registration.json"), tasks=tasks))
    write_csv(public/"task_map.csv", [dict(task=i, case=r["case"], age=r["age"], arm=r["arm"]) for i,r in enumerate(tasks)])
    publish_bindings(public,tasks)
    code = Path(__file__).with_name("measure_matched_region_drift.py")
    shutil.copyfile(code, stage/code.name)
    wrapper = ROOT/"scripts/kunanyi/matched_region_drift.pbs"
    shutil.copyfile(wrapper, stage/wrapper.name)
    members = sorted([stage/code.name, stage/wrapper.name, *inputs.glob("*")])
    (stage/"stage.sha256").write_text("".join(f"{digest(p)}  {p.relative_to(stage)}\n" for p in members))
    print(f"{len(tasks)} tasks, stage.sha256 {digest(stage/'stage.sha256')}")


def assemble_dispatch(stage):
    pin = digest(stage/"stage.sha256")
    if pin != "278abcecfcc120c7a364ccc4245b9225f0a918c82283cf71f9b3a29b751e5300":
        raise ValueError("The working PBS dispatcher expects the original science manifest")
    shutil.copyfile(stage/"stage.sha256",stage/"science.sha256")
    shutil.copyfile(ROOT/"scripts/kunanyi/matched_region_drift_dispatch.pbs",stage/"drift_dispatch.pbs")
    shutil.copyfile(Path(__file__).with_name("review_matched_region_drift.py"),stage/"review_matched_region_drift.py")
    (stage/"results").mkdir(exist_ok=True)
    files = [stage/line.split("  ",1)[1] for line in (stage/"science.sha256").read_text().splitlines()]
    files.extend(stage/n for n in ("science.sha256","drift_dispatch.pbs","review_matched_region_drift.py"))
    (stage/"stage.sha256").write_text("".join(f"{digest(p)}  {p.relative_to(stage)}\n" for p in sorted(files)))
    print(f"Submit drift_dispatch.pbs with -J 0-3 and DRIFT_STAGE_SHA={digest(stage/'stage.sha256')}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", type=Path, default=PUBLIC)
    parser.add_argument("--stage", type=Path, default=PRIVATE/"replay_stage")
    parser.add_argument("--science-only", action="store_true", help="Regenerate only the original immutable science manifest")
    args = parser.parse_args()
    prepare(args.public,args.stage)
    if not args.science_only:
        assemble_dispatch(args.stage)
