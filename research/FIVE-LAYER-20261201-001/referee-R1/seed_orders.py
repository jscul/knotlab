"""Necessary birth-order tests with the first two holders fixed in seeded blocks."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
import struct
import time

HERE = Path(__file__).resolve().parent
BLOCKS = ((0, 3, 6), (0, 4, 7), (1, 3, 7), (2, 4, 6), (0, 5, 8))
NAMES = ('t1', 't2', 't4', 't5', 't3')


@lru_cache(None)
def seed_choices(fours):
    # Assign a set of block owners independently of holder multiplicities.
    choices = []
    for dropped in product(range(3), repeat=len(fours)):
        assignments = [(b, c) for c, j in zip(fours, dropped)
                       for i, b in enumerate(BLOCKS[c]) if i != j]
        owners = dict(assignments)
        if len(owners) != len(assignments):
            continue
        if any(sum(b in owners and owners[b] != c for b in blocks) >= 2
               for c, blocks in enumerate(BLOCKS)):
            continue
        choices.append(tuple(assignments))
    return tuple(choices)


@lru_cache(None)
def read_cover(c, mask):
    blocks = BLOCKS[c]
    return tuple((3*blocks[0] + i//9, 3*blocks[1] + i//3%3, 3*blocks[2] + i%3)
                 for i in range(27) if mask & (1 << i))


class Carrier:
    def __init__(self, masks):
        self.covers = [read_cover(i, mask) for i, mask in enumerate(masks)]
        self.laws = [law for cover in self.covers for law in cover]
        self.n = len(self.laws)
        self.all_laws = (1 << self.n) - 1
        self.holders = [0] * 27
        self.local = [defaultdict(int) for _ in self.covers]
        index = 0
        for i, cover in enumerate(self.covers):
            for law in cover:
                for x in law:
                    self.holders[x] |= 1 << index
                    self.local[i][x] |= 1 << index
                index += 1

    def permits_order(self, choices, *, reserve=True, precedence=True):
        # A foreign holder of a seeded member takes it strictly after both
        # owner laws. Record the spent take even after the owners are removed.
        taken = [0] * self.n
        must_follow = [0] * self.n
        for b, c in choices:
            for x in range(3*b, 3*b+3):
                owners = self.local[c].get(x, 0)
                if not owners:
                    continue
                assert owners.bit_count() == 2
                outsiders = self.holders[x] ^ owners
                if precedence:
                    for i in indices(owners):
                        must_follow[i] |= outsiders
                if reserve:
                    for j in indices(outsiders):
                        taken[j] |= 1 << x
                        if taken[j].bit_count() > 1:
                            return False
        remaining = self.all_laws
        while remaining:
            removable = 0
            for i in indices(remaining):
                if remaining & must_follow[i]:
                    continue
                takes = taken[i]
                for x in self.laws[i]:
                    if (remaining & self.holders[x]).bit_count() > 2:
                        takes |= 1 << x
                if takes.bit_count() <= 1:
                    removable |= 1 << i
            if not removable:
                return False
            remaining ^= removable
        return True


def indices(bits):
    while bits:
        entry = bits & -bits
        yield entry.bit_length() - 1
        bits ^= entry


def archived_masks():
    raw = json.loads((HERE.parent / 'out/dfs5.json').read_text())
    for entry in raw['survivor_list']:
        yield tuple(sum(1 << (9*(a%3)+3*(b%3)+c%3) for a,b,c in entry[name])
                    for name in NAMES)


def count(rows):
    conditions = Counter()
    strata = defaultdict(Counter)
    variants = Counter()
    designations = 0
    for masks in rows:
        fours = tuple(i for i,m in enumerate(masks) if m.bit_count() == 4)
        choices = seed_choices(fours)
        counter = strata[','.join(str(i + 1) for i in fours) or 'none']
        if not choices:
            status = 'no_assignment_of_blocks'
        else:
            carrier = Carrier(masks)
            designations += len(choices)
            results = {}
            for variant, args in [('both', {}), ('precedence_only', {'reserve': False}),
                                  ('spent_takes_only', {'precedence': False})]:
                results[variant] = sum(carrier.permits_order(choice, **args) for choice in choices)
                variants[variant+'_passing_designations'] += results[variant]
                variants[variant+'_passing_rows'] += int(results[variant] > 0)
            status = 'permits_forced_order' if results['both'] else 'no_order_with_forced_takes'
        conditions[status] += 1
        counter[status] += 1
    return {'totals': dict(conditions), 'by_four_law_positions_one_based': dict(strata),
            'total_C3_passing_designations': designations, 'C2_plus': dict(variants)}


def controls():
    # Two partial cover fixtures seed different blocks of (0,3,6).
    # Its one extra law can take a member from the first, or one from both.
    four = sum(1 << i for i in (0,4,10,12))
    choices = [(0,1),(4,1),(1,2),(3,2)]
    one = Carrier((1 << 6, four, four, 0, 0))  # local (0,2,0)
    two = Carrier((1, four, four, 0, 0))        # local (0,0,0)
    result = {'one_forced_take_passes':one.permits_order(choices),
              'two_forced_takes_passes':two.permits_order(choices),
              'two_take_fixture_without_seeding_passes':two.permits_order(())}
    assert list(result.values()) == [True, False, True]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    parser.add_argument('--limit', type=int)
    parser.add_argument('--output')
    args = parser.parse_args()
    from itertools import islice
    if args.archive:
        rows = archived_masks()
    else:
        rows = struct.iter_unpack('<5I', (HERE / 'enumerate_rows.bin').read_bytes())
    start = time.monotonic()
    out = count(islice(rows, args.limit))
    out['partial_fixture_controls'] = controls()
    out['seconds'] = round(time.monotonic() - start, 3)
    out['source'] = 'deposited survivor prefix' if args.archive else 'independent complete rows after C1 and C2'
    out['choices_by_four_law_positions_one_based'] = {
        ','.join(str(i + 1) for i in fours) or 'none': len(seed_choices(fours))
        for size in range(6) for fours in combinations(range(5), size)}
    if args.output:
        (HERE / args.output).write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k:v for k,v in out.items() if k in ('totals','seconds','source')}))


if __name__ == '__main__':
    main()
