"""Measure the on-grid tracer radius of the flagged G-HI/50 endpoint by reading only tracer and coordinates."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import h5py
import numpy as np


def radius_receipt(path):
    before=path.stat()
    if path.name!="data.0050.flt.h5" or before.st_size!=44_890_581_676:
        raise ValueError("Unexpected endpoint name or size")
    with h5py.File(path) as h:
        group=h["Timestep_50"]
        data=group["vars/tr1"]
        if data.shape!=(1014,960,960) or not math.isclose(float(group.attrs["Time"]),15330.0696894,rel_tol=1e-12):
            raise ValueError("Endpoint shape or time does not match the August receipt")
        axes=[]
        for k,sl in (("X",(0,0,slice(None))),("Y",(0,slice(None),0)),("Z",(slice(None),0,0))):
            var=h["cell_coords/"+k]
            axes.append(np.asarray(var[:] if var.ndim==1 else var[sl],dtype=float))
        x,y,z=axes
        bounds=[len(x),-1,len(y),-1,len(z),-1]
        r2max=-1.
        extent=None
        checksum=hashlib.sha256()
        for start in range(0,len(z),4):
            raw=data[start:start+4]
            checksum.update(np.asarray(raw,dtype="<f4").tobytes(order="C"))
            mask=raw.astype(np.float64)>.001
            planes,ys=np.nonzero(mask.any(axis=2))
            if not len(ys):
                continue
            left=np.argmax(mask,axis=2)[planes,ys]
            right=len(x)-1-np.argmax(mask[:,:,::-1],axis=2)[planes,ys]
            zs=planes+start
            xs=np.where(abs(x[left])>abs(x[right]),left,right)
            r2=x[xs]**2+y[ys]**2+z[zs]**2
            best=np.argmax(r2)
            if r2[best]>r2max:
                r2max=float(r2[best])
                extent=[float(x[xs[best]]),float(y[ys[best]]),float(z[zs[best]])]
            bounds=[min(bounds[0],int(left.min())),max(bounds[1],int(right.max())),
                    min(bounds[2],int(ys.min())), max(bounds[3],int(ys.max())),
                    min(bounds[4],int(zs.min())),max(bounds[5],int(zs.max()))]
    after=path.stat()
    if (before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)!=(after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns):
        raise ValueError("Endpoint changed during the tracer read")
    limits=[float(a[idx]) for a,idx in zip((x,x,y,y,z,z),bounds)]
    if not np.allclose(limits,[-62.91791915893555,67.4725341796875,-67.4725341796875,63.47068405151367,
                               -248.9480743408203,248.9480743408203],rtol=0,atol=2e-5):
        raise ValueError("Native tracer extrema do not reproduce the archived August endpoints")
    return dict(case="G-HI",index=50,actual_time_myr=50.00000000000777,threshold=.001,boundary_contaminated=True,
                tracer_radius_kpc=math.sqrt(r2max),exclude_radius_kpc=2*math.sqrt(r2max),furthest_cell_kpc=extent,
                axis_extrema_kpc=limits,tracer_sha256_little_endian_float32=checksum.hexdigest(),
                receipt="Validated endpoint filename, byte count, timestep/time, shape and all six prior tracer extrema; historical full-file digest unavailable.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    args.output.write_text(json.dumps(radius_receipt(args.snapshot),indent=2,allow_nan=False)+"\n")
