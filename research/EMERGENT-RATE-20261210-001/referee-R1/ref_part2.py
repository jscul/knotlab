"""Referee R1, Part 2: my own exact reader of a fixed set's words and closures (no import of the authors' code).

Words R_W: depth-first projected enumeration over W's names with Glucose 4 under assumptions (a satisfying model of the
current prefix witnesses one child, so only the other child costs a call). The stage: every knot (u, v, w) is
not-all-equal, (u or v or w) and (not u or not v or not w). Stage at N: the knots before the first knot that would make
the names exceed N. Closures C_k (k = 2..5): survivors of C_{k-1} whose projection on each k-name set T is not one of
the patterns R_W misses on T (missing patterns found from R_W's own projections; survivors filtered with isin).
Also: R_W(N') subset of R_W(N) for N < N' (the newborn lemma, checked on the data), and knots inside W.
Usage: ref_part2.py OUT.json HISTORY.json.gz [HISTORY.json.gz ...]"""
from itertools import combinations
from math import log2
from pathlib import Path
import gzip, json, sys, time

import numpy as np
from pysat.solvers import Glucose4

SIZES = (150, 300, 600, 1200)
WINDOWS = {'first 16': list(range(16)), 'from 100': list(range(100, 116)), 'from 300': list(range(300, 316))}


def stage(start, acc, N):
    names = set()
    for k in start:
        names.update(k)
    for i, k in enumerate(acc):
        nn = names.union(k)
        if len(nn) > N:
            return [tuple(x) for x in start] + [tuple(x) for x in acc[:i]], names, i
        names = nn
    return None, None, None


def enum_words(knots, W):
    s = Glucose4()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    out = []
    calls = 0
    # stack of (prefix assumptions, prefix bits, witness model as dict-less list)
    assert s.solve(); calls += 1
    stack = [([], s.get_model())]
    while stack:
        pre, model = stack.pop()
        j = len(pre)
        if j == len(W):
            out.append(sum((1 << i) for i, lit in enumerate(pre) if lit > 0))
            continue
        v = W[j] + 1
        wb = model[v - 1] > 0
        lit_w = v if wb else -v
        stack.append((pre + [lit_w], model))           # child agreeing with the witness: satisfiable
        other = -lit_w
        calls += 1
        if s.solve(assumptions=pre + [other]):
            stack.append((pre + [other], s.get_model()))
    s.delete()
    R = np.array(sorted(set(out)), dtype=np.int64)
    assert len(R) == len(out)
    return R, calls


def closure_sizes(R, m):
    cand = np.arange(1 << m, dtype=np.int64)
    sizes = {}
    for k in (2, 3, 4, 5):
        for T in combinations(range(m), k):
            pr = np.zeros(len(R), dtype=np.int64)
            for i, t in enumerate(T):
                pr |= ((R >> t) & 1) << i
            present = np.unique(pr)
            if len(present) == (1 << k):
                continue
            miss = np.setdiff1d(np.arange(1 << k, dtype=np.int64), present)
            pc = np.zeros(len(cand), dtype=np.int64)
            for i, t in enumerate(T):
                pc |= ((cand >> t) & 1) << i
            cand = cand[~np.isin(pc, miss)]
        sizes[k] = int(len(cand))
    assert np.isin(R, cand).all()
    return sizes


def main():
    outp = Path(sys.argv[1])
    res = json.loads(outp.read_text()) if outp.exists() else {}
    for hp in sys.argv[2:]:
        h = json.loads(gzip.open(hp).read())
        key = f"{h['arm']}_{h['seed']}"
        if key in res:
            continue
        t0 = time.time()
        rec = {}
        prevR = {}
        for N in SIZES:
            kn, names, births = stage(h['start'], h['accepted'], N)
            if kn is None:
                rec[str(N)] = None; continue
            r = {'births': births, 'names': len(names), 'knots': len(kn), 'windows': {}}
            for wn, W in WINDOWS.items():
                if not set(W) <= names:
                    r['windows'][wn] = None; continue
                R, calls = enum_words(kn, W)
                c = closure_sizes(R, 16)
                inside = [k for k in kn if set(k) <= set(W)]
                # each knot inside W shows exactly six words on W's projection?
                six = all(len({tuple(((int(w) >> W.index(v)) & 1) for v in k) for w in R}) == 6 for k in inside)
                lr = log2(len(R))
                sub = None
                if wn in prevR:
                    sub = bool(np.isin(R, prevR[wn]).all())
                prevR[wn] = R
                r['windows'][wn] = {'words': int(len(R)), 'C': c, 'calls': calls, 'knots_inside': len(inside),
                                    'inside_show_six': six, 'subset_of_previous_size': sub,
                                    'pairs_see': 16 - log2(c[2]), 'three': log2(c[2]) - log2(c[3]),
                                    'four': log2(c[3]) - log2(c[4]), 'five': log2(c[4]) - log2(c[5]),
                                    'wider': log2(c[5]) - lr, 'hidden_from_pairs': log2(c[2]) - lr, 'total': 16 - lr}
            rec[str(N)] = r
        rec['seconds'] = round(time.time() - t0, 1)
        res[key] = rec
        outp.write_text(json.dumps(res) + '\n')
        print(key, rec['seconds'], flush=True)


if __name__ == '__main__':
    main()
