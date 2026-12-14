"""All ten-name descriptions, each possible exterior entry, and the internal controls."""

from argparse import ArgumentParser
from fractions import Fraction
from itertools import islice

from one import C, all_shapes, grouped, layout, missing, op, prepare, root_tables
from count import inside


def cut_price(shape):
    width = shape[0]
    actual = missing(shape, range(width))
    groups = grouped(shape)
    worst = Fraction(0)
    for same, reversed_target in root_tables(shape):
        assert not actual & ~same
        alternatives = tuple(sorted({s for s in (same, reversed_target) if s & ~actual}))
        value = Fraction(width, 4)
        for more in range(3):
            value = min(value, op.within(actual, alternatives, groups, width, 5, more))
            if value < Fraction(9, 10):
                break
        worst = max(worst, value)
    return worst


def ordinary():
    # The old four are the low bits. At odd entrance they can even be constant.
    actual = alternate = 0
    for value in range(1024):
        four, six = value % 16, value // 16
        if 0 < six < 63:
            if value.bit_count() % 2:
                if 0 < four < 15:
                    actual |= 1 << value
            else:
                alternate |= 1 << value
    groups = tuple(range(4)), tuple(range(4, 10))
    assert actual.bit_count() == 432
    return op.within(actual, (alternate,), groups, 10, 5, 2)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    prepare(8)
    rows = []
    terminals = []
    for index, shape in enumerate(islice(all_shapes(10), args.limit)):
        cost = cut_price(shape)
        rows.append((cost, index))
        counts, kinds, links = layout(shape)
        if any(r == 6 and kind == C and len(neighbors) == 1
               for r, kind, neighbors in zip(counts, kinds, links)):
            terminals.append((cost, index))

    print("descriptions, exterior maximum", len(rows), float(max(rows)[0]))
    if args.limit is None:
        internal = inside(10, 5)
        two = internal + max(terminals)[0]
        simple = ordinary()
        print("terminal-six exterior prices", [(index, float(cost)) for cost, index in terminals])
        print("internal, combined, ordinary", float(internal), float(two), float(simple))
        assert len(rows) == 129 and len(terminals) == 5
        assert max(rows)[0] < Fraction(981255694, 10**9)
        assert two < Fraction(985055649, 10**9)
        assert simple < Fraction(673461, 10**6)
