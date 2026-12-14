"""Check both omission sections by enumerating all internal bit assignments."""

from argparse import ArgumentParser
from itertools import islice, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bounds"))
from one import C, all_shapes, missing, root_tables


def explicit_tables(shape):
    width = shape[0]
    sites = []
    links = []
    offset = 0

    def visit(node):
        nonlocal offset
        mass, kind, count, children = node
        v = len(sites)
        direct = ((1 << count) - 1) << offset
        offset += count
        sites.append((kind, direct))
        for child in children:
            downstream = visit(child)
            # The bit at the child is the variable. Opposite signs at two C sites.
            links.append((v, downstream, kind == child[1] == C, child[0] % 2))
        return v

    visit(shape)
    full = (1 << (1 << width)) - 1
    local = []
    for v, (kind, direct) in enumerate(sites):
        incident = [(i, reverse if v == parent else 0, odd)
                    for i, (parent, child, reverse, odd) in enumerate(links)
                    if v in (parent, child)]
        target = 0 if kind == C else (len(incident) - 1) % 2
        even = zero = ones = 0
        for word in range(1 << width):
            bits = word & direct
            if bits.bit_count() % 2 == 0:
                even |= 1 << word
            if bits == 0:
                zero |= 1 << word
            if bits == direct:
                ones |= 1 << word
        local.append((kind, target, incident, (even, full ^ even), zero, ones))

    ordinary = 0
    sectors = [[0, 0] for _ in sites]
    for filling in product((0, 1), repeat=len(links)):
        kept = []
        relaxed = []
        for kind, target, incident, parity, zero, ones in local:
            values = [filling[i] ^ reverse for i, reverse, _ in incident]
            hole = [odd for _, _, odd in incident]
            same = parity[target ^ (sum(values) % 2)]
            relaxed.append((same, full ^ same))
            if kind == C and not any(values):
                same &= full ^ zero
            if kind == C and values == hole:
                same &= full ^ ones
            kept.append(same)
        joint = full
        for rows in kept:
            joint &= rows
        ordinary |= joint
        for dropped in range(len(sites)):
            other_rows = full
            for v, rows in enumerate(kept):
                if v != dropped:
                    other_rows &= rows
            for sign, rows in enumerate(relaxed[dropped]):
                sectors[dropped][sign] |= other_rows & rows
    return ordinary, list(map(tuple, sectors))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int)
    limit = parser.parse_args().limit
    descriptions = pairs = 0
    for shape in islice(all_shapes(10), limit):
        actual, sectors = explicit_tables(shape)
        assert actual == missing(shape, range(10))
        assert sectors == root_tables(shape)
        descriptions += 1
        pairs += len(sectors)
    print("descriptions", descriptions, "pairs of fixed-site sections", pairs)
    if limit is None:
        assert descriptions == 129
