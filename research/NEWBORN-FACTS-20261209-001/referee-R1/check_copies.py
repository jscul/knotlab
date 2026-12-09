"""Referee R1: is a kind made in one write a copy of a kind already there? For every kind made in one write (first change =
made-at = R) on the histories given, both routes (a newborn's birth or an old write): just before R, is some set with one of
its names replaced by another present name already a kind? Uses a plain solver at R - 1 and sampled states to skip sets
with more than 24 words. Usage: check_copies.py OUT.json LAW:SEED:HISTFILE ..."""
from itertools import product
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as L  # noqa: E402

ROOT = HERE.parents[2]
outp = sys.argv[1]
res = []
for spec in sys.argv[2:]:
    law, seed, hf = spec.split(':', 2)
    seed = int(seed)
    start, acc, _ = L.load(hf)
    H = L.Hist(start, acc)
    st = json.loads((HERE.parent / 'out' / f'nb_{law}_{seed}.json').read_text())[0]
    ks = [(k['set'], k['first_change'], '150') for k in st['kinds_150_routes'] if k['made_at'] == k['first_change']]
    ks += [(e['set'], e['first_change'], 'new') for e in st['new_kinds'] if e['made_at'] == e['first_change']]
    by_R = {}
    for S, R, w in ks:
        by_R.setdefault(R, []).append((S, w))
    for R, lst in sorted(by_R.items()):
        knots = H.knots(R - 1)
        s = L.solver_of(knots)
        names = list(range(H.names_after[R - 1]))
        rng = random.Random(R)
        rows = []
        for _ in range(400):
            if s.solve(assumptions=[L.lit(v, rng.random() < 0.5) for v in rng.sample(names, 10)]):
                m = s.get_model(); rows.append([1 if m[v] > 0 else 0 for v in names])
        for S, where in lst:
            copies = []
            for x in S:
                for y in names:
                    if y in S:
                        continue
                    T = sorted([u for u in S if u != x] + [y])
                    if T[-1] >= len(names):
                        continue          # a name not yet born is free, so T cannot be the kind
                    seen = {tuple(r[v] for v in T) for r in rows}
                    if len(seen) > 24:
                        continue
                    allowed = set(seen)
                    over = False
                    for w in product((0, 1), repeat=5):
                        if w in allowed:
                            continue
                        if s.solve(assumptions=[L.lit(v, b) for v, b in zip(T, w)]):
                            allowed.add(w)
                            if len(allowed) > 24:
                                over = True
                                break
                    if not over:
                        g = L.grade(allowed)
                        if g and g[0] != 'odd':
                            copies.append({'out': x, 'in': y})
            knot = acc[R - 1]
            res.append({'law': law, 'seed': seed, 'birth': R, 'where': where, 'set': S, 'newborn_birth': R in H.fresh,
                        'knot': list(knot), 'knot_names_in_set': len(set(knot) & set(S)), 'copies': copies})
        s.delete()
Path(outp).write_text(json.dumps(res, indent=1) + '\n')
for r in res:
    print(r['law'], r['seed'], r['birth'], r['where'], 'newborn' if r['newborn_birth'] else 'old', r['set'], r['knot'], r['knot_names_in_set'],
          'copies', len(r['copies']), r['copies'][:4])
