"""twoup.py OUT.json L [L ...]: the step one layer up on bare chains, and whether any two of its patterns could be joined
into a step two layers up.  TWO-UP-20261130-001; README.md.

For each length L, the bare chain K_i = (2i, 2i+1, 2i+2), i < L, under not-all-equal:
  patterns   the four-clause patterns (FOUR-CLAUSE's find_patterns on the full bond search), each a set of three pairs of
             agreement readings with their forbidden values, with the knots its carriers touch (its span)
  shared     every pair of readings that lies in two or more patterns, and every two patterns sharing one pair whose
             other eight readings lie on pairwise disjoint carriers, disjoint from the shared pair's carriers too.
A step two layers up in the strict form (README.md) needs two layer-three relations that share one upper reading, that
is two patterns sharing one pair with all other carriers disjoint.  So "joinable = 0" rules it out on that chain."""
import sys, json, time, itertools, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'FOUR-CLAUSE-20261127-001')); sys.path.insert(0, str(HERE.parent / 'UPPER-GROWN-20261127-001'))
import fourclause as FC, boxes as BX
RB = BX.RB


def key(r):
    (C, lab), v = r
    return (tuple(C), v)


def run(L):
    S = tuple((2 * i, 2 * i + 1, 2 * i + 2) for i in range(L))
    t0 = time.time(); st = RB.Stage(S, 'nae'); b = RB.bonds(st, 'agree')['bonds']; t1 = time.time()
    P = FC.find_patterns(b)
    pats = []
    for p in P:
        pairs = [frozenset([key(p[i][0]), key(p[i][1])]) for i in range(3)]
        dist = sorted({x for pr in pairs for (C, v) in pr for x in C})
        knots = sorted({k for k, r in enumerate(S) if set(r) & set(dist)})
        pats.append({'pairs': pairs, 'distinctions': dist, 'span': knots[-1] - knots[0] + 1})
    by_pair = collections.defaultdict(list)
    for n, p in enumerate(pats):
        for pr in p['pairs']: by_pair[pr].append(n)
    shared = {pr: ns for pr, ns in by_pair.items() if len(ns) >= 2}
    joinable = []
    for pr, ns in shared.items():
        for a, c in itertools.combinations(ns, 2):
            others = [q for q in pats[a]['pairs'] + pats[c]['pairs'] if q != pr]
            carriers = [set(C) for q in others for (C, v) in q] + [set(C) for (C, v) in pr]
            if all(not (x & y) for x, y in itertools.combinations(carriers, 2)): joinable.append((a, c))
    return {'knots': L, 'distinctions': 2 * L + 1, 'bonds': len(b), 'patterns': len(pats),
            'spans': dict(sorted(collections.Counter(p['span'] for p in pats).items())),
            'forbidden values': dict(collections.Counter(v for p in pats for pr in p['pairs'] for (C, v) in pr)),
            'pairs in two or more patterns': len(shared), 'joinable pattern pairs': len(joinable),
            'joinable examples': [[[[list(C), v] for (C, v) in sorted(q)] for q in pats[a]['pairs'] + pats[c]['pairs']] for a, c in joinable[:3]],
            'patterns listed': [[[[list(C), v] for (C, v) in sorted(q)] for q in p['pairs']] for p in pats],
            'seconds': [round(t1 - t0, 1), round(time.time() - t1, 1)]}


if __name__ == '__main__':
    out = {}
    for L in map(int, sys.argv[2:]):
        out[L] = run(L)
        print(L, out[L]['patterns'], out[L]['pairs in two or more patterns'], out[L]['joinable pattern pairs'], out[L]['seconds'], flush=True)
        json.dump(out, open(sys.argv[1], 'w'), indent=1)
