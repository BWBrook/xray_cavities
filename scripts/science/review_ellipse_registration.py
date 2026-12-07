"""Cross-lab review of the registered ellipse comparison and the archived tracer-cut checks.

Before any ellipse is fitted, this measures what the frozen adoption rule
(docs/science/peak_ellipse_and_tracer_protocol_2026-12-07.md) asks of it:

- the two image-only DET-05 baselines (observer refit, retained-linear
  emission) on the 72 registered science sides, scored as the protocol
  scores the ellipse: revolution volume over native side volume, the
  count within [0.5, 2], the bounded error |V-V0|/(V+V0) with an empty
  outline counted as 1, completeness, intersection over union,
  nondetections and the share of the target inside the search aperture;
- the same scoring on all 108 DET-05 science sides, which must return the
  published median volume ratios of 0.164 and 0.508;
- how often the three azimuths of one lobe side agree on the factor-of-two
  flag, and the factor-of-two counts inside and outside the search
  aperture;
- the signed log volume ratio and its 16-84 per cent width for each
  baseline, as the descriptive report the rule could add;
- how a uniform overestimate of 1.5 or 1.76 times native volume would
  score against the two volume conditions alone (no areas are modelled);
- the archived Q-029 side volumes and enthalpies at tracer cuts 0.001,
  0.005 and 0.01 against the protocol's table and against the native
  clock receipts at 0.001.

Compact tables go to docs/science/assets/ellipse_registration_review_2026-12-07.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / 'docs/science/assets'
OUT = A / 'ellipse_registration_review_2026-12-07'
KEYS = {'seed_grow': 'observer_refit__seed_grow_goal045__retained_linear__v0',
        'radial': 'observer_refit__deficit_threshold_observer_radial_0.05__retained_linear__v0'}


def bounded_error(v, v0):
    return np.abs(v - v0) / (v + v0)


def main():
    OUT.mkdir(exist_ok=True)
    views = pd.read_csv(A / 'peak_ellipse_protocol_2026-12-07/views.csv')
    science = views[views['role'] == 'science']
    scores = pd.read_csv(A / 'heldout_xray_2026-11-24/scores.csv.gz')
    sides = pd.read_csv(A / 'native_clocks_2026-11-28/side_clocks.csv')
    native = sides.set_index(['case', 'snapshot_index', 'side'])['volume_kpc3']

    rows = []
    for name, key in KEYS.items():
        s = scores[(scores['key'] == key) & scores['unit_id'].isin(science['unit_id'])].copy()
        if len(s) != 72:
            raise ValueError(f'{name}: {len(s)} science sides')
        s['baseline'] = name
        s['native_volume_kpc3'] = [native[(c, i, h)] for c, i, h in zip(s['case'], s['snapshot_index'], s['hemisphere'])]
        vol = np.where(s['nondetection'], 0.0, s['revolution_volume_kpc3'])
        s['volume_ratio'] = vol / s['native_volume_kpc3']
        s['bounded_error'] = bounded_error(vol, s['native_volume_kpc3'])
        union = s['recovered_area_kpc2'] + s['truth_area_kpc2'] - s['intersection_area_kpc2']
        s['iou'] = np.where(union > 0, s['intersection_area_kpc2'] / union, 0.0)
        s['completeness'] = s['completeness'].fillna(0.0)
        rows.append(s)
    base = pd.concat(rows, ignore_index=True)
    base['within_factor_two'] = base['volume_ratio'].between(0.5, 2.0)

    published = {}
    for name, key in KEYS.items():
        p = scores[(scores['key'] == key) & (scores['kind'] == 'science')]
        v0 = np.array([native[(c, i, h)] for c, i, h in zip(p['case'], p['snapshot_index'], p['hemisphere'])])
        published[name] = float(np.median(np.where(p['nondetection'], 0.0, p['revolution_volume_kpc3']) / v0))
    if not (round(published['seed_grow'], 3) == 0.164 and round(published['radial'], 3) == 0.508):
        raise ValueError(f'Scoring does not reproduce the published DET-05 medians: {published}')

    base['lobe_side'] = base['case'] + '/' + base['snapshot_index'].astype(str) + '/' + base['hemisphere']
    agreement = {name: g.groupby('lobe_side')['within_factor_two'].sum().value_counts().sort_index().to_dict()
                 for name, g in base.groupby('baseline')}
    base['clipped'] = base['truth_fraction_inside_candidate_aperture'] < 1
    aperture_split = {name: {'clipped_sides': int(g['clipped'].sum()),
                             'within_factor_two_clipped': int((g['within_factor_two'] & g['clipped']).sum()),
                             'unclipped_sides': int((~g['clipped']).sum()),
                             'within_factor_two_unclipped': int((g['within_factor_two'] & ~g['clipped']).sum())}
                      for name, g in base.groupby('baseline')}
    signed = {}
    for name, g in base.groupby('baseline'):
        det = g[g['volume_ratio'] > 0]
        lr = np.log10(det['volume_ratio'])
        signed[name] = {'detected_sides': len(det), 'median_log10_ratio': float(lr.median()),
                        'width_16_84_dex': float(np.diff(np.percentile(lr, [16, 84]))[0])}

    def summarise(g):
        return pd.Series({'sides': len(g), 'within_factor_two': int(g['within_factor_two'].sum()),
                          'median_volume_ratio': g['volume_ratio'].median(),
                          'median_bounded_error': g['bounded_error'].median(),
                          'median_completeness': g['completeness'].median(), 'median_iou': g['iou'].median(),
                          'nondetections': int(g['nondetection'].sum()),
                          'target_inside_aperture_below_1': int((g['truth_fraction_inside_candidate_aperture'] < 1).sum()),
                          'target_inside_aperture_below_0p75': int((g['truth_fraction_inside_candidate_aperture'] < 0.75).sum())})

    overall = base.groupby('baseline').apply(summarise, include_groups=False)
    by_run_age = base.groupby(['baseline', 'case', 'snapshot_index']).apply(summarise, include_groups=False).reset_index()

    # Paired view of the two baselines on each side, and what a uniform overestimate would score.
    wide = base.pivot_table(index=['unit_id', 'hemisphere'], columns='baseline',
                            values=['volume_ratio', 'bounded_error', 'within_factor_two',
                                    'truth_fraction_inside_candidate_aperture'], aggfunc='first')
    either = (wide[('within_factor_two', 'seed_grow')] | wide[('within_factor_two', 'radial')]).astype(bool)
    aperture = wide[('truth_fraction_inside_candidate_aperture', 'radial')]
    uniform = {}
    for ratio in (1.5, 1.76):
        err = bounded_error(ratio, 1.0)
        uniform[str(ratio)] = {
            'bounded_error': float(err),
            'extra_within_factor_two_vs_seed_grow': int(72 - base[base['baseline'] == 'seed_grow']['within_factor_two'].sum()),
            'extra_within_factor_two_vs_radial': int(72 - base[base['baseline'] == 'radial']['within_factor_two'].sum()),
            'median_paired_error_reduction_vs_seed_grow': float(np.median(wide[('bounded_error', 'seed_grow')] - err)),
            'median_paired_error_reduction_vs_radial': float(np.median(wide[('bounded_error', 'radial')] - err))}

    # Archived tracer cuts against the protocol table and the native clock receipts.
    hist = []
    for case in ('C-HI', 'C-LO', 'G-HI', 'G-LO'):
        t = pd.read_csv(A / f'q029_binary_native_refresh_2026-09-06/remote_analysis/{case}/native_energy_selected_age.csv')
        t = t[t['side'].isin(['negative_z', 'positive_z'])]
        for (i, side), g in t.groupby(['snapshot_index', 'side']):
            if (case, i, side) not in native.index:
                continue
            g = g.set_index('partition_method')
            row = {'case': case, 'index': int(i), 'side': side}
            for cut in ('1e-3', '5e-3', '1e-2'):
                r = g.loc[f'binary_threshold_{cut}']
                row[f'volume_{cut}'] = float(r['lobe_volume_kpc3'])
                row[f'enthalpy_{cut}'] = float(r['lobe_enthalpy_2p5pv_erg'])
                row[f'cells_{cut}'] = float(r['lobe_cell_equivalent'])
            clock = sides.set_index(['case', 'snapshot_index', 'side']).loc[(case, i, side)]
            row['volume_rel_diff_vs_clock'] = row['volume_1e-3'] / clock['volume_kpc3'] - 1
            row['enthalpy_rel_diff_vs_clock'] = row['enthalpy_1e-3'] / clock['enthalpy_2p5pv_erg'] - 1
            row['cells_minus_clock'] = row['cells_1e-3'] - clock['cell_count']
            hist.append(row)
    hist = pd.DataFrame(hist)
    for q in ('volume', 'enthalpy'):
        hist[f'{q}_decrease_1e-3_to_1e-2'] = 1 - hist[f'{q}_1e-2'] / hist[f'{q}_1e-3']
        hist[f'{q}_decrease_1e-3_to_5e-3'] = 1 - hist[f'{q}_5e-3'] / hist[f'{q}_1e-3']
    decreases = hist.groupby('case').agg(
        sides=('side', 'size'),
        volume_min=('volume_decrease_1e-3_to_1e-2', 'min'), volume_max=('volume_decrease_1e-3_to_1e-2', 'max'),
        enthalpy_min=('enthalpy_decrease_1e-3_to_1e-2', 'min'), enthalpy_max=('enthalpy_decrease_1e-3_to_1e-2', 'max'),
        half_decade_volume_min=('volume_decrease_1e-3_to_5e-3', 'min'),
        half_decade_volume_max=('volume_decrease_1e-3_to_5e-3', 'max'))

    summary = {
        'published_det05_medians_reproduced_on_108_sides': published,
        'baselines_on_72_sides': overall.round(4).to_dict(orient='index'),
        'factor_two_flags_per_lobe_side_over_three_azimuths': {
            k: {f'{int(n)}_of_3': int(c) for n, c in v.items()} for k, v in agreement.items()},
        'factor_two_by_aperture': aperture_split,
        'signed_log_volume_ratio_detected': signed,
        'sides_within_factor_two_for_either_baseline': int(either.sum()),
        'sides_with_target_partly_outside_aperture': int((aperture < 1).sum()),
        'sides_with_target_below_75pc_inside_aperture': int((aperture < 0.75).sum()),
        'uniform_overestimate_against_volume_conditions_only': uniform,
        'archived_cut_decreases': decreases.round(4).to_dict(orient='index'),
        'archived_vs_clock_at_1e-3': {
            'max_abs_volume_rel_diff': float(hist['volume_rel_diff_vs_clock'].abs().max()),
            'max_abs_enthalpy_rel_diff': float(hist['enthalpy_rel_diff_vs_clock'].abs().max()),
            'max_abs_cell_difference': float(hist['cells_minus_clock'].abs().max())},
        'sides_failing_decade_volume_test_1e-3_to_1e-2': int((hist['volume_1e-2'] < 0.95 * hist['volume_1e-3']).sum()),
        'archived_sides': len(hist),
    }
    base.drop(columns=['key', 'mode', 'correction', 'truth_assisted_input', 'velocity_cut_km_s', 'primary',
                       'qualification_holds', 'generalization_criterion_passed']).to_csv(
        OUT / 'baseline_sides.csv', index=False, lineterminator='\n')
    by_run_age.to_csv(OUT / 'baseline_by_run_age.csv', index=False, lineterminator='\n')
    hist.to_csv(OUT / 'archived_tracer_cuts.csv', index=False, lineterminator='\n')
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    summary['tables'] = {n: digest(OUT / n) for n in ('baseline_sides.csv', 'baseline_by_run_age.csv', 'archived_tracer_cuts.csv')}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    pd.set_option('display.width', 250)
    print(json.dumps({k: v for k, v in summary.items() if k != 'tables'}, indent=1))
    print(by_run_age.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
