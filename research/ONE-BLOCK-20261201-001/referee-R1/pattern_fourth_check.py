"""Check arbitrary compatible pairs on the isolated raw laws by marked finite words."""

import argparse
from functools import cache
from itertools import product
import json
from pathlib import Path
from time import perf_counter


BITS = (0, 1)
HEAD_LAWS = ((0, 1, 2), (1, 3, 4), (0, 3, 6), (0, 4, 5))


def nae(*values):
    return len(set(values)) > 1


def head_allowed(raw):
    return all(nae(*(raw[i] for i in law)) for law in HEAD_LAWS)


def state_bits(values):
    return sum(bit << (3 - j) for j, bit in enumerate(values))


HEAD_MODELS = [word for word in product(BITS, repeat=7) if head_allowed(word)]
STATES = {word[3:] for word in HEAD_MODELS}
UNIVERSE = sum(1 << state_bits(s) for s in STATES)
PAIR_VALUES = tuple(product(BITS, repeat=2))
TRIPLES = tuple(product(range(4), repeat=3))
MARKS = tuple(product(range(4), repeat=2))


def raw_maps():
    """For each new raw pair, map subsets of previous or following raw states."""
    direct, reverse = [], []
    for x, y in PAIR_VALUES:
        forward = [0] * 16
        backward = [0] * 16
        for previous in STATES:
            p, q, u, v = previous
            if nae(x, q, v) and nae(y, p, u):
                after = (u, v, x, y)
                assert after in STATES
                i, j = state_bits(previous), state_bits(after)
                forward[i] |= 1 << j
                backward[j] |= 1 << i

        def halves(single):
            tables = []
            for offset in (0, 8):
                table = [0] * 256
                for mask in range(1, 256):
                    bit = mask & -mask
                    table[mask] = table[mask ^ bit] | single[offset + bit.bit_length() - 1]
                tables.append(table)
            return tables

        direct.append(halves(forward))
        reverse.append(halves(backward))
    return direct, reverse


FORWARD, BACKWARD = raw_maps()


def charge(labels):
    """The blocks spending their one permitted 1, or None if a block spends two."""
    spending = 0
    for value in labels:
        if value:
            bit = 1 << (value - 1)
            if spending & bit:
                return None
            spending |= bit
    return spending


def signature(names):
    return tuple(names.count(j) for j in (1, 2, 3))


OCCURS = {m: signature(m) for m in MARKS}
READ = {}
for pair in MARKS:
    operations = []
    for allowance in range(8):
        choices = []
        for j, word in enumerate(PAIR_VALUES):
            spent = charge([label for bit, label in zip(word, pair) if bit])
            if spent is not None and spent & allowance == spent:
                choices.append((j, allowance ^ spent))
        operations.append(choices)
    READ[pair] = operations


def absorb_full(counts, regs):
    # If one block is complete, its allowance can be spent entirely on this side.
    full = sum(1 << j for j, count in enumerate(counts) if count == 3)
    return tuple(regs[i | full] for i in range(8))


def transition(regs, end_counts, pair, relation):
    out = []
    for choices in READ[pair]:
        allowed = 0
        for value, previous in choices:
            source = regs[previous]
            lo, hi = relation[value]
            allowed |= lo[source & 255] | hi[source >> 8]
        out.append(allowed)
    return absorb_full(end_counts, out)


def packed(regs):
    return sum(mask << (16 * j) for j, mask in enumerate(regs))


def suffix_table():
    """Smallest reverse footprints for arbitrary future colours; ignore raw co-membership."""
    minima = {(0, 0, 0): [(UNIVERSE,) * 8]}
    for counts in sorted(TRIPLES, key=sum)[1:]:
        candidates = set()
        for pair in MARKS[1:]:
            previous = tuple(x - y for x, y in zip(counts, OCCURS[pair]))
            for before in minima.get(previous, ()):
                after = transition(before, counts, pair, BACKWARD)
                while after not in candidates:
                    candidates.add(after)
                    after = transition(after, counts, (0, 0), BACKWARD)
        ordered = sorted((packed(item), item) for item in candidates)
        ordered.sort(key=lambda item: item[0].bit_count())
        saved, entries = [], []
        for mask, item in ordered:
            if all(old & ~mask for old in saved):
                saved.append(mask)
                entries.append(item)
        minima[counts] = entries
    return minima


class Majority:
    def __init__(self):
        self.minima = suffix_table()
        self.completions = {
            tuple(3 - x for x in counts): tuple(packed(foot[::-1]) for foot in entries)
            for counts, entries in self.minima.items()
        }

    @cache
    def viable(self, counts, regs):
        footprint = packed(regs)
        if any(footprint & end == 0 for end in self.completions[counts]):
            return counts, regs
        return None

    @cache
    def head(self, marks):
        counts = signature(marks)
        if max(counts) > 3:
            return None
        regs = [0] * 8
        for raw in HEAD_MODELS:
            spent = charge([label for bit, label in zip(raw, marks) if bit])
            if spent is not None:
                for allowance in range(8):
                    if allowance & spent == spent:
                        regs[allowance] |= 1 << state_bits(raw[3:])
        return self.viable(counts, absorb_full(counts, regs))

    @cache
    def step(self, state, pair):
        counts, regs = state
        after = tuple(x + y for x, y in zip(counts, OCCURS[pair]))
        if max(after) > 3:
            return None
        return self.viable(after, transition(regs, after, pair, FORWARD))

    def audit_suffix_cover(self):
        """For each colour pair including an unmarked step, verify inductive coverage."""
        table = {c: tuple(packed(item) for item in group) for c, group in self.minima.items()}
        assert table[(0, 0, 0)] == (packed((UNIVERSE,) * 8),)
        checks = 0
        for counts, entries in self.minima.items():
            for pair in MARKS:
                after = tuple(x + y for x, y in zip(counts, OCCURS[pair]))
                if max(after) > 3:
                    continue
                collection = table[after]
                for item in entries:
                    extended = packed(transition(item, after, pair, BACKWARD))
                    assert any(old & ~extended == 0 for old in collection)
                    checks += 1
        return checks


def legal(labels):
    present = [x for x in labels if x]
    return len(present) == len(set(present))


# Alphabet 1 is the common block. Each possible naming of the two triples and
# their two private blocks gets its own explicit template, in both orientations.
FAMILIES = []
for left, right in (((2, 3), (4, 5)), ((4, 5), (2, 3))):
    for a, b in (left, left[::-1]):
        for d, e in (right, right[::-1]):
            for side in BITS:
                FAMILIES.append((a, b, d, e, side))


@cache
def permitted_templates(level, pair):
    good = 0
    for j, (a, b, d, e, side) in enumerate(FAMILIES):
        x, y = pair[:: -1] if side else pair
        if level in (2, 3, 4, 5):
            allowed = x == y == {2: b, 3: 1, 4: d, 5: e}[level]
        elif level == 6:
            allowed = x == 1 and y in (0, b)
        elif level == 7:
            allowed = x in (0, d) and y in (0, b)
        else:
            allowed = x in (0, d) and y in (0, b, e)
        if allowed:
            good |= 1 << j
    return good


def template_head(word):
    return sum(1 << j for j, (a, *_) in enumerate(FAMILIES)
               if word == (0, 0, a, 0, 0, a, a))


def pairs(majority, shared, through):
    images = ((0, 1, 2, 3, 0), (0, 1, 2, 0, 3)) if shared == 2 else (
        (0, 1, 2, 3, 0, 0), (0, 1, 0, 0, 2, 3))
    alphabet = range(len(images[0]))
    expanded = []
    for pair in product(alphabet, repeat=2):
        projected = [tuple(image[k] for k in pair) for image in images]
        expanded.append((pair, *projected))
    frontier = set()
    for word in product(alphabet, repeat=7):
        if not all(legal([word[i] for i in law]) for law in HEAD_LAWS):
            continue
        left = majority.head(tuple(images[0][k] for k in word))
        if left is None:
            continue
        right = majority.head(tuple(images[1][k] for k in word))
        if right is not None:
            candidates = template_head(word) if shared == 1 else 0
            frontier.add((left, right, word[3:5], word[5:7], candidates, int(shared == 1)))
    visited = set(frontier)
    sizes = []
    recognized = 0
    only_with_reversed_orientation = 0
    first_orientation = sum(1 << j for j, row in enumerate(FAMILIES) if not row[-1])
    any_other = 0
    level = 1
    while frontier:
        sizes.append(len(frontier))
        more = set()
        for left, right, p, q, candidates, phase in frontier:
            complete = all(counts == (3, 3, 3) and regs[7] == 0 for counts, regs in (left, right))
            if complete:
                if phase == 8 and candidates:
                    recognized += 1
                    only_with_reversed_orientation += not (candidates & first_orientation)
                else:
                    any_other += 1
            if level == through:
                continue
            next_phase = min(phase + 1, 8) if shared == 1 else 0
            for raw, lpair, rpair in expanded:
                x, y = raw
                if not legal((x, q[1], p[1])) or not legal((y, q[0], p[0])):
                    continue
                a = majority.step(left, lpair)
                if a is None:
                    continue
                b = majority.step(right, rpair)
                if b is None:
                    continue
                possible = candidates & permitted_templates(next_phase, raw) if candidates else 0
                key = a, b, q, raw, possible, next_phase
                if key not in visited:
                    more.add(key)
        if level == through:
            return dict(counts_by_first_depth=sizes, levels_checked_through=through,
                        saturated=False, recognized=recognized, other=any_other)
        visited.update(more)
        frontier = more
        level += 1
    return dict(counts_by_first_depth=sizes, states=len(visited), saturated=True,
                recognized=recognized, other=any_other,
                missed_if_one_orientation_removed=only_with_reversed_orientation)


def positive_three(end=12):
    """Read three fixed crossing triples by listing every allowed raw state."""
    assert end == 12

    def pair(t):
        return 3 + 2 * t, 4 + 2 * t

    laws = list(HEAD_LAWS)
    words = [sum(bit << j for j, bit in enumerate(w)) for w in HEAD_MODELS]
    for t in range(2, end + 1):
        x, y = pair(t)
        u, v = pair(t - 1)
        p, q = pair(t - 2)
        laws.extend(((x, v, q), (y, u, p)))
        extended = []
        for w in words:
            for a, b in PAIR_VALUES:
                if nae(a, (w >> v) & 1, (w >> q) & 1) and nae(b, (w >> u) & 1, (w >> p) & 1):
                    extended.append(w | a << x | b << y)
        words = extended

    x6, y6 = pair(6)
    x7, y7 = pair(7)
    _, y8 = pair(8)
    x9, y9 = pair(9)
    groups = [(2, *pair(1)), (*pair(2), y6), (*pair(3), x6), (*pair(4), x7),
              (*pair(5), y9), (*pair(10), y7), (*pair(11), y8), (*pair(12), x9)]
    assert len({i for g in groups for i in g}) == 24
    assert all(len(set(law) & set(g)) <= 1 for law in laws for g in groups)
    n = len(words)
    data = [bytearray((n + 7) // 8) for _ in range(3 + 2 * (end + 1))]
    for j, w in enumerate(words):
        place, bit = divmod(j, 8)
        while w:
            least = w & -w
            data[least.bit_length() - 1][place] |= 1 << bit
            w ^= least
    columns = [int.from_bytes(part, 'little') for part in data]
    full = (1 << n) - 1
    readings = []
    for g in groups:
        x, y, z = (columns[i] for i in g)
        readings.append((x & y) | (x & z) | (y & z))

    def slices(values):
        parts = [full]
        for val in values:
            parts = [piece & bit for piece in parts for bit in (~val, val)]
        return parts

    rosters = ((0, 1, 2), (2, 3, 4), (5, 6, 7))
    grouping = ((2, 5), (0, 3, 6), (1, 4, 7))
    assert sorted(i for section in grouping for i in section) == list(range(8))
    assert all(len(section) <= 3 and len(set(section) & set(roster)) == 1
               for section in grouping for roster in rosters)
    allowed_words = [[format(j, '03b') for j, part in enumerate(slices([readings[i] for i in roster])) if part]
                     for roster in rosters]
    assert all(w == ['001', '010', '011', '100', '101', '110'] for w in allowed_words)

    def distinguishes(masks, reading):
        return any(piece & reading and piece & ~reading for piece in masks)

    local_ambiguities = 0
    for law in laws:
        raw_classes = slices([columns[i] for i in law])
        for reading in readings:
            assert distinguishes(raw_classes, reading)
            local_ambiguities += 1
    boundary = slices([columns[i] for t in (11, 12) for i in pair(t)])
    assert all(distinguishes(boundary, reading) for reading in readings)
    next_law_pairs = ((pair(12)[1], pair(11)[1]), (pair(12)[0], pair(11)[0]))
    assert all(len(set(inputs) & set(g)) <= 1 for inputs in next_law_pairs for g in groups)
    return dict(level=end, raw_states=n, raw_laws=len(laws), blocks=groups, crossing_triples=rosters,
                compatible_groups_of_blocks=grouping,
                allowed_words=allowed_words, block_law_ambiguities=local_ambiguities,
                blocks_vary_at_fixed_last_two_raw_pairs=len(groups))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--through', type=int, help='pilot ending after this level')
    parser.add_argument('--output', type=Path, required=True)
    options = parser.parse_args()
    t0 = perf_counter()
    engine = Majority()
    out = dict(raw_head_assignments=len(HEAD_MODELS), reachable_raw_pair_states=len(STATES),
               reverse_footprints_by_total=[sum(len(v) for c, v in engine.minima.items() if sum(c) == i)
                                            for i in range(10)],
               reverse_coverage_checks=engine.audit_suffix_cover())
    for shared in (2, 1):
        out[f'shared_{shared}_blocks'] = pairs(engine, shared, options.through)
    if options.through is None:
        assert out['shared_2_blocks']['recognized'] == out['shared_2_blocks']['other'] == 0
        assert out['shared_1_blocks']['recognized'] > 0 and out['shared_1_blocks']['other'] == 0
        assert out['shared_1_blocks']['missed_if_one_orientation_removed'] > 0
        out['three_compatible'] = positive_three()
    out['seconds'] = round(perf_counter() - t0, 3)
    options.output.write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out, separators=(',', ':')))


if __name__ == '__main__':
    main()
