"""Named histories, full opening factors, table correspondence and replacement witnesses."""

import argparse
from collections import Counter
from itertools import chain
import json
import re


class History:
    def __init__(self):
        self.pairs = []
        self.living = set(range(1, 9))

    def pay(self, a, b):
        x, y = a.pop(0), b.pop(0)
        assert x != y and {x, y} <= self.living
        start = 9 + 6*len(self.pairs)
        issue = list(range(start, start+6))
        self.living.difference_update((x, y))
        self.living.update(issue)
        self.pairs.append([x, y])
        return issue


def factor(parity, mixed, free=()):
    return {'parity': parity, 'mixed': [list(g) for g in mixed], 'free': list(free)}


def names(part):
    return list(chain.from_iterable(part['mixed'])) + part['free']


def start(hist):
    left = list(range(1, 9))
    right = hist.pay(left, left)
    common = [hist.pay(left, right) for _ in range(3)]
    roots = [hist.pay(g, g) for g in (left, right)]
    return roots, factor(0, common, left+right)


def prepare(hist, root, d):
    assert d >= 4 and d % 2 == 0
    x = root
    y = hist.pay(x, x)
    a = hist.pay(x, y)
    b = hist.pay(y, a)
    c = hist.pay(y, b)
    spare = [c, hist.pay(a, b), hist.pay(a, b)]
    triples = [x, y, a, b]
    while len(triples) < d:
        c, e = spare[:2]
        spare = spare[2:] + [hist.pay(c, e) for _ in range(3)]
        triples += [c, e]
    assert all(len(g) == 3 for g in triples)
    assert len(spare) == d//2 + 1 and all(len(g) == 6 for g in spare)
    return triples, spare


def odd_filter(hist, k):
    p = hist.pay(k, k)
    s = hist.pay(k, k)
    t = hist.pay(p, p)
    w = hist.pay(k, p)
    v = hist.pay(s, t)
    assert [len(g) for g in (k, p, s, t, w, v)] == [1, 3, 5, 5, 6, 6]
    return factor(0, [p, s, t, w, v], k)


def spend(hist, triples, count):
    issues = [hist.pay(g, g) for g in triples[:count]]
    free = list(chain.from_iterable(triples[:count]))
    return factor((1+count) % 2, triples[count:], free), [factor(0, [u]) for u in issues]


def replacement(part):
    """All orientations of these old pairs give missing words in the part."""
    pairs = []
    other = list(part['free'])
    for g in part['mixed']:
        pairs.append([g[0], g[1], 1])
        other.extend(g[2:])
    assert len(other) >= 2 and len(other) % 2 == 0
    pairs.extend([other[i], other[i+1], 0] for i in range(0, len(other), 2))
    pairs[-1][2] = (part['parity'] - len(part['mixed'])) % 2
    assert sorted(z for a, b, _ in pairs for z in (a, b)) == sorted(names(part))
    assert sum(q for _, _, q in pairs) % 2 == part['parity']
    return pairs


def arm(ds, counts):
    hist = History()
    roots, shared = start(hist)
    stages = {'two_sixes': len(hist.pairs)}
    prepared = [prepare(hist, root, d) for root, d in zip(roots, ds)]
    stages['before_filters'] = len(hist.pairs)
    odd = [odd_filter(hist, k) for _, spares in prepared for k in spares]
    stages['before_triple_payments'] = len(hist.pairs)
    out = [spend(hist, triples, count) for (triples, _), count in zip(prepared, counts)]
    data = [p for p, _ in out]
    sixes = [f for _, group in out for f in group]
    parts = [shared] + odd + sixes + data
    all_living = list(chain.from_iterable(names(p) for p in parts))
    assert len(all_living) == len(set(all_living)) == 8+4*len(hist.pairs)
    assert set(all_living) == hist.living
    gap = list(chain.from_iterable(replacement(p) for p in parts))
    assert len(gap) == len(all_living)//2
    return {'payments': hist.pairs, 'rank': len(hist.pairs), 'roster': len(all_living),
            'stage_ranks': stages, 'small_common': shared, 'odd_spectators': odd,
            'even_sixes': sixes, 'data': data, 'old_only_gap_pairs_with_parity': gap}


def table_map(a, b):
    """Match spectator factors by roles and match the pooled data triples and singles."""
    mapping = []
    for key in ('small_common', 'odd_spectators', 'even_sixes'):
        ls = [a[key]] if key == 'small_common' else a[key]
        rs = [b[key]] if key == 'small_common' else b[key]
        assert len(ls) == len(rs)
        for left, right in zip(ls, rs):
            assert left['parity'] == right['parity']
            assert [len(g) for g in left['mixed']] == [len(g) for g in right['mixed']]
            assert len(left['free']) == len(right['free'])
            mapping.extend(zip(names(left), names(right)))
    def pooled(arm):
        mixed = [g for p in arm['data'] for g in p['mixed']]
        assert len(mixed) == 2 and all(len(g) == 3 for g in mixed)
        return list(chain.from_iterable(mixed)) + [x for p in arm['data'] for x in p['free']]
    mapping.extend(zip(pooled(a), pooled(b)))
    assert len({i for i, _ in mapping}) == len({j for _, j in mapping}) == a['roster'] == b['roster']
    assert Counter(len(names(p)) for p in a['data']) == Counter(len(names(p)) for p in b['data'])
    return sorted(mapping)


def pair(s=None):
    if s is None:
        a, b = arm((6, 4), (6, 2)), arm((6, 4), (5, 3))
        assert (a['rank'], b['rank'], a['roster']) == (64, 64, 264)
    else:
        assert s >= 8 and s % 2 == 0
        a = arm((s, s-4), (s, s-6))
        b = arm((s-2, s-2), (s-3, s-3))
        assert (a['rank'], b['rank'], a['roster']) == (10*s-6, 10*s-6, 40*s-16)
    return {'A': a, 'B': b, 'named_table_bijection_A_to_B': table_map(a, b)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size', type=int, help='even target size for the equal-size trade')
    args = parser.parse_args()
    rendered = json.dumps(pair(args.size), indent=2)
    # Keep each named payment and each finite group on one readable line.
    print(re.sub(r'\[\s+(\d+(?:,\s+\d+)*)\s+\]',
                 lambda m: '[' + ', '.join(s.strip() for s in m.group(1).split(',')) + ']',
                 rendered))
