"""Exact joint-state and deletion counts for the three-holder carrier."""

import argparse
from collections import Counter
from itertools import product
import json
from time import perf_counter


TABLE = ((0, 3, 4), (4, 2, 0), (2, 4, 5))
UPPER = tuple((i, i + 3, 6 + (i + d) % 3) for i in range(3) for d in (0, 1))
GROUPS = ((0, 1, 2), (3, 4, 5), (6, 7, 8))
NAE = set(range(1, 7))


def build_laws():
    laws = []
    for i in range(3):
        for a in range(3):
            for b in range(3):
                tag = TABLE[a][b]
                target = 6 + (i + tag // 3) % 3
                laws.append((3 * i + a, 3 * (i + 3) + b, 3 * target + tag % 3))
    return tuple(laws)


def bit(word, place):
    return (word >> place) & 1


def pack(bits):
    return sum(value << place for place, value in enumerate(bits))


def majority(three_bits):
    return int(three_bits.bit_count() >= 2)


def project(word, places):
    return pack(bit(word, place) for place in places)


def top(word):
    return pack(majority((word >> offset) & 7) for offset in (0, 3, 6))


def lower_word(raw):
    return pack(majority((raw >> (3 * place)) & 7) for place in range(9))


def raw_witness(c_values, selected, options):
    raw = c_values << 18
    for i, (key, choices) in enumerate(zip(selected, options)):
        _, a, b = choices[key]
        raw |= a << (3 * i)
        raw |= b << (3 * (i + 3))
    return raw


def build_local_counts():
    # Condition on both C blocks, then count A/B assignments by their two
    # majorities and the sole failed law if any. Store one example per part.
    counts = {}
    for c, d in product(range(8), repeat=2):
        inputs = c | d << 3
        events = {-1: {}}
        for a, b in product(range(8), repeat=2):
            failed = [3 * p + q for p in range(3) for q in range(3)
                      if bit(a, p) == bit(b, q) == bit(inputs, TABLE[p][q])]
            if len(failed) > 1:
                continue
            cases = events.setdefault(failed[0] if failed else -1, {})
            key = (majority(a), majority(b))
            n = cases.get(key, (0, a, b))[0]
            cases[key] = (n + 1, a, b)
        counts[c, d] = events
    return counts


def combine(options, c_maj):
    for keys in product(*options):
        word = c_maj << 6
        count = 1
        for i, ((a, b), cases) in enumerate(zip(keys, options)):
            word |= a << i | b << (i + 3)
            count *= cases[a, b][0]
        yield word, count, keys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--c-words', type=int, default=512,
                        help='prefix of the 512 assignments to the nine C distinctions')
    args = parser.parse_args()
    start = perf_counter()
    laws = build_laws()
    local = build_local_counts()
    images = Counter()
    deleted_equal = [Counter() for _ in laws]
    own_equal = [Counter() for _ in laws]
    equal_at_both = [Counter() for _ in laws]
    certificates = [None] * len(laws)
    for c_values in range(args.c_words):
        c = [(c_values >> (3 * i)) & 7 for i in range(3)]
        c_maj = pack(majority(value) for value in c)
        tables = [local[c[i], c[(i + 1) % 3]] for i in range(3)]
        normal = tuple(table[-1] for table in tables)
        for word, count, _ in combine(normal, c_maj):
            images[word] += count
        for i, table in enumerate(tables):
            for cell, bad in table.items():
                if cell < 0:
                    continue
                law = 9 * i + cell
                options = list(normal)
                options[i] = bad
                tag = TABLE[cell // 3][cell % 3]
                own = UPPER[2 * i + tag // 3]
                for word, count, keys in combine(options, c_maj):
                    result = top(word)
                    own_word = project(word, own)
                    if own_word in (0, 7):
                        own_equal[law][own_word] += count
                        if result == own_word:
                            equal_at_both[law][result] += count
                    if result in (0, 7):
                        deleted_equal[law][result] += count
                        if result == own_word == 0 and certificates[law] is None:
                            raw = raw_witness(c_values, keys, options)
                            assert lower_word(raw) == word
                            assert [j for j, places in enumerate(laws)
                                    if project(raw, places) in (0, 7)] == [law]
                            certificates[law] = raw

    # A pair of explicit states for every one of the 12 reading x 27 law
    # comparisons. Only one of the nine target distinctions is held fixed.
    locality = []
    group_wide = (1 << 9) - 1
    for group in range(3):
        other_ones = group_wide << (9 * ((group + 1) % 3))
        for j, law in enumerate(laws):
            unread = (group_wide << (9 * group)) ^ (1 << law[group])
            left, right = other_ones, other_ones | unread
            assert all(project(left, k) in NAE and project(right, k) in NAE for k in laws)
            assert project(left, law) == project(right, law)
            w1, w2 = lower_word(left), lower_word(right)
            assert all(bit(w1, r) != bit(w2, r) for r in GROUPS[group])
            assert bit(top(w1), group) != bit(top(w2), group)
            locality.append([j, [*GROUPS[group], 9 + group], left, right])

    expected = {word for word in range(512) if all(project(word, k) in NAE for k in UPPER)}
    upper_removed = [Counter() for _ in UPPER]
    for word in range(512):
        failed = [j for j, k in enumerate(UPPER) if project(word, k) not in NAE]
        result = top(word)
        if len(failed) == 1 and result in (0, 7):
            upper_removed[failed[0]][result] += 1
    top_counts = Counter()
    for word, count in images.items():
        top_counts[top(word)] += count
    inputs = set(range(27))
    degrees = Counter(v for k in laws for v in k)
    out = dict(c_words=args.c_words, raw_assignments_accounted_for=args.c_words * 64 ** 3,
               allowed_states=sum(images.values()), laws=laws,
               holder_counts=dict(Counter(degrees[v] for v in inputs)),
               shared_raw_pairs=sum(len(set(k) & set(l)) >= 2 for j, k in enumerate(laws)
                                    for l in laws[:j]),
               lower_image_size=len(images), upper_image_size=len(expected),
               lower_image_equals_upper=set(images) == expected,
               abstract_upper_laws=UPPER,
               abstract_upper_deletion_equal_top_counts=[dict(sorted(c.items())) for c in upper_removed],
               crossing_triple_images=[sorted({project(word, k) for word in images}) for k in UPPER],
               reading_block_images=[sorted({project(word, k) for word in images}) for k in GROUPS],
               top_counts=dict(sorted(top_counts.items())),
               top_equal_counts_by_deleted_law=[dict(sorted(row.items())) for row in deleted_equal],
               own_upper_equal_counts_by_deleted_law=[dict(sorted(row.items())) for row in own_equal],
               equal_at_top_and_own_upper_by_deleted_law=[dict(sorted(row.items())) for row in equal_at_both],
               deletion_witness_raw_integers=certificates,
               deletion_witness_condition='only this law fails, own upper triple and top both 000',
               orientation='raw bit j is distinction j; the top word has A at bit 0 and C at bit 2',
               locality_certificate_row_fields=['law', 'changed readings', 'left raw', 'right raw'],
               locality_certificates=locality, locality_comparisons=4 * len(locality),
               elapsed_seconds=round(perf_counter() - start, 4))
    if args.c_words == 512:
        assert set(top_counts) == NAE and set(images) == expected
        assert all(set(row) == {0, 7} and row[0] == row[7] for row in deleted_equal)
        assert all(v is not None for v in certificates)
        assert len({v for k in laws for v in k}) == 27 and set(degrees.values()) == {3}
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
