"""Literal finite check of local missing words, reversible pairs and joint failures."""

from argparse import ArgumentParser
from itertools import combinations
from math import comb


def allowed_weight(weight):
    return weight in (0, 8) or weight % 2 == 1


def paid(size, missing, pair):
    """Existentially eliminate the two shared letters in a fresh eight-name copy."""
    old = tuple(k for k in range(size) if k not in pair)
    result = set()
    for z in range(1 << len(old)):
        surviving = sum(((z >> i) & 1) << k for i, k in enumerate(old))
        allowed_inputs = []
        for a in (0, 1):
            for b in (0, 1):
                filled = surviving | (a << pair[0]) | (b << pair[1])
                if filled not in missing:
                    allowed_inputs.append(a + b)
        for fresh in range(64):
            if all(not allowed_weight(fresh.bit_count() + t) for t in allowed_inputs):
                result.add(z | fresh << len(old))
    assert result
    return size + 4, result


def readings(size, missing):
    bits = bytearray((1 << size) // 8)
    for x in missing:
        bits[x // 8] |= 1 << (x % 8)
    table = int.from_bytes(bits, "little")
    full = (1 << (1 << size)) - 1
    lower = [full // ((1 << (1 << k)) + 1) for k in range(size)]

    def move(value, k):
        shift = 1 << k
        return ((value & lower[k]) << shift) | ((value >> shift) & lower[k])

    pairs = tuple(combinations(range(size), 2))
    changed = {(a, b): move(move(table, a), b) for a, b in pairs}
    single = sum(bool(table & changed[p]) for p in pairs)
    joint = [0, 0]
    for p, q in combinations(pairs, 2):
        same_setting = table & changed[p] & changed[q]
        if same_setting:
            both = move(move(changed[p], q[0]), q[1])
            if same_setting & ~both:
                joint[len(set(p) & set(q))] += 1
    return single, joint[1], joint[0]


def symbolic_missing(label):
    """The three local predicates in the proof, written directly on the 14 names."""
    sizes = {"AA": (2, 6, 6), "AB": (3, 5, 6), "BB": (4, 4, 6)}[label]
    words = set()
    for word in range(1 << sum(sizes)):
        if word.bit_count() % 2:
            continue
        weights = []
        offset = 0
        for g in sizes:
            weights.append(((word >> offset) & ((1 << g) - 1)).bit_count())
            offset += g
        mixed = tuple(0 < w < g for g, w in zip(sizes, weights))
        if label == "AB":
            admitted = all(mixed)
        else:
            remainder = 0 if label == "AA" else 1
            admitted = mixed[2] and mixed[1 - remainder] and (
                mixed[remainder] or weights[2] % 2 == 0
            )
        if admitted:
            words.add(word)
    return words


def remainder_counts(groups):
    """Independent arithmetic for each of the two fixed unchanged remainders."""
    names = sum(groups)
    separated_triples = sum(a * b * c for a, b, c in combinations(groups, 3))
    overlap = 3 * (comb(names, 3) - separated_triples)
    four = 3 * sum(comb(g, 4) for g in groups if g > 4)
    three_one = 3 * sum(comb(g, 3) * (names - g) for g in groups)
    two_two = 2 * sum(comb(g, 2) * comb(h, 2) for g, h in combinations(groups, 2))
    two_one_one = 0
    for i, g in enumerate(groups):
        others = groups[:i] + groups[i + 1:]
        two_one_one += 2 * comb(g, 2) * sum(h * k for h, k in combinations(others, 2))
    return comb(names, 2), overlap, four + three_one + two_two + two_one_one


def main():
    parser = ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = 6, {x for x in range(64) if x.bit_count() in (2, 4)}
    first = paid(*start, (4, 5))
    states = [("released", start), ("first", first)]
    if not args.pilot:
        for label, pair in (("AA", (0, 1)), ("AB", (0, 4)), ("BB", (4, 5))):
            states.append((label, paid(*first, pair)))
    print("local  names  missing  S  overlap  disjoint  I")
    counts = {}
    for label, (size, missing) in states:
        if label in ("AA", "AB", "BB"):
            assert missing == symbolic_missing(label)
        support, overlap, disjoint = readings(size, missing)
        assert support == comb(size, 2)
        print(label, size, len(missing), support, overlap, disjoint, overlap + disjoint)
        counts[label] = support, overlap, disjoint
    if args.pilot:
        return
    remainders = [remainder_counts(groups) for groups in ((6, 6, 6, 6), (4, 6, 6, 6))]
    print("part  S  overlap  disjoint  I")
    for label, row in zip(("initial remainder", "repeated remainder"), remainders):
        print(label, *row, sum(row[1:]))
    all_unchanged = [i + 137 * j for i, j in zip(*remainders)]
    left = [139 * v for v in counts["AA"]]
    right = [27 * a + 112 * c for a, c in zip(counts["AB"], counts["BB"])]
    totals = []
    for label, target in (("L", left), ("R", right)):
        combined = [r + t for r, t in zip(all_unchanged, target)]
        print(label, "targets", *target, sum(target[1:]))
        print(label, "whole", *combined, sum(combined[1:]))
        totals.append(combined)
    assert totals[0][0] == totals[1][0]
    assert sum(totals[0][1:]) == sum(totals[1][1:])
    assert totals[0][1] != totals[1][1]


if __name__ == "__main__":
    main()
