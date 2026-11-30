"""Test whether an essential part with unread distinctions can exclude equal majorities."""

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, permutations, product
import json
from pathlib import Path
import resource
from time import perf_counter


HERE = Path(__file__).resolve().parent
GROUPS = (0b000000111, 0b000111000, 0b111000000)
ALL_NAMES = (1 << 9) - 1
WORDS = tuple(sum(choice) for choice in product(*(
    (0, *(1 << i for i in range(9) if group >> i & 1)) for group in GROUPS
)))
ALL_WORDS = (1 << len(WORDS)) - 1


def indices(mask):
    while mask:
        first = mask & -mask
        yield first.bit_length() - 1
        mask ^= first


@dataclass(frozen=True)
class Part:
    positive: int
    negative: int
    doubled: int
    blocked: int

    @property
    def names(self):
        return self.positive | self.negative

    @property
    def holdings(self):
        return self.names.bit_count() + self.doubled.bit_count()

    def description(self):
        return dict(positive=list(indices(self.positive)), negative=list(indices(self.negative)),
                    occurs_twice=list(indices(self.doubled)))


@lru_cache(maxsize=None)
def possible_tree(positive, negative):
    """Necessary arity and block counts for two or more knots on alternating sides."""
    left, right = sum(positive), sum(negative)
    max_knots = left + right - 2
    for p in range(max(1, *positive), max_knots):
        for q in range(max(1, *negative), max_knots - p + 1):
            unread_per_side = p + q - 1
            if left + unread_per_side >= 3 * p and right + unread_per_side >= 3 * q:
                return True
    return False


def catalogue():
    direct, trees = [], []
    for values in product((0, 1, -1), repeat=9):
        positive = sum(1 << i for i, v in enumerate(values) if v == 1)
        negative = sum(1 << i for i, v in enumerate(values) if v == -1)
        names = positive | negative
        if not names or (names & -names) & negative:
            continue
        blocked = sum(1 << i for i, word in enumerate(WORDS)
                      if word & names in (positive, negative))
        if not blocked:
            continue
        direct_law = not negative and all((names & g).bit_count() == 1 for g in GROUPS)
        if direct_law:
            direct.append(Part(positive, negative, 0, blocked))
        # Keep the least repeat sets for this same signed constraint among trees.
        # If a larger set occurs, the search with the smaller cost still covers it.
        minimal = []
        members = tuple(indices(names))
        for more in range(len(members) + 1):
            for doubled_names in combinations(members, more):
                doubled = sum(1 << i for i in doubled_names)
                if any(old & doubled == old for old in minimal):
                    continue
                counts = [tuple((side & g).bit_count() + (doubled & side & g).bit_count()
                                for g in GROUPS) for side in (positive, negative)]
                if possible_tree(*counts):
                    minimal.append(doubled)
                    trees.append(Part(positive, negative, doubled, blocked))
    return direct, trees


def part_orbit(part, private_word):
    """Class under permutations of blocks or members preserving the word, and sign exchange."""
    by_sign = []
    for overall in (1, -1):
        blocks = []
        for g in GROUPS:
            members = []
            for i in indices(g):
                role = int(part.positive >> i & 1) - int(part.negative >> i & 1)
                count = 1 + int(part.doubled >> i & 1)
                members.append((int(private_word >> i & 1), overall * role * count))
            blocks.append(tuple(sorted(members)))
        by_sign.append(tuple(sorted(blocks)))
    return min(by_sign)


def unions(singletons):
    out = [0] * (ALL_NAMES + 1)
    for mask in range(1, len(out)):
        bit = mask & -mask
        out[mask] = out[mask ^ bit] | singletons[bit.bit_length() - 1]
    return out


class CatalogueIndex:
    def __init__(self, parts):
        self.parts = parts
        self.full = (1 << len(parts)) - 1
        first = [0] * 9
        second = [0] * 9
        self.excluding = [0] * len(WORDS)
        for i, part in enumerate(parts):
            flag = 1 << i
            for x in indices(part.names):
                first[x] |= flag
            for x in indices(part.doubled):
                second[x] |= flag
            for w in indices(part.blocked):
                self.excluding[w] |= flag
        self.any_member = unions(first)
        self.double_member = unions(second)


def prune(parts):
    """A substitute must cost no more at every distinction and exclude every word excluded before."""
    ordered = sorted(set(parts), key=lambda p: (p.holdings, -p.blocked.bit_count(), p.positive,
                                               p.negative, p.doubled))
    index = CatalogueIndex(ordered)
    keep = 0
    for i, part in enumerate(ordered):
        stronger = (keep & ~index.any_member[ALL_NAMES ^ part.names]
                    & ~index.double_member[ALL_NAMES ^ part.doubled])
        for w in indices(part.blocked):
            stronger &= index.excluding[w]
            if not stronger:
                break
        if not stronger:
            keep |= 1 << i
    return [ordered[i] for i in indices(keep)]


class Search:
    def __init__(self, others):
        self.pool = CatalogueIndex(others)
        self.visits = 0

    def remaining(self, used, full, needed):
        self.visits += 1
        if not needed:
            return ()
        pool = self.pool
        allowed = pool.full & ~pool.any_member[full] & ~pool.double_member[used]
        fewest = len(pool.parts) + 1
        choices = 0
        for w in indices(needed):
            choices_here = allowed & pool.excluding[w]
            count = choices_here.bit_count()
            if not count:
                return None
            if count < fewest:
                fewest, choices = count, choices_here
        for i in indices(choices):
            part = pool.parts[i]
            answer = self.remaining(used | part.names, full | (used & part.names) | part.doubled,
                                    needed & ~part.blocked)
            if answer is not None:
                return (part, *answer)
        return None


def tree_search(direct, trees, k, limit):
    # The private raw word has one 1 in each of its first k blocks.
    private_word = sum(1 << (3 * g) for g in range(k))
    private_bit = 1 << WORDS.index(private_word)
    others = [p for p in direct + trees if not p.blocked & private_bit]
    distinguished = [p for p in trees if p.blocked & private_bit]
    all_orbits = {}
    for p in distinguished:
        all_orbits.setdefault(part_orbit(p, private_word), p)
    representatives = sorted(all_orbits.values(), key=lambda p: (p.holdings, -p.blocked.bit_count(),
                                                                  p.positive, p.negative, p.doubled))
    active = representatives if limit is None else representatives[:limit]
    reduced = prune(others)
    search = Search(reduced)
    proofs = []
    for p in active:
        answer = search.remaining(p.names, p.doubled, ALL_WORDS ^ p.blocked)
        if answer is not None:
            proofs.append([part.description() for part in (p, *answer)])
    return dict(private_word=private_word, one_blocks=k, other_records=len(others),
                after_dominance=len(reduced), candidates=len(distinguished), orbits=len(representatives),
                orbits_searched=len(active), search_visits=search.visits, covers=proofs)


def direct_search(direct, first_laws):
    """Check every minimal cover by single laws, retaining classes by doubled knot pairs."""
    totals, bound = Counter(), Counter()
    minimal = {}

    def go(chosen, start, used, spent, covered):
        totals[len(chosen)] += 1
        if covered == ALL_WORDS:
            bound[len(chosen)] += 1
            if all(any((piece.blocked >> w) & 1 and
                       all(not (other.blocked >> w) & 1 for other in chosen if other != piece)
                       for w in range(len(WORDS))) for piece in chosen):
                doubled_pairs = sum((a.names & b.names).bit_count() == 2 for a, b in combinations(chosen, 2))
                key = (len(chosen), used.bit_count(), (used ^ spent).bit_count(), doubled_pairs)
                minimal.setdefault(key, set()).add(tuple(sorted(tuple(indices(p.names)) for p in chosen)))
        for i in range(start, len(direct)):
            p = direct[i]
            if not spent & p.names:
                go([*chosen, p], i + 1, used | p.names, spent | (used & p.names), covered | p.blocked)

    for i, p in enumerate(direct[:first_laws]):
        go([p], i + 1, p.names, 0, p.blocked)
    classes = []
    for (k, v, h, d), systems in sorted(minimal.items()):
        representative = min(systems)
        orbit = set()
        for order in permutations(range(3)):
            for members in product(permutations(range(3)), repeat=3):
                renaming = [3 * order[g] + members[g][i] for g in range(3) for i in range(3)]
                orbit.add(tuple(sorted(tuple(sorted(renaming[i] for i in law)) for law in representative)))
        classes.append(dict(knots=k, read_distinctions=v, once=h, doubled_pairs=d, count=len(systems),
                            example=representative, relabellings=len(orbit),
                            all_in_example_orbit=systems <= orbit, whole_orbit_searched=systems == orbit))
    return dict(first_laws=first_laws, visited_by_size=dict(sorted(totals.items())),
                bound_by_size=dict(sorted(bound.items())), minimal=classes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = perf_counter()
    direct, trees = catalogue()
    catalogue_seconds = perf_counter() - started
    rows = []
    for k in range(4):
        started_row = perf_counter()
        row = tree_search(direct, trees, k, 5 if args.pilot else None)
        row["seconds"] = round(perf_counter() - started_row, 6)
        rows.append(row)
        print(k, row["orbits_searched"], "/", row["orbits"], row["search_visits"],
              "covers", len(row["covers"]), row["seconds"], flush=True)
    pure = direct_search(direct, 1 if args.pilot else len(direct))
    result = dict(zero_majority_words=len(WORDS), direct_records=len(direct), tree_records=len(trees),
                  catalogue_seconds=round(catalogue_seconds, 6), trees=rows, direct=pure,
                  seconds=round(perf_counter() - started, 6),
                  maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    output = HERE / ("cover_pilot.json" if args.pilot else "cover_counts.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(output.name, result["seconds"], result["maximum_rss_kib"])


if __name__ == "__main__":
    main()
