"""Referee R1, item 3: what a kind rests on, checked directly for 15 stored representatives (own code; Minisat22).

For each chosen representative: (i) the kind on its own and later knots (every name >= its oldest name);
(ii) reach back: the boundary c* (gives at c*, fails at c* + 1) and, when 0, the kind's failure with every knot holding
name 0 deleted; (iii) m*: gives at m*, fails at m* - 1; (iv) the stored 'old first' cause: the knots induced on its
stored name list, whether they miss the kind's 8 words, whether that induced set has the stored knot count (then it is
the cause) and is deletion-minimal; else a deletion-minimal subset of it in old-first order, compared in size.
Also checks the two stated corollaries on the cause: holds a knot on name 0 when reach back is 0; holds a knot whose
oldest name lies in [m* - 1, oldest name) when m* >= 1.
Usage (repo root): .venv/bin/python -B research/LATE-KINDS-20261209-001/referee-R1/ref_rest.py
"""
from itertools import product
from pathlib import Path
import glob
import gzip
import json
import math
import random
import sys

from pysat.solvers import Minisat22

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_reader import missing_class, parts_free, stage_at  # noqa: E402  (the referee's own module)

D = 'research/LATE-KINDS-20261209-001'


def words(knots, S):
    s = Minisat22()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    got = {w for w in product((0, 1), repeat=5)
           if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)])}
    s.delete()
    return got


def order_S(x):
    a, b = x['pair']
    return tuple([a, b] + [v for v in x['set'] if v not in (a, b)])


def gives(knots, x):
    S = order_S(x)
    w = words(knots, S)
    c = missing_class(set(product((0, 1), repeat=5)) - w, S)
    ok = bool(c) and parts_free(w) and c[0] == x['class'] and (c[0] != 'neq' or c[1] == list(x['pair']))
    return ok, len(w)


def missing8(knots, x):
    """True when the knots miss all 8 of the kind's missing words."""
    S = order_S(x)
    full = words(knots, S)
    a, b = x['pair']
    miss = set()
    for w in product((0, 1), repeat=5):
        p = w[2] ^ w[3] ^ w[4]
        if x['class'] == 'eq_same' and w[0] == w[1] and p != w[0]: miss.add(w)
        if x['class'] == 'eq_opp' and w[0] == w[1] and p == w[0]: miss.add(w)
        if x['class'] == 'neq' and w[0] != w[1] and p != w[0]: miss.add(w)
    assert len(miss) == 8
    return not (full & miss)


def pick():
    rng = random.Random(20261209)
    cands = []
    for f in sorted(glob.glob(f'{D}/out/read_big_*_*.json')):
        r = json.load(open(f))
        for N, rd in r['reads'].items():
            N = int(N)
            for x in rd['kinds']:
                if x.get('representative'):
                    cands.append((r['arm'], r['seed'], N, x))
    def late(c): return min(c[3]['set']) >= math.ceil(c[2] / 16)
    groups = [
        ('A late 1200 reach 0', [c for c in cands if c[0] == 'A' and c[2] == 1200 and late(c) and c[3]['reach_back'] == 0], 3),
        ('A late 1200 reach > 0', [c for c in cands if c[0] == 'A' and c[2] == 1200 and late(c) and c[3]['reach_back'] > 0], 3),
        ('A late 600', [c for c in cands if c[0] == 'A' and c[2] == 600 and late(c)], 2),
        ('A early 300/600', [c for c in cands if c[0] == 'A' and c[2] in (300, 600) and min(c[3]['set']) < 10], 2),
        ('A m* = 0', [c for c in cands if c[0] == 'A' and c[3]['m_star'] == 0 and c[2] in (300, 600)], 1),
        ('A largest gap', sorted([c for c in cands if c[0] == 'A'], key=lambda c: min(c[3]['set']) - c[3]['m_star'])[-1:], 1),
        ('A 150', [c for c in cands if c[0] == 'A' and c[2] == 150], 1),
        ('T late 1200', [c for c in cands if c[0] == 'T' and c[2] == 1200 and late(c)], 1),
        ('D late 1200', [c for c in cands if c[0] == 'D' and c[2] == 1200 and late(c)], 1),
    ]
    out = []
    for label, pool, k in groups:
        for c in rng.sample(pool, min(k, len(pool))):
            out.append((label,) + c)
    return out


def main():
    rows = []
    hist = {}
    for label, arm, seed, N, x in pick():
        if (arm, seed) not in hist:
            hist[(arm, seed)] = json.loads(gzip.decompress(open(f'{D}/histories/{arm}_{seed}.json.gz', 'rb').read()))
        kn = stage_at(hist[(arm, seed)], N)
        lo = min(x['set'])
        full, wfull = gives(kn, x)
        own, wown = gives([k for k in kn if k[0] >= lo], x)
        rb = x['reach_back']
        rb_ok = gives([k for k in kn if k[0] >= rb], x)[0] and (rb == lo or not gives([k for k in kn if k[0] >= rb + 1], x)[0])
        ms = x['m_star']
        cut = lambda m: [k for k in kn if k[0] >= lo or k[0] < m]
        ms_ok = gives(cut(ms), x)[0] and (ms == 0 or not gives(cut(ms - 1), x)[0])
        c = x['cause old first']
        names = set(c['name_list'])
        induced = [k for k in kn if set(k) <= names]
        ind_miss = missing8(induced, x)
        exact = len(induced) == c['knots']
        minimal = None
        if exact and ind_miss:
            minimal = all(not missing8([k for k in induced if k != d], x) for d in induced)
        else:
            cur = list(induced)
            for d in sorted(induced):           # old first: try deleting the oldest knots first
                trial = [k for k in cur if k != d]
                if missing8(trial, x):
                    cur = trial
            minimal = ('own reduction', len(cur), len(set(v for k in cur for v in k)))
        name0 = any(0 in k for k in induced) if exact else None
        band_hit = any(ms - 1 <= k[0] < lo for k in induced) if (exact and ms >= 1) else None
        row = {'label': label, 'arm': arm, 'seed': seed, 'N': N, 'set': x['set'], 'class': x['class'],
               'pair': x['pair'], 'full stage gives': full, 'words full': wfull,
               'own and later: gives (mine / stored)': [own, x['kind_own']], 'words own (mine / stored)': [wown, x['words_own']],
               'reach back (stored)': rb, 'reach back boundary verified': rb_ok,
               'm* (stored)': ms, 'm* boundary verified': ms_ok,
               'cause knots / names (stored)': [c['knots'], c['names']], 'induced knots on stored names': len(induced),
               'induced misses the 8 words': ind_miss, 'induced = stored cause': exact, 'deletion-minimal': minimal,
               'cause holds a knot on name 0': name0, 'reach back 0 => name 0 holds': (rb != 0) or name0 is not False,
               'cause holds a knot with oldest name in [m*-1, lo)': band_hit}
        rows.append(row)
        print(json.dumps(row), flush=True)
    json.dump(rows, open(f'{D}/referee-R1/ref_rest.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
