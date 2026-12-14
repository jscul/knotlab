"""Keep the identity of each possible entry site through two independent test clocks."""

from argparse import ArgumentParser
from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement, islice
from math import comb

from one import all_shapes, grouped, missing, op, prepare, root_tables
from pooled import envelope
from signatures import project, restrict


@cache
def one(actual, sectors, groups, width):
    if not sectors:
        return F(0)
    cost = op.within(actual, sectors, groups, width, 5)
    for depth in ((1,2) if width <= 10 else ()):
        if cost < F(9,10):
            break
        cost = min(cost, op.within(actual, sectors, groups, width, 5, depth))
    return cost


@cache
def daughter(actual, sectors, groups, width, fresh, depth):
    active = tuple(rows for rows in sectors if rows)
    if not active:
        return F(0)
    bound = envelope(width, len(active), 5, fresh)
    if width > 14:
        return bound
    if len(active) == 1:
        return min(bound, one(actual, active[0], groups, width))
    if depth:
        return min(bound, both(actual, active, groups, width, depth))
    return min(bound, sum(one(actual, rows, groups, width) for rows in active))


@cache
def both(actual, sectors, groups, width, depth):
    left, right = sectors
    if not left or not right:
        return one(actual, left or right, groups, width)
    # If a dummy clock dies first, only the other labeled sections remain.
    expiry = 8*(one(actual, left, groups, width) + one(actual, right, groups, width))
    bill = F(0)
    for a,b,frequency in op.pair_types(groups):
        retained = actual & op.flip_pair(actual, a, b, width)
        parts = op.blocks(retained, groups, a, b, width)
        per_label = [[s & op.flip_pair(s, a, b, width) for s in rows] for rows in sectors]
        local = int(any(op.has_restored_watch(parts, rows, width) for rows in per_label))
        baseline = restrict(retained, a, 0, width)
        per_label = [tuple(restrict(s, a, 0, width) for s in rows if s) for rows in per_label]
        for i,(_,count,names) in enumerate(parts):
            fresh = i == 0
            proxy = b-int(b>a)
            keep = {v-int(v>a) for v in names}
            if fresh:
                keep.add(proxy)
            drop = set(range(width-1))-keep
            actual_projection = project(baseline, drop, width-1)
            choices = []
            for rows in per_label:
                labels = set()
                for table in rows:
                    if project(table, drop, width-1) & ~actual_projection:
                        labels.update(scope for scope in op.sections(table, drop, width-1)
                                      if scope & ~actual_projection)
                choices.append(labels)
            if not any(choices):
                continue
            if count > 14:
                local += envelope(count, sum(bool(x) for x in choices), 5, fresh)
                continue
            groups_out = op.compact_groups(groups, names)
            if fresh:
                groups_out += (tuple(range(len(names), count)),)
            pivot = sorted(keep).index(proxy) if fresh else 0
            def expand(tab):
                return op.expand_component(tab, set(range(len(keep))), pivot, len(keep), fresh)
            actual_out = expand(actual_projection)
            alternatives = tuple(sorted(tuple(sorted({expand(v) for v in rows})) for rows in choices))
            local += daughter(actual_out, alternatives, groups_out, count, fresh, depth-1)
        bill += frequency*local
    return (expiry + width*bill/comb(width,2))/(width+16)


def prices(shape, depth):
    width = shape[0]
    actual = missing(shape, range(width))
    groups = grouped(shape)
    unique = sorted({tuple(sorted(t for t in pair if t & ~actual)) for pair in root_tables(shape)})
    return max(both(actual, pair, groups, width, depth)
               for pair in combinations_with_replacement(unique,2))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--depth", type=int, default=1)
    args = parser.parse_args()
    prepare(8)
    rows = [(prices(s,args.depth),i) for i,s in enumerate(islice(all_shapes(10),args.limit))]
    print("descriptions and five largest bounds",len(rows), [(i,float(a)) for a,i in sorted(rows,reverse=True)[:5]])

    if args.limit is None and args.depth == 1:
        assert len(rows) == 129 and max(rows)[0] < F(1666646, 10**6)
