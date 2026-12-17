"""Scratch, not a study: every division of the living names of a small state, and how many row classes cross it.

A division (D, rest) of the living names "passes k row classes" when the missing words, read as a table with the
D-part as row index and the rest-part as column index, have k distinct nonempty rows.  One bit passes when k <= 2.
"Parity-set" when the row depends only on the parity of the D-part.  Exact: the table is a bitmap over all 2^n words
and each division is a transpose of that bitmap; rows are compared by an exact hash checked by np.unique.

Engine: the earlier studies' law (COMBINE-AGAIN words.py through FOUR-RECEIVERS prepare.py, via the sister session's
scratch helpers, which write nothing).  Run with python -B.
"""
import sys, time, itertools
import numpy as np
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fflib import law, state as replay


class Net:
    """Rule network of a history (rule 0 = seed, rule k = k-th payment): the living names of each piece left when
    one rule is removed (the sister session's helper of the same name, rewritten here)."""

    def __init__(self, pairs, living):
        self.R = len(pairs) + 1
        adj = [[] for _ in range(self.R)]
        for k, (x, y) in enumerate(pairs, 1):
            for z in (x, y):
                adj[k].append(law.issue(z)); adj[law.issue(z)].append(k)
        live_of = [[] for _ in range(self.R)]
        for x in living:
            live_of[law.issue(x)].append(x)
        self.pieces = []
        for v in range(self.R):
            seen, out = {v}, []
            for r in range(self.R):
                if r in seen:
                    continue
                comp, stack = [r], [r]
                seen.add(r)
                while stack:
                    a = stack.pop()
                    for b in adj[a]:
                        if b not in seen:
                            seen.add(b); comp.append(b); stack.append(b)
                out.append(dict(names=[x for c in comp for x in live_of[c]]))
            self.pieces.append(out)


def missing_words(h):
    out = []

    def rec(h, acc):
        if h == 1:
            out.append(acc)
            return
        i, a, b = law.nodes[h]
        if a:
            rec(a, acc)
        if b:
            rec(b, acc | (1 << i))
    rec(h, 0)
    return out


def bitmap(h):
    names = sorted(law.labels(h))
    idx = {x: k for k, x in enumerate(names)}
    n = len(names)
    W = missing_words(h)
    bm = np.zeros(1 << n, dtype=np.uint8)
    for w in W:
        m = 0
        for x in names:
            if w >> x & 1:
                m |= 1 << idx[x]
        bm[m] = 1
    return names, bm, len(W)


def row_classes(bm, n, D):
    """Distinct nonempty rows of the table (D-part x rest), and whether rows depend on D-parity only."""
    inD = [k for k in range(n) if D >> k & 1]
    out = [k for k in range(n) if not D >> k & 1]
    # numpy axis j of reshape((2,)*n) is bit n-1-j
    t = bm.reshape((2,) * n).transpose([n - 1 - k for k in reversed(inD)] + [n - 1 - k for k in reversed(out)])
    M = np.ascontiguousarray(t).reshape(1 << len(inD), 1 << len(out))
    nz = M.any(axis=1)
    rows = M[nz]
    uniq = np.unique(rows, axis=0)
    a_idx = np.nonzero(nz)[0]
    par = np.array([bin(int(a)).count('1') & 1 for a in a_idx])
    parity_set = True
    for p in (0, 1):
        sel = rows[par == p]
        if len(sel) and len(np.unique(sel, axis=0)) > 1:
            parity_set = False
    return len(uniq), parity_set


def crosses(D1, D2, full):
    return bool(D1 & D2) and bool(D1 & ~D2 & full) and bool(D2 & ~D1 & full) and bool(full & ~(D1 | D2))


def survey(h, pairs, label, out=sys.stdout):
    names, bm, nW = bitmap(h)
    n = len(names)
    full = (1 << n) - 1
    t0 = time.time()
    hist = {}
    onebit, parts = [], []
    for D in range(1, 1 << (n - 1)):          # divisions containing name index n-1 are the complements
        k, ps = row_classes(bm, n, D)
        hist[k] = hist.get(k, 0) + 1
        size = bin(D).count('1')
        if k == 1:
            parts.append(D)
        if k <= 2 and 1 < size < n - 1:
            onebit.append((D, ps))
    # divisions made by removing one rule of the rule network
    idx = {x: i for i, x in enumerate(names)}
    knot = set()
    if pairs:
        net = Net(pairs, names)
        for v in range(net.R):
            for pc in net.pieces[v]:
                D = sum(1 << idx[x] for x in pc['names'])
                if D and D != full:
                    knot.add(min(D, full ^ D) if (D >> (n - 1)) & 1 == 0 else full ^ D)
    norm = lambda D: D if not (D >> (n - 1)) & 1 else full ^ D
    cross_pairs = [(a, b) for (a, _), (b, _) in itertools.combinations(onebit, 2) if crosses(a, b, full)]
    show = lambda D: '{' + ','.join(str(names[k]) for k in range(n) if D >> k & 1) + '}'
    print('%s %s: %d names, %d missing words; row classes over all %d divisions: %s; product parts (one class): %d; '
          'one-bit divisions (both sides >= 2 names): %d (parity-set %d; made by one knot %d); crossing pairs: %d | %.0f s' % (
              label, pairs, n, nW, (1 << (n - 1)) - 1, dict(sorted(hist.items())), len(parts), len(onebit),
              sum(ps for _, ps in onebit), sum(1 for D, _ in onebit if norm(D) in knot), len(cross_pairs),
              time.time() - t0), file=out, flush=True)
    for D, ps in onebit:
        print('    one-bit %s | rest  parity-set=%s  by-one-knot=%s' % (show(D), ps, norm(D) in knot), file=out, flush=True)
    for a, b in cross_pairs[:10]:
        print('    CROSSING %s and %s' % (show(a), show(b)), file=out, flush=True)
    return dict(n=n, onebit=onebit, cross=cross_pairs, hist=hist)


def state(pairs):
    return replay(pairs)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'calibrate'
    if which == 'calibrate':
        cases = [('seed', []), ('1 payment', [(1, 2)])]
    elif which == '16':
        cases = [('2: old-old', [(1, 2), (3, 4)]), ('2: old-fresh', [(1, 2), (3, 9)]),
                 ('2: fresh-fresh', [(1, 2), (9, 10)])]
    else:
        raise SystemExit('calibrate | 16')
    for label, pairs in cases:
        h = state(pairs)
        if h is None:
            print(label, pairs, 'refused')
            continue
        survey(h, pairs, label)
