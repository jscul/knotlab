"""Check 1b: controls for the referee's own reader and for the closure lemma's premise.
  - each of the 10 stages at name 200 is faithful (the lemma needs a faithful P), by the own reader and the archived one;
  - negative controls: a closed stage with one implied knot removed, and random subsets of P, read by both readers;
  - how often the closure adds knots, and whether the bare core is then unfaithful.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/STOCK-CLOSURE-20261209-001/referee-R1/check1b_controls.py OUT.json
"""
from pathlib import Path
import json
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rlib as R   # noqa: E402
sys.path.insert(0, str(R.ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402

rows = json.loads((Path(__file__).resolve().parent / 'check1_all.json').read_text())['rows']
sets = json.loads(R.SETS.read_text())
res = {'stages': {}, 'remove_implied': [], 'random_subsets': {'agree': 0, 'disagree': [], 'faithful': 0, 'unfaithful': 0},
       'closure_added': {}}
stages = {}
for h in sorted({r['history'] for r in sets}):
    P = R.stage(h); stages[h] = P
    res['stages'][h] = {'own': R.faithful(P)[0], 'archived': growth.faithful(P)}
    print(h, res['stages'][h], flush=True)
rng = random.Random(7)
# negative control 1: drop from a closed stage a knot that the rest implies
for idx in range(0, 219, 9):
    r = sets[idx]; P = stages[r['history']]
    theirs = json.loads((R.OUT / f'{idx}.json').read_text())
    CL = sorted(tuple(t) for t in theirs[theirs['least']]['closed'])
    for t in CL:
        rest = [u for u in CL if u != t]
        if {v for u in rest for v in u} >= set(t) and R.implied_closure(CL, rest) == CL:
            res['remove_implied'].append({'index': idx, 'removed': t, 'own': R.faithful(rest)[0], 'archived': growth.faithful(rest)})
            break
print('remove_implied', res['remove_implied'], flush=True)
# negative control 2: random subsets of P, both readers
for k in range(60):
    h = rng.choice(sorted(stages)); P = stages[h]
    frac = rng.choice((0.3, 0.6, 0.9, 0.97))
    Q = [t for t in P if rng.random() < frac]
    o, a = R.faithful(Q, seed=k)[0], growth.faithful(Q)
    res['random_subsets']['agree' if o == a else 'disagree'] += 1 if o == a else 0
    if o != a:
        res['random_subsets']['disagree'].append([h, frac, o, a])
    res['random_subsets']['faithful' if a else 'unfaithful'] += 1
print('random', res['random_subsets'], flush=True)
# closure added knots, and the bare core's faithfulness
added = {'forward': 0, 'reverse': 0}; core_unfaithful_when_added = {'forward': 0, 'reverse': 0}; checked = 0
for r in rows:
    for n in ('forward', 'reverse'):
        if r[n]['closed_knots'] > r[n]['core_knots']:
            added[n] += 1
for idx in range(0, 219, 3):
    r = sets[idx]; P = stages[r['history']]
    for n, order in (('forward', list(range(len(P)))), ('reverse', list(range(len(P)))[::-1])):
        row = rows[idx][n]
        if row['closed_knots'] > row['core_knots']:
            C = [P[i] for i in R.deletion_core(P, r['set'], sorted(r['missing']), order)]
            checked += 1
            if not R.faithful(C)[0]:
                core_unfaithful_when_added[n] += 1
res['closure_added'] = {'sets_where_closure_adds_knots': added, 'checked_cores_where_added': checked,
                        'bare_core_unfaithful_among_checked': core_unfaithful_when_added}
print(res['closure_added'])
Path(sys.argv[1]).write_text(json.dumps(res, indent=1) + '\n')
