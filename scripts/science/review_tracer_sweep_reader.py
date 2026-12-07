"""Cross-lab checks of the staged native tracer-sweep reader before its first site run.

- Randomised brute force: on random stretched grids with tracer values
  placed on and next to every cut, compare the reader's per-side cell
  counts, volumes and 2.5pV enthalpies at all twelve cuts, and its three
  rank maps at every cut, with a direct strict `tr1 > cut` evaluation.
- Pinned inputs: the two digests the reader hard-codes, and for each of the
  19 selected outputs whether the clock receipt's native hash equals the
  projection receipts' current-snapshot hash at all three angles.
- Rerun path: whether np.savez_compressed writes identical bytes for
  identical arrays, which the reader's no-overwrite link relies on.

Run with the project environment: .venv/bin/python scripts/science/review_tracer_sweep_reader.py
Writes docs/science/assets/ellipse_registration_review_2026-12-07/reader_checks.json.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import json
import sys
import time
from pathlib import Path
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/science'))
import measure_lobe_tracer_sweep as reader  # noqa: E402
from measure_q031_fluxes import Grid  # noqa: E402

A = ROOT / 'docs/science/assets'
OUT = A / 'ellipse_registration_review_2026-12-07/reader_checks.json'


def random_grid(rng):
    def edges(n, lo):
        w = rng.uniform(0.2, 2.0, n)
        e = np.concatenate([[0.0], np.cumsum(w)])
        return e - e[int(lo * n)]
    ex, ey, ez = edges(rng.integers(4, 9), 0.5), edges(rng.integers(4, 9), 0.5), edges(rng.integers(6, 12), 0.5)
    centre = lambda e: (e[1:] + e[:-1]) / 2
    return Grid(centre(ex), centre(ey), centre(ez), np.diff(ex), np.diff(ey), np.diff(ez), ex, ey, ez)


def random_fields(rng, grid):
    shape = (len(grid.z), len(grid.y), len(grid.x))
    tr = np.zeros(shape, dtype=np.float32)
    mask = rng.random(shape) < 0.6
    tr[mask] = (10 ** rng.uniform(-7.5, 0, mask.sum())).astype(np.float32)
    flat = tr.ravel()
    picks = rng.choice(flat.size, size=min(flat.size, 3 * len(reader.CUTS)), replace=False)
    for k, idx in enumerate(picks):
        c = np.float32(reader.CUTS[k % len(reader.CUTS)])
        flat[idx] = (c, np.nextafter(c, np.float32(0)), np.nextafter(c, np.float32(1)))[k // len(reader.CUTS)]
    p = rng.uniform(0.1, 10.0, shape).astype(np.float32)
    return tr, p


def direct(grid, tr, p, axes):
    dv = grid.dz[:, None, None] * grid.dy[None, :, None] * grid.dx[None, None, :]
    side = (grid.z >= 0).astype(int)
    out = {k: np.zeros((2, len(reader.CUTS))) for k in ('cell_count', 'volume_kpc3', 'enthalpy_2p5pv_erg')}
    maps = {}
    for j, cut in enumerate(reader.CUTS):
        sel = tr.astype(np.float64) > cut
        for s in (0, 1):
            m = sel & (side == s)[:, None, None]
            out['cell_count'][s, j] = m.sum()
            out['volume_kpc3'][s, j] = dv[m].sum()
            out['enthalpy_2p5pv_erg'][s, j] = 2.5 * reader.UNIT_ENERGY_ERG * (dv * p.astype(np.float64))[m].sum()
        for angle in reader.ANGLES:
            _, operator, _, _ = reader.build_projection(grid, angle, axes[angle]['horizontal_axis_kpc'])
            if operator is None:
                fp = sel.any(axis=1)
            else:
                op = operator.tocsr()
                cells = len(grid.y) * len(grid.x)
                flat = sel.reshape(len(grid.z), cells).astype(float)
                fp = (flat @ op > 0) if op.shape[0] == cells else (op @ flat.T > 0).T
            maps[(angle, j)] = np.asarray(fp)
    return out, maps


def brute_force(trials=40, seed=20261207):
    rng = np.random.default_rng(seed)
    worst = {'cell_count': 0.0, 'volume_kpc3': 0.0, 'enthalpy_2p5pv_erg': 0.0}
    map_mismatches = 0
    for _ in range(trials):
        grid = random_grid(rng)
        tr, p = random_fields(rng, grid)
        axes = {}
        for angle in reader.ANGLES:
            horizontal = grid.x if angle == 0 else np.arange(-12.05, 12.1, rng.uniform(0.5, 1.5))
            he, _, _, _ = reader.build_projection(grid, angle, horizontal)
            axes[angle] = dict(horizontal_axis_kpc=horizontal, horizontal_edges_kpc=he,
                               z_axis_kpc=grid.z, z_edges_kpc=grid.z_edges)
        got = reader.measure({'tr1': tr, 'prs': p}, grid, axes)
        want, maps = direct(grid, tr, p, axes)
        for key in worst:
            ref = want[key]
            diff = np.abs(got[key] - ref) / np.where(ref > 0, ref, 1)
            worst[key] = max(worst[key], float(diff.max()))
        for (angle, j), fp in maps.items():
            map_mismatches += int(np.count_nonzero((got[f'rank_{angle}'] > j) != fp))
    return {'trials': trials, 'seed': seed, 'max_relative_difference': worst, 'footprint_pixel_mismatches': map_mismatches}


def pinned_inputs():
    clock_zip = A / 'native_clocks_2026-11-28/native_receipts.zip'
    support = A / 'source_excluded_backgrounds_2026-11-25/input_receipts.csv.gz'
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    with gzip.open(support, 'rt') as stream:
        refs = list(csv.DictReader(stream))
    bound = {}
    with ZipFile(clock_zip) as archive:
        for name in sorted(n for n in archive.namelist() if n.endswith('.json')):
            clock = json.loads(archive.read(name))
            case, index = clock['case'], int(clock['index'])
            rows = [r for r in refs if r['case'] == case and int(r['index']) == index]
            bound[f'{case}_{index:04d}'] = {
                'angles': sorted(int(r['angle']) for r in rows),
                'native_hash_matches_all_angles': bool(rows) and all(r['current_h5_sha256'] == clock['native_sha256'] for r in rows)}
    return {'clock_archive_digest_matches_reader': digest(clock_zip) == reader.CLOCK_SHA,
            'support_table_digest_matches_reader': digest(support) == reader.SUPPORT_TABLE_SHA,
            'outputs': len(bound),
            'outputs_bound_at_three_angles': sum(v['native_hash_matches_all_angles'] and v['angles'] == [0, 45, 90]
                                                 for v in bound.values())}


def savez_repeatable():
    arrays = {'a': np.arange(10.0), 'b': np.ones((3, 3), dtype=np.uint8)}
    digests = []
    for _ in range(2):
        buffer = io.BytesIO()
        np.savez_compressed(buffer, **arrays)
        digests.append(hashlib.sha256(buffer.getvalue()).hexdigest())
        time.sleep(2.1)
    return {'numpy': np.__version__, 'identical_bytes_two_seconds_apart': digests[0] == digests[1]}


def main():
    result = {'brute_force': brute_force(), 'pinned_inputs': pinned_inputs(), 'savez_compressed': savez_repeatable()}
    OUT.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
