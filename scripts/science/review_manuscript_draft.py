"""Cross-lab checks for the 9 December 2026 manuscript draft (board 4467).

Recomputes, from the committed tables and without importing the producing
scripts:

- RAD-03: the nearest-case counts for the 36 catalogue-associated sources,
  from the archived literature rows and MCXC luminosities, with the
  sensitivity to the Willott factor, the same proxies applied to the
  simulated luminosities, and matching in luminosity itself;
- Figure 3(d): the ambient pressure at each native lobe centroid against the
  native mean lobe pressure the panel supplies, and the inferred volume ratios
  split by whether the native lobe lies wholly inside the search aperture;
- RAD-02 and NAT-15 additions: the dispersion-gravity and sky-area buoyant
  ages and slopes, and the offsets from the Cavagnolo relation for delivered
  and cavity powers;
- the main-text numbers added on 9 December.

Run from the repository root:

    uv run --no-project --with pandas python scripts/science/review_manuscript_draft.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / 'docs/science/assets'
OUT = A / 'manuscript_draft_review_2026-12-09'
MPC = 3.0856775814913673e24
KPC = MPC / 1e3
MYR = 3.15576e13
PRESSURE_UNIT = 1.0023678e-24 * 2.99792458e10 ** 2
CASES = ('C-HI', 'C-LO', 'G-HI', 'G-LO')
LABEL = {'HI': 2e45, 'LO': 2e43}
KEYS = {'seed_grow': 'observer_refit__seed_grow_goal045__retained_linear__v0',
        'radial': 'observer_refit__deficit_threshold_observer_radial_0.05__retained_linear__v0'}


def luminosity_distance_cm(z, h0=70.0, om=0.3, n=20001):
    x = np.linspace(0.0, z, n)
    e = np.sqrt(om * (1 + x) ** 3 + 1 - om)
    integral = np.sum((1 / e[1:] + 1 / e[:-1]) / 2 * np.diff(x))
    return (1 + z) * 299792.458 / h0 * integral * MPC


def m500_from_l500(l500, z):
    e = np.sqrt(0.3 * (1 + z) ** 3 + 0.7)
    return 3e14 * (e ** (-7 / 3) * l500 / 1e44 / 10 ** 0.274) ** (1 / 1.64)


def q_cavagnolo(nu_lnu):
    return 10 ** (43.91 + 0.75 * np.log10(nu_lnu / 1e40))


def q_willott(lnu151_erg_s_hz, f):
    per_sr_w = lnu151_erg_s_hz * 1e-7 / (4 * np.pi)
    return 3e45 * f ** 1.5 * (per_sr_w / 1e28) ** (6 / 7)


def source_matching():
    lit = json.loads((A / 'source_simulation_matching_2026-12-08/literature_inputs.json').read_text())
    mcxc = pd.read_csv(A / 'source_simulation_matching_2026-12-08/mcxc_input_rows.csv').set_index('name')
    published = pd.read_csv(A / 'source_simulation_matching_2026-12-08/source_matches.csv').set_index('source')
    audit = pd.read_csv(A / 'buoyant_gravity_bias_2026-12-08/observed_source_audit.csv').set_index('source')
    low = lit['c10_p200_400_nu_lnu_1e39erg_s']
    parents = lit['parent_halo_bindings']
    m_cut = float(np.sqrt(0.7 * lit['halo_reference_mass_msun']['C'] * 0.7 * lit['halo_reference_mass_msun']['G']))
    q_cut = float(np.sqrt(LABEL['HI'] * LABEL['LO']))
    alpha_low = 0.8

    rows = []
    for name, z, s1400, s327, alpha, _, mcxc_id in lit['b08']:
        if name == 'M84':
            continue
        d = luminosity_distance_cm(z)
        if s1400 is None:
            s1400 = s327 * (327 / 1400) ** alpha
        l1400 = 4 * np.pi * d ** 2 * s1400 * 1e-23 * (1 + z) ** (alpha - 1)
        l327 = 4 * np.pi * d ** 2 * s327 * 1e-23 * (1 + z) ** (alpha - 1)
        rows.append({'source': name, 'cohort': 'B08', 'mcxc_id': mcxc_id, 'association': 'direct',
                     'nu_lnu_1400': 1.4e9 * l1400, 'lnu151': l327 * (327 / 151) ** alpha_low,
                     'lnu151_from_1400': l1400 * (1400 / 151) ** alpha_low})
    for name, _, _, _, p1400, _, mcxc_id in lit['c10']:
        association = 'direct'
        if mcxc_id is None and name in parents:
            mcxc_id, association = parents[name][0], 'shared_parent'
        nu_lnu = p1400 * 1e39
        from_1400 = nu_lnu / 1.4e9 * (1400 / 151) ** alpha_low
        lnu151 = low[name] * 1e39 / 3e8 * (300 / 151) ** alpha_low if name in low else from_1400
        rows.append({'source': name, 'cohort': 'C10', 'mcxc_id': mcxc_id,
                     'association': association if mcxc_id else 'none',
                     'nu_lnu_1400': nu_lnu, 'lnu151': lnu151, 'lnu151_from_1400': from_1400})
    t = pd.DataFrame(rows).set_index('source')
    has_mass = t['mcxc_id'].notna()
    t.loc[has_mass, 'm500'] = [m500_from_l500(mcxc.loc[i, 'lx_500'], mcxc.loc[i, 'redshift'])
                               for i in t.loc[has_mass, 'mcxc_id']]
    t['environment'] = np.where(t['m500'] >= m_cut, 'C', 'G')
    t.loc[~has_mass, 'environment'] = ''
    powers = {'cavagnolo': q_cavagnolo(t['nu_lnu_1400'])}
    for f in (1, 5, 10, 15, 20):
        powers[f'willott_f{f}'] = q_willott(t['lnu151'], f)
    powers['willott_from1400_f10'] = q_willott(t['lnu151_from_1400'], 10)
    pcav = audit['c10_table_pcav_1e42_erg_s'].reindex(t.index) * 1e42
    powers['c10_published_cavity_power'] = pcav
    for key, q in powers.items():
        t[f'q_{key}'] = q
        t[f'case_{key}'] = np.where(q.notna() & has_mass,
                                    t['environment'] + '-' + np.where(q >= q_cut, 'HI', 'LO'), '')

    compare = {}
    for mine, theirs in (('cavagnolo', 'q_cavagnolo_erg_s'), ('willott_f10', 'q_willott_f10_erg_s'),
                         ('willott_f1', 'q_willott_f1_erg_s'), ('willott_f20', 'q_willott_f20_erg_s')):
        dex = np.log10(t[f'q_{mine}'] / published[theirs].reindex(t.index))
        compare[mine] = {'max_abs_dex': float(dex.abs().max()), 'source': str(dex.abs().idxmax())}
    mass_dex = np.log10(t['m500'] / published['m500_rexcess_msun'].reindex(t.index)).abs()
    same = {mine: int((t.loc[has_mass, f'case_{mine}']
                       == published.loc[t.index[has_mass], f'closest_case_{mine}']).sum())
            for mine in ('cavagnolo', 'willott_f1', 'willott_f10', 'willott_f20')}

    counted = t[has_mass]
    counts = {key: {c: int((counted[f'case_{key}'] == c).sum()) for c in CASES} for key in powers}
    counts['c10_published_cavity_power']['sources_with_both'] = int((counted['case_c10_published_cavity_power'] != '').sum())
    near = {key: int((np.log10(counted[f'q_{key}'] / q_cut).abs() < 0.3).sum())
            for key in ('cavagnolo', 'willott_f10')}
    moved = counted[counted['case_cavagnolo'] != counted['case_willott_f10']]
    ratio = np.log10(counted['q_cavagnolo'] / counted['q_willott_f10'])
    # The same proxies applied to the simulated luminosities, and matching in luminosity itself.
    tracks = pd.read_csv(A / 'cavity_power_radio_literature_2026-12-08/full_loss_tracks.csv')
    tracks['label'] = tracks['case'].str[-2:]
    tracks['environment'] = tracks['case'].str[0]
    self_proxy = {}
    for key, col in (('cavagnolo', 'q_cavagnolo_erg_s'), ('willott_f10', 'q_willott_f10_erg_s')):
        mine = (q_cavagnolo(1.4e9 * tracks['full_loss_1p4ghz_lnu_w_hz'] * 1e7) if key == 'cavagnolo'
                else q_willott(tracks['full_loss_151mhz_lnu_w_hz'] * 1e7, 10))
        if np.abs(np.log10(mine / tracks[col])).max() > 1e-9:
            raise ValueError(f'{key}: proxy power of the simulated tracks differs from the published column')
        assigned = np.where(mine >= q_cut, 'HI', 'LO')
        self_proxy[key] = {
            'case_ages_assigned_their_own_label': int((assigned == tracks['label']).sum()),
            'case_ages': int(len(tracks)),
            'misassigned': [f'{c}/{i}' for c, i, ok in zip(tracks['case'], tracks['index'], assigned == tracks['label'])
                            if not ok],
            'log10_proxy_over_delivered': [float(np.log10(mine / tracks['q_true_erg_s']).min()),
                                           float(np.log10(mine / tracks['q_true_erg_s']).max())]}
    lum_counts = {}
    for key, col, obs in (('lnu_1p4ghz', 'full_loss_1p4ghz_lnu_w_hz', counted['nu_lnu_1400'] / 1.4e9 * 1e-7),
                          ('lnu_151mhz', 'full_loss_151mhz_lnu_w_hz', counted['lnu151'] * 1e-7)):
        mean_log = np.log10(tracks[col]).groupby([tracks['environment'], tracks['label']]).mean()
        divider = {env: 10 ** ((mean_log[(env, 'HI')] + mean_log[(env, 'LO')]) / 2) for env in 'CG'}
        cut = counted['environment'].map(divider)
        case = counted['environment'] + '-' + np.where(obs >= cut, 'HI', 'LO')
        lo_max = tracks[tracks['label'] == 'LO'].groupby('environment')[col].max()
        lum_counts[key] = {'divider_w_hz': {k: float(v) for k, v in divider.items()},
                           'counts': {c: int((case == c).sum()) for c in CASES},
                           'fainter_than_every_simulated_epoch_of_its_environment': int(
                               (obs < counted['environment'].map(
                                   tracks.groupby('environment')[col].min())).sum()),
                           'brighter_than_low_power_track_maximum': int(
                               (obs > counted['environment'].map(lo_max)).sum())}
        t.loc[counted.index, f'case_{key}'] = case
    mcxc_mass = np.array([mcxc.loc[i, 'mass_500'] for i in counted['mcxc_id']])
    catalogue_dex = np.abs(np.log10(counted['m500'].to_numpy() / mcxc_mass))
    t.reset_index().to_csv(OUT / 'source_matching_recomputed.csv', index=False, float_format='%.6g')
    return {
        'sources': int(len(t)), 'with_catalogue_mass': int(has_mass.sum()),
        'direct': int((t['association'] == 'direct').sum() - (~has_mass & (t['association'] == 'direct')).sum()),
        'shared_parent': int((t['association'] == 'shared_parent').sum()),
        'mass_divider_msun': m_cut, 'power_divider_erg_s': q_cut,
        'nearer_cluster': int((counted['environment'] == 'C').sum()),
        'counts': counts,
        'agreement_with_published_table': {'power_dex': compare, 'max_mass_dex': float(mass_dex.max()),
                                           'same_case_of_36': same},
        'within_0p3_dex_of_power_divider': near,
        'sources_changing_case_between_cavagnolo_and_willott_f10': sorted(moved.index),
        'log10_cavagnolo_over_willott_f10': {'median': float(ratio.median()), 'min': float(ratio.min()),
                                             'max': float(ratio.max())},
        'proxies_applied_to_simulated_luminosities': self_proxy,
        'matching_in_luminosity': lum_counts,
        'recomputed_over_catalogue_m500_dex': {
            'median': float(np.median(catalogue_dex)),
            'above_0p01': sorted(counted.index[catalogue_dex > 0.01])},
    }


def pressure_condition():
    """Ambient pressure an observer would assign at the centroid against the native lobe mean."""
    sides = pd.read_csv(A / 'native_clocks_2026-11-28/side_clocks.csv')
    atm = pd.read_csv(A / 'native_clocks_2026-11-28/initial_atmospheres.csv')
    profile = {env: (np.log(g['radius_kpc'].to_numpy()), np.log(g['pressure_code'].to_numpy() * PRESSURE_UNIT))
               for env, g in atm.sort_values('radius_kpc').groupby('environment')}
    t = sides[['case', 'snapshot_index', 'side', 'centroid_radius_kpc']].copy()
    t['mean_lobe_pressure'] = sides['enthalpy_2p5pv_erg'] / (2.5 * sides['volume_kpc3'] * KPC ** 3)
    t['initial_pressure_at_centroid'] = [float(np.exp(np.interp(np.log(r), *profile[c[0]])))
                                         for c, r in zip(t['case'], t['centroid_radius_kpc'])]
    t['initial_over_lobe_pressure'] = t['initial_pressure_at_centroid'] / t['mean_lobe_pressure']
    t.to_csv(OUT / 'pressure_condition.csv', index=False, float_format='%.6g')
    ratio = t['initial_over_lobe_pressure']
    return {
        'sides': int(len(t)),
        'initial_pressure_at_centroid_over_native_lobe_mean': {
            'min': float(ratio.min()), 'median': float(ratio.median()), 'max': float(ratio.max()),
            'by_case': {c: [float(g.min()), float(g.median()), float(g.max())]
                        for c, g in ratio.groupby(t['case'])},
            'below_one': int((ratio < 1).sum()),
        },
    }


def held_out_volume_split():
    scores = pd.read_csv(A / 'heldout_xray_2026-11-24/scores.csv.gz')
    sides = pd.read_csv(A / 'native_clocks_2026-11-28/side_clocks.csv')
    native = sides.set_index(['case', 'snapshot_index', 'side'])['volume_kpc3']
    out, rows = {}, []
    for name, key in KEYS.items():
        s = scores[(scores['key'] == key) & (scores['kind'] == 'science')].copy()
        if len(s) != 108:
            raise ValueError(f'{name}: {len(s)} held-out sides')
        v0 = np.array([native[(c, i, h)] for c, i, h in zip(s['case'], s['snapshot_index'], s['hemisphere'])])
        s['volume_ratio'] = np.where(s['nondetection'], 0.0, s['revolution_volume_kpc3']) / v0
        s['coverage'] = s['completeness'].fillna(0.0)
        s['enclosed'] = s['truth_fraction_inside_candidate_aperture'] >= 1
        s['method'] = name
        rows.append(s)
        detected = s[~s['nondetection']]
        out[name] = {
            'median_volume_ratio_all_108': float(s['volume_ratio'].median()),
            'median_coverage_all_108': float(s['coverage'].median()),
            'nondetections': int(s['nondetection'].sum()),
            'enclosed_sides': int(s['enclosed'].sum()),
            'median_volume_ratio_enclosed': float(s.loc[s['enclosed'], 'volume_ratio'].median()),
            'median_volume_ratio_aperture_clipped': float(s.loc[~s['enclosed'], 'volume_ratio'].median()),
            'within_factor_two_enclosed': int(s.loc[s['enclosed'], 'volume_ratio'].between(0.5, 2).sum()),
            'within_factor_two_clipped': int(s.loc[~s['enclosed'], 'volume_ratio'].between(0.5, 2).sum()),
            'overestimates': int((s['volume_ratio'] > 1).sum()),
            'detected_ratio_16_50_84': [float(q) for q in np.percentile(detected['volume_ratio'], [16, 50, 84])],
            'qualifying_sides': int(((s['coverage'] >= 0.75) & (s['purity'] >= 0.95) & ~s['aperture_contact']).sum()),
        }
    allrows = pd.concat(rows)
    chi = allrows[(allrows['method'] == 'radial') & (allrows['case'] == 'C-HI') & (allrows['snapshot_index'] >= 20)]
    by = chi.groupby('snapshot_index').agg(volume=('volume_ratio', 'median'), coverage=('coverage', 'median'))
    out['c_hi_radial_20_to_50'] = {
        'case_age_median_volume_ratio': [float(by['volume'].min()), float(by['volume'].max())],
        'case_age_median_coverage': [float(by['coverage'].min()), float(by['coverage'].max())],
        'side_volume_ratio': [float(chi['volume_ratio'].min()), float(chi['volume_ratio'].max())],
        'side_coverage': [float(chi['coverage'].min()), float(chi['coverage'].max())],
    }
    by_case = (allrows.groupby(['method', 'case', 'snapshot_index'])
               .agg(median_volume_ratio=('volume_ratio', 'median'), median_coverage=('coverage', 'median'),
                    enclosed_sides=('enclosed', 'sum'), nondetections=('nondetection', 'sum')).reset_index())
    by_case.to_csv(OUT / 'heldout_volume_by_case_age.csv', index=False, float_format='%.4f')
    return out


def clocks_and_radio():
    sides = pd.read_csv(A / 'native_clocks_2026-11-28/side_clocks.csv')
    sky = pd.read_csv(A / 'buoyant_gravity_bias_2026-12-08/simulation_sides.csv')
    ca = pd.read_csv(A / 'radio_bias_review_2026-12-07/case_ages.csv')
    published = pd.read_csv(A / 'buoyant_gravity_bias_2026-12-08/matched_clock_slope_effects.csv')
    sides = sides.merge(sky[['case', 'index', 'side', 'sky_area_0deg_kpc2']],
                        left_on=['case', 'snapshot_index', 'side'], right_on=['case', 'index', 'side'])
    r = sides['centroid_radius_kpc'] * KPC
    v = sides['volume_kpc3'] * KPC ** 3
    h = sides['enthalpy_2p5pv_erg']
    sigma = 295e5

    def buoyant(g, area_kpc2):
        return r * np.sqrt(0.75 * area_kpc2 * KPC ** 2 / (2 * g * v))

    g_native = sides['gravity_cm_s2']
    g_sigma = 2 * sigma ** 2 / r
    ages = {'native': buoyant(g_native, sides['axial_max_section_kpc2']),
            'sigma295': buoyant(g_sigma, sides['axial_max_section_kpc2']),
            'sigma295_sky': buoyant(g_sigma, sides['sky_area_0deg_kpc2']),
            'native_sky': buoyant(g_native, sides['sky_area_0deg_kpc2'])}
    for k, tt in ages.items():
        sides[f't_{k}_myr'] = tt / MYR
        sides[f'q_{k}'] = h / tt
    bip = sides.groupby(['case', 'snapshot_index']).agg(
        h=('enthalpy_2p5pv_erg', 'sum'), **{f'q_{k}': (f'q_{k}', 'sum') for k in ages}).reset_index()
    bip = bip.merge(ca[['case', 'index', 'true_age_myr', 'delivery_erg', 'q_true', 'q_h', 'q_sound_crossing',
                        'q_buoyant_rise', 'q_refill', 'lnu_full_rest1400']],
                    left_on=['case', 'snapshot_index'], right_on=['case', 'index'])
    for k in ages:
        bip[f't_eff_{k}_myr'] = bip['h'] / bip[f'q_{k}'] / MYR

    # Main-text clock numbers.
    bip['f_h'] = bip['h'] / bip['delivery_erg']
    clocks = bip[['q_sound_crossing', 'q_buoyant_rise', 'q_refill']].to_numpy()
    bip['closest_power_fraction'] = clocks.max(axis=1) / bip['q_true']
    bip['closest_age_over_true'] = bip['q_h'].to_numpy() / clocks.max(axis=1)
    bip['closest_clock'] = np.array(['sound', 'buoyant', 'refill'])[clocks.argmax(axis=1)]
    bip['buoyant_age_over_true'] = bip['q_h'] / bip['q_buoyant_rise']
    first = bip[bip['snapshot_index'] == 10]
    last = bip.loc[bip.groupby('case')['snapshot_index'].idxmax()]
    kin = bip['case'].str[-2:].map(LABEL) * bip['true_age_myr'] * MYR
    bip['delivery_over_label'] = bip['delivery_erg'] / kin

    def pick(case, index):
        return bip[(bip['case'] == case) & (bip['snapshot_index'] == index)].iloc[0]

    ghi, clo, chi = pick('G-HI', 30), pick('C-LO', 50), pick('C-HI', 30)

    # Matched slopes at rest 1.4 GHz.
    slopes = []
    for env in 'CG':
        for index in (10, 20, 30, 40, 50):
            if env == 'G' and index == 50:
                continue
            hi, lo = pick(f'{env}-HI', index), pick(f'{env}-LO', index)
            dl = np.log10(hi['lnu_full_rest1400'] / lo['lnu_full_rest1400'])
            row = {'environment': env, 'index': index, 'delta_log_l': dl,
                   'delivered': np.log10(hi['q_true'] / lo['q_true']) / dl,
                   'enthalpy_true_age': np.log10(hi['q_h'] / lo['q_h']) / dl}
            for k in ages:
                row[f'buoyant_{k}'] = np.log10(hi[f'q_{k}'] / lo[f'q_{k}']) / dl
            slopes.append(row)
    s = pd.DataFrame(slopes)
    for k in ages:
        s[f'clock_term_{k}'] = s[f'buoyant_{k}'] - s['enthalpy_true_age']
    s['flattening_percent'] = 100 * (1 - s['enthalpy_true_age'] / s['delivered'])
    s.to_csv(OUT / 'matched_slopes_recomputed.csv', index=False, float_format='%.6f')

    pub = published[published['radio_coordinate'] == '1p4ghz'].set_index(['environment', 'index', 'method'])
    slope_difference = max(
        abs(float(getattr(r, f'buoyant_{k}')) - float(pub.loc[(r.environment, r.index, k), 'slope_enthalpy_clock']))
        for r in s.itertuples() for k in ages)

    # Offsets from the Cavagnolo 1.4-GHz relation.
    nu_lnu = 1.4e9 * bip['lnu_full_rest1400'] * 1e7
    q_cav = 10 ** (43.91 + 0.75 * np.log10(nu_lnu / 1e40))
    off = pd.DataFrame({'case': bip['case'], 'index': bip['snapshot_index'],
                        'delivered': np.log10(q_cav / bip['q_true']),
                        'buoyant_2p5pv': np.log10(q_cav / bip['q_buoyant_rise']),
                        'buoyant_4pv': np.log10(q_cav / (1.6 * bip['q_buoyant_rise'])),
                        'closest_clock_2p5pv': np.log10(q_cav / clocks.max(axis=1))})
    off.to_csv(OUT / 'cavagnolo_offsets_recomputed.csv', index=False, float_format='%.4f')
    bip.to_csv(OUT / 'bipolar_recomputed.csv', index=False, float_format='%.6g')

    def rng(x):
        return [float(np.min(x)), float(np.max(x))]

    return {
        'delivery_over_kinetic_label_at_30myr': rng(bip.loc[bip['snapshot_index'] == 30, 'delivery_over_label']),
        'delivery_over_kinetic_label_all': rng(bip['delivery_over_label']),
        'enthalpy_fraction_by_case': {c: rng(g['f_h']) for c, g in bip.groupby('case')},
        'c_lo_enthalpy_fraction_by_age': {int(i): float(f) for i, f in
                                          bip.loc[bip['case'] == 'C-LO', ['snapshot_index', 'f_h']].to_numpy()},
        'closest_clock_power_fraction': rng(bip['closest_power_fraction']),
        'closest_clock_age_over_true': rng(bip['closest_age_over_true']),
        'closest_clock_by_case': {c: ''.join(k[0] for k in g.sort_values('snapshot_index')['closest_clock'])
                                  for c, g in bip.groupby('case')},
        'buoyant_age_over_true_at_10myr': rng(first['buoyant_age_over_true']),
        'buoyant_age_over_true_at_last_epoch': rng(last['buoyant_age_over_true']),
        'g_hi_30': {'f_h': float(ghi['f_h']), 'buoyant_effective_age_myr': float(ghi['t_eff_native_myr']),
                    'buoyant_power_fraction': float(ghi['q_buoyant_rise'] / ghi['q_true'])},
        'c_lo_50': {'f_h': float(clo['f_h']), 'sound_power_fraction': float(clo['q_sound_crossing'] / clo['q_true'])},
        'c_hi_30_buoyant_effective_age_myr': {k: float(chi[f't_eff_{k}_myr']) for k in ages},
        'flattening_percent': rng(s['flattening_percent']),
        'slopes_at_30myr': {env: {k: float(s[(s['environment'] == env) & (s['index'] == 30)][k].iloc[0])
                                  for k in ('delivered', 'enthalpy_true_age', 'buoyant_native')} for env in 'CG'},
        'clock_term_by_prescription': {
            k: {f'{r.environment}/{r.index}': round(float(getattr(r, f'clock_term_{k}')), 4)
                for r in s.itertuples()} for k in ages},
        'max_abs_difference_from_published_clock_slopes': slope_difference,
        'log10_cavagnolo_over_power': {k: rng(off[k]) for k in off.columns[2:]},
    }


def main():
    OUT.mkdir(exist_ok=True)
    summary = {'rad03_source_matching': source_matching(),
               'figure3_volume_ratios': held_out_volume_split(),
               'figure3_pressure_condition': pressure_condition(),
               'clocks_and_radio': clocks_and_radio()}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
