"""Cross-lab review of the pressure-jump head strengths (NAT-17).

An independent implementation of the registered 1 December head locator
(docs/science/axial_head_protocol_2026-12-01.md), written from the protocol
text and run on the 201 retained native axial profiles (private inputs,
passed with --profiles). For every positive-age side it

- finds the outermost tracer-selected face of each patch, admits faces
  whose complete sampling window lies beyond it and inside the last grid
  cell, out to max(5 kpc, 0.25 R_tracer);
- applies the registered pressure, density, flow and upstream cuts with
  dz-weighted band means against the same bands at time zero;
- picks the largest adjacent pressure drop in each contiguous group and
  qualifies a primary face that forms a single group and has a unique
  match in one alternative radius and one alternative band pair;
- evaluates M_p = sqrt((4 J_p + 1)/5) at the qualified face.

It compares the counts, faces and strengths with Codex's annual table,
recounts the faces lost only to the density cuts, recomputes the HI/LO
comparisons at matched outputs and the near-band sensitivity, and measures
how the pressure ratio changes as the downstream band moves inward
(the averaging question for Patrick). Compact tables go to
docs/science/assets/pressure_jump_review_2026-12-07; the profiles stay
private.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
PUBLISHED = ROOT / 'docs/science/assets/pressure_mach_enthalpy_2026-12-07/annual_sides.csv'
ENERGY = ROOT / 'docs/science/assets/four_case_energy_partition_2026-11-26/snapshots.csv'
OUT = ROOT / 'docs/science/assets/pressure_jump_review_2026-12-07'
GAMMA = 5 / 3
LAST = {'C-HI': 50, 'C-LO': 50, 'G-HI': 47, 'G-LO': 50}
SIDES = ('negative_z', 'positive_z')
PATCH = {'disk1': 1, 'disk2': 2, 'disk4': 3}
BANDS = {'near': ((-1, 0), (1, 2)), 'primary': ((-2, -1), (2, 3)), 'wide': ((-3, -2, -1), (2, 3, 4))}
TRACER = 1e-3
SWEEP = tuple(float(f'{10 ** (e / 2):.3g}') for e in range(-12, -1))
VARIANTS = {'primary': ('disk2', 'primary'), 'disk1': ('disk1', 'primary'), 'disk4': ('disk4', 'primary'),
            'near': ('disk2', 'near'), 'wide': ('disk2', 'wide')}


def mach_pressure(j):
    return np.sqrt((4 * j + 1) / 5)


def side_view(profile, patch, side):
    z, e = profile['z'], profile['z_edges']
    if side == 'positive_z':
        idx = np.flatnonzero(z > 0)
        inner, outer = e[idx], e[idx + 1]
    else:
        idx = np.flatnonzero(z < 0)[::-1]
        inner, outer = -e[idx + 1], -e[idx]
    return {'inner': inner, 'outer': outer, 'dz': outer - inner,
            **{k: profile[f][patch, idx] for k, f in (('p', 'prs'), ('rho', 'rho'), ('u', 'uout'), ('tr', 'max_tr1'),
                                                       ('tagged', 'frac_lobe'))}}


def band_mean(v, field, planes):
    return float(np.average(v[field][planes], weights=v['dz'][planes]))


def scan(v, b, bands):
    """All faces in the stand-off window with their band means and cut outcomes."""
    down, up = bands
    n = len(v['p'])
    tracer = np.flatnonzero(v['tr'] > TRACER)
    if not len(tracer):
        return None, 'no_tracer'
    k = int(tracer.max())
    r_tr = float(v['outer'][k])
    reach = r_tr + max(5.0, 0.25 * r_tr)
    faces = []
    for j in range(k + 1, n):
        if v['outer'][j] > reach:
            break
        if j + min(down) <= k or j + max(up) > n - 2:
            continue
        d, u = list(j + np.array(down)), list(j + np.array(up))
        pd_, pu, rd, ru = (band_mean(v, f, s) for f, s in (('p', d), ('p', u), ('rho', d), ('rho', u)))
        pd0, pu0, rd0, ru0 = (band_mean(b, f, s) for f, s in (('p', d), ('p', u), ('rho', d), ('rho', u)))
        ud, uu = band_mean(v, 'u', d), band_mean(v, 'u', u)
        cs = np.sqrt(GAMMA * pu / ru)
        jp, jr, jp0, jr0 = pd_ / pu, rd / ru, pd0 / pu0, rd0 / ru0
        pressure_cuts = jp > 1.05 and jp / jp0 > 1.05
        density_cuts = jr > 1.05 and jr / jr0 > 1.05 and jr < 4
        flow_cuts = (ud - uu >= 0.1 * cs) and abs(uu) < 0.5 * cs
        upstream_cuts = abs(pu / pu0 - 1) <= 0.25 and abs(ru / ru0 - 1) <= 0.25
        faces.append({'j': j, 'face_kpc': float(v['outer'][j]), 'dz_kpc': float(v['dz'][j]),
                      'downstream_inner_kpc': float(v['inner'][min(d)]),
                      'drop': float(v['p'][j] / v['p'][j + 1]), 'jp': jp, 'jr': jr, 'jp0': jp0, 'jr0': jr0,
                      'pressure_cuts': pressure_cuts, 'density_cuts': density_cuts, 'flow_cuts': flow_cuts,
                      'upstream_cuts': upstream_cuts,
                      'eligible': pressure_cuts and density_cuts and flow_cuts and upstream_cuts})
    if not faces:
        return {'r_tr': r_tr, 'faces': [], 'selected': []}, 'no_complete_window_outside_tracer'
    groups, current = [], []
    for f in faces:
        if f['eligible'] and current and f['j'] == current[-1]['j'] + 1:
            current.append(f)
        elif f['eligible']:
            if current:
                groups.append(current)
            current = [f]
    if current:
        groups.append(current)
    selected = [max(g, key=lambda f: f['drop']) for g in groups]
    status = ('no_qualified_jump_in_window' if not groups else
              'unique_jump' if len(groups) == 1 else 'multiple_jump_groups')
    return {'r_tr': r_tr, 'faces': faces, 'selected': selected}, status


def locate(profile, base, side):
    out = {}
    for name, (patch, bands) in VARIANTS.items():
        v, b = side_view(profile, PATCH[patch], side), side_view(base, PATCH[patch], side)
        out[name] = scan(v, b, BANDS[bands])
    res, status = out['primary']
    row = {'status': status, 'face_kpc': np.nan, 'jp': np.nan, 'jr': np.nan, 'mach_pressure': np.nan,
           'local_tracer_tip_kpc': res['r_tr'] if res else np.nan}
    if status != 'unique_jump':
        return row, out
    face = res['selected'][0]
    tol = max(1.0, 2 * face['dz_kpc'])

    def unique_match(name):
        alt, _ = out[name]
        hits = [f for f in (alt['selected'] if alt else []) if abs(f['face_kpc'] - face['face_kpc']) <= tol]
        return len(hits) == 1

    def strict_match(name):
        alt, status = out[name]
        return status == 'unique_jump' and abs(alt['selected'][0]['face_kpc'] - face['face_kpc']) <= tol

    radius_ok = unique_match('disk1') or unique_match('disk4')
    band_ok = unique_match('near') or unique_match('wide')
    strict_ok = (strict_match('disk1') or strict_match('disk4')) and (strict_match('near') or strict_match('wide'))
    row.update({'face_kpc': face['face_kpc'], 'jp': face['jp'], 'jr': face['jr'],
                'downstream_inner_kpc': face['downstream_inner_kpc'],
                'radius_match': radius_ok, 'band_match': band_ok, 'alternatives_single_group': strict_ok})
    if radius_ok and band_ok:
        row.update({'status': 'measured', 'mach_pressure': float(mach_pressure(face['jp']))})
    else:
        row['status'] = 'patch_or_band_disagreement'
    return row, out


def downstream_offsets(profile, side, face_kpc, offsets=(1, 2, 3, 4, 5, 6, 8)):
    """Pressure ratio with a two-plane downstream band k planes inside the face, primary upstream band."""
    v = side_view(profile, PATCH['disk2'], side)
    j = int(np.flatnonzero(np.isclose(v['outer'], face_kpc))[0])
    up = [j + 2, j + 3]
    pu = band_mean(v, 'p', up)
    k = int(np.flatnonzero(v['tr'] > TRACER).max())
    res = {}
    for off in offsets:
        d = [j - off - 1, j - off]
        res[off] = (band_mean(v, 'p', d) / pu, min(d) <= k)
    return res


def tracer_face_drop(profile, side, patch):
    """Largest adjacent plane pressure ratio within three planes of a patch's own tracer face."""
    v = side_view(profile, PATCH[patch], side)
    k = int(np.flatnonzero(v['tr'] > TRACER).max())
    faces = np.arange(k - 3, k + 4)
    ratio = v['p'][faces] / v['p'][faces + 1]
    return int(faces[np.argmax(ratio)] - k), float(ratio.max()), float(ratio[3])


def steepest_drop(profile, side, face_kpc, before=3, after=3):
    """Where the largest adjacent plane pressure ratio lies, searching from inside the tracer face."""
    v = side_view(profile, PATCH['disk2'], side)
    j = int(np.flatnonzero(np.isclose(v['outer'], face_kpc))[0])
    k = int(np.flatnonzero(v['tr'] > TRACER).max())
    faces = np.arange(k - before, min(j + after, len(v['p']) - 2) + 1)
    ratio = v['p'][faces] / v['p'][faces + 1]
    f = int(faces[np.argmax(ratio)])
    # Primary bands: downstream planes j-2, j-1; omitted j, j+1; upstream j+2, j+3.
    where = ('band_in_front_of_drop' if f <= j - 3 else 'downstream_band_straddles_drop' if f == j - 2
             else 'drop_between_bands' if f <= j + 1 else 'upstream_band_at_or_behind_drop')
    return {'steepest_face_class': where, 'steepest_minus_selected_planes': f - j, 'steepest_minus_tracer_face': f - k,
            'steepest_at_or_inside_tracer_face': f <= k, 'steepest_ratio': float(ratio.max()),
            'selected_face_ratio': float(v['p'][j] / v['p'][j + 1]), 'pinned': j - 2 == k + 1}


def tracer_sweep(profiles):
    """Rerun the locator with the lobe edge at each half-decade tracer threshold from 1e-6 to 0.1."""
    global TRACER
    load = lambda case, i: dict(np.load(profiles / f'{case}_{i:04d}.npz'))
    cache = {(c, i): load(c, i) for c, last in LAST.items() for i in range(0, last + 1)}
    rows = []
    for threshold in SWEEP:
        TRACER = threshold
        for case, last in LAST.items():
            for i in range(1, last + 1):
                for side in SIDES:
                    row, _ = locate(cache[(case, i)], cache[(case, 0)], side)
                    measured = row['status'] == 'measured' and row.get('alternatives_single_group', False)
                    rec = {'threshold': threshold, 'case': case, 'index': i, 'side': side, 'measured': measured,
                           'tracer_face_kpc': row['local_tracer_tip_kpc'], 'face_kpc': row['face_kpc'] if measured else np.nan,
                           'mach_pressure': row['mach_pressure'] if measured else np.nan, 'steepest_face_class': ''}
                    if measured:
                        d = steepest_drop(cache[(case, i)], side, row['face_kpc'])
                        rec['steepest_face_class'] = d['steepest_face_class']
                        rec['drop_on_tracer_face'] = d['steepest_minus_tracer_face'] == 0
                        v = side_view(cache[(case, i)], PATCH['disk2'], side)
                        j = int(np.flatnonzero(np.isclose(v['outer'], row['face_kpc']))[0])
                        band = [j - 2, j - 1]
                        # Area fraction of the 2-kpc disk with tr1 > 1e-3 (the paper's lobe cut) in the downstream band.
                        rec['downstream_tagged_area_fraction'] = band_mean(v, 'tagged', band)
                        rec['downstream_max_tracer'] = float(v['tr'][band].max())
                    rows.append(rec)
    TRACER = 1e-3
    table = pd.DataFrame(rows)
    table.to_csv(OUT / 'tracer_threshold_sweep.csv', index=False, lineterminator='\n')
    keys = ['case', 'index', 'side']
    ref = table[table['threshold'] == 1e-3].set_index(keys)
    focus = ref[(ref['steepest_face_class'] == 'band_in_front_of_drop') & ref['drop_on_tracer_face'].eq(True)].index
    summary = []
    for (threshold, case), g in table.groupby(['threshold', 'case']):
        m = g[g['measured']]
        shift = g.set_index(keys)['tracer_face_kpc'] - ref.loc[g.set_index(keys).index, 'tracer_face_kpc']
        f = g.set_index(keys).reindex([k for k in focus if k[0] == case])
        summary.append({'threshold': threshold, 'case': case, 'measured': int(len(m)),
                        'drop_between_bands': int((m['steepest_face_class'] == 'drop_between_bands').sum()),
                        'band_straddles_drop': int((m['steepest_face_class'] == 'downstream_band_straddles_drop').sum()),
                        'band_ahead_of_drop': int((m['steepest_face_class'] == 'band_in_front_of_drop').sum()),
                        'median_mach': float(m['mach_pressure'].median()) if len(m) else np.nan,
                        'median_tracer_face_shift_kpc': float(shift.median()),
                        'focus_heads': int(len(f)), 'focus_measured': int(f['measured'].sum()) if len(f) else 0,
                        'focus_drop_between_bands': int((f['steepest_face_class'] == 'drop_between_bands').sum()) if len(f) else 0,
                        'focus_median_mach': float(f.loc[f['measured'], 'mach_pressure'].median()) if len(f) and f['measured'].any() else np.nan,
                        'median_downstream_tagged_area_fraction': float(m['downstream_tagged_area_fraction'].median()) if len(m) else np.nan,
                        'focus_median_downstream_tagged_area_fraction': float(f.loc[f['measured'], 'downstream_tagged_area_fraction'].median())
                        if len(f) and f['measured'].any() else np.nan})
    summary = pd.DataFrame(summary)
    order, pairs = [], []
    for threshold, g in table[table['measured']].groupby('threshold'):
        med = g.groupby('case')['mach_pressure'].median().sort_values()
        order.append({'threshold': threshold, 'median_mach_order': ' < '.join(med.index)})
        k = g.set_index(keys)['mach_pressure']
        for env in ('C', 'G'):
            hi, lo = k.xs(f'{env}-HI', level='case'), k.xs(f'{env}-LO', level='case')
            common = hi.index.intersection(lo.index)
            pairs.append({'threshold': threshold, 'environment': env, 'pairs': len(common),
                          'hi_mach_larger': int((hi[common] > lo[common]).sum())})
    order, pairs = pd.DataFrame(order), pd.DataFrame(pairs)
    order.merge(pairs.pivot(index='threshold', columns='environment', values=['pairs', 'hi_mach_larger']).pipe(
        lambda x: x.set_axis([f'{a}_{b}' for a, b in x.columns], axis=1)).reset_index(), on='threshold').to_csv(
        OUT / 'tracer_threshold_order.csv', index=False, lineterminator='\n')
    print(order.to_string(index=False))
    print(pairs.pivot(index='threshold', columns='environment', values=['pairs', 'hi_mach_larger']).to_string())
    summary.to_csv(OUT / 'tracer_threshold_summary.csv', index=False, lineterminator='\n')
    pd.set_option('display.width', 250)
    print(summary.round(3).to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profiles', type=Path, required=True)
    parser.add_argument('--tracer-sweep', action='store_true',
                        help='rerun the locator at half-decade tracer thresholds and write only the sweep tables')
    args = parser.parse_args()
    if args.tracer_sweep:
        OUT.mkdir(exist_ok=True)
        tracer_sweep(args.profiles)
        return
    OUT.mkdir(exist_ok=True)
    load = lambda case, i: dict(np.load(args.profiles / f'{case}_{i:04d}.npz'))

    rows, near_rows, offset_rows, faces_rows = [], [], [], []
    for case, last in LAST.items():
        base = load(case, 0)
        for i in range(1, last + 1):
            prof = load(case, i)
            meta = json.loads((args.profiles / f'{case}_{i:04d}.json').read_text())
            for side in SIDES:
                row, out = locate(prof, base, side)
                row.update({'case': case, 'index': i, 'age_myr': meta['actual_age_myr'], 'side': side})
                rows.append(row)
                res, _ = out['primary']
                if res:
                    passing_other = [f for f in res['faces'] if f['pressure_cuts'] and f['flow_cuts'] and f['upstream_cuts']]
                    for f in passing_other:
                        faces_rows.append({'case': case, 'index': i, 'side': side, 'face_kpc': f['face_kpc'],
                                           'density_veto': not f['density_cuts'], 'jp': f['jp'], 'jr': f['jr'],
                                           'jr_corrected': f['jr'] / f['jr0']})
                if row['status'] == 'measured':
                    alt, _ = out['near']
                    if alt and alt['selected']:
                        nf = min(alt['selected'], key=lambda f: abs(f['face_kpc'] - row['face_kpc']))
                        near_rows.append({'case': case, 'index': i, 'side': side, 'same_face': bool(np.isclose(nf['face_kpc'], row['face_kpc'])),
                                          'mach_primary': row['mach_pressure'], 'mach_near': float(mach_pressure(nf['jp']))})
                    row.update(steepest_drop(prof, side, row['face_kpc']))
                    for patch in ('disk1', 'disk4'):
                        off, ratio, at_face = tracer_face_drop(prof, side, patch)
                        row.update({f'{patch}_steepest_minus_tracer_face': off, f'{patch}_steepest_ratio': ratio,
                                    f'{patch}_tracer_face_ratio': at_face})
                    if True:
                        for off, (ratio, crosses) in downstream_offsets(prof, side, row['face_kpc']).items():
                            offset_rows.append({'case': case, 'index': i, 'side': side, 'offset_planes': off,
                                                'jp': ratio, 'band_reaches_tracer': crosses})
    mine = pd.DataFrame(rows)

    pub = pd.read_csv(PUBLISHED)
    pub = pub[pub['index'] > 0]
    j = mine.merge(pub, on=['case', 'index', 'side'], suffixes=('', '_pub'))
    if len(j) != 394:
        raise ValueError(f'joined {len(j)} sides')
    both = j[(j['status'] == 'measured') & (j['pressure_status'] == 'measured')]
    counts = mine.groupby('case')['status'].value_counts().unstack(fill_value=0)
    status_agreement = pd.crosstab(j['status'], j['pressure_status'])

    faces = pd.DataFrame(faces_rows)
    vetoed_only = faces.groupby(['case', 'index', 'side'])['density_veto'].agg(['all', 'any', 'size'])

    # HI/LO at the same output and side, and the bipolar deficits.
    energy = pd.read_csv(ENERGY).set_index(['case', 'snapshot_index'])
    contrasts = []
    for rule, sel in (('alternatives_single_group', mine['status'].eq('measured') & mine['alternatives_single_group'].eq(True)),
                      ('any_unique_match', mine['status'].eq('measured'))):
      measured = mine[sel].set_index(['case', 'index', 'side'])
      for env in ('C', 'G'):
        hi = measured.xs(f'{env}-HI', level='case')
        lo = measured.xs(f'{env}-LO', level='case')
        for key in hi.index.intersection(lo.index):
            i, side = key
            dh = 1 - energy.loc[(f'{env}-HI', i), 'native_lobe_2p5pV_over_delivery']
            dl = 1 - energy.loc[(f'{env}-LO', i), 'native_lobe_2p5pV_over_delivery']
            contrasts.append({'rule': rule, 'environment': env, 'index': i, 'side': side,
                              'mach_hi': hi.loc[key, 'mach_pressure'], 'mach_lo': lo.loc[key, 'mach_pressure'],
                              'deficit_hi': dh, 'deficit_lo': dl})
    contrasts = pd.DataFrame(contrasts)

    pinned = mine[mine['status'].eq('measured') & mine['alternatives_single_group'].eq(True)].copy()
    pinned['pinned'] = [bool(np.isclose(f - t, 0) or False) for f, t in zip(pinned['downstream_inner_kpc'], pinned['local_tracer_tip_kpc'])]
    hi_deficit_everywhere = {}
    for env in ('C', 'G'):
        h = energy.xs(f'{env}-HI', level='case')['native_lobe_2p5pV_over_delivery'].dropna()
        l = energy.xs(f'{env}-LO', level='case')['native_lobe_2p5pV_over_delivery'].dropna()
        common = h.index.intersection(l.index)
        common = [i for i in common if 1 <= i <= LAST[f'{env}-HI']]
        hi_deficit_everywhere[env] = f"{int((h[common] < l[common]).sum())} of {len(common)}"
    spearman = {}
    m = mine[mine['status'] == 'measured'].copy()
    m['deficit'] = [1 - energy.loc[(c, i), 'native_lobe_2p5pV_over_delivery'] for c, i in zip(m['case'], m['index'])]
    for case, g in m.groupby('case'):
        res = {side: float(spearmanr(s_['mach_pressure'], s_['deficit'])[0]) for side, s_ in g.groupby('side')}
        epoch = g.groupby('index').agg(mach=('mach_pressure', 'mean'), deficit=('deficit', 'first'))
        res['one_per_epoch'] = float(spearmanr(epoch['mach'], epoch['deficit'])[0])
        spearman[case] = res
    keys = ['case', 'index', 'side']
    strict = mine.loc[mine['status'].eq('measured') & mine['alternatives_single_group'].eq(True), keys].assign(codex_rule=True)
    near = pd.DataFrame(near_rows).merge(strict, on=keys, how='left').fillna({'codex_rule': False})
    near['change'] = near['mach_near'] / near['mach_primary'] - 1
    offsets = pd.DataFrame(offset_rows).merge(strict, on=keys, how='left').fillna({'codex_rule': False})
    first = offsets[offsets['offset_planes'] == 1].set_index(keys)['jp']
    offsets['jp_over_primary'] = offsets['jp'].values / first.loc[list(zip(offsets['case'], offsets['index'], offsets['side']))].values
    offsets['mach_over_primary'] = mach_pressure(offsets['jp']) / mach_pressure(first.loc[list(zip(offsets['case'], offsets['index'], offsets['side']))].values)
    clean = offsets[offsets['codex_rule']].groupby(keys)['band_reaches_tracer'].any()
    fixed_set = offsets[offsets['codex_rule']].merge(clean[~clean].rename('x').reset_index()[keys], on=keys)
    near_strict = near[near['codex_rule']].set_index(keys)
    near_order = {}
    for env in ('C', 'G'):
        hi, lo = near_strict.xs(f'{env}-HI', level='case'), near_strict.xs(f'{env}-LO', level='case')
        common = hi.index.intersection(lo.index)
        near_order[env] = f"{int((hi.loc[common, 'mach_near'] > lo.loc[common, 'mach_near']).sum())} of {len(common)}"
    heads = mine[mine['status'].eq('measured') & mine['alternatives_single_group'].eq(True)]
    tf = heads[(heads['steepest_face_class'] == 'band_in_front_of_drop') & (heads['steepest_minus_tracer_face'] == 0)]
    spearman_strict = {}
    m2 = heads.copy()
    m2['deficit'] = [1 - energy.loc[(c, i), 'native_lobe_2p5pV_over_delivery'] for c, i in zip(m2['case'], m2['index'])]
    for case, g in m2.groupby('case'):
        res = {side: float(spearmanr(s_['mach_pressure'], s_['deficit'])[0]) for side, s_ in g.groupby('side')}
        epoch = g.groupby('index').agg(mach=('mach_pressure', 'mean'), deficit=('deficit', 'first'))
        res['one_per_epoch'] = float(spearmanr(epoch['mach'], epoch['deficit'])[0])
        spearman_strict[case] = res

    summary = {
        'counts_by_case': {c: {k: int(v) for k, v in r.items() if v} for c, r in counts.iterrows()},
        'measured_total': int((mine['status'] == 'measured').sum()),
        'status_agreement_with_published': {f'{a} | {b}': int(n) for (a, b), n in status_agreement.stack().items() if n},
        'measured_by_both': len(both),
        'max_abs_face_difference_kpc': float(np.max(np.abs(both['face_kpc'] - both['front_kpc']))),
        'max_rel_mach_difference': float(np.max(np.abs(both['mach_pressure'] / both['mach_pressure_pub'] - 1))),
        'faces_passing_non_density_cuts': len(faces),
        'faces_vetoed_by_density': int(faces['density_veto'].sum()),
        'vetoed_faces_failing_corrected_floor': int((faces['density_veto'] & (faces['jr_corrected'] <= 1.05)).sum()),
        'vetoed_faces_failing_raw_floor': int((faces['density_veto'] & (faces['jr'] <= 1.05)).sum()),
        'vetoed_faces_at_raw_ceiling': int((faces['density_veto'] & (faces['jr'] >= 4)).sum()),
        'sides_losing_only_face_to_density': int(vetoed_only['all'].sum()),
        'sides_losing_only_face_by_case': vetoed_only[vetoed_only['all']].reset_index()['case'].value_counts().to_dict(),
        'hi_lo_same_side_pairs': {f'{rule}/{env}': {'pairs': int(len(g)), 'hi_mach_larger': int((g['mach_hi'] > g['mach_lo']).sum()),
                                                    'hi_deficit_larger': int((g['deficit_hi'] > g['deficit_lo']).sum()),
                                                    'distinct_outputs': int(g['index'].nunique())}
                                  for (rule, env), g in contrasts.groupby(['rule', 'environment'])},
        'near_band_change_median': {c: [float(g['change'].median()), int(len(g)),
                                        float(g.loc[g['same_face'], 'change'].median()) if g['same_face'].any() else None,
                                        int(g['same_face'].sum())]
                                    for c, g in near[near['codex_rule']].groupby('case')},
        'near_band_mach_median': {c: [float(g['mach_primary'].median()), float(g['mach_near'].median()), int(len(g))]
                                  for c, g in near[near['codex_rule']].groupby('case')},
        'near_band_hi_mach_larger': near_order,
        'fixed_lobe_free_set_mach_over_primary': {
            c: {'heads': int(g[['index', 'side']].drop_duplicates().shape[0]),
                **{int(o): float(go['mach_over_primary'].median()) for o, go in g.groupby('offset_planes')}}
            for c, g in fixed_set.groupby('case')},
        'steepest_drop_location': {c: g.groupby('pinned')['steepest_face_class'].value_counts().unstack(fill_value=0)
                                   .rename(index={True: 'pinned', False: 'not_pinned'}).to_dict(orient='index')
                                   for c, g in heads.groupby('case')},
        'steepest_drop_at_or_inside_tracer_face': {c: int(g['steepest_at_or_inside_tracer_face'].sum())
                                                   for c, g in heads.groupby('case')},
        'same_heads_as_published': bool(set(map(tuple, heads[keys].values))
                                        == set(map(tuple, pub.loc[pub['pressure_status'] == 'measured', keys].values))),
        'ahead_class_steepest_minus_tracer_face': {f'{c}/{int(o)}': int(n) for (c, o), n in
                                                   heads[heads['steepest_face_class'] == 'band_in_front_of_drop']
                                                   .groupby(['case', 'steepest_minus_tracer_face']).size().items()},
        'tracer_face_heads_other_disks': {
            patch: {'at_own_tracer_face': int((tf[f'{patch}_steepest_minus_tracer_face'] == 0).sum()), 'heads': int(len(tf)),
                    'median_ratio_at_own_tracer_face': float(tf[f'{patch}_tracer_face_ratio'].median())}
            for patch in ('disk1', 'disk4')},
        'tracer_face_heads_disk2_median_ratio': float(tf['steepest_ratio'].median()),
        'within_run_spearman_267': spearman_strict,
        'mach_by_steepest_class_median': {f'{c}/{k}': [float(gg['mach_pressure'].median()), int(len(gg))]
                                          for (c, k), gg in heads.groupby(['case', 'steepest_face_class'])},
        'downstream_offset_median_jp_over_primary': {
            c: {int(o): [float(g['jp_over_primary'].median()), int(g['band_reaches_tracer'].sum()), int(len(g))]
                for o, g in gc.groupby('offset_planes')} for c, gc in offsets.groupby('case')},
        'ghi_downstream_offset_median_jp': {int(o): float(g['jp'].median())
                                            for o, g in offsets[offsets['case'] == 'G-HI'].groupby('offset_planes')},
        'downstream_band_starts_at_tracer_face': {
            c: f"{int(g['pinned'].sum())} of {len(g)}" for c, g in pinned.groupby('case')},
        'offset_median_jp_over_primary_outside_lobe': {
            c: {int(o): [float(g['jp_over_primary'].median()), int(len(g))] for o, g in gc.groupby('offset_planes')}
            for c, gc in offsets[~offsets['band_reaches_tracer']].groupby('case')},
        'measured_if_alternatives_must_be_single_group': int((mine['status'].eq('measured') & mine['alternatives_single_group'].eq(True)).sum()),
        'hi_deficit_larger_at_every_common_output': hi_deficit_everywhere,
        'within_run_spearman': spearman,
        'mach_range_by_case': {c: [float(g['mach_pressure'].median()), float(g['mach_pressure'].min()), float(g['mach_pressure'].max())]
                               for c, g in mine[mine['status'] == 'measured'].groupby('case')},
    }
    mine.to_csv(OUT / 'sides.csv', index=False, lineterminator='\n')
    contrasts.to_csv(OUT / 'hi_lo_pairs.csv', index=False, lineterminator='\n')
    near.to_csv(OUT / 'near_band.csv', index=False, lineterminator='\n')
    offsets.to_csv(OUT / 'downstream_offsets.csv', index=False, lineterminator='\n')
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    summary['tables'] = {n: digest(OUT / n) for n in ('sides.csv', 'hi_lo_pairs.csv', 'near_band.csv', 'downstream_offsets.csv')}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
