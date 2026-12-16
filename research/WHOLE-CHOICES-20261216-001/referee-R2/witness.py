"""Independent referee: shortest witness histories, from the original eight,
for each kind of receivers' part found by search.py, replayed as an actual
whole opening with named payments and checked with the factored law.

The closure of search.py is rerun with parent pointers to the depth at which
each kind first appears; the chain of part types is turned into named
payments (the other parts simply wait), replayed from the seed, and the
receivers' part is classified again from the replayed state.

Usage: python -B witness.py MAXDEPTH CAP [--stop TAGS]
"""
import sys, json, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw
import search


def closure(maxdepth, cap, stop=None):
    start = ([(8, 'S')], {(wlaw.M0,)})
    key, _ = search.canon(*start)
    parent = {key: None}
    frontier = [key]
    targets = {}
    for depth in range(1, maxdepth + 1):
        nxt = []
        for k in frontier:
            cells, TT = k
            succ, lp, tp = search.successors(list(cells), set(TT))
            for ab, res in succ:
                for n, (cl, G) in enumerate(res):
                    k2, _ = search.canon(cl, G)
                    if k2 in parent:
                        continue
                    parent[k2] = (k, ab, n)
                    tags = [t for _, t in k2[0]]
                    if all(t in 'DX' for t in tags) and all(s == 6 for s, _ in k2[0]) and len(tags) <= 3:
                        sg = search.classify(k2[0], k2[1])
                        kind = (len(tags), ''.join(sorted(tags)), sg)
                        targets.setdefault(kind, (depth, k2))
                    if sum(s for s, _ in cl) <= cap:
                        nxt.append(k2)
        frontier = nxt
        print(json.dumps(dict(depth=depth, types=len(parent))), file=sys.stderr, flush=True)
        if stop and any(kd[1] == stop for kd in targets):
            break
    return parent, targets


def chain(parent, k):
    out = []
    while parent[k] is not None:
        p, ab, n = parent[k]
        out.append((p, ab, n))
        k = p
    return out[::-1]


def replay(ch, final_key):
    """Follow the chain on an actual state: at each step find the factor of the
    current state isomorphic to the chain's part type and pay the named
    representatives of the chain's cell pair inside it."""
    s = wlaw.State.seed()
    paid = []
    current = None
    for (pk, ab, n) in ch:
        # locate the factor with type pk
        F = None
        for G in s.factors:
            cells = [(len(c[1]), tag(s, c)) for c in G.cells]
            kk, _ = search.canon(cells, G.T)
            if kk == pk:
                F = G
                break
        assert F is not None
        # map canonical cell order to the factor's cells
        cells = [(len(c[1]), tag(s, c)) for c in F.cells]
        order = canon_order(cells, F.T, pk)
        a, b = ab
        ca, cb = F.cells[order[a]], F.cells[order[b]]
        i = ca[1][0]
        j = ca[1][1] if a == b else cb[1][0]
        s = s.pay(i, j)
        assert s is not None
        paid.append((i, j))
    for G in s.factors:
        cells = [(len(c[1]), tag(s, c)) for c in G.cells]
        kk, _ = search.canon(cells, G.T)
        if kk == final_key:
            return s, G, paid
    raise AssertionError('final part not found')


def tag(s, cell):
    b, names = cell
    if b == 0:
        return 'S'
    if len(names) == 6:
        o = s.births[b]['origins']
        return 'D' if o[0] == o[1] else 'X'
    return '-'


def canon_order(cells, T, key):
    """A permutation 'order' with cells[order[c]] the c-th canonical cell and
    the permuted table equal to the canonical one."""
    from itertools import permutations, product
    from collections import Counter
    k = len(cells)
    prof = [tuple(sorted(Counter(t[c] for t in T).items())) for c in range(k)]
    base = sorted(range(k), key=lambda c: (cells[c], prof[c]))
    groups = []
    for c in base:
        kk = (cells[c], prof[c])
        if groups and groups[-1][0] == kk:
            groups[-1][1].append(c)
        else:
            groups.append((kk, [c]))
    for choice in product(*[permutations(g) for _, g in groups]):
        order = [c for g in choice for c in g]
        TT = tuple(sorted(tuple(t[c] for c in order) for t in T))
        if TT == key[1] and tuple(cells[c] for c in order) == key[0]:
            return order
    raise AssertionError('no canonical order')


def main(maxdepth, cap, stop=None):
    t0 = time.time()
    parent, targets = closure(maxdepth, cap, stop)
    out = []
    for kind, (depth, k2) in sorted(targets.items()):
        ch = chain(parent, k2)
        s, G, paid = replay(ch, k2)
        births = [b for b, _ in G.cells]
        rec = []
        for b in births:
            i, j = s.births[b]['payers']
            rec.append(dict(issue=list(s.births[b]['names']), payers=[i, j],
                            payer_births=list(s.births[b]['origins']),
                            one_birth=s.births[b]['origins'][0] == s.births[b]['origins'][1]))
        signs = sorted(''.join('0' if v == wlaw.M0 else '1' for v in t) for t in G.T)
        out.append(dict(k=kind[0], tags=kind[1], signs=signs, payments=len(paid), paid=paid,
                        receivers=rec, part_sizes=sorted(F.size() for F in s.factors),
                        N=len(s.living())))
    return dict(maxdepth=maxdepth, cap=cap, witnesses=out, seconds=round(time.time() - t0, 1))


if __name__ == '__main__':
    st = sys.argv[sys.argv.index('--stop') + 1] if '--stop' in sys.argv else None
    print(json.dumps(main(int(sys.argv[1]), int(sys.argv[2]), st), indent=1))
