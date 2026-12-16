"""Independent referee: executable named sequences of payments, to a fixed depth.

Sequences are ranked by a mixed radix: after j payments there are N + j(q-2) living
names, always kept sorted by label (survivors keep order, fresh labels are larger), so
the pair index at step j ranges over C(N + j(q-2), 2) values."""
from itertools import combinations
from math import comb
import numpy as np
import rlaw

def sizes(N, q, d):
    """Number of syntactically valid sequences of each length 0..d."""
    out = [1]
    for j in range(d):
        out.append(out[-1] * comb(N + j * (q - 2), 2))
    return out

def offsets(N, q, d):
    s = sizes(N, q, d)
    off = [0]
    for k in range(d):
        off.append(off[-1] + s[k])
    return off, sum(s)

_pairs = {}
def pairs_of(n):
    if n not in _pairs:
        _pairs[n] = list(combinations(range(n), 2))
    return _pairs[n]

def legal_mask(H, n):
    """For each pair index (combinations order) whether it is legal (two missing words
    differ exactly on that pair; equal to K1-K3 of the successor by claim 1)."""
    w = np.nonzero(H)[0]
    out = np.zeros(len(pairs_of(n)), dtype=bool)
    if len(w) == 0:
        return out
    for k, (i, j) in enumerate(pairs_of(n)):
        out[k] = bool(np.any(H[w ^ ((1 << i) | (1 << j))]))
    return out

def language(H0, N, q, d, IN=None, check_def=False, definitional=False):
    """Bool array over all valid sequences of length <= d: executable or not.
    definitional=True decides every payment by paying it and applying K1-K3 (needed for
    q < 4 or other incoming tables, where the two-word criterion is not legality)."""
    if IN is None:
        IN = rlaw.incoming(q)
    off, total = offsets(N, q, d)
    L = np.zeros(total, dtype=bool)
    names0 = list(range(1, N + 1))
    def rec(names, H, k, rank):
        L[off[k] + rank] = True
        if k == d:
            return
        n = len(names)
        if definitional:
            fresh = list(range(N + k * q + 1, N + (k + 1) * q + 1))
            npairs = len(pairs_of(n))
            for p, (i, j) in enumerate(pairs_of(n)):
                nn, nH = rlaw.pay(names, H, names[i], names[j], fresh, IN)
                if rlaw.knot_ok(nH, len(nn)):
                    rec(nn, nH, k + 1, rank * npairs + p)
            return
        lm = legal_mask(H, n)
        npairs = len(lm)
        fresh = list(range(N + k * q + 1, N + (k + 1) * q + 1))
        for p in np.nonzero(lm)[0] if not check_def else range(npairs):
            i, j = pairs_of(n)[p]
            if k + 1 == d and not check_def:
                L[off[k + 1] + rank * npairs + p] = True
                continue
            nn, nH = rlaw.pay(names, H, names[i], names[j], fresh, IN)
            if check_def:
                ok = rlaw.knot_ok(nH, len(nn))
                assert ok == bool(lm[p]), (names, i, j)
                if not ok:
                    continue
            rec(nn, nH, k + 1, rank * npairs + p)
    rec(names0, H0, 0, 0)
    return L

def decode(rank_global, N, q, d):
    """Inverse of the ranking: the named sequence with this global rank."""
    off, total = offsets(N, q, d)
    k = max(i for i in range(d + 1) if off[i] <= rank_global)
    r = rank_global - off[k]
    idxs = []
    for j in reversed(range(k)):
        m = comb(N + j * (q - 2), 2)
        idxs.append(r % m)
        r //= m
    idxs.reverse()
    names = list(range(1, N + 1))
    seq = []
    for j, p in enumerate(idxs):
        i, jj = pairs_of(len(names))[p]
        a, b = names[i], names[jj]
        seq.append((a, b))
        names = [x for x in names if x not in (a, b)] + list(range(N + j * q + 1, N + (j + 1) * q + 1))
    return seq

def encode(seq, N, q, d):
    off, total = offsets(N, q, d)
    names = list(range(1, N + 1))
    r = 0
    for j, (a, b) in enumerate(seq):
        a, b = min(a, b), max(a, b)
        i, jj = names.index(a), names.index(b)
        p = pairs_of(len(names)).index((i, jj))
        r = r * comb(len(names), 2) + p
        names = [x for x in names if x not in (a, b)] + list(range(N + j * q + 1, N + (j + 1) * q + 1))
    return off[len(seq)] + r

def run_sequence(H0, N, q, seq, IN=None):
    """Execute one named sequence literally; returns the number of payments carried out
    before the first refusal (len(seq) when it all works)."""
    if IN is None:
        IN = rlaw.incoming(q)
    names = list(range(1, N + 1))
    H = H0
    for k, (a, b) in enumerate(seq):
        fresh = list(range(N + k * q + 1, N + (k + 1) * q + 1))
        nn, nH = rlaw.pay(names, H, a, b, fresh, IN)
        if not rlaw.knot_ok(nH, len(nn)):
            return k
        names, H = nn, nH
    return len(seq)
