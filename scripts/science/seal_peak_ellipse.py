"""Seal the registered image-only ellipse on the 36 comparison and 12 null images.

The subprocess receives only the four coordinate arrays and current brightness.
This module has no target, tracer sweep, native clock or pressure input.
"""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile

import numpy as np
import scipy

from peak_guided_ellipse import AXES, BRIGHTNESS, SIGNS, RADIUS
from source_excluded_inputs import DET05_SEAL_SHA, verified_member, read_fields
from summarise_heldout_xray import verify_archive


HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "docs/science/assets"
VIEWS = ASSETS / "peak_ellipse_protocol_2026-12-07/views.csv"
VIEW_SHA = "9989a4d71fc7d0115f26d4c2576f8e0e2b35acaa8f1bbbe3721d0404835a217b"
ARCHIVE_SHA = "d9e36825bd6c6032adc2f9124bef3aaa7044401b879efb6a82862012ae4d9c77"
PREDICTOR = HERE / "peak_guided_ellipse.py"
CODE = {
    PREDICTOR.name: "43d8ca15050909e3278cf6f58d3dd111de05a4ee35fd6cfaa420ec0c7425de71",
    "run_background_refit_blind.py": "a56d6700176e47003c8ea53d1f0187414278a39dc87050e3bcc4d4a2d50bb708",
    "xray_cavity_method_ladder.py": "e56e4a356485b113489c27d5ba681fe7b802ac54452113f2d45c7779440e5f5b",
    "three_case_cavity_recovery.py": "7db67dbf7efcf6a8ad5ac7a1ebc04a89776b89e7b8d3d3b4adafc488854bd1f3",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def registered():
    verify_archive(VIEWS, VIEW_SHA)
    with VIEWS.open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["role"] != "development"]
    expected = {f"{c}_{t:04d}_{a}deg" for c in ("C-HI", "C-LO", "G-HI", "G-LO")
                for t in (0, 10, 30, 40) for a in (0, 45, 90)}
    if len(rows) != 48 or {r["unit_id"] for r in rows} != expected:
        raise ValueError("Incorrect ellipse cohort")
    return rows


def stripped_images(archive, rows, folder):
    verify_archive(archive, ARCHIVE_SHA)
    with tarfile.open(archive, "r:") as tar:
        old = json.loads(verified_member(tar, "seal.json", DET05_SEAL_SHA))
        units = {u["unit_id"]: u for u in old["units"]}
        for row in rows:
            uid = row["unit_id"]
            u = units[uid]
            if (u["file"] != uid + ".npz" or row["role"] != u["kind"]
                    or row["case"] != u["case"] or int(row["snapshot_index"]) != u["snapshot_index"]
                    or int(row["azimuth_deg"]) != u["view_deg"]
                    or row["map_package_sha256"] != u["maps_sha256"]
                    or row["det05_mask_package_sha256"] != u["prediction_sha256"]):
                raise ValueError(f"Incorrect DET-05 binding for {uid}")
            verified_member(tar, "predictions/" + u["file"], u["prediction_sha256"])
            channels = read_fields(tar, "map_inputs/" + u["file"], u["maps_sha256"], BRIGHTNESS)
            if set(channels) != {*AXES, BRIGHTNESS}:
                raise ValueError("Unexpected channel")
            np.savez_compressed(folder / u["file"], **channels)


def inspect_masks(product, axes):
    """Bind failures to empty masks and require every pixel to be on the declared side."""
    z = axes["z_axis_kpc"][:, None]
    h = axes["horizontal_axis_kpc"][None, :]
    aperture = (h/RADIUS)**2 + (z/RADIUS)**2 <= 1
    with np.load(product, allow_pickle=False) as data:
        if set(data.files) != {"fit_json", *SIGNS}:
            raise ValueError("Expected fits and two side masks")
        fits = json.loads(data["fit_json"].item())
        if [f["hemisphere"] for f in fits] != list(SIGNS):
            raise ValueError("Missing or reordered lobe sides")
        records = {}
        for fit in fits:
            side = fit["hemisphere"]
            mask = data[side]
            if (fit["arm"] != "image_tip" or mask.shape != aperture.shape or mask.dtype != bool
                    or np.any(mask & ((z * SIGNS[side] <= 0) | ~aperture))
                    or (fit["status"] == "ok") != bool(mask.any())):
                raise ValueError(f"Invalid image-only prediction on {side}")
            records[side] = {"fit": fit, "mask_sha256": hashlib.sha256(mask.tobytes()).hexdigest()}
    return records


def seal(archive, private, receipt, workers=3):
    rows = registered()
    for name, sha in CODE.items():
        verify_archive(HERE / name, sha)
    if receipt.exists() or private.exists():
        raise FileExistsError("Use fresh paths for a new prediction set")
    private.mkdir(parents=True, mode=0o700)
    images, masks = private/"images", private/"masks"
    images.mkdir()
    masks.mkdir()
    stripped_images(archive, rows, images)

    def run(row):
        filename = row["unit_id"] + ".npz"
        image, product = images / filename, masks / filename
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
        subprocess.run([sys.executable, str(PREDICTOR), "--image", str(image), "--output", str(product)],
                       env=env, check=True)
        with np.load(image, allow_pickle=False) as data:
            sides = inspect_masks(product, data)
        return dict(**row, image_sha256=digest(image), mask_package_sha256=digest(product), sides=sides)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        units = list(pool.map(run, rows))
    for name, sha in CODE.items():
        verify_archive(HERE / name, sha)
    record = dict(view_manifest_sha256=VIEW_SHA, det05_seal_sha256=DET05_SEAL_SHA,
                  original_archive_sha256=ARCHIVE_SHA, predictor_sources=CODE, channels=[*AXES, BRIGHTNESS],
                  sealer_sha256=digest(Path(__file__)), python=platform.python_version(),
                  numpy=np.__version__, scipy=scipy.__version__, units=units)
    payload = json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n"
    (private / "seal.json").write_text(payload)
    (private / "archived.sha256").write_text("".join(
        f"{digest(p)}  {p.relative_to(private)}\n" for p in sorted(private.rglob("*")) if p.is_file()))
    receipt.parent.mkdir(exist_ok=True, parents=True)
    with receipt.open("x") as output:
        output.write(payload)
    print(f"Sealed {len(units)} images, {sum(len(u['sides']) for u in units)} sides, SHA-256 {digest(receipt)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("archive", "private", "receipt"):
        parser.add_argument("--"+field, type=Path, required=True)
    parser.add_argument("--workers", type=int, default=3)
    seal(**vars(parser.parse_args()))
