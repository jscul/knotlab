"""Section tables and independent-deadline prices at one observed whole part."""

from fractions import Fraction
from functools import cache
from pathlib import Path
import sys

PRIOR = Path(__file__).resolve().parents[2] / "SMALL-RETURNS-20261213-001"
sys.path.insert(0, str(PRIOR / "passage"))
import size
import onepart as op
from signatures import C, all_shapes, layout, masks, missing


def grouped(shape):
    groups = []
    offset = 0
    for count in layout(shape)[0]:
        if count:
            groups.append(tuple(range(offset, offset + count)))
        offset += count
    return tuple(groups)


def prepare(depth):
    """Use unit reward even when the current payment is at a larger width."""
    size.reward = lambda *_: size.SCALE
    original_external = op.external
    original_fresh = op.conditional_fresh

    @cache
    def external(count, rate, levels):
        value = Fraction(size.outside(count, rate, depth), size.SCALE)
        return min(original_external(count, rate, levels), value)

    @cache
    def fresh(count, rate, levels, signature):
        value = Fraction(size.known(count, rate, depth), size.SCALE)
        return min(original_fresh(count, rate, levels, signature), value)

    op.external = external
    op.conditional_fresh = fresh


def root_tables(shape):
    """Relax one fixed site; keep all others and vary just that parity target."""
    width = shape[0]
    full, bits = masks(width)

    def build(site, change_target):
        active = iter(range(width))
        index = 0
        good = full

        def visit(node, parent):
            nonlocal good, index
            here = index
            index += 1
            mass, kind, count, children = node
            ports = [(bits[next(active)], True) for _ in range(count)]
            for child in children:
                value = visit(child, kind)
                if kind == child[1] == C:
                    value ^= full
                ports.append((value, child[0] % 2))

            degree = len(children) + int(parent is not None)
            parity = full if kind != C and (degree - 1) % 2 else 0
            if here == site and change_target:
                parity ^= full
            for value, _ in ports:
                parity ^= value
            if parent is None:
                good &= full ^ parity
            else:
                ports.append((parity, mass % 2))

            if kind == C and here != site:
                away_from_zero = away_from_other = 0
                for value, changing in ports:
                    away_from_zero |= value
                    away_from_other |= (value ^ full) if changing else value
                good &= away_from_zero & away_from_other
            return parity

        visit(shape, None)
        assert next(active, None) is None
        return good

    def number_of_sites(node):
        return 1 + sum(number_of_sites(child) for child in node[3])

    assert build(-1, False) == missing(shape, range(width))
    return [(build(site, False), build(site, True))
            for site in range(number_of_sites(shape))]
