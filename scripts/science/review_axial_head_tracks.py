"""Review of the axial head and enthalpy-deficit comparison (NAT-16).

Works from Codex's public annual_sides.csv. It re-derives the three Mach
estimates with its own Rankine-Hugoniot inversions for gamma = 5/3, the
centred-secant front speeds from the tabulated positions and actual ages,
and the frozen pass rule. It then asks two questions of the result:

- does the strength-agreement rule select on Mach (pass rate and the
  limiting estimate by propagation Mach);
- does the cross-case ordering need the rule (medians over all timed heads,
  and the enthalpy deficit at matched ages);

and places each passing head against the wider (off-axis) tracer tip.
Tables go to docs/science/assets/axial_head_review_2026-12-01.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/science/assets/axial_head_tracks_2026-12-01/annual_sides.csv'
OUT = ROOT / 'docs/science/assets/axial_head_review_2026-12-01'
MYR_S = 3.15576e13
KPC_KM = 3.0856775814913673e16
BINS = (0, 1, 1.5, 2, 3, 4, 6, 20)
AGREEMENT = 1.5


def mach_from_pressure(ratio):
    return np.sqrt((4 * ratio + 1) / 5)


def mach_from_density(ratio):
    ratio = np.asarray(ratio, dtype=float)
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.sqrt(np.where((ratio > 0) & (ratio < 4), 3 * ratio / (4 - ratio), np.nan))


def main():
    OUT.mkdir(exist_ok=True)
    table = pd.read_csv(SOURCE)
    sides = table[table['age_myr'] > 0].set_index(['case', 'side', 'index'])

    speeds = []
    for (case, side, _), row in sides.iterrows():
        if pd.isna(row['left_index']) or pd.isna(row['right_index']):
            speeds.append(np.nan)
            continue
        left, right = (sides.loc[(case, side, int(row[k]))] for k in ('left_index', 'right_index'))
        speeds.append((right['front_kpc'] - left['front_kpc']) * KPC_KM / ((right['age_myr'] - left['age_myr']) * MYR_S))
    sides['speed_review_kms'] = speeds
    sides = sides.reset_index()
    sides['mach_propagation_review'] = (sides['speed_review_kms'] - sides['u_up_out_kms']) / sides['cs_up_kms']
    sides['mach_pressure_review'] = mach_from_pressure(sides['pressure_jump'])
    sides['mach_density_review'] = mach_from_density(sides['density_jump'])
    estimates = sides[['mach_propagation_review', 'mach_pressure_review', 'mach_density_review']]
    sides['agreement_ratio'] = estimates.max(axis=1, skipna=False) / estimates.min(axis=1, skipna=False)
    complete = estimates.notna().all(axis=1)
    sides['lowest_estimate'] = ''
    sides.loc[complete, 'lowest_estimate'] = (estimates[complete].idxmin(axis=1)
                                              .str.replace('mach_', '').str.replace('_review', ''))
    sides['pass_review'] = (sides['mach_propagation_review'] > 1) & (sides['agreement_ratio'] <= AGREEMENT)

    differences = {
        'front_speed_kms': float(np.nanmax(np.abs(sides['speed_review_kms'] - sides['front_speed_kms']))),
        'mach_propagation': float(np.nanmax(np.abs(sides['mach_propagation_review'] - sides['mach_propagation']))),
        'mach_pressure': float(np.nanmax(np.abs(sides['mach_pressure_review'] - sides['mach_pressure']))),
        'mach_density': float(np.nanmax(np.abs(sides['mach_density_review'] - sides['mach_density']))),
    }
    timed = sides[sides['mach_propagation_review'].notna()].copy()
    passing = timed[timed['pass_review']]

    timed['mach_bin'] = pd.cut(timed['mach_propagation_review'], BINS)
    by_mach = timed.groupby('mach_bin', observed=True).agg(
        timed_sides=('pass_review', 'size'), passing=('pass_review', 'sum'),
        density_lowest=('lowest_estimate', lambda x: int((x == 'density').sum())),
        median_agreement_ratio=('agreement_ratio', 'median'),
        median_density_jump=('density_jump', 'median'),
        median_propagation_mach=('mach_propagation_review', 'median')).reset_index()
    by_mach['density_jump_expected_at_median_mach'] = [
        4 * m * m / (m * m + 3) if m > 1 else np.nan for m in by_mach['median_propagation_mach']]
    by_mach['mach_bin'] = by_mach['mach_bin'].astype(str)
    by_mach.to_csv(OUT / 'pass_rate_by_mach.csv', index=False, lineterminator='\n')

    snapshots = sides.drop_duplicates(['case', 'index'])
    rows = []
    for case in sorted(sides['case'].unique()):
        row = {
            'case': case, 'positive_age_sides': int((sides['case'] == case).sum()),
            'spatially_qualified': int(sides.loc[sides['case'] == case, 'spatially_qualified'].sum()),
            'timed': int((timed['case'] == case).sum()), 'passing': int((passing['case'] == case).sum()),
            'median_mach_all_timed': timed.loc[timed['case'] == case, 'mach_propagation_review'].median(),
            'median_mach_passing': passing.loc[passing['case'] == case, 'mach_propagation_review'].median(),
            'median_u2p5_all_ages': snapshots.loc[snapshots['case'] == case, 'u_2p5'].median(),
            'median_u2p5_passing': passing.loc[passing['case'] == case, 'u_2p5'].median(),
            'passing_heads_behind_wider_tip': int((passing.loc[passing['case'] == case, 'front_minus_wider_tip_kpc'] < 0).sum()),
        }
        for index in (10, 20, 30, 40):
            value = snapshots.loc[(snapshots['case'] == case) & (snapshots['index'] == index), 'u_2p5']
            row[f'u2p5_at_index_{index}'] = float(value.iloc[0]) if len(value) else np.nan
        rows.append(row)
    ordering = pd.DataFrame(rows)
    ordering.to_csv(OUT / 'case_ordering.csv', index=False, lineterminator='\n')

    rank = lambda column: ' < '.join(ordering.sort_values(column)['case'])
    summary = {
        'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'largest_difference_from_published': differences,
        'counts': {'positive_age_sides': len(sides), 'spatially_qualified': int(sides['spatially_qualified'].sum()),
                   'timed': len(timed), 'passing_review': len(passing),
                   'passing_flag_mismatches': int((sides['pass_review'] != sides['jointly_qualified']).sum())},
        'supersonic_failures': int(((timed['mach_propagation_review'] > 1) & ~timed['pass_review']).sum()),
        'supersonic_failures_with_density_lowest': int(((timed['mach_propagation_review'] > 1) & ~timed['pass_review']
                                                        & (timed['lowest_estimate'] == 'density')).sum()),
        'orderings': {column: rank(column) for column in (
            'median_mach_all_timed', 'median_mach_passing', 'median_u2p5_all_ages', 'median_u2p5_passing',
            'u2p5_at_index_10', 'u2p5_at_index_20', 'u2p5_at_index_30', 'u2p5_at_index_40')},
        'tables': {name: hashlib.sha256((OUT / name).read_bytes()).hexdigest()
                   for name in ('pass_rate_by_mach.csv', 'case_ordering.csv')},
    }
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=1))
    print(by_mach.to_string(index=False))
    print(ordering.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
