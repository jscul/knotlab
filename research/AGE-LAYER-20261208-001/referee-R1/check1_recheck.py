"""Item 1: recheck stored implied knots with the referee's own SAT code (Glucose4), and every row's metadata.

(a) Stage rule: on every history, names are born in order and "every knot before name N first appears" equals the
    authors' rule (every knot before the first knot holding a name >= N).
(b) Every stored row (sizes 4 to 7 and above): the set lies in its class pool, its least / mean / greatest knots per name
    and knots meeting it in two or more names recomputed from the rebuilt stage.
(c) A stratified sample of rows (per arm and class: 12 at random, seed 7, plus every row with three or more pairs, up to
    12 more): missed words recomputed by SAT, pairs = missed words / 2, complement-closed, and every part free checked
    directly (every word on S minus each name has a state).
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/AGE-LAYER-20261208-001/referee-R1/check1_recheck.py
"""
from collections import defaultdict
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rlib as R  # noqa: E402

t0 = time.time()
rows = R.load_rows(sizes=(1, 99))
out = {'rows_total': len(rows)}

# (a) stage rule on every history
hist_paths = sorted({R.path_of(r['arm'], r['stage']) for r in rows if r['stage'].startswith('A_')})
stage_rule = {}
for p in hist_paths:
    ks = R.history_knots(p)
    births = [R.first_index(ks, n) for n in range(max(max(k) for k in ks) + 1)]
    in_order = all(births[i] is not None and births[i] <= births[i + 1] for i in range(len(births) - 1))
    agree = {}
    for N in (200, 300, 400, 500, 600):
        mine = R.history_stage(ks, N)
        theirs_i = next((i for i, k in enumerate(ks) if max(k) >= N), None)
        theirs = ks[:theirs_i] if theirs_i is not None else None
        agree[N] = (mine == theirs, len(mine) if mine is not None else None)
    stage_rule[p.split('/')[-1]] = {'names_born_in_order': in_order, 'max_name': len(births) - 1, 'agree_and_knots': agree}
out['stage_rule'] = stage_rule

# rebuild every stage once
stages = {}
for r in rows:
    key = (r['stage'], r['read'])
    if key in stages:
        continue
    p = R.path_of(r['arm'], r['stage'])
    if r['stage'].startswith('A_'):
        stages[key] = (None, R.history_stage(R.history_knots(p), r['read']))
    else:
        stages[key] = R.tape_stage(p)

# (b) metadata on every row
bad = defaultdict(list)
deg_cache = {k: R.degrees(v[1]) for k, v in stages.items()}
for i, r in enumerate(rows):
    V, knots = stages[(r['stage'], r['read'])]
    deg = deg_cache[(r['stage'], r['read'])]
    S = r['set']
    if V is None:
        c = r['class']
        if not all(100 * c <= v < 100 * c + 100 for v in S):
            bad['class'].append(i)
    else:
        if r['class'] == 'originals' and not all(v < V for v in S):
            bad['class'].append(i)
        if r['class'] == 'upper-born' and not all(v >= V for v in S):
            bad['class'].append(i)
    d = [deg.get(v, 0) for v in S]
    if min(d) != r['min_kpn'] or max(d) != r['max_kpn'] or abs(sum(d) / len(d) - r['mean_kpn']) > 1e-9:
        bad['kpn'].append(i)
    meet = sum(1 for k in knots if len(set(k) & set(S)) >= 2)
    if meet != r['knots_meeting_2plus']:
        bad['meet2'].append(i)
    if len(S) != r['size'] or len(r['missing']) != 2 * r['pairs']:
        bad['size_pairs'].append(i)
out['metadata_mismatches'] = {k: len(v) for k, v in bad.items()}
out['metadata_mismatch_examples'] = {k: [rows[i] for i in v[:3]] for k, v in bad.items()}

# (c) SAT recheck on a stratified sample
rng = random.Random(7)
groups = defaultdict(list)
for i, r in enumerate(rows):
    groups[(r['arm'], 'lower' if r['class'] in (0, 'originals') else 'upper')].append(i)
pick = []
for g, idx in sorted(groups.items()):
    pick += rng.sample(idx, min(12, len(idx)))
    rich = [i for i in idx if rows[i]['pairs'] >= 3 and i not in pick]
    pick += rng.sample(rich, min(12, len(rich)))
boards = {}
checked = []
for i in pick:
    r = rows[i]
    key = (r['stage'], r['read'])
    if key not in boards:
        boards[key] = R.Board(stages[key][1])
    B = boards[key]
    S = r['set']
    miss = B.missing(S)
    comp_closed = all(''.join('1' if c == '0' else '0' for c in w) in miss for w in miss)
    free = B.every_part_free(S)
    checked.append({'arm': r['arm'], 'stage': r['stage'], 'read': r['read'], 'class': r['class'], 'set': S, 'size': r['size'],
                    'stored_pairs': r['pairs'], 'kind': r['kind'], 'missing_match': sorted(miss) == sorted(r['missing']),
                    'pairs_match': len(miss) == 2 * r['pairs'], 'complement_closed': comp_closed, 'every_part_free': free,
                    'nonempty': bool(miss)})
for B in boards.values():
    B.close()
out['sat_rechecked'] = len(checked)
out['sat_all_ok'] = all(c['missing_match'] and c['pairs_match'] and c['every_part_free'] and c['nonempty'] for c in checked)
out['sat_by_group'] = {f'{a}|{c}': sum(1 for x in checked if x['arm'] == a and (('lower' if x['class'] in (0, 'originals') else 'upper') == c))
                       for a, c in groups}
out['sat_pairs_distribution'] = dict(sorted(defaultdict(int, {p: sum(1 for x in checked if x['stored_pairs'] == p) for p in {x['stored_pairs'] for x in checked}}).items()))
out['sat_failures'] = [c for c in checked if not (c['missing_match'] and c['pairs_match'] and c['every_part_free'] and c['nonempty'])]
out['sat_rows'] = checked
out['seconds'] = round(time.time() - t0, 1)
(HERE / 'check1_recheck.json').write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps({k: v for k, v in out.items() if k not in ('sat_rows', 'stage_rule', 'metadata_mismatch_examples')}, indent=1))
print('stage rule all agree:', all(all(a for a, _ in v['agree_and_knots'].values()) for v in stage_rule.values()),
      'all in order:', all(v['names_born_in_order'] for v in stage_rule.values()))
