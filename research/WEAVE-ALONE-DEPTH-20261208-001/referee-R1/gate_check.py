"""Referee R1, claim 4: READY-DEPTH-TWO's step 7 (whole-stage gate) on the two planted stages with a close that passes
every logical step: after the last close, does every written triple keep exactly six of its eight words and every
unwritten triple all eight? Words are read up to complement (NAE knots are symmetric), i.e. by (x_a == x_b, x_a == x_c).
Coverage from many solver models, then one solver call per still-uncovered word."""
from pathlib import Path
from itertools import combinations
import json, random, sys
from pysat.solvers import Minisat22
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from census_check import load_sample, frozen

recs = json.load(open(HERE / 'results/compare_reader_depth2.json'))
out = {}
for r in recs:
    lower = frozen(load_sample(r['seed']), r['W'], 11.5)[1]
    knots = [tuple(k) for k in lower] + [tuple(b) for b in r['births']]
    n = max(max(k) for k in knots) + 1
    s = Minisat22()
    for a, b, c in knots:
        s.add_clause([a + 1, b + 1, c + 1]); s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    rng = random.Random(1)
    models = []
    for _ in range(3000):
        names = rng.sample(range(n), 6)
        assume = [v + 1 if rng.random() < 0.5 else -(v + 1) for v in names]
        if s.solve(assumptions=assume):
            mdl = s.get_model()
            models.append([mdl[v] > 0 for v in range(n)])
    K = len(models)
    full = (1 << K) - 1
    col = [sum(1 << i for i, m in enumerate(models) if m[v]) for v in range(n)]
    eq = {}
    for a, b in combinations(range(n), 2):
        eq[(a, b)] = full ^ (col[a] ^ col[b])
    written = set(knots)
    bad = []
    sat_calls = 0
    for a, b, c in combinations(range(n), 3):
        eab, eac = eq[(a, b)], eq[(a, c)]
        missing = []
        for wab in (1, 0):
            for wac in (1, 0):
                x = (eab if wab else full ^ eab) & (eac if wac else full ^ eac)
                if not x:
                    pins = [-(a + 1), -(b + 1) if wab else b + 1, -(c + 1) if wac else c + 1]
                    sat_calls += 1
                    if not s.solve(assumptions=pins):
                        missing.append((wab, wac))
        t = (a, b, c)
        if t in written:
            if missing != [(1, 1)]:
                bad.append({'triple': t, 'written': True, 'missing': missing})
        elif missing:
            bad.append({'triple': t, 'written': False, 'missing': missing})
    out[r['case']] = {'names': n, 'knots': len(knots), 'models': K, 'sat_calls': sat_calls, 'violations': bad[:20],
                      'violation_count': len(bad)}
    print(r['case'], out[r['case']], flush=True)
(HERE / 'results/gate_check.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
