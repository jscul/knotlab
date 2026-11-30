"""Recount closed six-knot classes, all strict partitions, and earlier covers."""

import argparse
from collections import Counter
from itertools import combinations, combinations_with_replacement, islice, permutations, product
import json
from math import factorial, prod
from pathlib import Path
import resource
from time import perf_counter


HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "out" / "strict_closed.json"
EARLIER = HERE.parent.parent / "ONE-RULE-20261130-001" / "referee-R1" / "local_strict.json"
BLOCKS = ((0, 1, 2), (3, 4, 5), (6, 7, 8))
STOCK_TAKE = tuple(
    (i, 3 + i, 6 + (i + offset) % 3) for offset in (0, 1) for i in range(3)
)
BUILT_START = ((0, 1, 2), (0, 1, 3), (3, 6, 7), (4, 6, 8), (5, 7, 8))
BUILT = BUILT_START + ((2, 4, 5),)
NAE_WORDS = {1, 2, 3, 4, 5, 6}
S1 = "S1 stock-take system"
S2 = "S2 closed six-knot classes"
S4 = "built, (2,4,5) as a birth"


def named_meetings(size):
    """Spend the three holdings of each knot in order, on later knots."""
    def assign(knot, remaining, pairs):
        if knot == size:
            yield pairs
            return
        later = [other for other in range(knot + 1, size) if remaining[other]]
        for others in combinations_with_replacement(later, remaining[knot]):
            used = Counter(others)
            if any(count > min(2, remaining[other]) for other, count in used.items()):
                continue
            rest = list(remaining)
            for other, count in used.items():
                rest[other] -= count
            yield from assign(knot + 1, rest, pairs + tuple((knot, other) for other in others))

    yield from assign(0, [3] * size, ())


def supports(pairs, size):
    return tuple(tuple(i for i, held_by in enumerate(pairs) if knot in held_by)
                 for knot in range(size))


def meetings(system):
    names = sorted(set().union(*map(set, system)))
    result = [tuple(i for i, knot in enumerate(system) if name in knot) for name in names]
    assert all(len(held_by) == 2 for held_by in result)
    return tuple(sorted(result))


def connected(pairs, size):
    reached = {0}
    for _ in range(size - 1):
        for a, b in pairs:
            if a in reached or b in reached:
                reached.update((a, b))
    return len(reached) == size


def relabellings(pairs, size):
    return {tuple(sorted(tuple(sorted((labels[a], labels[b]))) for a, b in pairs))
            for labels in permutations(range(size))}


def classes(size, limit=None):
    classified = {}
    representatives = []
    scanned = 0
    connected_count = 0
    for pairs in named_meetings(size):
        scanned += 1
        if connected(pairs, size):
            connected_count += 1
            if pairs not in classified:
                orbit = relabellings(pairs, size)
                representative = min(orbit)
                representatives.append(representative)
                classified.update(dict.fromkeys(orbit, representative))
        if scanned == limit:
            break
    if limit is None:
        assert connected_count == len(classified)
        assert scanned == connected_count
    return sorted(representatives), classified, scanned, connected_count


def mask(distinctions):
    return sum(1 << name for name in distinctions)


def partitions(names):
    if not names:
        yield ()
        return
    for two in combinations(names[1:], 2):
        block = (names[0], *two)
        remaining = tuple(name for name in names if name not in block)
        for rest in partitions(remaining):
            yield (block, *rest)


def word(state, block_masks):
    result = 0
    for block in block_masks:
        result = 2 * result + ((state & block).bit_count() >= 2)
    return result


def histogram(states, block_masks):
    counts = Counter(word(state, block_masks) for state in states)
    return {f"{value:03b}": counts[value] for value in range(8)}


def readable_at_one_knot(allowed, block, knot_masks):
    for knot in knot_masks:
        positive = {state & knot for state in allowed if (state & block).bit_count() >= 2}
        negative = {state & knot for state in allowed if (state & block).bit_count() <= 1}
        if positive.isdisjoint(negative):
            return True
    return False


def recount(system, start_count):
    names = tuple(sorted(set().union(*map(set, system))))
    assert names == tuple(range(9))
    knot_masks = tuple(map(mask, system))
    allowed = []
    allowed_only_after_deletion = [[] for _ in system]
    for state in range(1 << len(names)):
        violated = [i for i, knot in enumerate(knot_masks) if state & knot in (0, knot)]
        if not violated:
            allowed.append(state)
        elif len(violated) == 1:
            allowed_only_after_deletion[violated[0]].append(state)

    rows = []
    hits = []
    partition_count = 0
    for blocks in partitions(names):
        partition_count += 1
        block_masks = tuple(map(mask, blocks))
        if any((block & knot).bit_count() > 1 for block in block_masks for knot in knot_masks):
            continue
        per_word = histogram(allowed, block_masks)
        local_readings = [i for i, block in enumerate(block_masks)
                          if readable_at_one_knot(allowed, block, knot_masks)]
        observed = {int(key, 2) for key, count in per_word.items() if count}
        assert NAE_WORDS <= observed
        assert list(per_word.values()) == list(reversed(per_word.values()))
        deletions = [histogram(states, block_masks) for states in allowed_only_after_deletion]
        laws_needed = [i for i, counts in enumerate(deletions) if counts["000"] or counts["111"]]
        bound = observed == NAE_WORDS and not local_readings
        row = {"blocks": blocks, "word counts": per_word, "single-knot readings": local_readings,
               "bound": bound, "added word counts by law deletion": deletions}
        if bound:
            row["laws needed"] = laws_needed
            row["a birth needed"] = any(i >= start_count for i in laws_needed)
            hits.append({"blocks": [list(block) for block in blocks], "laws needed": laws_needed,
                         "a birth needed": row["a birth needed"]})
        rows.append(row)
    assert partition_count == 280
    return {"knots": system, "joint states tested": 1 << len(names), "allowed states": len(allowed),
            "partitions": partition_count, "strict partitions": len(rows), "strict partition rows": rows,
            "distinctions": len(names), "strict bound triples": len(hits),
            "with every law needed": sum(len(hit["laws needed"]) == len(system) for hit in hits),
            "with a birth needed": sum(hit["a birth needed"] for hit in hits), "examples": hits[:2]}


def compare_row(recounted, raw):
    for key in ("distinctions", "strict bound triples", "with every law needed",
                "with a birth needed", "examples"):
        assert recounted[key] == raw[key], (key, recounted[key], raw[key])


def prior_covers(classified, limit):
    named_supports = list(product(*BLOCKS))
    fixed_words = [mask(name for name in names if name is not None)
                   for names in product(*[(None, *block) for block in BLOCKS])]
    support_masks = {support: mask(support) for support in named_supports}
    violates = {support: sum(1 << i for i, state in enumerate(fixed_words) if state & bits in (0, bits))
                for support, bits in support_masks.items()}
    families, covering, minimal, six_split = Counter(), Counter(), Counter(), Counter()
    examples = {}
    considered = 0
    for size in range(1, 7):
        for system in islice(combinations(named_supports, size), limit):
            considered += 1
            used = 0
            twice = 0
            for support in system:
                support_mask = support_masks[support]
                if twice & support_mask:
                    break
                twice |= used & support_mask
                used |= support_mask
            else:
                families[size] += 1
                word_coverage = [0] * len(fixed_words)
                for support in system:
                    forbidden = violates[support]
                    union = forbidden
                    while union:
                        bit = union & -union
                        index = bit.bit_length() - 1
                        word_coverage[index] += 1
                        union ^= bit
                if 0 in word_coverage:
                    continue
                covering[size] += 1
                singly_covered = sum(1 << i for i, count in enumerate(word_coverage) if count == 1)
                if any(not violates[support] & singly_covered for support in system):
                    continue
                loose = (used ^ twice).bit_count()
                key = f"{size} laws, {loose} loose read distinctions"
                minimal[key] += 1
                examples.setdefault(key, [list(support) for support in system])
                if size == 6:
                    pairs = meetings(system)
                    assert connected(pairs, size)
                    representative = classified.get(pairs)
                    if representative is None and limit is not None:
                        representative = min(relabellings(pairs, size))
                    six_split[representative] += 1
    if limit is None:
        raw = json.loads(EARLIER.read_text())
        assert raw["first_law_choices_examined"] == len(named_supports)
        assert raw["families_by_size"] == {str(key): count for key, count in families.items()}
        assert raw["bound_by_size"] == {str(key): count for key, count in covering.items()}
        assert raw["minimal_by_size_and_loose_count"] == minimal
        assert raw["first_minimal_examples"] == examples
        assert raw["all_000_reading_states"] == len(fixed_words)
    return {"candidate sets examined": considered, "families by size": families,
            "covers by size": covering, "minimal covers by size and loose count": minimal,
            "first minimal examples": examples,
            "six-law split": [{"pairs sharing distinctions": representative, "covers": count}
                              for representative, count in sorted(six_split.items())]}


def take_three_from_different_blocks(pairs, blocks):
    return sum(len(set().union(*(set(pairs[name]) for name in selected))) == 6
               for selected in product(*blocks))


def s4_precursors():
    paired = set(BUILT[0]) & set(BUILT[1])
    assert len(paired) == 2
    pairs = meetings(BUILT)
    automorphisms = [labels for labels in permutations(range(len(BUILT)))
                     if tuple(sorted(tuple(sorted((labels[a], labels[b]))) for a, b in pairs)) == pairs]
    assert {labels[2] for labels in automorphisms} == {2, 5}
    assert {labels[3] for labels in automorphisms} == {3, 4}
    rows = []
    for index, birth in enumerate(BUILT[2:], start=2):
        start = BUILT[:index] + BUILT[index + 1:]
        parents = [[i for i, knot in enumerate(start) if name in knot] for name in birth]
        assert all(len(holders) == 1 for holders in parents)
        assert len({holders[0] for holders in parents}) == 3
        parent_ids = [holders[0] for holders in parents]
        start_counts = recount(start, len(start))
        restored_counts = recount(start + (birth,), len(start))
        rows.append({"closing birth": birth, "parents supplying each distinction": [start[i] for i in parent_ids],
                     "parents in the pair sharing two distinctions": sum(i in (0, 1) for i in parent_ids),
                     "start": start_counts, "after restoring": restored_counts})
    assert len({row["parents in the pair sharing two distinctions"] for row in rows}) == 2
    return rows


def run(pilot):
    started = perf_counter()
    small, _, small_scanned, _ = classes(4)
    assert len(small) == 2
    representatives, classified, scanned, connected_count = classes(6, 12 if pilot else None)
    classes_elapsed = perf_counter() - started
    raw = json.loads(RAW.read_text())
    s1 = recount(STOCK_TAKE, len(STOCK_TAKE))
    s4 = recount(BUILT, len(BUILT_START))
    precursor = recount(BUILT_START, len(BUILT_START))
    compare_row(s1, raw[S1])
    compare_row(s4, raw["S4 the ingredient"][S4])
    raw_s2_rows = raw[S2]["rows"]
    if pilot:
        raw_s2_rows = raw_s2_rows[:1]
    by_rep = {}
    for row in raw_s2_rows:
        pairs = tuple(tuple(pair) for pair in row["links"])
        assert row["parallel pairs"] == sum(count == 2 for count in Counter(pairs).values())
        observed = recount(supports(pairs, 6), 6)
        compare_row(observed, row)
        representative = min(relabellings(pairs, 6))
        assert representative not in by_rep
        by_rep[representative] = observed
    s2 = []
    for pairs in representatives:
        observed = recount(supports(pairs, 6), 6)
        transitive_forms = sum(rep == pairs for rep in classified.values())
        holding_symmetries = prod(factorial(count) for count in Counter(pairs).values())
        full_symmetries = factorial(6) // transitive_forms * holding_symmetries
        observed.update({"pairs sharing distinctions": pairs,
                         "pairs of knots sharing two distinctions": sum(count == 2 for count in Counter(pairs).values()),
                         "knot labellings": transitive_forms,
                         "knot and distinction automorphisms": full_symmetries,
                         "covers predicted by labelling bound partitions":
                             observed["strict bound triples"] * factorial(3)**4 // full_symmetries})
        for partition in observed["strict partition rows"]:
            assert partition["word counts"]["000"] == take_three_from_different_blocks(pairs, partition["blocks"])
            assert not partition["single-knot readings"]
        s2.append(observed)
        if not pilot:
            for key in ("allowed states", "strict partitions", "strict bound triples", "with every law needed"):
                assert observed[key] == by_rep[pairs][key]
    if not pilot:
        assert set(representatives) == set(by_rep)
        assert len(representatives) == raw[S2]["classes"]
        assert sum(bool(row["strict bound triples"]) for row in s2) == raw[S2]["with a strict bound triple"]
        assert sum(bool(row["with every law needed"]) for row in s2) == raw[S2]["with every law needed"]
    alternate = [] if pilot else s4_precursors()
    partitions_elapsed = perf_counter() - started - classes_elapsed
    earlier = prior_covers(classified, limit=1500 if pilot else None)
    if not pilot:
        assert {row["pairs sharing distinctions"]: row["covers"] for row in earlier["six-law split"]} == {
            row["pairs sharing distinctions"]: row["covers predicted by labelling bound partitions"]
            for row in s2 if row["strict bound triples"]
        }
    wall_seconds = perf_counter() - started
    return {"pilot": pilot, "four-knot named patterns examined": small_scanned,
            "four-knot closed class witnesses": [supports(pairs, 4) for pairs in small],
            "six-knot named patterns examined": scanned, "six-knot named connected patterns": connected_count,
            "S1 stock-take system": s1, "S2 closed six-knot classes": s2,
            "S4 five-knot start": precursor, "S4 built control": s4,
            "other omissions and restorations of the one-pair class": alternate,
            "earlier fixed-family recount": earlier, "class enumeration seconds": round(classes_elapsed, 5),
            "partition recount seconds": round(partitions_elapsed, 5),
            "earlier covers seconds": round(wall_seconds - classes_elapsed - partitions_elapsed, 5),
            "wall seconds": round(wall_seconds, 5), "maximum RSS KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = run(args.pilot)
    path = HERE / ("six_pilot.json" if args.pilot else "six_counts.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(f'{path}  {result["wall seconds"]} seconds, {result["maximum RSS KiB"]} KiB')


if __name__ == "__main__":
    main()
