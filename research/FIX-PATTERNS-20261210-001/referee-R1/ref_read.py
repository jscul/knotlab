"""Referee R1's own reader for FIX-PATTERNS-20261210-001 (does not import patterns.py, maximal.py or windows.py).

Stage of N names: the longest prefix of start + accepted whose knots hold at most N names. Each knot allows the states
where its three names are not all equal. S = names 100..115, a word of S as an int with name 100+j at bit j.

R: S's words, by a depth-first search over S's names with assumptions (glucose4), checked against a blocking
enumeration (minisat22).
Patterns: projection of the allowed words onto keys (for each s in S: forced-to-0, forced-to-1; for each knot with two
names of S: its outside name's value), enumerated with blocking clauses (glucose4), with each key defined by Tseitin
equivalences of my own. Each pattern's set is built on all 2^16 words of S from the stated rules. A sample of outside
words b is also checked directly: the set of S words allowed with b held equals the rule-built set.

Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/FIX-PATTERNS-20261210-001/referee-R1/ref_read.py N OUT.json
"""
from collections import defaultdict
from math import log2
from pathlib import Path
import gzip
import json
import sys
import time

import numpy as np
from pysat.solvers import Solver

HIST = 'research/LATE-KINDS-20261209-001/histories/A_7000008.json.gz'
S = list(range(100, 116))
M = 16
FULL = 1 << M
IDX = {v: j for j, v in enumerate(S)}
W = np.arange(FULL, dtype=np.int64)
B = [((W >> j) & 1).astype(bool) for j in range(M)]


def load(path=HIST):
    h = json.loads(gzip.open(path).read())
    seq = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    for k in seq:
        assert len(k) == 3 and len(set(k)) == 3
    return seq


def stage(seq, N):
    seen = set()
    for i, k in enumerate(seq):
        if len(seen | set(k)) > N:
            return seq[:i], len(seen)
        seen |= set(k)
    raise ValueError('history never exceeds N names')


def base_solver(knots, name):
    s = Solver(name=name)
    for k in knots:
        s.add_clause([v + 1 for v in k])
        s.add_clause([-(v + 1) for v in k])
    return s


def words_dfs(knots):
    s = base_solver(knots, 'g4')
    out = []
    calls = [0]

    def go(j, word, assum):
        calls[0] += 1
        if not s.solve(assumptions=assum):
            return
        if j == M:
            out.append(word)
            return
        v = S[j] + 1
        go(j + 1, word, assum + [-v])
        go(j + 1, word | (1 << j), assum + [v])
    go(0, 0, [])
    s.delete()
    return np.array(sorted(out), dtype=np.int64), calls[0]


def words_block(knots):
    s = base_solver(knots, 'm22')
    out = []
    while s.solve():
        m = s.get_model()
        val = {abs(x): x > 0 for x in m}
        w = sum(1 << j for j, v in enumerate(S) if val.get(v + 1, False))
        out.append(w)
        s.add_clause([-(v + 1) if (w >> j) & 1 else (v + 1) for j, v in enumerate(S)])
    s.delete()
    return np.array(sorted(out), dtype=np.int64)


def split(knots):
    Ss = set(S)
    one = defaultdict(list)
    two, three = [], []
    for k in knots:
        a = [v for v in k if v in Ss]
        o = [v for v in k if v not in Ss]
        if len(a) == 1:
            one[a[0]].append((o[0], o[1]))
        elif len(a) == 2:
            two.append((a[0], a[1], o[0]))
        elif len(a) == 3:
            three.append(tuple(a))
    return one, two, three


def enum_patterns(knots):
    one, two, three = split(knots)
    s = base_solver(knots, 'g4')
    top = [max(v for k in knots for v in k) + 1]

    def new():
        top[0] += 1
        return top[0]
    keys = []
    for v in S:
        F0, F1 = new(), new()
        a0s, a1s = [], []
        for u, w in one[v]:
            U, Wv = u + 1, w + 1
            a1 = new()   # u = w = 0, forces v to 1
            s.add_clause([-a1, -U]); s.add_clause([-a1, -Wv]); s.add_clause([a1, U, Wv])
            a0 = new()   # u = w = 1, forces v to 0
            s.add_clause([-a0, U]); s.add_clause([-a0, Wv]); s.add_clause([a0, -U, -Wv])
            a1s.append(a1); a0s.append(a0)
        for F, As in ((F0, a0s), (F1, a1s)):
            for a in As:
                s.add_clause([-a, F])
            s.add_clause([-F] + As)
        keys += [F0, F1]
    keys += [u + 1 for _, _, u in two]
    pats = []
    while s.solve():
        m = s.get_model()
        bits = tuple(m[x - 1] > 0 for x in keys)
        pats.append(bits)
        s.add_clause([-x if b else x for x, b in zip(keys, bits)])
    s.delete()
    return pats, one, two, three


def set_of(bits, two, three):
    mask = np.ones(FULL, dtype=bool)
    for j in range(M):
        f0, f1 = bits[2 * j], bits[2 * j + 1]
        assert not (f0 and f1)
        if f0:
            mask &= ~B[j]
        if f1:
            mask &= B[j]
    for t, (a, b, u) in enumerate(two):
        ja, jb = IDX[a], IDX[b]
        if bits[2 * M + t]:      # u = 1 refuses a = b = 1
            mask &= ~(B[ja] & B[jb])
        else:
            mask &= (B[ja] | B[jb])
    for a, b, c in three:
        ja, jb, jc = IDX[a], IDX[b], IDX[c]
        mask &= ~((B[ja] & B[jb] & B[jc]) | ~(B[ja] | B[jb] | B[jc]))
    return mask


def direct_check(knots, one, two, three, nsamples=200, seed=1):
    """Hold a random-ish allowed outside word b (models from random assumption flips); compare the S-words allowed
    with b (brute force over all 2^16, from the knots touching S) with the rule-built set."""
    rng = np.random.default_rng(seed)
    Ss = set(S)
    touch = [k for k in knots if any(v in Ss for v in k)]
    names = sorted({v for k in knots for v in k} - Ss)
    s = base_solver(knots, 'g4')
    bad = 0
    for _ in range(nsamples):
        sub = rng.choice(names, size=min(30, len(names)), replace=False)
        ass = [int(v + 1) if rng.random() < 0.5 else -int(v + 1) for v in sub]
        if not s.solve(assumptions=ass):
            if not s.solve():
                break
        m = s.get_model()
        val = {abs(x): x > 0 for x in m}
        # brute force: S words allowed with b held
        mask = np.ones(FULL, dtype=bool)
        for k in touch:
            terms = []
            for v in k:
                if v in Ss:
                    terms.append(B[IDX[v]])
                else:
                    terms.append(np.full(FULL, val[v + 1]))
            allv = terms[0] & terms[1] & terms[2]
            nonev = ~(terms[0] | terms[1] | terms[2])
            mask &= ~(allv | nonev)
        # rule-built set from b's pattern
        bits = []
        for v in S:
            f0 = any(val[u + 1] and val[w + 1] for u, w in one[v])
            f1 = any((not val[u + 1]) and (not val[w + 1]) for u, w in one[v])
            bits += [f0, f1]
        bits += [val[u + 1] for _, _, u in two]
        rule = set_of(tuple(bits), two, three)
        if not (rule == mask).all():
            bad += 1
    s.delete()
    return bad


def maximal(members, packed, sizes):
    """Indices of sets contained in no other (distinct) set."""
    n = len(members)
    inc = defaultdict(list)
    for i, ws in enumerate(members):
        for w in ws:
            inc[int(w)].append(i)
    inc = {w: np.array(l) for w, l in inc.items()}
    out = []
    for i in range(n):
        ws = members[i]
        rare = min(ws, key=lambda w: len(inc[int(w)]))
        cand = inc[int(rare)]
        cand = cand[sizes[cand] > sizes[i]]
        if len(cand) == 0:
            out.append(i)
            continue
        A = packed[i]
        # A is a subset of C  <=>  A & ~C == 0
        contained = ((A[None, :] & ~packed[cand]) == 0).all(axis=1)
        if not contained.any():
            out.append(i)
    return out


def read(N, seq):
    t0 = time.time()
    knots, nn = stage(seq, N)
    names = {v for k in knots for v in k}
    Ss = set(S)
    nbr = {v for k in knots if any(x in Ss for x in k) for v in k} - Ss
    R, calls = words_dfs(knots)
    R2 = words_block(knots)
    assert np.array_equal(R, R2)
    tR = time.time() - t0
    pats, one, two, three = enum_patterns(knots)
    tP = time.time() - t0
    Rm = np.zeros(FULL, dtype=bool); Rm[R] = True
    union = np.zeros(FULL, dtype=bool)
    psizes, pfixed, pfree = [], [], []
    distinct = {}
    for bits in pats:
        m = set_of(bits, two, three)
        assert not (m & ~Rm).any()     # each pattern's set lies in R
        union |= m
        sz = int(m.sum()); psizes.append(sz)
        f = sum(1 for j in range(M) if bits[2 * j] or bits[2 * j + 1]); pfixed.append(f)
        pk = np.packbits(m)
        key = pk.tobytes()
        if key not in distinct:
            distinct[key] = (np.flatnonzero(m), pk)
    members = [v[0] for v in distinct.values()]
    packed = np.stack([v[1] for v in distinct.values()])
    ssizes = np.array([len(ws) for ws in members])

    def fixed_of(ws):
        return sum(1 for j in range(M) if len(np.unique((ws >> j) & 1)) == 1)
    mx = maximal(members, packed, ssizes)
    mx_sizes = ssizes[mx]
    mx_union = np.zeros(FULL, dtype=bool)
    for i in mx:
        mx_union[members[i]] = True
    mx_fixed = [fixed_of(members[i]) for i in mx]
    bad = direct_check(knots, one, two, three)
    lR = log2(len(R))
    out = {
        'N': N, 'stage_names': nn, 'knots': len(knots), 'neighbours': len(nbr),
        'one_S_knots': sum(len(x) for x in one.values()), 'two_S_knots': len(two), 'three_S_knots': len(three),
        'words': int(len(R)), 'S_bits': M - lR, 'dfs_calls': calls,
        'patterns': len(pats), 'distinct_sets': len(members), 'union_equals_R': bool((union == Rm).all()),
        'ub_patterns_bits': M - log2(sum(psizes)), 'overlap_patterns': log2(sum(psizes)) - lR,
        'ub_sets_bits': M - log2(int(ssizes.sum())), 'overlap_sets': log2(int(ssizes.sum())) - lR,
        'maximal': len(mx), 'maximal_cover_R': bool((mx_union == Rm).all()),
        'ub_maximal_bits': M - log2(int(mx_sizes.sum())), 'overlap_maximal': log2(int(mx_sizes.sum())) - lR,
        'maximal_size_median': float(np.median(mx_sizes)), 'maximal_fixed_median': float(np.median(mx_fixed)),
        'pattern_fixed_mean': float(np.mean(pfixed)), 'pattern_size_median': float(np.median(psizes)),
        'set_fixed_mean': float(np.mean([fixed_of(ws) for ws in members])),
        'direct_check_mismatches_of_200': bad,
        'seconds_R': round(tR, 1), 'seconds_patterns': round(tP - tR, 1), 'seconds': round(time.time() - t0, 1),
    }
    return out


def main():
    N = int(sys.argv[1]); outp = sys.argv[2]
    seq = load()
    r = read(N, seq)
    print(json.dumps(r), flush=True)
    Path(outp).write_text(json.dumps(r, indent=1) + '\n')


if __name__ == '__main__':
    main()
