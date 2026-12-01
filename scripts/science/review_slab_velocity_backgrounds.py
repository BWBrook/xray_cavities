"""Review of the velocity-excluded slab backgrounds (DET-08).

Works from Codex's public areas.csv and initial_controls.csv for the 18
comparison case-ages. It reproduces the published bipolar medians and
false-area sums, then splits the comparison by the outcome of the two
time-zero controls at each depth:

- both clean: the unmasked fit and the evolved velocity exclusion both
  leave the matched initial image empty;
- velocity control fails: only the evolved exclusion selects area on the
  initial image;
- both fail: both fits select area on the initial image.

For each stratum it reports coverage with each fit, the false exterior
area, how much of that area dimmed by more than 5% against the initial
image, and how much of the evolved lobe each failed control already
covers, and a lower bound on selected lobe area that did not dim by more
than 5% (overlap minus dimmed lobe area, floored at zero). Tables go to
docs/science/assets/slab_velocity_review_2026-12-01.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/science/assets/slab_velocity_2026-12-01'
OUT = ROOT / 'docs/science/assets/slab_velocity_review_2026-12-01'
STRATA = ('both clean', 'velocity control fails', 'both controls fail')
KEY = ['case', 'snapshot_index', 'depth']


def main():
    OUT.mkdir(exist_ok=True)
    areas = pd.read_csv(SOURCE / 'areas.csv')
    controls = pd.read_csv(SOURCE / 'initial_controls.csv')
    areas = areas[(areas['cohort'] == 'remaining_18') & (areas['hemisphere'] == 'both')
                  & areas['depth'].isin(('slab30', 'slab10'))].copy()
    areas['coverage'] = areas['overlap_kpc2'] / areas['full_lobe_kpc2']
    controls = controls[(controls['cohort'] == 'remaining_18') & (controls['hemisphere'] == 'both')]
    status = controls.pivot_table(index=KEY, columns='fit', values='false_area_kpc2').reset_index()
    status['stratum'] = np.where(status['old_initial'] > 0, STRATA[2],
                                 np.where(status['initial_evolved_velocity'] > 0, STRATA[1], STRATA[0]))
    cover = controls[controls['fit'] == 'initial_evolved_velocity'][
        KEY + ['evolved_lobe_kpc2', 'evolved_lobe_in_control_kpc2']]
    old_cover = controls[controls['fit'] == 'old_initial'][KEY + ['evolved_lobe_in_control_kpc2']].rename(
        columns={'evolved_lobe_in_control_kpc2': 'evolved_lobe_in_old_control_kpc2'})
    merged = (areas.merge(status[KEY + ['stratum', 'old_initial', 'initial_evolved_velocity']], on=KEY)
              .merge(cover, on=KEY).merge(old_cover, on=KEY))
    if not np.allclose(merged['evolved_lobe_kpc2'], merged['full_lobe_kpc2']):
        raise ValueError('control and score tables use different lobe areas')
    merged['velocity_control_cover'] = merged['evolved_lobe_in_control_kpc2'] / merged['evolved_lobe_kpc2']
    merged['old_control_cover'] = merged['evolved_lobe_in_old_control_kpc2'] / merged['evolved_lobe_kpc2']
    # Lower bound on selected lobe area that did not dim by more than 5%.
    merged['undimmed_overlap_lower_kpc2'] = (merged['overlap_kpc2'] - merged['true_area_physically_dimmed_kpc2']).clip(lower=0)

    published, rows = {}, []
    for depth in ('slab30', 'slab10'):
        old = merged[(merged['depth'] == depth) & (merged['fit'] == 'old')].set_index(['case', 'snapshot_index'])
        new = merged[(merged['depth'] == depth) & (merged['fit'] == 'velocity')].set_index(['case', 'snapshot_index'])
        published[depth] = {
            'median_coverage_old': old['coverage'].median(), 'median_coverage_velocity': new['coverage'].median(),
            'false_old_kpc2': old['false_exterior_kpc2'].sum(), 'false_velocity_kpc2': new['false_exterior_kpc2'].sum(),
            'false_change': new['false_exterior_kpc2'].sum() / old['false_exterior_kpc2'].sum() - 1}
        for stratum in STRATA:
            o, n = old[old['stratum'] == stratum], new[new['stratum'] == stratum]
            rows.append({
                'depth': depth, 'stratum': stratum, 'case_ages': len(o),
                'cases': ' '.join(f'{c}/{i}' for c, i in o.index),
                'median_coverage_old': o['coverage'].median(), 'median_coverage_velocity': n['coverage'].median(),
                'median_coverage_gain': (n['coverage'] - o['coverage']).median(),
                'false_old_kpc2': o['false_exterior_kpc2'].sum(), 'false_velocity_kpc2': n['false_exterior_kpc2'].sum(),
                'false_old_dimmed_kpc2': o['false_physically_dimmed_kpc2'].sum(),
                'false_velocity_dimmed_kpc2': n['false_physically_dimmed_kpc2'].sum(),
                'share_of_cohort_false_old': o['false_exterior_kpc2'].sum() / old['false_exterior_kpc2'].sum(),
                'share_of_cohort_false_velocity': n['false_exterior_kpc2'].sum() / new['false_exterior_kpc2'].sum(),
                'velocity_control_false_kpc2': n['initial_evolved_velocity'].sum(),
                'median_velocity_control_cover_of_lobe': n['velocity_control_cover'].median(),
                'median_old_control_cover_of_lobe': o['old_control_cover'].median(),
                'undimmed_overlap_lower_old_kpc2': o['undimmed_overlap_lower_kpc2'].sum(),
                'undimmed_overlap_lower_velocity_kpc2': n['undimmed_overlap_lower_kpc2'].sum(),
                'case_ages_with_undimmed_overlap_velocity': int((n['undimmed_overlap_lower_kpc2'] > 0).sum()),
                'median_lobe_fraction_dimmed': n['fraction_of_lobe_dimmed'].median()})
    table = pd.DataFrame(rows)
    table.to_csv(OUT / 'strata.csv', index=False, lineterminator='\n')
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    summary = {
        'inputs': {name: digest(SOURCE / name) for name in ('areas.csv', 'initial_controls.csv')},
        'published_values_recomputed': published,
        'tables': {'strata.csv': digest(OUT / 'strata.csv')}}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    pd.set_option('display.width', 250)
    print(json.dumps(published, indent=1))
    print(table.drop(columns='cases').round(3).to_string(index=False))


if __name__ == '__main__':
    main()
