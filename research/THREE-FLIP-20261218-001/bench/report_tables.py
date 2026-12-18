"""THREE-FLIP-20261218-001: print the summary's tables in Markdown (for finding.md).
usage: python -B report_tables.py SUMMARY.json
"""
import sys, json

S = json.load(open(sys.argv[1]))
V = S['verdicts']
ARMS = [a for a in ('FT', 'TF', 'F', 'blind', 'FTw', 'TFw', 'FTpair', 'TFpair', 'FTcap4', 'TFcap4', 'FTn', 'TnF',
                    'grid2', 'grid3', 'grid4', 'grid5') if a in S]

print('## Cells\n')
print('| Arm | Flat | Rising | Several | One | Mixed | β median [range] | pooled β [95%] | ρ median | ρ < 1.3 | β to 25,600 (median) | Cell |')
print('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
for a in ARMS:
    x = S[a]
    print(f"| {a} | {x['flat']} | {x['rising']} | {x['several']} | {x['one']} | {x['mixed']} | {x['beta_median']} "
          f"[{x['beta_range'][0]}, {x['beta_range'][1]}] | {x['beta_pooled']} [{x['beta_pooled_ci95'][0]}, {x['beta_pooled_ci95'][1]}] | "
          f"{x['rho_median']} | {x['rho_flat']} | {x.get('beta_ext_median', '—')} | {V.get(a)} |")
print()
print('verdicts:', json.dumps({k: v for k, v in V.items() if k not in ARMS}))
print('\n## Mean steps apart (arm means) and increments\n')
print('| Arm | 100 | 200 | 400 | 800 | 1,600 | 3,200 | 6,400 | increments to 6,400 | increments 6,400→12,800→25,600 |')
print('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
for a in ARMS:
    x = S[a]
    ext = x.get('incr_ext_mean')
    print(f"| {a} | " + ' | '.join(str(round(v, 2)) for v in x['mean_apart_mean']) + ' | ' +
          ', '.join(str(round(v, 2)) for v in x.get('incr_mean', [])) + ' | ' +
          (', '.join(str(round(v, 2)) for v in ext[6:]) if ext else '—') + ' |')
print('\n## Groups\n')
print('| Arm | parts of "several" (count 6,400; u(3) persists; count 25,600) | large (R=2, R=3) at 6,400 | removed at 6,400 | u(2), u(3) at 1,600 | at 6,400 | at 25,600 | second share R=2 at 6,400 / 25,600 |')
print('| --- | --- | --- | --- | --- | --- | --- | --- |')
for a in ARMS:
    x = S[a]
    if 'several_parts' not in x:
        continue
    u = x['u_mean']
    sp = x['several_parts']
    ss = x['second_share_mean']
    print(f"| {a} | {sp['count_6400']}; {sp['u3_persists']}; {sp['count_25600']} | {x['large_6400']} | {x['removed_6400'][:3]}… | "
          f"{u.get('1600')} | {u.get('6400')} | {u.get('25600', '—')} | {ss.get('6400', {}).get('2')} / {ss.get('25600', {}).get('2', '—')} |")
print('\n## Births by age\n')
for a in ARMS:
    x = S[a]
    if 'older_half_mean' not in x:
        continue
    print(a, 'older half', x['older_half_mean'])
    print('   oldest origin', x['oldest_origin_older_half_mean'])
    print('   newest holder', x['newest_holder_older_half_mean'])
    print('   min older half 400..6400', x['older_half_min_400_6400'], 'tapes all >= 0.40:', x['older_half_tapes_all_ge_040'])
    print('   to-seed half minus quarter', x['to_seed_half_minus_quarter_mean'])
    print('   mean to seed', x['mean_to_seed_mean'])
    print('   own older half', x['own_older_half_mean'], 'own by decile', x['own_by_decile_mean'], 'hand', x['own_by_decile_hand'])
    print('   zero names 6400', x['zero_names_6400'], 'older half', x['zero_older_half_6400'])
    if 'columns_sum' in x:
        for n, cols in x['columns_sum'].items():
            print('   columns', n, cols)
print('\n## Ratios (pooled)\n')
for a in ARMS:
    x = S[a]
    print(a, json.dumps(x['ratios_mean']), 'D_r 6400', x['D_r_6400_mean'], 'tight agree', x.get('agree_tight_count'))
print('\n## Short share and births\n')
for a in ARMS:
    x = S[a]
    if 'short_mean_6400' not in x:
        continue
    print(a, 'short', x['short_mean_6400'], x['short_range_6400'], 'of d>=1', x['short_of_pos_range_6400'],
          'vs blind', S.get('short_vs_blind', {}).get(a), 'c effect', x['c_effect_6400_total'],
          'old merges', x['births_with_old_merge_6400'], 'closed by route', x['closed_by_route_6400'], 'src', x['src_6400'],
          'fallback', x['fallback_total'], 'T1 violations', x['lemma_T1_violations'], 'merge checks', x['merge_pairs_checked'],
          'c', x['c_6400_mean'], 'classes', x['classes_6400_mean'], 'max s', x['seconds_max'])
print('\n## Rule check\n')
for k, v in S['rule_check'].items():
    print(k, v)
