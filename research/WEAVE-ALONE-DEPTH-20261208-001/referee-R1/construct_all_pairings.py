"""Referee R1, claim 4 over every legal planted stretch (results/construct_many.json): the referee's own reader-free
parts at the four closes that make a part (births 2 and 3 with free m, 6 with free a, 7 with free b), then every
choice of free name g at the last close (a, m, b) and every pair of parts on the other two names: name clauses of A471
recorded, later steps (zero_check.deep, A471 cause count) run regardless."""
from pathlib import Path
from collections import Counter
import json, sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census_check import load_sample, frozen
from zero_check import Oracle, deep, name_checks
from construct import find_part

d = json.load(open(HERE / 'results/construct_many.json'))
rows = []
for key, recs in d['records'].items():
    seed, W = int(key.split('_')[0][1:]), int(key.split('_W')[1])
    lower = frozen(load_sample(seed), W, 11.5)[1]
    for r in recs:
        if not (all(r['legal']) and len(r['legal']) == 8):
            continue
        births = [tuple(b) for b in r['births']]
        x0, x1, x2, x3, x4, x5 = r['stretch']
        m, a, b = births[0][2], births[0][2] + 1, births[0][2] + 2
        parents = {m: (x2, x3), a: (x1, m), b: (m, x4)}
        parts = []
        for i, (p, q, f) in ((2, (x1, x2, m)), (3, (x3, x4, m)), (6, (x0, x1, a)), (7, (x4, x5, b))):
            P = find_part(lower, births[:i - 1], births[i - 1], p, q, f, W)
            if P:
                parts.append(dict(P, birth=i))
        tests = []
        for g in (m, a, b):
            u, v = [x for x in (m, a, b) if x != g]
            for P in [p for p in parts if p['out'] == u]:
                for Q in [p for p in parts if p['out'] == v]:
                    O = Oracle(lower)
                    for k in births[:7]:
                        O.add(k)
                    status, info = deep(O, P, Q, g)
                    tests.append({'g_role': {m: 'm', a: 'a', b: 'b'}[g], 'part_births': (P['birth'], Q['birth']),
                                  'name_refusals': name_checks(P, Q, parents), 'status': status})
        rows.append({'case': key, 'stretch': r['stretch'], 'parts_at': [p['birth'] for p in parts], 'tests': tests})
        print(key, r['stretch'], 'parts at births', [p['birth'] for p in parts],
              [(t['g_role'], t['part_births'], t['name_refusals'], t['status']) for t in tests], flush=True)
summary = Counter()
for row in rows:
    summary['legal_stretches'] += 1
    summary['with_any_pair_tested'] += bool(row['tests'])
    summary['with_READY_ignoring_names'] += any(t['status'] == 'READY' for t in row['tests'])
    summary['with_READY_and_no_name_refusal'] += any(t['status'] == 'READY' and not t['name_refusals'] for t in row['tests'])
    for t in row['tests']:
        summary[f"g={t['g_role']}:{t['status']}{'(name-refused)' if t['name_refusals'] else ''}"] += 1
print(dict(summary))
(HERE / 'results/construct_all_pairings.json').write_text(json.dumps({'summary': summary, 'rows': rows}, indent=1, default=list) + '\n')
