"""Referee R1, check 1: the 33 recorded five-name sets with every part free, rechecked with the referee's own SAT code,
read with the referee's own implementation of the kinds study's structure() definition, and traced to their births.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/PINNED-PARITY-20261209-001/referee-R1/check1_sets.py [EXTRA.json]
EXTRA.json (optional): a census output of check2_census.py; its extra free sets are traced too.
"""
from itertools import combinations, product
import json
import sys
from pathlib import Path

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcore as R  # noqa: E402  (the referee's own module)

OUTDIR = HERE.parent / 'out'


def allowed(knots, S):
    with Glucose4(bootstrap_with=R.clauses(knots)) as s:
        return {w for w in product((0, 1), repeat=len(S))
                if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)])}


def word_dead(knots, S, w):
    with Glucose4(bootstrap_with=R.clauses(knots)) as s:
        return not s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)])


def first_fall(kn, S, w, hi):
    """Least i such that kn[:i+1] has no state with word w on S (kn[:hi] has none)."""
    lo, up = 0, hi - 1
    while lo < up:
        mid = (lo + up) // 2
        if word_dead(kn[:mid + 1], S, w):
            up = mid
        else:
            lo = mid + 1
    return lo


def structure(miss, n):
    """Own reading of the kinds study's definition: groups = classes of names whose xor is constant on the missed words;
    'choice' when the missed words number 2^groups; 'other' when not affine; else 'check' with the least weight of a
    vector orthogonal to the missed words' differences that is not a sum of group equalities."""
    ws = [int(w, 2) for w in miss]
    def bit(w, i):
        return (w >> (n - 1 - i)) & 1
    cls = []
    for i in range(n):
        for c in cls:
            j = c[0]
            if len({bit(w, i) ^ bit(w, j) for w in ws}) == 1:
                c.append(i); break
        else:
            cls.append([i])
    sizes = sorted(len(c) for c in cls)
    if len(ws) == 2 ** len(cls):
        return {'kind': 'choice', 'groups': sizes}
    s = set(ws)
    if not all(a ^ b ^ c in s for a in ws for b in ws for c in ws):
        return {'kind': 'other', 'groups': sizes}
    diffs = R.RREF()
    for w in ws:
        diffs.add(w ^ ws[0])
    eqs = R.RREF()
    for c in cls:
        for j in c[1:]:
            eqs.add((1 << (n - 1 - c[0])) | (1 << (n - 1 - j)))
    best = None
    for c in range(1, 1 << n):
        if any(R.dot(c, d) for d in diffs.rows.values()):
            continue
        if eqs.reduce(c) == 0:
            continue
        wt = bin(c).count('1')
        best = wt if best is None else min(best, wt)
    return {'kind': 'check', 'groups': sizes, 'check_weight': best, 'affine_dim': len(diffs)}


def check_set(h, S, pin, kn, stage):
    a, b, kind = pin
    S = sorted(S)
    n = len(S)
    A = allowed(stage, S)
    miss = sorted(''.join(map(str, w)) for w in product((0, 1), repeat=n) if w not in A)
    # parts directly by SAT (not by projection), to be independent of the projection argument
    parts_free = all(len(allowed(stage, [v for v in S if v != u])) == 2 ** (n - 1) for u in S)
    sub3_free = all(len(allowed(stage, list(T))) == 8 for T in combinations(S, 3))
    ia, ib = S.index(a), S.index(b)
    T = [i for i in range(n) if i not in (ia, ib)]
    par = {}
    for w in A:
        par.setdefault((w[ia], w[ib]), set()).add(sum(w[i] for i in T) % 2)
    pinned = (0, 0) if kind == 'eq' else (0, 1)
    flip = (1, 1) if kind == 'eq' else (1, 0)
    forced_under_pin = len(par.get(pinned, ())) == 1 and len(par.get(flip, ())) == 1
    other_signs_free = all(len(par.get(p, ())) == 2 for p in {(0, 0), (0, 1), (1, 0), (1, 1)} - {pinned, flip})
    # "missing = pin's sign and the wrong parity on the other three"
    c = next(iter(par[pinned])) if forced_under_pin else None
    expect = set()
    for w in product((0, 1), repeat=n):
        if (w[ia], w[ib]) == pinned and sum(w[i] for i in T) % 2 != c:
            expect.add(w)
        if (w[ia], w[ib]) == flip and sum(w[i] for i in T) % 2 != (c + len(T)) % 2:
            expect.add(w)
    exact_form = forced_under_pin and expect == set(product((0, 1), repeat=n)) - A
    join = {w for w in product((0, 1), repeat=n)
            if all(w[:i] + w[i + 1:] in {x[:i] + x[i + 1:] for x in A} for i in range(n))}
    # births: each complementary pair of missed words
    hi = len(stage)
    pairs = sorted({min(w, ''.join('1' if ch == '0' else '0' for ch in w)) for w in miss})
    falls = {}
    for w in pairs:
        i = first_fall(kn, S, tuple(map(int, w)), hi)
        wc = tuple(1 - int(ch) for ch in w)
        assert word_dead(kn[:i + 1], S, wc) and not word_dead(kn[:i], S, wc), 'flip symmetry'
        falls[w] = {'birth': i, 'knot': list(kn[i]), 'knot_meets_set': bool(set(kn[i]) & set(S)),
                    'newest_name_then': max(max(k) for k in kn[:i + 1])}
    done = max(f['birth'] for f in falls.values())
    return {'history': h, 'set': S, 'pin': [a, b, kind], 'missing_count': len(miss), 'missing': miss,
            'parts_free': parts_free, 'every_3_subset_free': sub3_free, 'pinned_parity_forced': forced_under_pin,
            'other_pair_signs_leave_parity_free': other_signs_free, 'missing_is_pin_sign_and_wrong_parity': exact_form,
            'implied_by_parts': join == A, 'K1': len(miss) > 0, 'K3': len(A) > 0,
            'structure': structure(miss, n),
            'pair_births': falls, 'completed_at_birth': done,
            'one_write': len({f['birth'] for f in falls.values()}) == 1,
            'completing_knot_meets_set': falls[max(falls, key=lambda w: falls[w]['birth'])]['knot_meets_set']}


def main():
    recorded = []
    for f in sorted(OUTDIR.glob('*_r200.json')):
        h = f.name.split('_r')[0]
        d = json.loads(f.read_text())
        for r in d['rows']:
            for g in r['graded']:
                if g['parts_free']:
                    recorded.append((h, tuple(g['set']), (r['pin'][0], r['pin'][1], r['kind'])))
    recorded = sorted(set(recorded))
    todo = [(h, S, p, 'recorded') for h, S, p in recorded]
    if len(sys.argv) > 1:
        for p in sys.argv[1:]:
            ex = json.loads(Path(p).read_text())
            for h, v in ex.items():
                for g in v['free_sets_mine']:
                    key = (h, tuple(g['set']))
                    if key not in {(x[0], x[1]) for x in recorded}:
                        todo.append((h, tuple(g['set']), tuple(g['pin']), 'referee census only'))
    cache = {}
    out = []
    for h, S, pin, src in todo:
        if h not in cache:
            kn = R.knot_list(h)
            cache = {h: (kn, R.prefix_at(kn, 200))}
        kn, stage = cache[h]
        r = check_set(h, S, pin, kn, stage)
        r['source'] = src
        out.append(r)
        print(json.dumps({k: r[k] for k in ('history', 'set', 'pin', 'missing_count', 'parts_free', 'pinned_parity_forced',
                                              'missing_is_pin_sign_and_wrong_parity', 'implied_by_parts', 'structure',
                                              'completed_at_birth', 'one_write', 'completing_knot_meets_set', 'source')}), flush=True)
    name = 'check1_sets.json' if len(sys.argv) == 1 else 'check1_sets_all.json'
    (HERE / name).write_text(json.dumps(out, indent=1) + '\n')
    rec = [r for r in out if r['source'] == 'recorded']
    print('recorded sets', len(rec),
          'all 8 missing', sum(r['missing_count'] == 8 for r in rec),
          'parts free', sum(r['parts_free'] for r in rec),
          'parity forced', sum(r['pinned_parity_forced'] for r in rec),
          'exact form', sum(r['missing_is_pin_sign_and_wrong_parity'] for r in rec),
          'not implied', sum(not r['implied_by_parts'] for r in rec),
          'one write', sum(r['one_write'] for r in rec),
          'completing knot meets set', sum(r['completing_knot_meets_set'] for r in rec))


if __name__ == '__main__':
    main()
