"""Count five-triple carriers under relabellings that preserve the reading."""

import argparse
from collections import Counter
from functools import cache, lru_cache
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
from struct import Struct


HERE = Path(__file__).resolve().parent
TRIPLES = ((0, 3, 6), (0, 4, 7), (1, 3, 7), (2, 4, 6), (0, 5, 8))
ITEMS = tuple(product(range(3), repeat=3))
PERMS = tuple(permutations(range(3)))
IDENTITY = PERMS[0]
PERM_INDICES = range(len(PERMS))
GROUP_ACTIONS = tuple(product(PERM_INDICES, repeat=3))
FULL_MASK = (1 << len(ITEMS)) - 1
ROW = Struct("<5I")
ROW_INDEX = Struct("<I")
CLASS_INFO = Struct("<3I")


def item_number(item):
    a, b, c = item
    return 9 * a + 3 * b + c


def image_tables(images):
    """Map each of the three 9-bit pieces of a cover independently."""
    tables = []
    for start in (0, 9, 18):
        table = [0] * 512
        for mask in range(1, 512):
            low_bit = mask & -mask
            table[mask] = table[mask ^ low_bit] | (1 << images[start + low_bit.bit_length() - 1])
        tables.append(tuple(table))
    return tuple(tables)


def transform(mask, tables):
    low, middle, high = tables
    return low[mask & 511] | middle[(mask >> 9) & 511] | high[mask >> 18]


def member_tables():
    tables = {}
    for action in GROUP_ACTIONS:
        images = [item_number(tuple(PERMS[p][value] for p, value in zip(action, item)))
                  for item in ITEMS]
        tables[action] = image_tables(images)
    return tables


def middle_actions():
    """Permute the three groups and the three blocks of each group."""
    actions = []
    for groups in PERMS:
        for within in product(PERMS, repeat=3):
            blocks = tuple(3 * groups[b // 3] + within[b // 3][b % 3] for b in range(9))
            triples = tuple(tuple(sorted(blocks[b] for b in t)) for t in TRIPLES)
            if set(triples) == set(TRIPLES):
                destinations = tuple(TRIPLES.index(t) for t in triples)
                place_orders = tuple(tuple(groups.index(g) for g in range(3)) for _ in TRIPLES)
                actions.append((blocks, destinations, place_orders))
    return tuple(actions)


@cache
def place_tables(order):
    return image_tables([item_number(tuple(item[i] for i in order)) for item in ITEMS])


@lru_cache(maxsize=131072)
def reorder_cover(mask, order):
    if order == IDENTITY:
        return mask
    return transform(mask, place_tables(order))


def move_reading(row, destinations, place_orders):
    image = [0] * len(TRIPLES)
    for cover, destination, order in zip(row, destinations, place_orders):
        image[destination] = reorder_cover(cover, order)
    return tuple(image)


def make_stage(triple, before, after, tables):
    fixed_axes = tuple(i for i, b in enumerate(triple) if b in before)
    fixed_indices = tuple(before.index(triple[i]) for i in fixed_axes)
    keep_old = tuple(before.index(b) for b in after if b in before)
    keep_new = tuple(triple.index(b) for b in after if b not in before)
    choices = {}
    for perms in GROUP_ACTIONS:
        fixed = tuple(perms[i] for i in fixed_axes)
        suffix = tuple(perms[i] for i in keep_new)
        choices.setdefault(fixed, []).append((tables[perms], suffix))

    @lru_cache(maxsize=65536)
    def least_local(cover, fixed):
        """Track the maps on new blocks that will occur in a later cover."""
        best = FULL_MASK + 1
        ties = Counter()
        for action, suffix in choices[fixed]:
            image = transform(cover, action)
            if image < best:
                best = image
                ties.clear()
            if image == best:
                ties[suffix] += 1
        return best, tuple(ties.items())

    @lru_cache(maxsize=65536)
    def step(cover, previous):
        best = FULL_MASK + 1
        ties = Counter()
        for perms, weight in previous:
            fixed = tuple(perms[i] for i in fixed_indices)
            image, suffixes = least_local(cover, fixed)
            if image < best:
                best = image
                ties.clear()
            if image == best:
                prefix = tuple(perms[i] for i in keep_old)
                for suffix, count in suffixes:
                    ties[prefix + suffix] += weight * count
        return best, tuple(sorted(ties.items()))

    return step


class Canonicalizer:
    def __init__(self):
        self.actions = middle_actions()
        self.member_tables = member_tables()
        self.stages = []
        active = ()
        for i, triple in enumerate(TRIPLES):
            touched = active + tuple(b for b in triple if b not in active)
            after = tuple(b for b in touched if any(b in next_t for next_t in TRIPLES[i + 1:]))
            self.stages.append(make_stage(triple, active, after, self.member_tables))
            active = after

    def lower(self, row):
        """Give the least row and the number of member maps taking it there."""
        word = []
        states = (((), 1),)
        for cover, step in zip(row, self.stages):
            best, states = step(cover, states)
            word.append(best)
        ((active, weight),) = states
        assert not active
        return tuple(word), weight

    def full(self, row):
        best = None
        stabilizer = 0
        for _, destinations, orders in self.actions:
            word, weight = self.lower(move_reading(row, destinations, orders))
            if best is None or word < best:
                best, stabilizer = word, weight
            elif word == best:
                stabilizer += weight
        return best, stabilizer


@cache
def passes_seeding(four_indices):
    through = tuple(sum(1 << b for b in triple) for triple in TRIPLES)
    own_options = tuple(tuple(sum(1 << b for b in pair) for pair in combinations(TRIPLES[i], 2))
                        for i in four_indices)
    for options in product(*own_options):
        seeded = 0
        for option in options:
            if seeded & option:
                break
            seeded |= option
        else:
            own = dict(zip(four_indices, options))
            if all((blocks & (seeded ^ own.get(i, 0))).bit_count() <= 1
                   for i, blocks in enumerate(through)):
                return True
    return False


def recorded_rows(data):
    record = json.loads(data)
    for entry in record["survivor_list"]:
        by_triple = {}
        for laws in entry.values():
            triple = tuple(x // 3 for x in laws[0])
            assert all(tuple(x // 3 for x in law) == triple for law in laws)
            by_triple[triple] = sum(1 << item_number(tuple(x % 3 for x in law)) for law in laws)
        yield tuple(by_triple[t] for t in TRIPLES)


def direct_move(row, blocks, member_perms):
    """Apply a relabelling to individual laws as a check on the mask tables."""
    image = [0] * len(TRIPLES)
    for cover, triple in zip(row, TRIPLES):
        destination = tuple(sorted(blocks[b] for b in triple))
        index = TRIPLES.index(destination)
        for n, item in enumerate(ITEMS):
            if cover & (1 << n):
                moved = {blocks[b]: member_perms[b][v] for b, v in zip(triple, item)}
                image[index] |= 1 << item_number(tuple(moved[b] for b in destination))
    return tuple(image)


def representative_summary(classes, fixed_group_size):
    multiplicities = Counter()
    stabilizers = Counter()
    by_sizes = Counter()
    labeled = 0
    for cover_masks, (count, stabilizer, _) in classes.items():
        multiplicities[count] += 1
        stabilizers[stabilizer] += 1
        by_sizes["+".join(map(str, sorted(mask.bit_count() for mask in cover_masks)))] += 1
        assert fixed_group_size % stabilizer == 0
        labeled += fixed_group_size // stabilizer
    return {
        "rows": sum(count for count, _, _ in classes.values()),
        "distinct_carriers": len(classes),
        "classes_by_cover_size_multiset": dict(sorted(by_sizes.items())),
        "classes_by_row_multiplicity": dict(sorted(multiplicities.items())),
        "classes_by_stabilizer_size": dict(sorted(stabilizers.items())),
        "labeled_carriers_on_fixed_middle": labeled,
    }


def run(data, *, recorded, limit):
    rows = recorded_rows(data) if recorded else ROW.iter_unpack(data)
    normal = Canonicalizer()
    assert len({blocks for blocks, _, _ in normal.actions}) == 4
    group_size = len(normal.actions) * len(PERMS) ** 9
    classes = {True: {}, False: {}}
    row_classes_digest = sha256()
    seen = set()
    seen_count = 0
    controls = 0
    for index, row in enumerate(rows):
        if limit is not None and index >= limit:
            break
        assert row not in seen and all(0 < c <= FULL_MASK and 4 <= c.bit_count() <= 8 for c in row)
        seen.add(row)
        seen_count += 1
        four = tuple(i for i, cover in enumerate(row) if cover.bit_count() == 4)
        passed = passes_seeding(four)
        word, stab = normal.full(row)
        assert word not in classes[not passed] and stab > 0
        same = classes[passed]
        if word in same:
            count, previous_stab, first = same[word]
            assert stab == previous_stab
            same[word] = (count + 1, stab, first)
        else:
            first = index
            same[word] = (1, stab, first)
        row_classes_digest.update(ROW_INDEX.pack(first))
        if index < 9 or index % 10007 == 0:
            member_perms = tuple(PERMS[(index + i * (index + 1)) % 6] for i in range(9))
            for blocks, _, _ in normal.actions:
                renamed = direct_move(row, blocks, member_perms)
                assert normal.full(renamed) == (word, stab)
                controls += 1

    representative_index = {first: word for word, (_, _, first) in classes[True].items()}
    rows = recorded_rows(data) if recorded else ROW.iter_unpack(data)
    reps = []
    for index, row in enumerate(rows):
        if limit is not None and index >= limit:
            break
        if index in representative_index:
            word = representative_index[index]
            count, stab, _ = classes[True][word]
            reps.append({"row_index": index, "cover_masks": row, "multiplicity": count,
                         "stabilizer_size": stab})
    assert len(reps) == len(classes[True])
    class_info = sorted((first, count, stab)
                        for same in classes.values() for count, stab, first in same.values())
    class_info_digest = sha256(b"".join(CLASS_INFO.pack(*info) for info in class_info)).hexdigest()

    summary = {
        "source_sha256": sha256(data).hexdigest(),
        "source_rows_checked": seen_count,
        "source_prefix_limit": limit,
        "middle_triples": TRIPLES,
        "middle_block_automorphisms": [blocks for blocks, _, _ in normal.actions],
        "reading_preserving_group_size_on_fixed_middle": group_size,
        "renaming_controls_passed": controls,
        "ordered_row_class_first_index_sha256": row_classes_digest.hexdigest(),
        "class_first_index_row_count_stabilizer_sha256": class_info_digest,
        "surviving_c3": representative_summary(classes[True], group_size),
        "failing_c3": representative_summary(classes[False], group_size),
    }
    return summary, reps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "enumerate_rows.bin")
    parser.add_argument("--recorded-survivors", action="store_true")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--representatives", type=Path, required=True)
    args = parser.parse_args()
    source = args.input.read_bytes()
    summary, reps = run(source, recorded=args.recorded_survivors, limit=args.limit)
    args.output.write_text(json.dumps(summary, indent=2) + "\n")
    args.representatives.write_text(json.dumps({"middle_triples": TRIPLES, "representatives": reps},
                                               separators=(",", ":")) + "\n")
    print(f'{summary["source_rows_checked"]} rows; '
          f'{summary["surviving_c3"]["distinct_carriers"]} passing classes; '
          f'{summary["failing_c3"]["distinct_carriers"]} failing classes')


if __name__ == "__main__":
    main()
