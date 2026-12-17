"""Referee R1: structure of blocks under two-name payments.  Claim checked: every block of the rule multigraph has
exactly 2(|B|-1) links and its two earliest rules are joined by two links.  Hence a block of four rules is a ring with
two doubled links or a ring with one chord and one doubled link: never K4, and always exactly one Hamiltonian ring.
The multigraph is built from the payments alone (no replay needed: every payment of two living names is a multigraph
step; refused payments only remove histories)."""
import sys, itertools, collections, json
from rlaw import rings, law, first
from survey import histories


def blocks_of(R, links):
    # common-cycle closure, as in rlaw.System.blocks
    L = len(links)
    par = list(range(L))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a

    def reach(start, banned):
        seen = {start}; st = [start]
        while st:
            a = st.pop()
            for (u, w) in links:
                for s, t in ((u, w), (w, u)):
                    if s == a and t not in seen and t not in banned:
                        seen.add(t); st.append(t)
        return seen
    for e in range(L):
        for f in range(e + 1, L):
            a, b = links[e]; c, d = links[f]
            for m in {a, b} & {c, d}:
                x = a if b == m else b
                y = c if d == m else d
                if x == y or y in reach(x, {m}):
                    par[find(e)] = find(f)
    comps = {}
    for e in range(L):
        comps.setdefault(find(e), []).append(e)
    return [(sorted({r for e in c for r in links[e]}), c) for c in comps.values()]


depth = int(sys.argv[1])
hs = histories(depth)
stat = collections.Counter()
bad = []
for pairs in hs:
    links = []
    for k, (x, y) in enumerate(pairs, 1):
        links += [(law.issue(x), k), (law.issue(y), k)]
    for rules, c in blocks_of(len(pairs) + 1, links):
        nl = len(c)
        r1, r2 = rules[0], rules[1]
        dbl = sum(1 for e in c if set(links[e]) == {r1, r2})
        ok = (nl == 2 * (len(rules) - 1)) and dbl == 2
        if not ok:
            bad.append((pairs, rules))
        if len(rules) == 4:
            simple = {frozenset(links[e]) for e in c}
            stat[('block of 4', len(simple), 'rings', len(rings(rules, [tuple(s) for s in simple])))] += 1
        elif len(rules) >= 5:
            simple = {frozenset(links[e]) for e in c}
            stat[('block of %d' % len(rules), 'rings', len(rings(rules, [tuple(s) for s in simple])))] += 1
print(json.dumps(dict(depth=depth, histories=len(hs), violations=bad[:5], n_violations=len(bad),
                      blocks={' '.join(map(str, k)): v for k, v in sorted(stat.items())})))
