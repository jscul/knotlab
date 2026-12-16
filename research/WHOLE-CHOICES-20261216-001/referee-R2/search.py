"""Independent referee: search of reachable parts for claims 1 and 2.

A payment between two different parts is never legal (one-letter erasure on a
product), so every part evolves by itself, and every part type reachable from
the seed by payments inside parts and splitting into factors occurs in some
whole opening from the one original eight (the other parts simply wait).
This file closes the set of part types under payment, up to a cap on the
number of names in a part, and records every part made exactly of k intact
issues (k = 1, 2, 3) with the class table on them and, for each issue,
whether its receiving pair was two names of one earlier birth.

A cell carries a tag: S (names of the seed), D (an intact issue whose two
payers came from one earlier birth), X (an intact issue whose payers came
from two births), '-' (an issue with at least one name spent).

Usage: python -B search.py CAP [--maxtypes M] [--budget SECONDS] [--partial FILE]
The cap makes this a censored reading: parts above CAP names are not followed.
"""
import sys, json, time
from itertools import permutations, product
from collections import Counter, defaultdict
from math import factorial
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw


def canon(cells, T):
    """cells: list of (size, tag); T: set of tuples.  Canonical key."""
    k = len(cells)
    prof = []
    for c in range(k):
        prof.append(tuple(sorted(Counter(t[c] for t in T).items())))
    base = sorted(range(k), key=lambda c: (cells[c], prof[c]))
    groups = []
    for c in base:
        key = (cells[c], prof[c])
        if groups and groups[-1][0] == key:
            groups[-1][1].append(c)
        else:
            groups.append((key, [c]))
    nperm = 1
    for _, g in groups:
        nperm *= factorial(len(g))
    best = None
    if nperm <= 5040:
        for choice in product(*[permutations(g) for _, g in groups]):
            order = [c for g in choice for c in g]
            TT = tuple(sorted(tuple(t[c] for c in order) for t in T))
            if best is None or TT < best[1]:
                best = (order, TT)
        exact = True
    else:
        order = base
        best = (order, tuple(sorted(tuple(t[c] for c in order) for t in T)))
        exact = False
    order, TT = best
    return (tuple(cells[c] for c in order), TT), exact


def to_factor(cells, T):
    """Synthetic names; birth id = (index, tag)."""
    fc = []
    nm = 1
    for n, (size, tag) in enumerate(cells):
        fc.append(((n, tag), tuple(range(nm, nm + size))))
        nm += size
    return wlaw.Factor(fc, T), nm


def successors(cells, T):
    F, nm = to_factor(cells, T)
    out = []
    legal_pairs = 0
    total_pairs = 0
    for a in range(len(cells)):
        for b in range(a, len(cells)):
            na, nb = F.cells[a][1], F.cells[b][1]
            if a == b and len(na) < 2:
                continue
            total_pairs += 1
            i = na[0]
            j = na[1] if a == b else nb[0]
            newcell = ((len(cells), 'D' if a == b else 'X'), tuple(range(nm, nm + 6)))
            cs, T2 = wlaw.pay_factor(F, i, j, newcell)
            if not T2:
                continue
            legal_pairs += 1
            parts = wlaw.finest(cs, T2)
            res = []
            for G in parts:
                cl = []
                for (bid, names) in G.cells:
                    tag = bid[1]
                    orig = len(names)
                    if tag in 'DX' and orig < 6:
                        tag = '-'
                    cl.append((len(names), tag))
                res.append((cl, G.T))
            out.append(((a, b), res))
    return out, legal_pairs, total_pairs


def classify(cells, T):
    """For a part made only of intact issues: sign table and tags."""
    signs = tuple(sorted(''.join('0' if v == wlaw.M0 else '1' if v == wlaw.M1 else '?' for v in t)
                         for t in T))
    return signs


EXPECT = {1: {('0',)}, 2: {('01', '10')},
          3: {('001', '010', '100'), ('000', '011', '101', '110')}}


def main(cap, maxtypes):
    t0 = time.time()
    start = ([(8, 'S')], {(wlaw.M0,)})
    key, _ = canon(*start)
    seen = {key: 0}
    frontier = [key]
    depth = 0
    stats = Counter()
    receivers = defaultdict(Counter)    # (k, tags) -> Counter(signs)
    first_found = {}
    incomplete = []
    odd_parts = []
    const_cells = []
    nonexact = 0
    by_size = Counter()
    budget = float(BUDGET[0]) if BUDGET else 1e18
    while frontier and len(seen) < maxtypes and time.time() - t0 < budget:
        depth += 1
        nxt = []
        for key in frontier:
            cells, TT = key
            T = set(TT)
            succ, lp, tp = successors(list(cells), T)
            stats['types_expanded'] += 1
            if lp != tp:
                incomplete.append(dict(cells=cells, legal=lp, total=tp))
            for (ab, res) in succ:
                stats['payments'] += 1
                for (cl, G) in res:
                    size = sum(s for s, _ in cl)
                    if size % 2:
                        odd_parts.append(dict(cells=cl))
                    k2, exact = canon(cl, G)
                    if not exact:
                        nonexact += 1
                    if k2 in seen:
                        continue
                    if any(len({t[c] for t in G}) == 1 and next(iter(G))[c] in (0, 1)
                           for c in range(len(cl))):
                        const_cells.append(dict(cells=cl))
                    seen[k2] = depth
                    by_size[size] += 1
                    tags = [t for _, t in k2[0]]
                    if all(t in 'DX' for t in tags) and all(s == 6 for s, _ in k2[0]):
                        kk = len(tags)
                        if kk <= 3:
                            sg = classify(k2[0], k2[1])
                            tagkey = ''.join(sorted(tags))
                            receivers[(kk, tagkey)][sg] += 1
                            first_found.setdefault((kk, tagkey, sg), depth)
                    if size <= cap:
                        nxt.append(k2)
                    else:
                        stats['over_cap'] += 1
        frontier = nxt
        stats['depth_reached'] = depth
        print(json.dumps(dict(depth=depth, types=len(seen), frontier=len(frontier),
                              seconds=round(time.time() - t0, 1))), file=sys.stderr, flush=True)
        if PARTIAL:
            with open(PARTIAL[0], 'w') as fh:
                json.dump(dict(depth=depth, types=len(seen), frontier=len(frontier),
                               receivers=[dict(k=a, tags=b, signs=sg, types=c)
                                          for (a, b), cnt in sorted(receivers.items())
                                          for sg, c in cnt.items()]), fh, default=list)
    # verdicts
    rec = []
    bad = []
    for (kk, tagkey), cnt in sorted(receivers.items()):
        for sg, c in cnt.items():
            ok = sg in EXPECT[kk]
            if kk == 3:
                one = (sg == ('001', '010', '100'))
                crit = ('D' in tagkey)
                ok = ok and (one == crit)
            rec.append(dict(k=kk, tags=tagkey, signs=sg, types=c, matches_claim=ok,
                            first_depth=first_found[(kk, tagkey, sg)]))
            if not ok:
                bad.append(rec[-1])
    return dict(cap=cap, maxtypes=maxtypes, finished=not frontier, stats=dict(stats),
                types=len(seen), types_by_size=dict(sorted(by_size.items())),
                receivers=rec, counterexamples=bad,
                incomplete_menus=incomplete[:20], n_incomplete=len(incomplete),
                odd_parts=len(odd_parts), constant_cells=const_cells[:20],
                n_constant_cells=len(const_cells), nonexact_canon=nonexact,
                seconds=round(time.time() - t0, 1))


BUDGET = []
PARTIAL = []

if __name__ == '__main__':
    if '--budget' in sys.argv:
        BUDGET.append(sys.argv[sys.argv.index('--budget') + 1])
    if '--partial' in sys.argv:
        PARTIAL.append(sys.argv[sys.argv.index('--partial') + 1])
    cap = int(sys.argv[1])
    mt = int(sys.argv[sys.argv.index('--maxtypes') + 1]) if '--maxtypes' in sys.argv else 10 ** 7
    print(json.dumps(main(cap, mt), indent=1, default=list))
