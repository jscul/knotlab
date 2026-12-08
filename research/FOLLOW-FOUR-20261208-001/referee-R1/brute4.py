"""Referee R1: every four-name set on a chosen list of names at a stage, read exactly (no pinning).

For every three-name set of the list, decide which of its 8 words the stage allows; for every four-name set whose four
three-name parts are all free, decide which of its 16 words the stage allows. A word counts as allowed only when a state
of the stage shows it (from a bank of sampled states, or from a SAT call that asks for it); it counts as missed only
after a SAT call for it fails. So the reading is exact. Kept: parts free and at least one missed word.

  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/referee-R1/brute4.py HISTORY READ NAMES OUT [--bank 3000]
NAMES is a list of ranges such as 0-39 or 70-129 or 0-29,100-129, or ball:NAME:SIZE (the SIZE names nearest NAME
in the stage's knot graph, by breadth-first order, ties by name).
"""
import argparse
import json
import random
import sys
import time
from collections import Counter, deque
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mysat import Stage, stage, klass, lots_missed  # noqa: E402  (the referee's own module)


def parse_names(spec, st):
    present = set(st.names)
    if spec.startswith('ball:'):
        _, c, size = spec.split(':')
        c, size = int(c), int(size)
        adj = {}
        for k in st.knots:
            for u in k:
                adj.setdefault(u, set()).update(v for v in k if v != u)
        order, seen, q = [], {c}, deque([c])
        while q and len(order) < size:
            u = q.popleft(); order.append(u)
            for v in sorted(adj.get(u, ())):
                if v not in seen:
                    seen.add(v); q.append(v)
        return sorted(order)
    out = []
    for part in spec.split(','):
        lo, hi = map(int, part.split('-'))
        out += [v for v in range(lo, hi + 1) if v in present]
    return sorted(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('history'); ap.add_argument('read', type=int); ap.add_argument('names'); ap.add_argument('out')
    ap.add_argument('--bank', type=int, default=3000); ap.add_argument('--seed', type=int, default=11)
    a = ap.parse_args()
    t0 = time.time()
    st = Stage(stage(a.history, a.read))
    T = parse_names(a.names, st)
    n = len(T)
    idx = {v: i for i, v in enumerate(T)}
    rng = random.Random(a.seed)
    # bank of states, with their flips (the stage is flip-symmetric: a not-all-equal clause pair is)
    rows = []
    for r in range(a.bank):
        st.s.set_phases([(v + 1) if rng.random() < 0.5 else -(v + 1) for v in st.names])
        assert st.sat({})
        m = st.model()
        rows.append([m[v] for v in T])
    B = np.array(rows, dtype=np.uint8)
    B = np.vstack([B, 1 - B])
    distinct = len({r.tobytes() for r in B})

    def masks_for(sets, X, k):
        """OR over rows of X of the bit for each set's word."""
        mk = np.zeros(len(sets), dtype=np.uint32)
        for s0 in range(0, len(sets), 100000):
            sc = sets[s0:s0 + 100000]
            for i0 in range(0, len(X), 128):
                Xc = X[i0:i0 + 128].astype(np.uint32)
                code = np.zeros((len(Xc), len(sc)), dtype=np.uint32)
                for j in range(k):
                    code = code * 2 + Xc[:, sc[:, j]]
                mk[s0:s0 + 100000] |= np.bitwise_or.reduce(np.left_shift(np.uint32(1), code), axis=0)
        return mk

    def read_exact(sets, k):
        """For each k-name set (rows of index arrays), the missed words as a bit mask, exactly."""
        full = (1 << (1 << k)) - 1
        mk = masks_for(sets, B, k)
        todo = np.nonzero(mk != full)[0]
        missed = np.zeros(len(sets), dtype=np.uint32)
        pending = []
        pos = 0
        while pos < len(todo):
            i = todo[pos]
            S = [T[j] for j in sets[i]]
            for w in range(1 << k):
                if mk[i] >> w & 1:
                    continue
                bits = [(w >> (k - 1 - j)) & 1 for j in range(k)]
                if st.sat(dict(zip(S, bits))):
                    m = st.model()
                    row = np.array([m[v] for v in T], dtype=np.uint8)
                    pending.append(row); pending.append(1 - row)
                    code = 0
                    for j in range(k):
                        code = code * 2 + int(row[sets[i][j]])
                    mk[i] |= np.uint32(1 << code)
                    mk[i] |= np.uint32(1 << ((1 << k) - 1 - code))   # the flipped state shows the flipped word
                else:
                    missed[i] |= np.uint32(1 << w)
            pos += 1
            if len(pending) >= 256 and pos < len(todo):
                rest = todo[pos:]
                mk[rest] |= masks_for(sets[rest], np.array(pending, dtype=np.uint8), k)
                pending = []
        # a word is missed exactly when no state shows it: every set's mask plus its missed bits must cover every word
        assert np.all((mk | missed) == full)
        assert not np.any(mk & missed)
        return missed

    three = np.array(list(combinations(range(n), 3)), dtype=np.int32)
    miss3 = read_exact(three, 3)
    free3 = np.zeros((n, n, n), dtype=bool)
    for (i, j, k), mm in zip(three.tolist(), miss3.tolist()):
        free3[i, j, k] = (mm == 0)
    four = np.array(list(combinations(range(n), 4)), dtype=np.int32)
    i0, i1, i2, i3 = four.T
    pf = free3[i0, i1, i2] & free3[i0, i1, i3] & free3[i0, i2, i3] & free3[i1, i2, i3]
    cand = four[pf]
    miss4 = read_exact(cand, 4)
    kept = []
    parity_mixed = 0
    not_one_lot = 0
    for row, mm in zip(cand.tolist(), miss4.tolist()):
        if mm == 0:
            continue
        S = [T[j] for j in row]
        words = [format(w, '04b') for w in range(16) if mm >> w & 1]
        par = {w.count('1') % 2 for w in words}
        parity_mixed += len(par) > 1
        lots = lots_missed(words)
        if len(words) == 4 and len(lots) != 1:
            not_one_lot += 1
        kept.append({'set': S, 'pairs': len(words) // 2, 'missing': words, 'class': klass(words), 'lots': lots})
    res = {'history': a.history, 'read': a.read, 'names_spec': a.names, 'names': T, 'n': n,
           'stage_knots': len(st.knots), 'bank_rows': int(len(B)), 'bank_distinct': distinct,
           'three_sets': len(three), 'three_constrained': int((miss3 != 0).sum()),
           'four_sets': len(four), 'four_parts_free': int(pf.sum()),
           'implied_any': len(kept), 'by_pairs': dict(Counter(r['pairs'] for r in kept)),
           'by_class': dict(Counter(f"{r['pairs']}:{r['class']}" for r in kept)),
           'parity_mixed': parity_mixed, 'two_pair_not_one_lot': not_one_lot,
           'sat_calls': st.calls, 'seconds': round(time.time() - t0, 1), 'rows': kept}
    st.close()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res) + '\n')
    print({k: v for k, v in res.items() if k not in ('rows', 'names')})


if __name__ == '__main__':
    main()
