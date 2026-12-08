"""Referee R1, claim 1: recount the stretches and the legality of the eight planted births with the referee's own A454
rule (rule.py). Reads the stored samples and the study's plant_*.json (data only, for comparison); imports nothing of the
author's. Writes results/legality.json."""
from collections import Counter
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
from rule import Stage, key  # noqa: E402

SAMPLES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'


def load(seed):
    return [tuple(k) for k in json.loads(gzip.decompress((SAMPLES / f'seed_{seed:02d}.json.gz').read_bytes()))['knots']]


def cut(knots, N):
    for i, k in enumerate(knots):
        if max(k) >= N:
            return knots[:i]
    raise ValueError('short')


def replay(base):
    st = Stage([base[0]])
    assert key(base[0]) == (0, 1, 2)
    for i, k in enumerate(base[1:], 1):
        ok, why = st.legal(k)
        assert ok, (i, k, why)
        st.add(k)
    return st


def selvage_stretches(st):
    once = {x: st.once(x) for x in range(st.N)}
    sel = {x: o for x, o in once.items() if o}
    assert all(len(o) == 2 for o in sel.values())
    # one cycle?
    start = next(iter(sel))
    seen, prev, here = [start], None, start
    while True:
        nxt = [y for y in sorted(sel[here]) if y != prev]
        y = nxt[0]
        if y == start:
            break
        seen.append(y)
        prev, here = here, y
    one_cycle = len(seen) == len(sel)
    out = []
    for x2 in sel:
        for x3 in sel[x2]:
            for x1 in sel[x2] - {x3}:
                for x4 in sel[x3] - {x2}:
                    for x0 in sel[x1] - {x2}:
                        for x5 in sel[x4] - {x3}:
                            xs = (x0, x1, x2, x3, x4, x5)
                            if len(set(xs)) < 6:
                                continue
                            c = st.count
                            if (c[x1] >= 3 and c[x1] % 2 and c[x4] >= 3 and c[x4] % 2
                                    and c[x2] % 2 == 0 and c[x3] % 2 == 0):
                                out.append(xs)
    return out, len(sel), one_cycle


def births(xs, m):
    x0, x1, x2, x3, x4, x5 = xs
    a, b = m + 1, m + 2
    return [key(t) for t in ((x2, x3, m), (x1, x2, m), (m, x3, x4), (x1, m, a), (m, x4, b),
                             (x0, x1, a), (b, x4, x5), (a, m, b))]


def plant(base, xs):
    st = Stage(base)
    seq = births(xs, st.N)
    for i, t in enumerate(seq, 1):
        ok, why = st.legal(t)
        # cross-check against the full menu
        assert ok == (t in st.menu()), (t, ok)
        if not ok:
            return seq, i, why
        st.add(t)
    return seq, None, None


def main():
    rows = []
    tot = Counter()
    for N in (100, 200):
        for seed in range(16):
            base = cut(load(seed), N)
            st = replay(base)
            assert st.N == N
            found, selvage, one_cycle = selvage_stretches(st)
            author = json.loads((STUDY / f'plant_s{seed}_n{N}.json').read_text())
            tried = [tuple(r['stretch']) for r in author['results']]
            a_illegal = {tuple(r['stretch']): r['illegal_birth'] for r in author['results']}
            recs = []
            for xs in found:
                seq, bad, why = plant(base, xs)
                recs.append({'stretch': xs, 'illegal_birth': bad, 'why': why, 'tried_by_author': xs in tried,
                             'author_illegal_birth': a_illegal.get(xs, 'not tried'),
                             'agree': (xs not in a_illegal) or a_illegal[xs] == bad,
                             'births_match': (xs not in a_illegal) or
                             [key(t) for t in next(r['births'] for r in author['results'] if tuple(r['stretch']) == xs)] == seq})
            distinct = {frozenset([xs, xs[::-1]]) for xs in found}
            legal_or = [r['stretch'] for r in recs if r['illegal_birth'] is None]
            legal_distinct = {frozenset([xs, xs[::-1]]) for xs in legal_or}
            row = {'seed': seed, 'N': N, 'base_knots': len(base), 'selvage_names': selvage, 'selvage_one_cycle': one_cycle,
                   'oriented': len(found), 'distinct': len(distinct), 'author_found': author['stretches_found'],
                   'set_equal_author_prefix': set(tried) <= set(found), 'tried': len(tried),
                   'legal_oriented_all': len(legal_or),
                   'legal_oriented_tried': sum(1 for r in recs if r['illegal_birth'] is None and r['tried_by_author']),
                   'legal_distinct': len(legal_distinct), 'records': recs}
            rows.append(row)
            print(seed, N, {k: v for k, v in row.items() if k != 'records'}, flush=True)
    # totals
    allrecs = [r for row in rows for r in row['records']]
    T = {
        'oriented': sum(r['oriented'] for r in rows),
        'distinct': sum(r['distinct'] for r in rows),
        'tried_by_author': sum(r['tried'] for r in rows),
        'legal_oriented_tried': sum(r['legal_oriented_tried'] for r in rows),
        'legal_oriented_all': sum(r['legal_oriented_all'] for r in rows),
        'legal_distinct': sum(r['legal_distinct'] for r in rows),
        'illegal_by_birth': dict(Counter(r['illegal_birth'] for r in allrecs if r['illegal_birth'] is not None)),
        'illegal_reasons': dict(Counter(r['why'] for r in allrecs if r['illegal_birth'] is not None)),
        'agree_with_author_on_tried': all(r['agree'] for r in allrecs),
        'births_match_author': all(r['births_match'] for r in allrecs),
        'cuts_with_legal': sum(1 for r in rows if r['legal_oriented_all']),
        'samples_with_legal': len({r['seed'] for r in rows if r['legal_oriented_all']}),
        'cuts_with_legal_tried': sum(1 for r in rows if r['legal_oriented_tried']),
        'samples_with_legal_tried': len({r['seed'] for r in rows if r['legal_oriented_tried']}),
        'all_one_cycle': all(r['selvage_one_cycle'] for r in rows),
    }
    both = 0
    one = 0
    untried = []
    for row in rows:
        legal = {r['stretch'] for r in row['records'] if r['illegal_birth'] is None and r['tried_by_author']}
        ds = {frozenset([xs, xs[::-1]]) for xs in legal}
        for d in ds:
            if len([xs for xs in legal if xs in d]) == 2:
                both += 1
            else:
                one += 1
        untried += [(row['seed'], row['N'], r['stretch'], r['illegal_birth']) for r in row['records'] if not r['tried_by_author']]
    T['tried_legal_distinct_both_orders'] = both
    T['tried_legal_distinct_one_order'] = one
    T['untried'] = untried
    print(json.dumps(T, indent=1, default=list))
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results/legality.json').write_text(json.dumps({'totals': T, 'rows': rows}, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
