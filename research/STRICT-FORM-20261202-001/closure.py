"""closure.py: a stage with the three-place relations it forces added as knots (reading d allows a law the rest
forces).  STRICT-FORM-20261202-001.
For a stage S on 27 distinctions: every non-law triple whose pairs are free and which S keeps from taking all eight
words is an extra bond (the registered gate's reason for refusing S).  When every extra bond is exactly the
not-all-equal relation (only 000 and 111 kept away), adding those triples as knots changes no allowed state and leaves
a stage the gate can accept; then: faithful (registered), connected by shared pairs, every law of S needed at the top
or forced.  Usage: closure.py FILE SEED...   (a sample2 output and seeds in it)"""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'research/PAIR-TOWER-20261202-001'))
import strict2 as S2, order2
from pysat.solvers import Solver


def law_solver(laws):
    cl = []
    for l in laws:
        cl.append([x + 1 for x in l]); cl.append([-(x + 1) for x in l])
    return Solver(name='g4', bootstrap_with=cl)


def extra_bonds(laws):
    s = law_solver(laws)
    def ok(vs, w):
        return s.solve(assumptions=[v + 1 if b else -(v + 1) for v, b in zip(vs, w)])
    free = {p for p in itertools.combinations(range(27), 2) if all(ok(p, w) for w in itertools.product((0, 1), repeat=2))}
    knots = {tuple(sorted(l)) for l in laws}
    out = []
    for t in itertools.combinations(range(27), 3):
        if t in knots or not all(q in free for q in itertools.combinations(t, 2)):
            continue
        miss = [w for w in itertools.product((0, 1), repeat=3) if not ok(t, w)]
        if miss:
            out.append((t, miss))
    return out, len(free)


def connected(laws):
    pairs = [set(itertools.combinations(sorted(l), 2)) for l in laws]
    seen = {0}; stack = [0]
    while stack:
        u = stack.pop()
        for v in range(len(laws)):
            if v not in seen and pairs[u] & pairs[v]:
                seen.add(v); stack.append(v)
    return len(seen) == len(laws), len(seen)


if __name__ == '__main__':
    d = {r['seed']: r for r in json.load(open(HERE / sys.argv[1]))}
    for seed in map(int, sys.argv[2:]):
        laws = [S2.POOL[i] for i in d[seed]['stage']]
        eb, nfree = extra_bonds(laws)
        nae = all(set(m) == {(0, 0, 0), (1, 1, 1)} for _, m in eb)
        res = {'seed': seed, 'laws': len(laws), 'free pairs': nfree, 'extra bonds': len(eb), 'all not-all-equal': nae,
               'connected': connected(laws)}
        if nae:
            closed = laws + [t for t, _ in eb]
            res['closed laws'] = len(closed)
            res['closed faithful (registered)'] = order2.registered(closed)
            res['closed connected'] = connected(closed)
            res['added triples by kind'] = {}
            for t, _ in eb:
                k = 'under a crossing' if tuple(sorted(t)) in S2.INDEX else 'other'
                res['added triples by kind'][k] = res['added triples by kind'].get(k, 0) + 1
        else:
            res['other relations'] = [(t, m) for t, m in eb if set(m) != {(0, 0, 0), (1, 1, 1)}][:5]
        print(json.dumps(res), flush=True)
