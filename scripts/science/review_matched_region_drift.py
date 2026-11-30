"""Read the 30 Myr high-power cluster corner cells individually on all three grids."""
import argparse
from collections import defaultdict
import itertools
import json
import math
from pathlib import Path

import h5py
import numpy as np


def vectors(h5, group):
    result = []
    for name, index in (("X",(0,0,slice(None))),("Y",(0,slice(None),0)),("Z",(slice(None),0,0))):
        d = h5[group+"/"+name]
        result.append(np.asarray(d[:] if d.ndim == 1 else d[index],dtype=np.float64))
    return result


def sample(task, atmosphere):
    records = task["states"]
    radius = task["exclude_radius_kpc"]
    sums, peak, count = defaultdict(list), {}, 0
    with h5py.File(records[0]["path"]) as zero, h5py.File(records[1]["path"]) as current:
        centres, edges = vectors(current,"cell_coords"), vectors(current,"node_coords")
        valid = [np.flatnonzero((c-e[0]>=50)&(e[-1]-c>=50)) for c,e in zip(centres,edges)]
        max2 = [max(c[i]**2) for c,i in zip(centres,valid)]
        candidates = [i[c[i]**2 + sum(max2)-mx >= radius**2] for c,i,mx in zip(centres,valid,max2)]
        states = [handle[row["timestep"]+"/vars"] for handle,row in zip((zero,current), records)]
        length, density, velocity = 3.0856775814913673e21, 1.0023678e-24, 2.99792458e10
        rr, g = atmosphere[:,0], -atmosphere[:,4]
        phi = np.r_[0,np.cumsum(np.diff(rr)*(g[:-1]+g[1:])/2)]
        for i,j,k in itertools.product(*candidates):
            xyz = [c[n] for c,n in zip(centres,(i,j,k))]
            r = math.hypot(*xyz)
            if r <= radius:
                continue
            count += 1
            vol = math.prod(e[n+1]-e[n] for e,n in zip(edges,(i,j,k)))
            massunit = vol*length**3*density
            potential = np.interp(r*length,rr,phi)
            stocks = []
            for st in states:
                rho,p,vx,vy,vz = (float(st[name][k,j,i]) for name in ("rho","prs","vx1","vx2","vx3"))
                v = math.hypot(vx,vy,vz)
                mass = rho*massunit
                stocks.append((mass, 1.5*p*massunit*velocity**2, mass*(v*velocity)**2/2, mass*potential))
            delta = [b-a for a,b in zip(*stocks)]
            for label, val in zip(("mass_g","thermal_erg","kinetic_erg","gravitational_erg","total_energy_erg"),
                                  [*delta,sum(delta[1:])]):
                sums["signed_"+label].append(val)
                sums["absolute_"+label].append(abs(val))
            mach = v / math.sqrt((5/3)*p/rho)
            peak["speed_km_s"] = max(peak.get("speed_km_s",0.),v*velocity/1e5)
            peak["mach"] = max(peak.get("mach",0.),mach)
            sums["volume_kpc3"].append(vol)
            sums["initial_mass_g"].append(stocks[0][0])
    if count not in (24,72):
        raise ValueError(f"Expected a recorded 24- or 72-cell corner, found {count}")
    return dict(cell_count=count, maxima=peak, sums={name:math.fsum(v) for name,v in sums.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    plan = json.loads((args.inputs/"site_inputs.json").read_text())
    checks = {t["arm"]:sample(t,np.loadtxt(args.inputs/t["atmosphere_file"])) for t in plan["tasks"]
              if t["case"]=="C-HI" and t["age"]==30}
    if set(checks) != {"production","uniform_outflow","uniform_reflective"}:
        raise ValueError("Missing comparison arm")
    args.output.write_text(json.dumps(dict(case="C-HI",age=30,buffer_kpc=50,
        registration_sha256=plan["registration_sha256"],corner_checks=checks),indent=2,allow_nan=False)+"\n")
