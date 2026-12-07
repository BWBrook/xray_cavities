"""Cross-lab review of the cavity-power radio-luminosity bias (RAD-02).

Works only from the original tables: the archived August PRAiSE2 radio
time series (45-degree view, plus the three-view table), the native side
table behind NAT-15, the native energy snapshots, the whole-lobe tip faces
and the initial atmospheres. With its own arithmetic it recomputes

- Q_true = D/t, Q_H = sum_s H_s/t and Q_j = sum_s H_s/tau_j,s for the
  19 selected case-ages;
- for the nine HI/LO pairs matched by atmosphere and nominal age, the
  two-point slopes of log Q against log L_nu on identical radio points,
  split into the enthalpy term and each clock term;
- the C/20 buoyant reversal again with the whole-silhouette drag area;
- the cluster-minus-group luminosity offsets at matched power and age;
- the equation-4 within-atmosphere slope from measured supply and
  tip-to-tip size, with its own log-uniform density fit (the shape and
  microphysical factors cancel inside one atmosphere);
- the Cavagnolo residuals at rest-frame 1.4 GHz and 327 MHz;
- the known-age flattening with the lobe edge at 0.5% and 1% jet material,
  and the C/20 buoyant margin hemisphere by hemisphere;

and compares each with Codex's published tables. Tables go to
docs/science/assets/radio_bias_review_2026-12-07.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / 'docs/science/assets'
RADIO = A / 'four_case_selected_age_observables_2026-08-26'
RADIO_DIRS = {'C-HI': 'completed_radio_pair_1/C-HI', 'C-LO': 'completed_radio_final/C-LO',
              'G-HI': 'completed_radio_pair_1/G-HI', 'G-LO': 'completed_pair_2/G-LO-radio'}
PUBLISHED = A / 'cavity_power_radio_bias_2026-12-07'
OUT = A / 'radio_bias_review_2026-12-07'
MYR_S = 3.15576e13
Z = 0.05
S_ELECTRON = 2.2
CLOCKS = ('sound_crossing', 'buoyant_rise', 'refill')


def radio_tables():
    series, views = [], []
    for case, sub in RADIO_DIRS.items():
        s = pd.read_csv(RADIO / sub / 'radio_luminosity_timeseries.csv')
        v = pd.read_csv(RADIO / sub / 'radio_view_luminosity.csv')
        for t in (s, v):
            t['case'] = case
        series.append(s)
        views.append(v)
    return pd.concat(series, ignore_index=True), pd.concat(views, ignore_index=True)


def lnu(series, case, index, ghz, loss):
    row = series[(series['case'] == case) & (series['snapshot_index'] == index)
                 & np.isclose(series['frequency_ghz'], ghz) & (series['loss_model'] == loss)]
    if len(row) != 1:
        raise ValueError(f'{case}/{index} {ghz} GHz {loss}: {len(row)} rows')
    return float(row['luminosity_w_hz'].iloc[0])


def rest_frame(series, case, index, rest_ghz, loss):
    """Log-log interpolation in emitted frequency, nu_emit = (1+z) nu_obs."""
    obs = np.array([0.15, 0.5, 1.4, 4.5, 15.0])
    emit = obs * (1 + Z)
    k = np.searchsorted(emit, rest_ghz)
    lo, hi = emit[k - 1], emit[k]
    llo, lhi = (np.log10(lnu(series, case, index, o, loss)) for o in (obs[k - 1], obs[k]))
    w = (np.log10(rest_ghz) - np.log10(lo)) / (np.log10(hi) - np.log10(lo))
    return 10 ** (llo + w * (lhi - llo))


def density_slope(atm, environment, lower=35.0, upper=220.0, samples=4001):
    """Least squares of ln rho on ln r with equal weight per log-radius interval."""
    a = atm[atm['environment'] == environment].sort_values('radius_kpc')
    lr = np.linspace(np.log(lower), np.log(upper), samples)
    lrho = np.interp(lr, np.log(a['radius_kpc']), np.log(a['density_code']))
    slope, _ = np.polyfit(lr, lrho, 1)
    return -slope


def main():
    OUT.mkdir(exist_ok=True)
    series, views = radio_tables()
    sides = pd.read_csv(A / 'native_clocks_2026-11-28/side_clocks.csv')
    stocks = pd.read_csv(A / 'four_case_energy_partition_2026-11-26/snapshots.csv')
    tips = pd.read_csv(A / 'axial_head_tracks_2026-12-01/whole_lobe_tip_faces.csv')
    atm = pd.read_csv(A / 'native_clocks_2026-11-28/initial_atmospheres.csv')

    rows = []
    for (case, index), g in sides.groupby(['case', 'snapshot_index']):
        if len(g) != 2:
            raise ValueError(f'{case}/{index} has {len(g)} sides')
        stock = stocks[(stocks['case'] == case) & (stocks['snapshot_index'] == index)].iloc[0]
        t = float(g['true_age_myr'].iloc[0])
        if abs(t - stock['actual_age_myr']) > 1e-9:
            raise ValueError(f'{case}/{index} age mismatch')
        D = float(stock['cumulative_net_gas_delivery_erg'])
        H = g['enthalpy_2p5pv_erg'].sum()
        row = {'case': case, 'index': int(index), 'true_age_myr': t, 'delivery_erg': D,
               'q_true': D / (t * MYR_S), 'h_2p5': H, 'f_h': H / D, 'q_h': H / (t * MYR_S)}
        for clock in CLOCKS:
            row[f'q_{clock}'] = (g['enthalpy_2p5pv_erg'] / (g[f'{clock}_myr'] * MYR_S)).sum()
        row['q_buoyant_union'] = (g['enthalpy_2p5pv_erg'] / (g['buoyant_union_myr'] * MYR_S)).sum()
        tip = tips[(tips['case'] == case) & (tips['index'] == index)].iloc[0]
        row['tip_to_tip_kpc'] = float(tip['negative_z_kpc'] + tip['positive_z_kpc'])
        row['lnu_lossless_150'] = lnu(series, case, index, 0.15, 'lossless')
        row['lnu_full_150'] = lnu(series, case, index, 0.15, 'full_loss')
        row['lnu_full_rest1400'] = rest_frame(series, case, index, 1.4, 'full_loss')
        row['lnu_full_rest327'] = rest_frame(series, case, index, 0.327, 'full_loss')
        rows.append(row)
    cases = pd.DataFrame(rows)
    if len(cases) != 19:
        raise ValueError(f'expected 19 case-ages, found {len(cases)}')

    beta = {env: density_slope(atm, env) for env in ('C', 'G')}
    a = (S_ELECTRON + 5) / 12

    def eq4_dlog(hi, lo, env):
        return (2 * a * np.log10(hi['q_true'] / lo['q_true'])
                + (3 - (4 + beta[env]) * a) * np.log10(hi['tip_to_tip_kpc'] / lo['tip_to_tip_kpc']))

    pairs = []
    key = cases.set_index(['case', 'index'])
    for env in ('C', 'G'):
        for index in sorted(set(key.loc[f'{env}-HI'].index) & set(key.loc[f'{env}-LO'].index)):
            hi, lo = key.loc[(f'{env}-HI', index)], key.loc[(f'{env}-LO', index)]
            d = lambda c: np.log10(hi[c] / lo[c])
            row = {'environment': env, 'index': index,
                   'age_mismatch_myr': abs(hi['true_age_myr'] - lo['true_age_myr']),
                   'd_log_q_true': d('q_true'), 'd_log_f_h': d('f_h'),
                   'f_h_hi': hi['f_h'], 'f_h_lo': lo['f_h']}
            for clock in CLOCKS + ('buoyant_union',):
                row[f'd_log_b_{clock}'] = d(f'q_{clock}') - d('q_h')
            for arm, col in (('lossless', 'lnu_lossless_150'), ('full', 'lnu_full_150')):
                dl = d(col)
                row[f'd_log_l_{arm}'] = dl
                row[f'm_true_{arm}'] = d('q_true') / dl
                row[f'm_h_{arm}'] = d('q_h') / dl
                for clock in CLOCKS + ('buoyant_union',):
                    row[f'm_{clock}_{arm}'] = d(f'q_{clock}') / dl
            dl4 = eq4_dlog(hi, lo, env)
            row['d_log_l_eq4'] = dl4
            row['m_true_eq4'] = d('q_true') / dl4
            row['m_h_eq4'] = d('q_h') / dl4
            row['flattening_at_known_age'] = 1 - d('q_h') / d('q_true')
            pairs.append(row)
    pairs = pd.DataFrame(pairs)

    # Lobe-edge sensitivity: enthalpy fractions at 0.1%, 0.5% and 1% jet material (bipolar).
    cuts = pd.read_csv(A / 'native_delivery_review_2026-11-21/threshold_and_lobe_state.csv').set_index(['case', 'snapshot_index'])
    side_tab = sides.set_index(['case', 'snapshot_index', 'side'])
    edge = []
    for _, r in pairs.iterrows():
        env, index = r['environment'], int(r['index'])
        row = {'environment': env, 'index': index}
        for cut in ('1e-3', '5e-3', '1e-2'):
            col = f'enthalpy_over_net_gas_tr{cut}'
            dlf = np.log10(cuts.loc[(f'{env}-HI', index), col] / cuts.loc[(f'{env}-LO', index), col])
            row[f'flattening_tr{cut}'] = -dlf / r['d_log_q_true']
            # Hybrid: this cut's enthalpy fraction with the 0.1% buoyant clock factor.
            row[f'buoyant_minus_true_slope_sign_tr{cut}_hybrid'] = float(np.sign(dlf + r['d_log_b_buoyant_rise']))
        for side in ('negative_z', 'positive_z'):
            b_hi = (key.loc[(f'{env}-HI', index), 'true_age_myr'] / side_tab.loc[(f'{env}-HI', index, side), 'buoyant_rise_myr'])
            b_lo = (key.loc[(f'{env}-LO', index), 'true_age_myr'] / side_tab.loc[(f'{env}-LO', index, side), 'buoyant_rise_myr'])
            row[f'buoyant_margin_{side}_dex'] = r['d_log_f_h'] + np.log10(b_hi / b_lo)
        row['buoyant_margin_bipolar_dex'] = r['d_log_f_h'] + r['d_log_b_buoyant_rise']
        edge.append(row)
    edge = pd.DataFrame(edge)

    offsets = []
    for power in ('HI', 'LO'):
        for index in sorted(set(key.loc[f'C-{power}'].index) & set(key.loc[f'G-{power}'].index)):
            c, g = key.loc[(f'C-{power}', index)], key.loc[(f'G-{power}', index)]
            offsets.append({'power': power, 'index': index,
                            'd_log_l_lossless': np.log10(c['lnu_lossless_150'] / g['lnu_lossless_150']),
                            'd_log_q_true': np.log10(c['q_true'] / g['q_true'])})
    offsets = pd.DataFrame(offsets)

    cav = []
    for _, r in cases.iterrows():
        q_native = 1.6 * r['q_buoyant_rise']
        for name, col, ghz, slope, intercept in (('eq1_1p4GHz', 'lnu_full_rest1400', 1.4, 0.75, 1.91),
                                                 ('eq2_327MHz', 'lnu_full_rest327', 0.327, 0.64, 1.54)):
            nu_lnu = ghz * 1e9 * r[col] * 1e7
            q_cav = 1e42 * 10 ** (slope * np.log10(nu_lnu / 1e40) + intercept)
            cav.append({'case': r['case'], 'index': r['index'], 'relation': name,
                        'nu_lnu_erg_s': nu_lnu, 'q_native_4pv_buoyant': q_native,
                        'log10_native_over_cavagnolo': np.log10(q_native / q_cav)})
    cav = pd.DataFrame(cav)

    # Orientation: HI brighter in every matched view?
    v = views[np.isclose(views['frequency_ghz'], 0.15) & (views['loss_model'] == 'lossless')]
    selected = set(zip(cases['case'], cases['index']))
    v = v[[(c, int(i)) in selected for c, i in zip(v['case'], v['snapshot_index'])]]
    view_checks = []
    for env in ('C', 'G'):
        for (index, view), g in v[v['case'].str.startswith(env)].groupby(['snapshot_index', 'view']):
            lum = g.set_index('case')['luminosity_w_hz']
            if f'{env}-HI' in lum and f'{env}-LO' in lum:
                view_checks.append(lum[f'{env}-HI'] > lum[f'{env}-LO'])

    # Comparison with Codex's published tables.
    pub = pd.read_csv(PUBLISHED / 'matched_slopes.csv')
    pub = pub[pub['convention_pv'] == 2.5]
    diffs = {}
    for arm, mine in (('praise2_lossless_150MHz', 'lossless'), ('praise2_full_150MHz', 'full'),
                      ('eq4_relative_150MHz', 'eq4')):
        p = pub[pub['luminosity_arm'] == arm].assign(environment=lambda x: x['left_case'].str[0])
        j = pairs.merge(p, on=['environment', 'index'])
        if len(j) != 9:
            raise ValueError(f'{arm}: joined {len(j)} pairs')
        diffs[arm] = {'m_true': float(np.max(np.abs(j[f'm_true_{mine}'] - j['m_true']))),
                      'm_h': float(np.max(np.abs(j[f'm_h_{mine}'] - j['m_h_true_age'])))}
        if mine != 'eq4':
            for clock in CLOCKS:
                diffs[arm][clock] = float(np.max(np.abs(j[f'm_{clock}_{mine}'] - j[f'm_{clock}'])))
    pub_off = pd.read_csv(PUBLISHED / 'environment_offsets.csv')
    pub_off = pub_off[(pub_off['luminosity_arm'] == 'praise2_lossless_150MHz') & (pub_off['convention_pv'] == 2.5)]
    pub_off = pub_off.assign(power=pub_off['left_case'].str[2:])
    jo = offsets.merge(pub_off, on=['power', 'index'], suffixes=('', '_pub'))
    diffs['environment_offsets_lossless'] = float(np.max(np.abs(jo['d_log_l_lossless'] - jo['delta_log10_lnu'])))
    pub_cav = pd.read_csv(PUBLISHED / 'cavagnolo_comparison.csv')
    pub_cav['relation_key'] = np.where(pub_cav['relation'].str.contains('1.4'), 'eq1_1p4GHz', 'eq2_327MHz')
    jc = cav.merge(pub_cav, left_on=['case', 'index', 'relation'], right_on=['case', 'index', 'relation_key'],
                   suffixes=('', '_pub'))
    diffs['cavagnolo_residual'] = float(np.max(np.abs(jc['log10_native_over_cavagnolo']
                                                      - jc['log10_native_over_cavagnolo_pub'])))

    summary = {
        'density_slope_35_220_kpc': beta,
        'max_hi_lo_age_mismatch_myr': float(pairs['age_mismatch_myr'].max()),
        'hi_brighter_lossless_45deg': int((pairs['d_log_l_lossless'] > 0).sum()),
        'hi_brighter_all_views_lossless': f'{sum(view_checks)} of {len(view_checks)}',
        'hi_smaller_enthalpy_fraction': int((pairs['d_log_f_h'] < 0).sum()),
        'flattening_at_known_age_range': [float(pairs['flattening_at_known_age'].min()),
                                          float(pairs['flattening_at_known_age'].max())],
        'buoyant_steepens_enthalpy_slope_cluster_ages': int((pairs[pairs['environment'] == 'C']['d_log_b_buoyant_rise'] > 0).sum()),
        'all_clocks_flatten_group_ages': int((pairs[pairs['environment'] == 'G'][[f'd_log_b_{c}' for c in CLOCKS]] < 0).all(axis=1).sum()),
        'buoyant_exceeds_true_slope': pairs.loc[pairs['d_log_f_h'] + pairs['d_log_b_buoyant_rise'] > 0,
                                                ['environment', 'index']].astype(str).agg('/'.join, axis=1).tolist(),
        'buoyant_union_exceeds_true_slope': pairs.loc[pairs['d_log_f_h'] + pairs['d_log_b_buoyant_union'] > 0,
                                                      ['environment', 'index']].astype(str).agg('/'.join, axis=1).tolist(),
        'max_slope_change_full_vs_lossless': float(np.max(np.abs(np.r_[
            pairs['m_true_full'] - pairs['m_true_lossless'], pairs['m_h_full'] - pairs['m_h_lossless'],
            *[pairs[f'm_{c}_full'] - pairs[f'm_{c}_lossless'] for c in CLOCKS]]))),
        'environment_offset_lossless_range_dex': [float(offsets['d_log_l_lossless'].min()),
                                                  float(offsets['d_log_l_lossless'].max())],
        'environment_delivery_offset_range_dex': [float(offsets['d_log_q_true'].min()),
                                                  float(offsets['d_log_q_true'].max())],
        'cavagnolo_residual_range_dex': {r: [float(g['log10_native_over_cavagnolo'].min()),
                                             float(g['log10_native_over_cavagnolo'].max())]
                                         for r, g in cav.groupby('relation')},
        'lobe_edge_flattening_range': {cut: [float(edge[f'flattening_tr{cut}'].min()), float(edge[f'flattening_tr{cut}'].max())]
                                       for cut in ('1e-3', '5e-3', '1e-2')},
        'lobe_edge_flattening_by_pair': edge[['environment', 'index', 'flattening_tr1e-3', 'flattening_tr5e-3', 'flattening_tr1e-2']]
                                        .round(4).astype({'index': int}).to_dict(orient='records'),
        'c20_buoyant_margin_dex': edge.loc[(edge['environment'] == 'C') & (edge['index'] == 20),
                                           ['buoyant_margin_bipolar_dex', 'buoyant_margin_negative_z_dex', 'buoyant_margin_positive_z_dex']]
                                  .round(4).to_dict(orient='records')[0],
        'buoyant_exceeds_true_hybrid_cuts': {cut: edge.loc[edge[f'buoyant_minus_true_slope_sign_tr{cut}_hybrid'] > 0, ['environment', 'index']]
                                             .astype(str).agg('/'.join, axis=1).tolist() for cut in ('1e-3', '5e-3', '1e-2')},
        'largest_difference_from_published': diffs,
    }
    cases.to_csv(OUT / 'case_ages.csv', index=False, lineterminator='\n')
    pairs.to_csv(OUT / 'matched_pairs.csv', index=False, lineterminator='\n')
    edge.to_csv(OUT / 'lobe_edge_sensitivity.csv', index=False, lineterminator='\n')
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    summary['tables'] = {n: digest(OUT / n) for n in ('case_ages.csv', 'matched_pairs.csv', 'lobe_edge_sensitivity.csv')}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    pd.set_option('display.width', 250)
    print(json.dumps(summary, indent=1))
    show = ['environment', 'index', 'd_log_l_lossless', 'm_true_lossless', 'm_h_lossless',
            'm_sound_crossing_lossless', 'm_buoyant_rise_lossless', 'm_refill_lossless',
            'm_buoyant_union_lossless', 'm_true_eq4', 'flattening_at_known_age',
            'd_log_f_h', 'd_log_b_buoyant_rise', 'd_log_b_buoyant_union']
    print(pairs[show].round(3).to_string(index=False))


if __name__ == '__main__':
    main()
