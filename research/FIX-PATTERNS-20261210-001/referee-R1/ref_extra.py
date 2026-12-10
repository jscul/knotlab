"""Referee R1: other statistics of the patterns, on more prefixes of A_7000008 in the law's order (own reader).

Per prefix of N names: S's bits; mean free names over distinct patterns and over distinct sets; union-bound misses over
distinct patterns, distinct sets and maximal sets; and patterns over a smaller set T of outside names: for a word c of T,
P_T(c) = S's words allowed with c held (everything else projected out). The sum of |P_T(c)| over the distinct c equals
the number of distinct words of S + T, enumerated by blocking clauses (capped). T = the k neighbours sharing the most
knots with S (ties by name), and k neighbours drawn with equal weight (seed 0).

Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/FIX-PATTERNS-20261210-001/referee-R1/ref_extra.py OUT.json [--no-T] N1 N2 ...
"""
from collections import Counter, defaultdict
from math import log2
from pathlib import Path
import json
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_read as RR   # noqa: E402  (the referee's own reader)

CAP = 300000


def proj_count(knots, keys_vars, cap=CAP):
    """Distinct words of keys_vars (0-based names) over the allowed states, with their S part, by blocking."""
    s = RR.base_solver(knots, 'g4')
    out = []
    while s.solve():
        if len(out) >= cap:
            s.delete()
            return out, True
        m = s.get_model()
        bits = tuple(m[v] > 0 for v in keys_vars)
        out.append(bits)
        s.add_clause([-(v + 1) if b else (v + 1) for v, b in zip(keys_vars, bits)])
    s.delete()
    return out, False


def t_stat(knots, T, lR):
    keys = RR.S + list(T)
    ws, cut = proj_count(knots, keys)
    if cut:
        return {'k': len(T), 'cut': True}
    byc = defaultdict(set)
    for bits in ws:
        w = sum(1 << j for j in range(RR.M) if bits[j])
        byc[bits[RR.M:]].add(w)
    sets = {frozenset(v) for v in byc.values()}
    tot_c = len(ws)
    tot_sets = sum(len(x) for x in sets)
    return {'k': len(T), 'cut': False, 'words_ST': tot_c, 'c_words': len(byc), 'distinct_sets': len(sets),
            'overlap_c': log2(tot_c) - lR, 'overlap_sets': log2(tot_sets) - lR}


def one(N, seq, ks=(1, 2, 4, 8, 12, 16)):
    t0 = time.time()
    knots, nn = RR.stage(seq, N)
    Ss = set(RR.S)
    share = Counter(v for k in knots if any(x in Ss for x in k) for v in k if v not in Ss)
    nbr = sorted(share, key=lambda v: (-share[v], v))
    R, _ = RR.words_dfs(knots)
    lR = log2(len(R))
    pats, one_, two, three = RR.enum_patterns(knots)
    free_p, sizes = [], []
    distinct = {}
    for bits in pats:
        m = RR.set_of(bits, two, three)
        free_p.append(sum(1 for j in range(RR.M) if not (bits[2 * j] or bits[2 * j + 1])))
        sizes.append(int(m.sum()))
        pk = np.packbits(m)
        if pk.tobytes() not in distinct:
            distinct[pk.tobytes()] = (np.flatnonzero(m), pk)
    members = [v[0] for v in distinct.values()]
    packed = np.stack([v[1] for v in distinct.values()])
    ssz = np.array([len(x) for x in members])
    mx = RR.maximal(members, packed, ssz)

    def free_of(ws):
        return sum(1 for j in range(RR.M) if len(np.unique((ws >> j) & 1)) == 2)
    rec = {'N': N, 'knots': len(knots), 'neighbours': len(nbr), 'words': int(len(R)), 'S_bits': RR.M - lR,
           'patterns': len(pats), 'distinct_sets': len(members), 'maximal': len(mx),
           'mean_free_patterns': float(np.mean(free_p)), 'mean_free_sets': float(np.mean([free_of(x) for x in members])),
           'mean_free_maximal': float(np.mean([free_of(members[i]) for i in mx])),
           'overlap_patterns': log2(sum(sizes)) - lR, 'overlap_sets': log2(int(ssz.sum())) - lR,
           'overlap_maximal': log2(int(ssz[mx].sum())) - lR, 'seconds_main': round(time.time() - t0, 1)}
    rng = np.random.default_rng(0)
    rec['T_most_shared'] = [t_stat(knots, nbr[:k], lR) for k in ks]
    rec['T_drawn'] = [t_stat(knots, sorted(rng.choice(nbr, size=k, replace=False).tolist()), lR) for k in ks]
    rec['seconds'] = round(time.time() - t0, 1)
    return rec


def main():
    outp = sys.argv[1]
    ks = (1, 2, 4, 8, 12, 16)
    if sys.argv[2] == '--no-T':
        ks = ()
        Ns = [int(x) for x in sys.argv[3:]]
    else:
        Ns = [int(x) for x in sys.argv[2:]]
    seq = RR.load()
    res = []
    for N in Ns:
        r = one(N, seq, ks)
        print(json.dumps(r), flush=True)
        res.append(r)
        Path(outp).write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
