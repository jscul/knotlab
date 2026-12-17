"""Referee's own enumeration of the law's states: every sequence of issuing-rule choices, reduced to classes of
isomorphic rule multigraphs (all rules are O rules of eight places, so the multigraph fixes the table up to renaming)."""
import itertools
from rlib import law, replay, living, first


def canon(pairs):
    R = len(pairs) + 1
    mult = [[0] * R for _ in range(R)]
    for k, (x, y) in enumerate(pairs, 1):
        for z in (x, y):
            a = law.issue(z)
            mult[a][k] += 1; mult[k][a] += 1
    best = None
    for perm in itertools.permutations(range(R)):
        t = tuple(mult[perm[i]][perm[j]] for i in range(R) for j in range(R))
        if best is None or t < best:
            best = t
    return best


def all_histories(depth):
    out = []

    def rec(pairs, h):
        out.append(list(pairs))
        if len(pairs) == depth:
            return
        g = {}
        for x in living(h):
            g.setdefault(law.issue(x), []).append(x)
        keys = sorted(g)
        for a in range(len(keys)):
            for b in range(a, len(keys)):
                if a == b:
                    if len(g[keys[a]]) < 2:
                        continue
                    x, y = g[keys[a]][:2]
                else:
                    x, y = g[keys[a]][0], g[keys[b]][0]
                nxt = law.pay(h, x, y, first(len(pairs) + 1))
                if nxt:
                    rec(pairs + [(x, y)], nxt)
                else:
                    out.append(pairs + [(x, y), 'refused'])
    rec([], law.seed())
    return out


def classes(depth):
    hs = [h for h in all_histories(depth) if len(h) == depth and h[-1] != 'refused']
    refused = [h for h in all_histories(depth) if h and h[-1] == 'refused']
    cl = {}
    for h in hs:
        cl.setdefault(canon(h), []).append(h)
    return hs, refused, cl


if __name__ == '__main__':
    for d in (1, 2, 3, 4):
        hs, refused, cl = classes(d)
        print('payments', d, 'histories', len(hs), 'refused', len(refused), 'classes', len(cl))
        if d <= 3:
            for c, members in cl.items():
                print('   ', members[0], 'x%d' % len(members))
