"""check3.py: an independent check of a three-layer stage from strict3w.py, written apart from the search code.
STRICT-FORM-20261202-001.
A fresh state encoding of 81 distinctions (27 first-layer, 9 second-layer, 3 top majorities): the top's words; the
first-layer crossings bound (the 44-law stage's laws, read on first-layer readings); the second-layer crossings bound
(T7's seven); the first-layer crossings alone (not-all-equal on free first-layer readings) binding the second-layer
crossings and the top; every law needed at the top; a breadth-first order sharing a pair at every birth, and the
registered gate (KNOTS-ALONE read_law_sat) on every prefix of it (or on the prefixes listed in PREFIXES).
Usage: check3.py FILE [every|sample]   (writes out/check3.json)"""
import sys, json, itertools
from pathlib import Path
from pysat.solvers import Minisat22
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'research/PAIR-TOWER-20261202-001'))
import order2

T7 = [(0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)]


def enc(laws, sel=False):
    cl = []
    r = list(range(1, 82)); f = list(range(101, 128)); s = list(range(201, 210)); t = list(range(301, 304))
    def maj(a, b, c, o):
        for x, y in itertools.combinations((a, b, c), 2):
            cl.append([-x, -y, o]); cl.append([x, y, -o])
    for i in range(27):
        maj(*r[3 * i:3 * i + 3], f[i])
    for i in range(9):
        maj(*f[3 * i:3 * i + 3], s[i])
    for g in range(3):
        maj(*s[3 * g:3 * g + 3], t[g])
    sv = []
    for k, (x, y, z) in enumerate(laws):
        pre = [-(1000 + k)] if sel else []
        sv.append(1000 + k)
        cl.append(pre + [x + 1, y + 1, z + 1]); cl.append(pre + [-(x + 1), -(y + 1), -(z + 1)])
    return Minisat22(bootstrap_with=cl), f, s, t, sv


def bound(sol, trip, extra=()):
    return not sol.solve(assumptions=list(extra) + [-v for v in trip]) and not sol.solve(assumptions=list(extra) + list(trip))


if __name__ == '__main__':
    d = json.load(open(HERE / sys.argv[1]))
    laws = [tuple(l) for l in d['stage laws']]
    sys.path.insert(0, str(HERE))
    import strict2                                     # only to decode the two-layer stage's pool indices
    S44 = [strict2.POOL[i] for i in json.load(open(HERE / 'out/strict7_on_on.json'))['stage']]
    mode = sys.argv[2] if len(sys.argv) > 2 else 'every'
    out = {'file': sys.argv[1], 'laws': len(laws), 'distinct': len(set(laws)), 'held': len({x for l in laws for x in l})}
    sol, f, s, t, sv = enc(laws, sel=True)
    out['top words'] = [''.join(map(str, w)) for w in itertools.product((0, 1), repeat=3)
                        if sol.solve(assumptions=sv + [v if b else -v for v, b in zip(t, w)])]
    out['first-layer crossings bound'] = '%d of %d' % (sum(bound(sol, [f[a], f[b], f[c]], sv) for a, b, c in S44), len(S44))
    out['second-layer crossings bound'] = '%d of 7' % sum(bound(sol, [s[a], s[b], s[c]], sv) for a, b, c in T7)
    out['needed at the top'] = sum(sol.solve(assumptions=[v for v in sv if v != sv[k]] + [-x for x in t]) or
                                   sol.solve(assumptions=[v for v in sv if v != sv[k]] + list(t)) for k in range(len(laws)))
    # the first-layer crossings alone: not-all-equal on free first-layer readings
    cl = []
    def maj(a, b, c, o):
        for x, y in itertools.combinations((a, b, c), 2):
            cl.append([-x, -y, o]); cl.append([x, y, -o])
    F = list(range(1, 28)); Sx = list(range(31, 40)); Tx = list(range(41, 44))
    for i in range(9):
        maj(*F[3 * i:3 * i + 3], Sx[i])
    for g in range(3):
        maj(*Sx[3 * g:3 * g + 3], Tx[g])
    for (a, b, c) in S44:
        cl.append([F[a], F[b], F[c]]); cl.append([-F[a], -F[b], -F[c]])
    alone = Minisat22(bootstrap_with=cl)
    out['second-layer crossings bound by the first-layer crossings alone'] = '%d of 7' % sum(bound(alone, [Sx[a], Sx[b], Sx[c]]) for a, b, c in T7)
    out['top bound by the first-layer crossings alone'] = bound(alone, Tx)
    # order
    pairs = [set(itertools.combinations(sorted(l), 2)) for l in laws]
    order = [0]; seen = {0}; i = 0
    while i < len(order):
        for j in range(len(laws)):
            if j not in seen and pairs[order[i]] & pairs[j]:
                order.append(j); seen.add(j)
        i += 1
    out['pair order covers the stage'] = len(order) == len(laws)
    ol = [laws[j] for j in order]
    ks = list(range(1, len(ol) + 1)) if mode == 'every' else sorted(set(list(range(1, len(ol) + 1, max(1, len(ol) // 20))) + [len(ol)]))
    out['prefixes checked'] = len(ks)
    out['prefixes failing the registered gate'] = [k for k in ks if not order2.registered(ol[:k])]
    out['order'] = order
    print(json.dumps({k: v for k, v in out.items() if k != 'order'}), flush=True)
    json.dump(out, open(HERE / 'out/check3.json', 'w'), indent=1)
