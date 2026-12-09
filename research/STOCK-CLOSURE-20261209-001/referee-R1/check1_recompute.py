"""Check 1: recompute, with the referee's own code, the deletion-minimal cores (both orders), their closures, and the
closed stage's properties, then compare with the study's per-set rows in out/IDX.json.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check1_recompute.py OUT.json IDX...
(IDX 'all' means every set; 'part:K:M' means indices i with i % M == K.)
"""
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rlib as R   # noqa: E402

sys.path.insert(0, str(R.ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402  (the archived reader, allowed by the brief)

out_path = Path(sys.argv[1])
sets = json.loads(R.SETS.read_text())
args = sys.argv[2:]
if args == ['all']:
    idxs = list(range(len(sets)))
elif len(args) == 1 and args[0].startswith('part:'):
    _, k, m = args[0].split(':'); idxs = [i for i in range(len(sets)) if i % int(m) == int(k)]
else:
    idxs = [int(x) for x in args]
stages = {}
stage_checks = {}
rows = []
t0 = time.time()
for idx in idxs:
    r = sets[idx]
    h, S, miss = r['history'], r['set'], sorted(r['missing'])
    if h not in stages:
        stages[h] = R.stage(h)
        P = stages[h]
        stage_checks[h] = {'knots': len(P), 'names': len({v for t in P for v in t})}
    P = stages[h]
    rec = {'index': idx, 'history': h, 'set': S}
    own_miss = R.missing_words(P, S)
    rec['missing_on_P_matches_file'] = own_miss == miss
    theirs = json.loads((R.OUT / f'{idx}.json').read_text())
    for name, order in (('forward', list(range(len(P)))), ('reverse', list(range(len(P)))[::-1])):
        ci = R.deletion_core(P, S, miss, order)
        C = [P[i] for i in ci]
        CL = R.implied_closure(P, C)
        cn = {v for t in C for v in t}; cln = {v for t in CL for v in t}
        fa, why = R.faithful(CL)
        # deletion-minimality, checked directly: dropping any one core knot lets a missed word back
        sel = R.Sel(C)
        minimal = all(any(sel.sat([j for j in range(len(C)) if j != i], [R.L(v, int(b)) for v, b in zip(S, w)]) for w in miss)
                      for i in range(len(C)))
        sel.close()
        row = {'core_knots': len(C), 'core_names': len(cn), 'closed_knots': len(CL), 'closed_names': len(cln),
               'closed_names_equal_core_names': cln == cn,
               'closed_keeps_exactly_the_eight': R.missing_words(CL, S) == miss,
               'core_keeps_exactly_the_eight': R.missing_words(C, S) == miss,
               'parts_free_on_closed': R.parts_free(CL, S),
               'own_faithful': fa, 'own_faithful_failure': why,
               'archived_faithful': growth.faithful(CL),
               'core_deletion_minimal': minimal,
               'matches_study_closed_list': sorted(tuple(t) for t in theirs[name]['closed']) == CL,
               'study_sizes': [theirs[name][k] for k in ('core_knots', 'core_names', 'closed_knots', 'closed_names')]}
        row['sizes_match'] = row['study_sizes'] == [row['core_knots'], row['core_names'], row['closed_knots'], row['closed_names']]
        rec[name] = row
    rec['least'] = min(('forward', 'reverse'), key=lambda n: (rec[n]['closed_names'], rec[n]['closed_knots']))
    rec['least_matches_study'] = rec['least'] == theirs['least']
    rows.append(rec)
    print(idx, h, S, {n: (rec[n]['closed_names'], rec[n]['closed_knots'], rec[n]['own_faithful'], rec[n]['sizes_match'],
                          rec[n]['matches_study_closed_list']) for n in ('forward', 'reverse')}, round(time.time() - t0, 1), flush=True)
bad = [r['index'] for r in rows if not (r['missing_on_P_matches_file'] and r['least_matches_study'] and all(
    r[n][k] for n in ('forward', 'reverse') for k in ('closed_names_equal_core_names', 'closed_keeps_exactly_the_eight',
                                                       'core_keeps_exactly_the_eight', 'parts_free_on_closed', 'own_faithful',
                                                       'archived_faithful', 'core_deletion_minimal', 'matches_study_closed_list',
                                                       'sizes_match')))]
summary = {'sets': len(rows), 'all_checks_pass': not bad, 'failing_indices': bad, 'stages': stage_checks,
           'seconds': round(time.time() - t0, 1)}
out_path.write_text(json.dumps({'summary': summary, 'rows': rows}, indent=1) + '\n')
print(json.dumps(summary))
