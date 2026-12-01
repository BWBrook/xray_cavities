"""Review of the matched-region drift comparison (BND-18).

Works from Codex's public energy_drift.csv and registration.json and the
production native axes. It

- recounts the production-grid regions (cell centres strictly outside twice
  the registered tracer radius and at least the stated distance inside all
  six faces) with its own membership code;
- compares each arm's own initial thermal stock with the common
  uniform-outflow stock used for normalisation;
- tabulates, for every measured low-power row, the signed and cellwise
  absolute change in units of production delivery and of BND-04's
  low-power scale S = 2e43 erg/s x t, and the ratio of production to
  uniform-outflow gain.

Tables go to docs/science/assets/matched_region_drift_review_2026-12-01.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/science/assets/matched_region_drift_2026-12-01'
AXES = ROOT / 'docs/science/assets/ghi20_compressive_front_native_2026-11-23/native_axes.npz'
OUT = ROOT / 'docs/science/assets/matched_region_drift_review_2026-12-01'
MYR_S = 3.15576e13
LOW_POWER_ERG_S = 2e43
BUFFERS = (0, 40, 50)


def regions(registration, axes):
    x, y, z = axes['x'], axes['y'], axes['z']
    edges = {k: axes[f'{k}_edges'] for k in 'xyz'}
    widths = {k: np.diff(edges[k]) for k in 'xyz'}
    area = widths['y'][:, None] * widths['x'][None, :]
    radius_xy = x[None, :] ** 2 + y[:, None] ** 2
    inside = lambda c, e, buffer: (c - e[0] >= buffer) & (e[-1] - c >= buffer)
    rows = []
    for case in registration['cases']:
        exclude = case['exclude_radius_kpc']
        for buffer in BUFFERS:
            plane = inside(y, edges['y'], buffer)[:, None] & inside(x, edges['x'], buffer)[None, :]
            cells, volume, box = 0, 0.0, 0.0
            for k in np.flatnonzero(inside(z, edges['z'], buffer)):
                member = plane & (radius_xy + z[k] ** 2 > exclude ** 2)
                cells += int(member.sum())
                volume += float(area[member].sum() * widths['z'][k])
                box += float(area[plane].sum() * widths['z'][k])
            rows.append({'case': case['case'], 'requested_myr': case['age'], 'buffer_kpc': buffer,
                         'exclude_radius_kpc': exclude, 'cells_review': cells, 'volume_review_kpc3': volume,
                         'inset_box_review_kpc3': box, 'fraction_review': volume / box})
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    table = pd.read_csv(SOURCE / 'energy_drift.csv')
    registration = json.loads((SOURCE / 'registration.json').read_text())
    with np.load(AXES, allow_pickle=False) as data:
        axes = {key: data[key] for key in data.files}
    if hashlib.sha256(AXES.read_bytes()).hexdigest() != registration['axes_sha256']:
        raise ValueError('native axes differ from the registered grid')

    centre = table[table['membership'] == 'centre']
    production = centre[(centre['arm'] == 'production') & (centre['component'] == 'total')]
    geometry = regions(registration, axes).merge(
        production[['case', 'requested_myr', 'buffer_kpc', 'cell_count', 'volume_kpc3', 'fraction_of_inset_box']],
        on=['case', 'requested_myr', 'buffer_kpc'])
    geometry['cells_match'] = geometry['cells_review'] == geometry['cell_count']
    geometry['volume_relative_difference'] = np.where(
        geometry['volume_kpc3'] > 0, geometry['volume_review_kpc3'] / geometry['volume_kpc3'].where(geometry['volume_kpc3'] > 0) - 1, 0)
    geometry.to_csv(OUT / 'geometry.csv', index=False, lineterminator='\n')

    measured = centre[centre['status'] == 'measured']
    thermal = measured[measured['component'] == 'thermal'].set_index(['case', 'requested_myr', 'buffer_kpc', 'arm'])
    total = measured[measured['component'] == 'total'].set_index(['case', 'requested_myr', 'buffer_kpc', 'arm'])
    rows = []
    for (case, age, buffer), group in total.groupby(level=[0, 1, 2]):
        if case not in ('C-LO', 'G-LO'):
            continue
        row = {'case': case, 'requested_myr': age, 'buffer_kpc': buffer}
        for arm in ('production', 'uniform_outflow', 'uniform_reflective'):
            entry = group.loc[(case, age, buffer, arm)]
            scale = LOW_POWER_ERG_S * entry['actual_myr'] * MYR_S
            row.update({
                f'{arm}_signed_over_delivery': entry['signed_over_production_delivery'],
                f'{arm}_absolute_over_delivery': entry['absolute_over_production_delivery'],
                f'{arm}_signed_over_S': entry['signed_erg'] / scale,
                f'{arm}_absolute_over_S': entry['absolute_erg'] / scale,
                f'{arm}_own_initial_thermal_over_common': thermal.loc[(case, age, buffer, arm), 'initial_erg']
                / thermal.loc[(case, age, buffer, arm), 'common_uniform_outflow_initial_thermal_erg']})
        row['production_over_outflow_signed'] = (group.loc[(case, age, buffer, 'production'), 'signed_erg']
                                                 / group.loc[(case, age, buffer, 'uniform_outflow'), 'signed_erg'])
        rows.append(row)
    comparison = pd.DataFrame(rows)
    comparison.to_csv(OUT / 'comparison.csv', index=False, lineterminator='\n')

    insets = comparison[comparison['buffer_kpc'] > 0]
    summary = {
        'inputs': {name: hashlib.sha256((SOURCE / name).read_bytes()).hexdigest()
                   for name in ('energy_drift.csv', 'registration.json')},
        'production_regions_recounted': len(geometry), 'cell_counts_matching': int(geometry['cells_match'].sum()),
        'largest_volume_relative_difference': float(np.abs(geometry['volume_relative_difference']).max()),
        'inset_box_kpc3': {str(b): float(geometry.loc[geometry['buffer_kpc'] == b, 'inset_box_review_kpc3'].iloc[0]) for b in BUFFERS},
        'low_power_own_over_common_thermal_range': [float(comparison[f'{a}_own_initial_thermal_over_common'].min())
                                                    for a in ('production',)] +
                                                   [float(comparison['production_own_initial_thermal_over_common'].max())],
        'low_power_inset_rows': len(insets),
        'production_negative': int((insets['production_signed_over_delivery'] < 0).sum()),
        'uniform_outflow_positive': int((insets['uniform_outflow_signed_over_delivery'] > 0).sum()),
        'uniform_reflective_positive': int((insets['uniform_reflective_signed_over_delivery'] > 0).sum()),
        'tables': {name: hashlib.sha256((OUT / name).read_bytes()).hexdigest() for name in ('geometry.csv', 'comparison.csv')}}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    pd.set_option('display.width', 250)
    print(json.dumps(summary, indent=1))
    print(comparison.round(6).to_string(index=False))


if __name__ == '__main__':
    main()
