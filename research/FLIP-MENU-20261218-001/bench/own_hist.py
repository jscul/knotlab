"""(E3): the flip menu's own histories under the odd rule (run with KNOT_W=1,3,5,7), one per choice of holder classes
(lowest names), from the seed.  Through EXACT births legality is decided by the exact flip menu F from the diagram and
compared with the syndrome rule S name for name; beyond, through DEPTH births, by S alone (no diagram).  At every state:
F-legal pairs at d >= 1 (Lemma F2 says none), Lemma F2's invariants I1 and I2, consistency.
usage: KNOT_W=1,3,5,7 python -B own_hist.py EXACT DEPTH [CAP]
"""
import sys, os, json, time
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flip as F
vt = F.vt
assert sorted(vt.W) == [1, 3, 5, 7], 'run with KNOT_W=1,3,5,7'

EXACT = int(sys.argv[1]); DEPTH = int(sys.argv[2]); CAP = int(sys.argv[3]) if len(sys.argv) > 3 else 3
tab = Counter()
t0 = time.time()
examples = []


class Light:
    """Holder bookkeeping without a diagram (for states beyond EXACT)."""

    def __init__(self, src):
        self.cap = src.cap; self.live = set(src.live); self.holders = {k: list(v) for k, v in src.holders.items()}
        self.births = src.births; self.pairs = list(src.pairs); self.h = None

    def copy(self):
        return Light(self)

    def birth(self, x, y):
        k = self.births + 1
        first = 9 + 6 * (k - 1)
        for v in (x, y):
            self.holders[v].append(k)
            if len(self.holders[v]) >= self.cap:
                self.live.discard(v)
        for f in range(first, first + 6):
            self.live.add(f); self.holders[f] = [k]
        self.births = k; self.pairs.append((x, y))
        return self


def visit(s):
    b = s.births
    R = b + 1
    live = sorted(s.live)
    code = F.Code(R, s.holders, s.live)
    sy = code.menu()
    tab[(b, 'states')] += 1
    tab[(b, 'consistent')] += code.consistent
    if s.h is not None:
        ex, _ = F.exact_menu(s.h, live)
        bad = sum(1 for i, x in enumerate(live) for y in live[i + 1:] if (y in ex[x]) != (y in sy[x]))
        tab[(b, 'exact: pairs compared')] += len(live) * (len(live) - 1) // 2
        tab[(b, 'exact: pairs F != S')] += bad
        adj = ex
    else:
        adj = sy
    kadj = F.knot_adj(s.holders, R)
    cl = F.holder_classes(s.holders, s.live)
    far = 0
    legal_pairs = 0
    children = []
    for i in range(len(cl)):
        for j in range(i, len(cl)):
            na, nb = cl[i][1], cl[j][1]
            if i == j:
                if len(na) < 2:
                    continue
                x, y = na[0], na[1]; cnt = len(na) * (len(na) - 1) // 2
            else:
                x, y = na[0], nb[0]; cnt = len(na) * len(nb)
            if y in adj[x]:
                legal_pairs += cnt
                d = F.pair_d(kadj, s.holders[x], s.holders[y])
                if d >= 1:
                    far += cnt
                children.append((x, y))
    i1, i2 = F.invariants(code, s.holders)
    same = F.same_holder_menu(s.holders, s.live)
    tab[(b, 'menu = same-holder menu')] += all(same[v] == adj[v] for v in live)
    nspent = sum(1 for v in s.holders if v not in s.live)
    tab[(b, 'c = K - S/2')] += 2 * code.c == 2 * R - nspent
    tab[(b, 'legal pairs')] += legal_pairs
    tab[(b, 'name pairs')] += len(live) * (len(live) - 1) // 2
    tab[(b, 'states with every pair legal')] += legal_pairs == len(live) * (len(live) - 1) // 2
    tab[(b, 'legal pairs at d >= 1')] += far
    tab[(b, 'I1 and I2 hold')] += i1 and i2
    tab[(b, 'menu empty')] += legal_pairs == 0
    if (far or not (i1 and i2)) and len(examples) < 10:
        examples.append(dict(pairs=s.pairs, far=far, I1=i1, I2=i2))
    if b == DEPTH:
        return
    for x, y in children:
        t = s.copy()
        if t.h is not None and b + 1 > EXACT:
            t = Light(t)
        visit(t.birth(x, y))


start = vt.State(cap=CAP) if EXACT >= 0 else Light(vt.State(cap=CAP))
visit(start)
for b in range(DEPTH + 1):
    print(json.dumps(dict(births=b, cap=CAP, **{k[1]: v for k, v in tab.items() if k[0] == b})), flush=True)
print(json.dumps(dict(summary=True, cap=CAP, exact_through=EXACT, depth=DEPTH, seconds=round(time.time() - t0, 1),
                      examples=examples)), flush=True)
