"""Referee R1: claims 2-3 and the ring reading, with the referee's own engine (rlaw.py).

For every history (own enumerator; one representative per sequence of issuer-rule choices) of 3 and 4 payments, and
the eight SHARING-LINKS draws, every block of four or more rules:
  * the block's links, its simple graph, its Hamiltonian rings (and whether it is K4);
  * for blocks of four: at each of the three pairings, the witness rank, missing rank, allowed rank (exact, compressed),
    names on each side, spent names cut, the crossing links;
  * for blocks of five: every two-against-three grouping, the same ranks.
Checks: counts == 0 exactly on the missing words of words.py (all words at 20 names; 4000 sampled words at 24).
"""
import sys, json, itertools, random
import numpy as np
from rlaw import System, law, replay, first, rings, side_rank

DRAWS = [[(6, 4), (5, 12), (2, 7)], [(1, 3), (8, 7), (11, 5)], [(3, 6), (2, 12), (18, 4)], [(4, 2), (10, 11), (1, 16)],
         [(7, 6), (8, 11), (3, 1)], [(2, 8), (1, 13), (19, 17)], [(5, 8), (2, 10), (19, 18)], [(3, 5), (4, 12), (18, 19)]]


def histories(depth):
    out = []

    def rec(pairs, h):
        if len(pairs) == depth:
            out.append(list(pairs)); return
        groups = {}
        for x in sorted(law.labels(h)):
            groups.setdefault(law.issue(x), []).append(x)
        keys = sorted(groups)
        for a in range(len(keys)):
            for b in range(a, len(keys)):
                ga, gb = groups[keys[a]], groups[keys[b]]
                if a == b:
                    if len(ga) < 2:
                        continue
                    x, y = ga[0], ga[1]
                else:
                    x, y = ga[0], gb[0]
                nxt = law.pay(h, x, y, first(len(pairs) + 1))
                if nxt:
                    rec(pairs + [(x, y)], nxt)
    rec([], law.seed())
    return out


def is_missing(h, word_of_name):
    node = h
    while node > 1:
        i, a, b = law.nodes[node]
        node = b if word_of_name[i] else a
        if node == 0:
            return False
    return node == 1


def study(pairs, full_check, rng):
    S = System(pairs)
    c = S.counts()
    n = len(S.names)
    if full_check:
        bm = S.missing_bitmap()
        fc = S.full_counts(c)
        assert ((fc == 0) == bm).all(), 'counts vs missing'
        check = 'all %d words' % (1 << n)
    else:
        for _ in range(4000):
            w = {x: rng.randint(0, 1) for x in S.names}
            idx = tuple(sum(w[x] for x in S.living[v]) for v in range(S.R))
            assert (c[idx] == 0) == is_missing(S.h, w)
        check = '4000 sampled words'
    miss_c = (c == 0).astype(np.int64)
    allow_c = (c != 0).astype(np.int64)
    res = []
    for B in S.blocks():
        rules = B['rules']
        m = len(rules)
        if m < 4:
            continue
        mult = {}
        for e in B['links']:
            a, b, _ = S.links[e]
            key = tuple(sorted((a, b)))
            mult[key] = mult.get(key, 0) + 1
        rgs = rings(rules, list(mult))
        k4 = (m == 4 and len(mult) == 6)
        br = {v: S.branch(B, v) for v in rules}
        groupings = []
        seen = set()
        for r in range(2, m - 1):
            for G in itertools.combinations(rules, r):
                key = frozenset([frozenset(G), frozenset(x for x in rules if x not in G)])
                if key in seen:
                    continue
                seen.add(key)
                side = sorted(set().union(*[br[g] for g in G]))
                cross = {k: v for k, v in mult.items() if (k[0] in G) != (k[1] in G)}
                inner = {k: v for k, v in mult.items() if k not in cross}
                names_side = sum(S.ell[v] for v in side)
                nonn = [all(not (frozenset((cyc[i], cyc[(i + 1) % m])) <= set(G)) and
                            not (frozenset((cyc[i], cyc[(i + 1) % m])) <= set(rules) - set(G)) for i in range(m))
                        for cyc in rgs] if m == 4 else None
                interval = [any(set(cyc[(s + i) % m] for i in range(len(G))) == set(G) or
                                set(cyc[(s + i) % m] for i in range(m - len(G))) == set(rules) - set(G)
                                for s in range(m)) for cyc in rgs]
                groupings.append(dict(side=list(G), rules_on_side=side,
                                      witness=side_rank(c, side, S.R), missing=side_rank(miss_c, side, S.R),
                                      allowed=side_rank(allow_c, side, S.R),
                                      names=[names_side, n - names_side], spent_cut=sum(cross.values()),
                                      crossing={'%d%d' % k: v for k, v in sorted(cross.items())},
                                      inner={'%d%d' % k: v for k, v in sorted(inner.items())},
                                      ring_non_neighbours=nonn, interval_of_rings=interval))
        res.append(dict(rules=rules, links={'%d%d' % k: v for k, v in sorted(mult.items())}, rings=rgs, k4=k4,
                        living={v: S.ell[v] for v in rules}, groupings=groupings))
    return dict(pairs=[list(p) for p in pairs], n=n, check=check, max_count=int(c.max()), blocks=res)


if __name__ == '__main__':
    rng = random.Random(7)
    which = sys.argv[1]
    if which == '20':
        cases = histories(3) + DRAWS
        full = True
    else:
        cases = histories(4)
        full = False
    print('# cases', len(cases), file=sys.stderr)
    for pairs in cases:
        S0 = System(pairs)
        if not any(len(B['rules']) >= 4 for B in S0.blocks()):
            continue
        print(json.dumps(study(pairs, full, rng)), flush=True)
