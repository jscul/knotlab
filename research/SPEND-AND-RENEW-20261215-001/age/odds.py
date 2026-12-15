"""Exact enumeration of the 13-payment observation from the matched 120-name opening."""

import argparse
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
from runpy import run_path


old = Path(__file__).resolve().parents[2] / 'PRICE-THE-STOCK-20261215-001/parent/odds.py'
receiver = run_path(str(old))
OPEN = ((1, 4, 4, 2), (1, 3, 6, 1))  # number of mixed groups of sizes 3,4,5,6


def size(groups):
    return sum(i*count for i, count in enumerate(groups, 3))


def main_size(sides):
    return sum(map(size, sides)) + 2*(len(sides) == 2)


def edit(sides, first_side, other_side, first_delta, other_delta):
    rows = [list(row) for row in sides]
    for side, delta in ((first_side, first_delta), (other_side, other_delta)):
        for i, count in enumerate(delta):
            rows[side][i] += count
    assert min(min(row) for row in rows) >= 0
    if first_side != other_side:
        return (tuple(map(sum, zip(*rows))),), 0
    return tuple(map(tuple, rows)), first_side


def pair_price(population, part, pairs):
    return F(2*pairs, population*(part-1))


def fourth(sides, target, partner, kind, population):
    """The target is one identified triple. The other group varies over every kind-slot."""
    count = sides[partner][kind-3]
    price = pair_price(population, main_size(sides), 3*kind*count)
    delta = [0]*4
    delta[kind-3] -= 1
    delta[kind-4] += 1
    # Drop the target triple and place the issue on its side or in the merged part.
    after, new_target = edit(sides, target, partner, (-1, 0, 0, 1), delta)
    return after, new_target, price


def retire(sides, target, helper, population):
    """Other opposed pairs and eligible names still compete for all five draws."""
    choices = sides[helper][3] - int(helper == target)
    before = main_size(sides)
    weight = pair_price(population, before, 36*choices)
    after_first = before+4-2*(helper != target)
    # W×old whole K, W×previous issue three more times, then W-pair redemption.
    for j, pairs in enumerate((30, 24, 18)):
        weight *= pair_price(population+4*(j+1), after_first+4*j, pairs)
    weight *= pair_price(population+16, 2, 1)
    # Old K and W both go. Four fives and the last rolling six remain.
    after, new_target = edit(sides, target, helper, (0, 0, 4, 0), (0, 0, 0, -1))
    assert main_size(after) == before+14-2*(helper != target)
    return after, new_target, weight


@dataclass(frozen=True)
class Outcome:
    root: bool
    size: int
    weight: F
    reuse: F
    immediate: F
    through_three: F


def three_after(sides, marked, population):
    """Use one name of the preceding issue twice, then double in the latest six."""
    ways = F(0)
    for p, row in enumerate(sides):
        for kind in range(3,7):
            choices = row[kind-3] - int(p == marked and kind == 6)
            if not choices:
                continue
            delta = [0]*4
            delta[kind-3] -= 1
            if kind > 3:
                delta[kind-4] += 1
            # The marked six becomes a five; a new six is issued at its payment.
            after, new_mark = edit(sides, marked, p, (0,0,1,0), delta)
            a = after[new_mark]
            if len(after) == 2:
                b = after[1-new_mark]
                next_weight = receiver['root_one_fresh'](size(a),3*a[0],size(b),3*b[0])
            else:
                next_weight = receiver['ordinary_one_fresh'](size(a),3*a[0])
            ways += kind*choices*next_weight
    if len(sides) == 2:
        a = sides[marked]
        ways += 2 * receiver['ordinary_one_fresh'](size(a)+5,3*a[0])
    return F(720, population*(main_size(sides)-1)*(population+4)*(population+8))*ways


def paths(origin, only_private):
    def step(sides, target, stage, weight):
        people = 120+24*stage
        for partner in range(len(sides)):
            if only_private and partner != target:
                continue
            for kind in ((4,) if stage < 2 else (4, 5, 6)):
                if not sides[partner][kind-3]:
                    continue
                after, active, cost = fourth(sides, target, partner, kind, people)
                if stage < 2:
                    for helper in range(len(after)):
                        if only_private and helper != active:
                            continue
                        if not after[helper][3] - (helper == active):
                            continue
                        next_sides, new_target, retire_cost = retire(after, active, helper, people+4)
                        yield from step(next_sides, new_target, stage+1, weight*cost*retire_cost)
                else:
                    is_root = len(after) == 2
                    m = people+4
                    c = main_size(after)
                    assert m == 172 and c == 136+2*is_root
                    isolated = F(5+(not is_root),5) + F(4,3)
                    if is_root:
                        u, v = after
                        core = receiver['root'](size(u),3*u[0],size(v),3*v[0])
                    else:
                        u, = after
                        core = receiver['ordinary'](size(u),3*u[0])
                    reuse = F(60, m*(m+4))*(isolated+core)
                    immediate = F(30, m*(c-1))
                    yield Outcome(is_root, kind, weight*cost, reuse, immediate,
                                  three_after(after, active, m))
    return list(step(OPEN, origin, 0, F(1)))


def stats(outcomes, included):
    rows = [row for row in outcomes if included(row)]
    weight = sum(row.weight for row in rows)
    return weight, *(sum(row.weight*getattr(row,k) for row in rows)/weight
                     for k in ('reuse','immediate'))


def comparison(pilot, exact):
    for private in ((True,) if pilot else (True,False)):
        data = [paths(i, private) for i in (0,1)]
        print('private', private, 'profile paths', *map(len,data))
        for sector in (['root'] if private else ['all','collapsed']):
            for end in ('4','5+','any'):
                def included(row):
                    root_ok = sector == 'all' or row.root == (sector == 'root')
                    group_ok = end == 'any' or (row.size == 4) == (end == '4')
                    return root_ok and group_ok
                u, v = (stats(outcomes, included) for outcomes in data)
                result = (*u, v[0], v[1], v[2], u[1]-v[1], u[2]-v[2])
                print(sector, end, *(str(x) if exact else f'{float(x):.12g}' for x in result))
        for rooted in ([True] if private else [False]):
            for kind in (4,5,6):
                fixed = [{row.through_three for row in histories if row.root == rooted and row.size == kind}
                         for histories in data]
                assert all(len(x) == 1 for x in fixed)
                x, y = (next(iter(q)) for q in fixed)
                m, c = 172, 138
                expected = F(-720*4*216, m*(c-1)*(m+4)*(m+8)*(c+1)*(c+3)*(c+5)*(c+7))
                assert x-y == (expected if rooted else 0)
                print('three more draws', rooted, 'terminal size', kind, 'U minus V', x-y)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--exact', action='store_true')
    args = parser.parse_args()
    comparison(args.pilot, args.exact)
