"""Referee R1, own code: knots implied by all the others on stored histories at 150, 300, 600 and 1,200 names, compared
with the study's `red:` records. A second, independent test on every knot found and on a seeded sample of the others:
a fresh solver without the knot, asked for a state with the knot's three names equal."""
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bits_ref as B  # noqa: E402
from loc_ref import load, prefix  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def latest(path):
    out = {}
    for line in open(path):
        if line.strip():
            r = json.loads(line)
            out[r['case']] = r
    return out


def implied_fresh(knots, i):
    s = Solver(name='minisat22')
    for j, (a, b, c) in enumerate(knots):
        if j != i:
            s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    a, b, c = knots[i]
    r = not s.solve(assumptions=[-(a + 1), -(b + 1), -(c + 1)])
    s.delete()
    return r


names = sys.argv[1:]
G = latest(HERE.parent / 'runs/gate/results.jsonl')
out = {}
rng = random.Random(7)
for name in names:
    knots = load(name)
    rec = {}
    theirs = G.get(f'red:{name}', {}).get('result') or {}
    for size in (150, 300, 600, 1200):
        S = prefix(knots, size)
        if len({v for k in S for v in k}) < size:
            rec[size] = None
            continue
        t0 = time.time()
        r = B.redundant(S)
        pos = {k: i for i, k in enumerate(S)}
        rs = set(r)
        sample = rng.sample([i for i in range(len(S)) if S[i] not in rs], min(40, len(S) - len(rs)))
        second = all(implied_fresh(S, pos[k]) for k in r) and not any(implied_fresh(S, i) for i in sample)
        th = theirs.get(str(size))
        rec[size] = {'knots': len(S), 'redundant': len(r), 'share': len(r) / len(S),
                     'positions': sorted(pos[k] for k in r), 'start_knot_redundant': (0, 1, 2) in rs,
                     'second_test_agrees': second,
                     'study': None if th is None else {'redundant': th['redundant'], 'start': th['start_knot_redundant'],
                                                       'same_positions': th['positions'] == sorted(pos[k] for k in r)},
                     'seconds': round(time.time() - t0, 1)}
    out[name] = rec
    print(name, json.dumps({s: (None if v is None else (v['knots'], v['redundant'], v['start_knot_redundant'], v['second_test_agrees'], v['study'])) for s, v in rec.items()}), flush=True)
(HERE / 'out/red_ref.json').write_text(json.dumps(out) + '\n')
