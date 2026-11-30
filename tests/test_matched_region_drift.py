import csv
import itertools
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from zipfile import ZipFile

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/science"))
from measure_matched_region_drift import ENERGIES, RULES, GAMMA_GAS, UNIT_DENSITY_CGS, UNIT_ENERGY_ERG, UNIT_LENGTH_CM, geometry, measure


def member(point, bounds, domain, radius, buffer, rule):
    inset = [(low+buffer, high-buffer) for low, high in domain]
    if rule == "centre":
        return all(low <= x <= high for x,(low,high) in zip(point,inset)) and np.linalg.norm(point) > radius
    if rule == "whole_cell":
        if any(a < low or b > high for (a,b),(low,high) in zip(bounds,inset)):
            return False
        return np.linalg.norm([min(abs(a),abs(b)) if a*b>0 else 0. for a,b in bounds]) > radius
    clipped = [(max(a,low),min(b,high)) for (a,b),(low,high) in zip(bounds,inset)]
    return all(a < b for a,b in clipped) and any(np.linalg.norm(c) > radius for c in itertools.product(*clipped))


def test_native_mask_energy_and_motion_against_scalar_enumeration():
    edges = [[-8,-5,-1,2,7],[-7,-4,2,4,8],[-6,-3,-1,1,8]]
    axes = [(np.asarray(e[1:])/2+np.asarray(e[:-1])/2,np.array(e,dtype=float)) for e in edges]
    regions = [geometry(axes, 6, b, r) for b,r in itertools.product([0,2],RULES)]
    size = (4,4,4)
    iz,iy,ix = np.indices(size)
    initial = dict(rho=np.ones(size),prs=np.full(size,1e-7),vx1=ix*.00002,vx2=iy*.00002,vx3=iz*.00002)
    current = {k:v.copy() for k,v in initial.items()}
    current["rho"] *= 1 + .02 * (ix-iy)
    current["prs"] *= 1 + .005 * (iz-iy)
    current["vx1"] = np.where(ix==3, .002, .0003)
    phi = lambda r: r/UNIT_LENGTH_CM * 1e13
    rows = measure(axes,current,initial,SimpleNamespace(potential_at_radius=phi),6,regions)
    for row in rows:
        stocks, delta, motions = [], [], []
        for k,j,i in np.ndindex(size):
            idx = (i,j,k)
            p = [float(a[0][n]) for a,n in zip(axes,idx)]
            bounds = [(e[n],e[n+1]) for (_,e),n in zip(axes,idx)]
            if not member(p,bounds,[(e[0],e[-1]) for _,e in axes],6,row["buffer_kpc"],row["membership"]):
                continue
            vol = np.prod([b-a for a,b in bounds])
            s = []
            for fields in (initial,current):
                rho, prs = (fields[q][k,j,i] for q in ("rho","prs"))
                v2 = sum(fields[q][k,j,i]**2 for q in ("vx1","vx2","vx3"))
                m = rho*vol*UNIT_DENSITY_CGS*UNIT_LENGTH_CM**3
                e = [prs*vol*UNIT_ENERGY_ERG/(GAMMA_GAS-1), .5*rho*v2*vol*UNIT_ENERGY_ERG,
                     m*phi(np.linalg.norm(p)*UNIT_LENGTH_CM)]
                s.append([*e,sum(e)])
            stocks.append(s[0])
            delta.append(np.subtract(s[1],s[0]))
            motions.append((vol,np.sqrt(v2*rho/(GAMMA_GAS*prs)),p))
        assert row["cell_count"] == len(stocks)
        if not stocks:
            assert row["metrics"] is None and row["maxima"] is None
            continue
        for i,name in enumerate(ENERGIES):
            assert row["metrics"]["initial_"+name] == pytest.approx(np.sum(stocks,axis=0)[i], rel=2e-13)
            assert row["metrics"]["signed_"+name] == pytest.approx(np.sum(delta,axis=0)[i], rel=2e-11,
                                                                    abs=np.sum(np.abs(delta),axis=0)[i]*1e-13)
            assert row["metrics"]["absolute_"+name] == pytest.approx(np.sum(np.abs(delta),axis=0)[i], rel=2e-11)
        peak=max(m[1] for m in motions)
        assert row["maxima"]["mach"]["value"] == pytest.approx(peak)
        assert list(row["maxima"]["mach"]["xyz_kpc"]) in [p for _,mach,p in motions if mach == peak]
        volume=sum(vol for vol,_,_ in motions)
        assert row["metrics"]["mean_mach"] == pytest.approx(sum(vol*m for vol,m,_ in motions)/volume)
        assert row["metrics"]["volume_fraction_above_mach_005"] == pytest.approx(sum(vol for vol,m,_ in motions if m>.05)/volume)
        assert row["metrics"]["absolute_total_energy_erg"] < sum(row["metrics"]["absolute_"+k] for k in ENERGIES[:3])


def test_empty_matched_region_has_undefined_statistics():
    e = np.arange(-3,4,dtype=float)
    axes = [(e[:-1]+.5,e)]*3
    region = geometry(axes,20,1,"centre")
    result, = measure(axes, {}, {}, None, 20, [region])
    assert result["cell_count"] == result["volume_kpc3"] == 0
    assert result["metrics"] is None and result["maxima"] is None


def test_public_total_columns_match_cellwise_native_receipts():
    assets = Path(__file__).resolve().parents[1] / "docs/science/assets/matched_region_drift_2026-12-01"
    with (assets / "energy_drift.csv").open() as stream:
        total = {(row["case"], int(row["requested_myr"]), row["arm"], int(row["buffer_kpc"]), row["membership"]): row
                 for row in csv.DictReader(stream) if row["component"] == "total"}
    assert sum(r["status"] == "empty" and r["membership"] == "centre" for r in total.values()) == 21
    with ZipFile(assets / "native_region_receipts.zip") as archive:
        for key in archive.namelist():
            if not key.startswith("task_"):
                continue
            native = json.loads(archive.read(key))
            for region in native["regions"]:
                row = total[native["case"], native["age"], native["arm"], region["buffer_kpc"], region["membership"]]
                for aggregate in ("initial", "current", "signed", "absolute"):
                    column = row[f"{aggregate}_erg"]
                    if region["cell_count"]:
                        assert float(column) == region["metrics"][f"{aggregate}_total_energy_erg"]
                    else:
                        assert column == ""
