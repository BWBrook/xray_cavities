"""Assemble same-region drift, motion and coverage without filling unmeasured intervals."""
import argparse
import json
import math
from pathlib import Path
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from prepare_matched_region_drift import ASSETS, PUBLIC, ARMS, CASES, read_csv, write_csv, dump, digest


def compact_receipts(source, destination):
    files = sorted([*source.glob("task_*.json"),*source.glob("corner_review.json"),*source.glob("ghi50_radius.json")])
    expected = {f"task_{index:02d}.json" for index in range(18)} | {"corner_review.json", "ghi50_radius.json"}
    if {path.name for path in files} != expected:
        raise ValueError("Publication requires all 18 measurements, the scalar corner check and the endpoint radius")
    with zipfile.ZipFile(destination,"w") as bundle:
        for p in files:
            bundle.writestr(zipfile.ZipInfo(p.name,date_time=(2026,12,1,0,0,0)),p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)


def read_measurements(source):
    if source is None:
        return {}, None, None
    if source.is_dir():
        names = [p.name for p in source.glob("task_*.json")]
        data = {n:json.loads((source/n).read_bytes()) for n in names}
        corner = source/"corner_review.json"
        radius=source/"ghi50_radius.json"
        return (data,json.loads(corner.read_bytes()) if corner.is_file() else None,
                json.loads(radius.read_bytes()) if radius.is_file() else None)
    with zipfile.ZipFile(source) as archive:
        names = archive.namelist()
        if len(set(names))!=len(names):
            raise ValueError("Duplicate archive names")
        return ({n:json.loads(archive.read(n)) for n in names if n.startswith("task_")},
                json.loads(archive.read("corner_review.json")) if "corner_review.json" in names else None,
                json.loads(archive.read("ghi50_radius.json")) if "ghi50_radius.json" in names else None)


def merge(public, source):
    path = public/"registration.json"
    expected_sha = digest(path)
    registration = {(r["case"],r["age"]):r for r in json.loads(path.read_bytes())["cases"]}
    tasks = {f"task_{int(r['task']):02d}.json": (r["case"],int(r["age"]),r["arm"]) for r in read_csv(public/"task_map.csv")}
    geometries = {(r["case"],int(r["age"]),r["arm"],int(r["buffer_kpc"]),r["membership"]):r for r in read_csv(public/"coverage.csv")}
    bindings={}
    for r in read_csv(public/"native_bindings.csv"):
        bindings.setdefault((r["case"],int(r["requested_myr"]),r["arm"]),[]).append(r["source_sha256"])
    payloads, corner, endpoint = read_measurements(source)
    if endpoint:
        radius=endpoint["tracer_radius_kpc"]
        if (endpoint["case"],endpoint["index"],endpoint["boundary_contaminated"]) != ("G-HI",50,True) or not (
                radius >= registration["G-HI",50]["tracer_radius_kpc"] and math.isclose(2*radius,endpoint["exclude_radius_kpc"])
                and math.isclose(radius,math.hypot(*endpoint["furthest_cell_kpc"]),rel_tol=1e-12)):
            raise ValueError("Supplementary G-HI/50 radius disagrees with the registered empty-region bound")
    found, metrics, maxima = set(), {}, {}
    reader_shas = set()
    for name, receipt in payloads.items():
        prefix = receipt["case"],receipt["age"],receipt["arm"]
        if prefix != tasks[name] or receipt["registration_sha256"] != expected_sha:
            raise ValueError(f"Unregistered task {name}")
        if receipt["input_sha256"] != bindings[prefix] or receipt["reader_sha256"] != digest(Path(__file__).with_name("measure_matched_region_drift.py")):
            raise ValueError(f"Native source or reader hash differs at {name}")
        reader_shas.add(receipt["reader_sha256"])
        regions = set()
        for row in receipt["regions"]:
            key = (*prefix,int(row["buffer_kpc"]),row["membership"])
            geometry = geometries[key]
            regions.add(key[3:])
            if key in found or row["cell_count"] != int(geometry["cell_count"]) or not math.isclose(
                    row["volume_kpc3"],float(geometry["volume_kpc3"]),rel_tol=3e-12):
                raise ValueError(f"Native measurement and registered geometry disagree at {key}")
            if not math.isclose(float(geometry["actual_time_myr"]),receipt["source_time_myr"],abs_tol=1e-10,rel_tol=0):
                raise ValueError(f"Wrong observation time at {key}")
            found.add(key)
            if row["cell_count"]:
                metrics[key], maxima[key] = row["metrics"], row["maxima"]
            elif row["metrics"] is not None or row["maxima"] is not None:
                raise ValueError(f"Empty region has numerical drift at {key}")
        expected = {(b,"centre") for b in (0,40,50)}
        for b in (0,40,50):
            f=float(geometries[(*prefix,b,"centre")]["fraction_of_inset_box"])
            if 0 < f < .1:
                expected.update((b,k) for k in ("intersects","whole_cell"))
        if regions != expected:
            raise ValueError(f"Incomplete edge-sensitivity coverage at {prefix}")
    if len(reader_shas)>1:
        raise ValueError("Mixed reader versions")
    legacy = json.loads((ASSETS/"paired_boundary_interior_2026-11-04/full_decision.json").read_bytes())["cases"]
    control_checks = []
    for key, record in metrics.items():
        case, age, arm, b, policy = key
        if age!=50 or arm=="production" or policy!="centre":
            continue
        lo = next(v for v in legacy if v["case"].startswith("cluster" if case[0]=="C" else "group"))
        region = next(v for v in lo["regions"] if v["buffer_kpc"]==b)
        bound = region["component_l1_erg"][arm.split("_")[1]+"_delta_cell_l1"]
        for field, upper in bound.items():
            observed = record["absolute_"+field]
            if observed > upper*(1+1e-8):
                raise ValueError(f"Matched-mask L1 exceeds independently measured whole-inset L1 at {key} {field}")
            control_checks.append(observed/upper if upper else 0.)
    corner_errors = []
    corner_peaks = 0
    if corner:
        if corner["registration_sha256"] != expected_sha:
            raise ValueError("Wrong registration in independent spot check")
        for arm, read in corner["corner_checks"].items():
            key = "C-HI",30,arm,50,"centre"
            if key not in metrics:
                continue
            field = metrics[key]
            if read["cell_count"] != int(geometries[key]["cell_count"]):
                raise ValueError("Corner spot-check membership differs")
            for k,v in read["sums"].items():
                baseline = float(geometries[key][k]) if k=="volume_kpc3" else field[k]
                scale = abs(baseline)
                # Separate stock subtraction may cancel on quiet cells; compare to a floating-point stock error.
                if k.startswith(("signed_","absolute_")):
                    comp=k.split("_",1)[1]
                    scale=max(scale, field["initial_"+comp]*1e-6)
                err=abs(v-baseline)/max(scale,1e-100)
                if err>2e-8:
                    raise ValueError(f"Independent scalar corner audit differs on {arm}/{k}: {v}, {baseline}")
                corner_errors.append(err)
            for k,v in read["maxima"].items():
                if not math.isclose(v,maxima[key][k]["value"],rel_tol=2e-12,abs_tol=1e-16):
                    raise ValueError(f"Independent corner maximum differs on {arm}/{k}")
                corner_peaks += 1
    scalars, energy = [], []
    for key,geo in geometries.items():
        case,age,arm,b,rule=key
        row=registration[case,age]
        f=float(geo["fraction_of_inset_box"])
        centre_f=float(geometries[case,age,arm,b,"centre"]["fraction_of_inset_box"])
        cnt=int(geo["cell_count"])
        if rule!="centre" and not 0 < centre_f < .1:
            continue
        status="empty" if not cnt else ("measured" if key in metrics else "awaiting_native_fields")
        tags=dict(case=case,requested_myr=age,actual_myr=geo["actual_time_myr"],arm=arm,buffer_kpc=b,
            membership=rule,status=status,small_primary=0 < centre_f < .1,flagged_boundary=row["boundary_contaminated"],
            cell_count=cnt,volume_kpc3=geo["volume_kpc3"],fraction_of_inset_box=f)
        m,peaks=metrics.get(key,{}),maxima.get(key,{})
        M=tags.copy()
        keys=["initial_mass_g","current_mass_g","signed_mass_g","absolute_mass_g","volume_fraction_above_mach_005"]
        for fld in ("speed_km_s","mach","pressure_fraction","density_fraction"):
            keys.extend(["mean_"+fld,"rms_"+fld])
        M.update({k:m.get(k) for k in keys})
        for name in ("speed_km_s","mach"):
            p=peaks.get(name,{})
            M.update({f"max_{name}":p.get("value"),f"max_{name}_nearest_face_kpc":p.get("nearest_face_kpc")})
            M.update({f"max_{name}_{axis}_kpc":val for axis,val in zip("xyz",p.get("xyz_kpc",[None]*3))})
        scalars.append(M)
        common=metrics.get((case,age,"uniform_outflow",b,rule),{}).get("initial_thermal_erg")
        delivery=row["actual_delivery_erg"]
        for component, term in (("thermal","thermal_erg"), ("kinetic","kinetic_erg"),
                                ("gravitational","gravitational_erg"), ("total","total_energy_erg")):
            e=dict(tags,component=component,initial_erg=m["initial_"+term] if m else None,
                   current_erg=m["current_"+term] if m else None,
                   common_uniform_outflow_initial_thermal_erg=common,matched_production_delivery_erg=delivery)
            for col in ("signed","absolute"):
                val=m[col+"_"+term] if m else None
                for n,den in (("erg",1.),("erg_per_kpc3",float(geo["volume_kpc3"])),("over_common_thermal",common),
                              ("over_production_delivery",delivery)):
                    e[col+"_"+n]=val/den if val is not None and den else None
            energy.append(e)
    return scalars, energy, dict(completed_native_tasks=len(payloads),expected_native_tasks=len(tasks),
             native_reader_sha256=sorted(reader_shas), legacy_whole_inset_l1_checks=len(control_checks),
             maximum_matched_fraction_of_legacy_inset_l1=max(control_checks,default=None),
             scalar_corner_fields_checked=len(corner_errors), largest_corner_scaled_disagreement=max(corner_errors,default=None),
             scalar_corner_maxima_checked=corner_peaks, measured_nonempty_primary_regions=sum(
                 r["status"]=="measured" and r["membership"]=="centre" for r in scalars),
             flagged_endpoint_measured_radius_kpc=endpoint["tracer_radius_kpc"] if endpoint else None,
             empty_primary_regions=sum(r["status"]=="empty" and r["membership"]=="centre" for r in scalars))


def figure(path, rows, *, motion=False):
    colors=("#00737a","#b54f1d","#73498b")
    if motion:
        series=(("max_mach", "Maximum"), ("rms_mach", "Volume-weighted RMS"))
        ylabel="Local Mach number"
        factor=1.
    else:
        rows=[r for r in rows if r["component"]=="total"]
        series=(("signed_over_common_thermal", "Signed change"), ("absolute_over_common_thermal", "Cellwise absolute change"))
        ylabel="Total energy change (% of matched uniform initial thermal energy)"
        factor=100.
    fig, axes=plt.subplots(2,4,figsize=(12,6.4),sharex=True,sharey=True)
    fig.subplots_adjust(left=.09,right=.99,bottom=.17,top=.94,hspace=.26,wspace=.08)
    for i,age in enumerate((30,50)):
        for j,case in enumerate(CASES):
            ax=axes[i,j]
            subset=[r for r in rows if r["membership"]=="centre"
                    and r["case"]==case and r["requested_myr"]==age]
            if not any(r["status"]=="measured" for r in subset):
                ax.text(.5,.5,"Empty at all cuts" if all(r["status"]=="empty" for r in subset) else "Awaiting fields",
                        ha="center",transform=ax.transAxes)
            for arm,color in zip(ARMS,colors):
                data=[r for r in subset if r["arm"]==arm]
                for (key,_),style in zip(series,("-","--")):
                    vals=[r[key] for r in data]
                    ax.plot([r["buffer_kpc"] for r in data],[v*factor if v is not None else np.nan for v in vals],
                            style+"o",color=color,ms=3,lw=1.5)
            ax.set_title(f"{case} · {age} Myr")
            if motion:
                ax.axhline(.05,linewidth=.9,color="0.4",ls=":")
                ax.set_yscale("log")
            else:
                ax.axhline(0,linewidth=.5,color="0.5")
                ax.set_yscale("symlog",linthresh=.001)
            ax.set_xticks([0,40,50])
    from matplotlib.lines import Line2D
    handles=[Line2D([],[],color=c,label=n) for n,c in zip(("Stretched jet","Uniform outflow","Uniform reflective"),colors)]
    handles += [Line2D([],[],color="black",ls=s,label=n) for (_,n),s in zip(series,("-","--"))]
    if motion:
        handles.append(Line2D([],[],color="0.4",ls=":",label="Mach 0.05"))
    fig.legend(handles=handles,loc="lower center",bbox_to_anchor=(.53,.008),ncol=len(handles),frameon=False)
    fig.supxlabel("Distance excluded from all six faces (kpc)",y=.075)
    fig.supylabel(ylabel,x=.008)
    fig.savefig(path,dpi=170)
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public",type=Path,default=PUBLIC)
    parser.add_argument("--receipts",type=Path,help="Returned result directory, or the public receipt ZIP")
    parser.add_argument("--package",action="store_true",help="Retain a compact ZIP after all 18 receipts have returned")
    args=parser.parse_args()
    source=args.receipts or (args.public/"native_region_receipts.zip" if (args.public/"native_region_receipts.zip").exists() else None)
    motions,energy,checks=merge(args.public,source)
    if args.package:
        if not args.receipts or not args.receipts.is_dir():
            parser.error("--package needs a directory of returned native receipts")
        compact_receipts(args.receipts,args.public/"native_region_receipts.zip")
    write_csv(args.public/"motion_mass.csv",motions)
    write_csv(args.public/"energy_drift.csv",energy)
    dump(args.public/"verification.json",checks)
    figure(args.public/"total_drift.png",energy)
    figure(args.public/"mach_drift.png",motions,motion=True)
    print(json.dumps(checks,sort_keys=True))
