"""Referee's own reading of WEAVE-ROOTS raw rows (independent of the study's analysis.py)."""
import gzip, json, math
from pathlib import Path
from statistics import median
from math import comb, log2

STUDY = Path('/home/jscul/p-vs-np-contact-first/research/WEAVE-ROOTS-20261218-001')
W = (3747, 3748, 3749)
SIZES = (250000, 1000000, 4000000, 16000000)
TAPES = {'discovery': range(0, 16), 'heldout': range(16, 64)}

def load(cohort):
    data = {}
    for w in W:
        for t in TAPES[cohort]:
            p = STUDY / 'raw' / cohort / f'w{w}_t{t:02d}.jsonl.gz'
            rows = [json.loads(l) for l in gzip.open(p, 'rt')]
            assert [r['names'] for r in rows] == list(SIZES), p
            data[w, t] = {r['names']: r for r in rows}
    return data

def cnt(counts, r):
    return counts.get(str(r))

def alpha_full(curve, r, n, s):
    """registered protected reading on a full curve; None if unprotected"""
    if 2 * r > curve['eccentricity']: return None
    c = curve['counts']; a = cnt(c, r); b = cnt(c, 2 * r)
    if b is None or a is None: return None
    if 4 * b > n: return None
    if not (2 * r < curve['clearance']): return None
    return log2((b - s) / (a - s))

def alpha_trunc(ball, clearance, r, n, s):
    if 2 * r > ball['reached']: return None
    c = ball['counts']; a = cnt(c, r); b = cnt(c, 2 * r)
    if a is None or b is None: return None
    if 4 * b > n: return None
    if not (2 * r < clearance): return None
    return log2((b - s) / (a - s))

def med_or_none(xs):
    xs = [x for x in xs if x is not None]
    return median(xs) if xs else None

def group_value(row, group, r):
    n = row['names']
    if group == 'SEED_SET':
        return alpha_full(row['seed_set'], r, n, 3)
    if group == 'GROWN_HASH':
        return med_or_none([alpha_full(row['root_curves'][str(v)], r, n, 1) for v in row['grown_names']])
    if group == 'SEED_SINGLE':
        return med_or_none([alpha_trunc(x['ball'], x['clearance'], r, n, 1) for x in row['seed_single']])
    if group in ('LATE_NARROW', 'LATE_WIDE'):
        return med_or_none([alpha_trunc(x['ball'], x['clearance'], r, n, 1) for x in row[group.lower()]])
    if group.startswith('E'):
        k = int(group[1:]) - 1
        return med_or_none([alpha_trunc(x['ball'], x['clearance'], r, n, 1) for x in row['epochs'][k]['roots']])
    raise KeyError(group)

def order_ci(xs, coverage):
    """most central order-statistic interval [x_(k), x_(n+1-k)] with coverage >= target (sign-test)."""
    d = sorted(x for x in xs if x is not None); n = len(d)
    out = {'n': n, 'median': median(d) if d else None}
    if n < 8: return out
    def cov(k):  # coverage of [x_(k), x_(n+1-k)]
        return 1 - 2 * sum(comb(n, j) for j in range(k)) / 2 ** n
    k = 1
    while k + 1 <= n // 2 and cov(k + 1) >= coverage: k += 1
    out.update(lo=d[k - 1], hi=d[n - k], k=k, coverage=cov(k))
    return out
