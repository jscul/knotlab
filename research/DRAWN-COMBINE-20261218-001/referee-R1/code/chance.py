"""Referee R1: exact chance, under the frozen weighting, that the first two free draws at the state make
a configuration with a joint effect (and, separately, one with a joint removal).

The frozen weighting: a uniformly drawn eligible first name, then a uniformly drawn legal partner;
a legal pair x, y has chance (1/e)(1/d_x + 1/d_y), every living name of the whole state competing.
Every ordered pair (a then b) of name pairs is counted: a in group pair Ga, b in Gb on names other
than a's (b on a's issued names is not a configuration).  Prices are taken on the whole state (the
exterior included) from the law's menu, at one representative name choice per ordered group pair;
the within-group transpositions being renamings (checked in joint.py) makes them equal for all.

    chance.py <prep>     -> ../out/chance_<prep>.json
"""
from fractions import Fraction as Q
from math import comb
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import joint  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out'


def price(h, x, y):
    adj, d, e, _ = law.menu(h)
    if not (adj[x] >> y & 1):
        return Q(0)
    return Q(1, e) * (Q(1, d[x]) + Q(1, d[y]))


def count(groups, G, used):
    g0 = [x for x in groups[G[0]] if x not in used]
    if G[0] == G[1]:
        return comb(len(g0), 2)
    g1 = [x for x in groups[G[1]] if x not in used]
    return len(g0) * len(g1)


def main(prep):
    st = joint.setup(prep)
    h, groups, first = st['h'], st['groups'], st['first']
    rows = json.load(gzip.open(OUT / ('joint_%s.json.gz' % prep), 'rt'))['rows']
    # the first draw lands in the descendant part
    adj, d, e, _ = law.menu(h)
    desc = set(st['desc'])
    p_in = sum(price(h, x, y) for x in desc for y in desc if x < y and adj[x] >> y & 1)
    tot = {'joint': Q(0), 'strong': Q(0), 'both_in_part_second_legal': Q(0)}
    single = {}
    cache = {}
    for r in rows:
        A, B = tuple(r['Ga']), tuple(r['Gb'])
        for X, Y in ((A, B), (B, A)) if A != B else ((A, B),):
            a = core.pick(groups, X, set())
            b = core.pick(groups, Y, set(a))
            pa = price(h, *a)
            if not pa:
                continue
            if a not in cache:
                cache[a] = law.pay(h, a[0], a[1], first)
            ha = cache[a]
            pb = price(ha, *b)
            w = count(groups, X, set()) * pa * count(groups, Y, set(a)) * pb
            tot['both_in_part_second_legal'] += w
            if r['joint']:
                tot['joint'] += w
                if r.get('group_joint_removal'):
                    tot['strong'] += w
            single.setdefault(X, pa)
    out = dict(prep=prep, eligible=e, first_draw_in_part=str(p_in), first_draw_in_part_float=float(p_in),
               pair_prices_at_state=sorted({str(v) for v in single.values()}),
               **{k: str(v) for k, v in tot.items()}, **{k + '_float': float(v) for k, v in tot.items()})
    (OUT / ('chance_%s.json' % prep)).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
