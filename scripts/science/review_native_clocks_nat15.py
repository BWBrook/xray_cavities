"""Cross-lab review of the native cavity clocks (NAT-15).

Independent legs, each with its own arithmetic:

1. Ages and powers from the side inputs (V, R, S, c_s, g, H) with the
   25 November definitions, the enthalpy-weighted effective age and the
   bipolar power against cumulative net gas delivery over true age.
2. Sound speed and hydrostatic gravity at each centroid radius, derived
   from the tabulated initial density and pressure (centred differences,
   linear interpolation, velocity unit inferred from the table).
3. Volume, largest axial-normal section and the x and z centroid of each
   lobe side from the 0-degree tracer path-length projections of the slab
   jobs (a separate extraction): A(z) = sum_x path dx, V = sum A dz,
   S = max A(z). The y centroid is not constrained by this view.
4. Bipolar enthalpy, delivery and age against the energy-partition
   snapshot table (NAT-01 inputs), and V, R, S and H in the derived side
   table against the original native receipts.

It also tabulates each clock's bias by run and age, and splits the
squared ratio of buoyant to sound speed, (2/C_D) g (V/S) / c_s^2, into
its atmospheric factor g/c_s^2 and its geometric factor V/S. The biases
t_sound/t and t_buoy/t are, by definition, the time-averaged centroid
speed R/t divided by c_s and by the formal buoyant speed.

Tables go to docs/science/assets/native_clocks_review_2026-12-01.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLOCKS = ROOT / 'docs/science/assets/native_clocks_2026-11-28'
SNAPSHOTS = ROOT / 'docs/science/assets/four_case_energy_partition_2026-11-26/snapshots.csv'
OUT = ROOT / 'docs/science/assets/native_clocks_review_2026-12-01'
KPC_CM = 3.0856775814913673e21
MYR_S = 3.15576e13
DRAG = 0.75
GAMMA = 5 / 3
ENVIRONMENT = {'C-HI': 'C', 'C-LO': 'C', 'G-HI': 'G', 'G-LO': 'G'}
CLOCK_NAMES = ('sound_crossing', 'buoyant_rise', 'refill')


def ages(side):
    radius = side['centroid_radius_kpc'] * KPC_CM
    volume = side['volume_kpc3'] * KPC_CM ** 3
    section = side['axial_max_section_kpc2'] * KPC_CM ** 2
    gravity = side['gravity_cm_s2']
    r_eff = (3 * side['volume_kpc3'] / (4 * np.pi)) ** (1 / 3)
    buoyant_speed = np.sqrt(2 * gravity * volume / (DRAG * section))
    return pd.DataFrame({
        'effective_radius_kpc': r_eff,
        'buoyant_speed_km_s': buoyant_speed / 1e5,
        'sound_crossing_myr': radius / (side['sound_speed_km_s'] * 1e5) / MYR_S,
        'buoyant_rise_myr': radius / buoyant_speed / MYR_S,
        'refill_myr': 2 * np.sqrt(r_eff * KPC_CM / gravity) / MYR_S})


def atmosphere(table):
    """Sound speed and gravity from the tabulated initial density and pressure."""
    result = {}
    for environment, group in table.groupby('environment'):
        group = group.sort_values('radius_kpc')
        r, rho, p = (group[k].to_numpy() for k in ('radius_kpc', 'density_code', 'pressure_code'))
        velocity_unit = np.median(group['sound_speed_km_s'].to_numpy() * 1e5 / np.sqrt(GAMMA * p / rho))
        sound = np.sqrt(GAMMA * p / rho) * velocity_unit / 1e5
        gravity = -np.gradient(p, r) / rho * velocity_unit ** 2 / KPC_CM
        result[environment] = (r, sound, gravity, velocity_unit)
    return result


def projection(path):
    with np.load(path, allow_pickle=False) as data:
        tracer = data['tracer_path_full']
        x_edges, z_edges = data['horizontal_edges_kpc'], data['z_edges_kpc']
    dx, dz = np.diff(x_edges), np.abs(np.diff(z_edges))
    x, z = 0.5 * (x_edges[1:] + x_edges[:-1]), 0.5 * (z_edges[1:] + z_edges[:-1])
    section = (tracer * dx[None, :]).sum(axis=1)
    rows = {}
    for side, half in (('negative_z', z < 0), ('positive_z', z > 0)):
        volume = float((section * dz)[half].sum())
        rows[side] = {
            'volume_projection_kpc3': volume,
            'max_section_projection_kpc2': float(section[half].max()),
            'centroid_z_projection_kpc': float((z * section * dz)[half].sum() / volume),
            'centroid_x_projection_kpc': float((tracer[half] * dx[None, :] * dz[half][:, None] * x[None, :]).sum() / volume)}
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--slab-archive', type=Path, help='private_archive/turn34_four_case_slabs')
    parser.add_argument('--pilot-projection', type=Path, help='G-HI/20 slab projections.npz')
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    sides = pd.read_csv(CLOCKS / 'side_clocks.csv')
    bipolar = pd.read_csv(CLOCKS / 'bipolar_powers.csv')
    snapshots = pd.read_csv(SNAPSHOTS).set_index(['case', 'snapshot_index'])

    review = ages(sides)
    for column in review:
        sides[f'{column}_review'] = review[column]

    profiles = atmosphere(pd.read_csv(CLOCKS / 'initial_atmospheres.csv'))
    sound, gravity = [], []
    for _, row in sides.iterrows():
        r, c, g, _ = profiles[ENVIRONMENT[row['case']]]
        sound.append(np.interp(row['centroid_radius_kpc'], r, c))
        gravity.append(np.interp(row['centroid_radius_kpc'], r, g))
    sides['sound_speed_from_profile_km_s'] = sound
    sides['gravity_from_profile_cm_s2'] = gravity

    if args.slab_archive:
        geometry = []
        for (case, index), _ in sides.groupby(['case', 'snapshot_index']):
            source = (args.pilot_projection if (case, index) == ('G-HI', 20)
                      else args.slab_archive / f'native/{case}_{index:04d}/projections.npz')
            if source is None or not Path(source).exists():
                continue
            for side, values in projection(source).items():
                geometry.append({'case': case, 'snapshot_index': index, 'side': side, **values,
                                 'projection_sha256': hashlib.sha256(Path(source).read_bytes()).hexdigest()})
        sides = sides.merge(pd.DataFrame(geometry), on=['case', 'snapshot_index', 'side'], how='left')
        sides['xz_centroid_radius_projection_kpc'] = np.hypot(sides['centroid_x_projection_kpc'], sides['centroid_z_projection_kpc'])

    receipts = []
    with zipfile.ZipFile(CLOCKS / 'native_receipts.zip') as archive:
        for name in archive.namelist():
            record = json.loads(archive.read(name))
            for side, values in record['sides'].items():
                receipts.append({'case': record['case'], 'snapshot_index': record['index'], 'side': side,
                                 'receipt_volume_kpc3': values['volume_kpc3'], 'receipt_radius_kpc': values['centroid_radius_kpc'],
                                 'receipt_section_kpc2': values['axial_max_section_kpc2'], 'receipt_enthalpy_erg': values['enthalpy_2p5pV_erg']})
    sides = sides.merge(pd.DataFrame(receipts), on=['case', 'snapshot_index', 'side'], how='left')

    sides['mean_centroid_speed_km_s'] = (sides['centroid_radius_kpc'] * KPC_CM / (sides['true_age_myr'] * MYR_S)) / 1e5
    sides['mean_centroid_mach'] = sides['mean_centroid_speed_km_s'] / sides['sound_speed_km_s']
    sides['buoyant_speed_over_sound_speed'] = sides['buoyant_speed_km_s'] / sides['sound_speed_km_s']
    sides['volume_over_section_kpc'] = sides['volume_kpc3'] / sides['axial_max_section_kpc2']
    sides['gravity_over_sound_squared_per_kpc'] = sides['gravity_cm_s2'] * KPC_CM / (sides['sound_speed_km_s'] * 1e5) ** 2
    sides.to_csv(OUT / 'sides.csv', index=False, lineterminator='\n')

    rows = []
    for (case, index), pair in sides.groupby(['case', 'snapshot_index']):
        snap = snapshots.loc[(case, index)]
        enthalpy = pair['enthalpy_2p5pv_erg'].sum()
        delivery, age = float(snap['cumulative_net_gas_delivery_erg']), float(snap['actual_age_myr'])
        row = {'case': case, 'snapshot_index': index, 'true_age_myr': age,
               'side_enthalpy_sum_over_snapshot_2p5pv': enthalpy / float(snap['native_lobe_2p5pV_erg']),
               'enthalpy_over_delivery': enthalpy / delivery}
        for clock in CLOCK_NAMES:
            power = (pair['enthalpy_2p5pv_erg'] / (pair[f'{clock}_myr_review'] * MYR_S)).sum()
            row[f'{clock}_effective_over_true'] = enthalpy / power / MYR_S / age
            row[f'{clock}_power_over_mean_delivery'] = power / (delivery / (age * MYR_S))
        errors = {clock: abs(np.log(row[f'{clock}_effective_over_true'])) for clock in CLOCK_NAMES}
        row['closest_clock'] = min(errors, key=errors.get)
        published = bipolar[(bipolar['case'] == case) & (bipolar['snapshot_index'] == index)].set_index('clock')
        for clock in CLOCK_NAMES:
            row[f'{clock}_power_published'] = float(published.loc[clock, 'power_over_mean_delivery'])
        rows.append(row)
    table = pd.DataFrame(rows)
    table.to_csv(OUT / 'bipolar.csv', index=False, lineterminator='\n')
    by_run = sides.groupby('case').agg(
        volume_over_section_min_kpc=('volume_over_section_kpc', 'min'), volume_over_section_max_kpc=('volume_over_section_kpc', 'max'),
        gravity_over_sound_squared_min=('gravity_over_sound_squared_per_kpc', 'min'),
        gravity_over_sound_squared_max=('gravity_over_sound_squared_per_kpc', 'max'),
        buoyant_over_sound_min=('buoyant_speed_over_sound_speed', 'min'), buoyant_over_sound_max=('buoyant_speed_over_sound_speed', 'max'))
    for clock in CLOCK_NAMES:
        trend = table.pivot_table(index='case', columns='snapshot_index', values=f'{clock}_effective_over_true')
        by_run[f'{clock}_bias_first_age'] = trend.apply(lambda r: r.dropna().iloc[0], axis=1)
        by_run[f'{clock}_bias_last_age'] = trend.apply(lambda r: r.dropna().iloc[-1], axis=1)
        by_run[f'{clock}_bias_falls_every_step'] = trend.apply(lambda r: bool((np.diff(r.dropna().to_numpy()) < 0).all()), axis=1)
        power = table.pivot_table(index='case', columns='snapshot_index', values=f'{clock}_power_over_mean_delivery')
        by_run[f'{clock}_power_min'] = power.min(axis=1)
        by_run[f'{clock}_power_max'] = power.max(axis=1)
    by_run.reset_index().to_csv(OUT / 'by_run.csv', index=False, lineterminator='\n')

    relative = lambda a, b: float(np.nanmax(np.abs(np.asarray(a) / np.asarray(b) - 1)))
    summary = {
        'velocity_unit_cm_s': {env: float(v[3]) for env, v in profiles.items()},
        'largest_relative_difference': {
            'effective_radius': relative(sides['effective_radius_kpc_review'], sides['effective_radius_kpc']),
            'buoyant_speed': relative(sides['buoyant_speed_km_s_review'], sides['buoyant_speed_km_s']),
            **{f'{c}_age': relative(sides[f'{c}_myr_review'], sides[f'{c}_myr']) for c in CLOCK_NAMES},
            'sound_speed_from_profile': relative(sides['sound_speed_from_profile_km_s'], sides['sound_speed_km_s']),
            'gravity_from_profile': relative(sides['gravity_from_profile_cm_s2'], sides['gravity_cm_s2']),
            'bipolar_power': max(relative(table[f'{c}_power_over_mean_delivery'], table[f'{c}_power_published']) for c in CLOCK_NAMES),
            'side_enthalpy_sum_vs_snapshot': float(np.abs(table['side_enthalpy_sum_over_snapshot_2p5pv'] - 1).max()),
            'receipt_volume': relative(sides['receipt_volume_kpc3'], sides['volume_kpc3']),
            'receipt_radius': relative(sides['receipt_radius_kpc'], sides['centroid_radius_kpc']),
            'receipt_section': relative(sides['receipt_section_kpc2'], sides['axial_max_section_kpc2']),
            'receipt_enthalpy': relative(sides['receipt_enthalpy_erg'], sides['enthalpy_2p5pv_erg'])},
        'medians': {c: {'effective_over_true': float(table[f'{c}_effective_over_true'].median()),
                        'power_over_mean_delivery': float(table[f'{c}_power_over_mean_delivery'].median())} for c in CLOCK_NAMES},
        'all_side_ages_exceed_true_age': {c: bool((sides[f'{c}_myr_review'] > sides['true_age_myr']).all()) for c in CLOCK_NAMES},
        'sides_with_buoyant_speed_above_sound_speed': int((sides['buoyant_speed_over_sound_speed'] > 1).sum()),
        'closest_clock_counts': table['closest_clock'].value_counts().to_dict(),
        'mean_centroid_mach_range': [float(sides['mean_centroid_mach'].min()), float(sides['mean_centroid_mach'].max())],
        'inputs': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (
            CLOCKS / 'side_clocks.csv', CLOCKS / 'bipolar_powers.csv', CLOCKS / 'initial_atmospheres.csv', SNAPSHOTS)}}
    if args.slab_archive:
        summary['projection'] = {
            'sides': int(sides['volume_projection_kpc3'].notna().sum()),
            'volume': relative(sides['volume_projection_kpc3'], sides['volume_kpc3']),
            'max_section': relative(sides['max_section_projection_kpc2'], sides['axial_max_section_kpc2']),
            'xz_centroid_radius_minus_published_kpc': [
                float((sides['xz_centroid_radius_projection_kpc'] - sides['centroid_radius_kpc']).min()),
                float((sides['xz_centroid_radius_projection_kpc'] - sides['centroid_radius_kpc']).max())]}
    summary['tables'] = {n: hashlib.sha256((OUT / n).read_bytes()).hexdigest() for n in ('sides.csv', 'bipolar.csv', 'by_run.csv')}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
