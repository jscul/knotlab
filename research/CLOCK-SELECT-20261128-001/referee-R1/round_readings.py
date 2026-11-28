"""Check which selections can read only dates, and which can also read pair identities.

The whole-choice referee supplies the target membership and the 106 later census
closures. At a known first-round closure A3 says exactly one knot takes every loose
distinction. The four positive examples and the date-only example are also grown
again with the archived engine. No sample growth or search for new starts is needed.
"""

from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations, permutations, product
from operator import xor
from pathlib import Path
import gzip
import json
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
PRIOR = RESEARCH / "NATIVE-CARRY-20261128-001/referee-R1"
ENGINE = RESEARCH / "FORBID-EDITS-20261126-001"
sys.path.insert(0, str(ENGINE))
import forbid


def holders(knots):
    result = defaultdict(list)
    for knot, distinctions in enumerate(knots):
        for distinction in distinctions:
            result[distinction].append(knot)
    return result


def first_round_closure(start):
    knots = forbid.supports_of(start)
    loose = tuple(sorted(d for d, owners in holders(knots).items() if len(owners) == 1))
    return (*knots, loose), (len(knots), len(knots) + 1)


def read_rounds(knots, widths):
    """Construct a pair's entry from exactly the holdings present at its decision."""
    recorded = {}
    births = {}
    completions = {}
    for round_no, width in enumerate(widths):
        held = holders(knots[:width])
        new = set(held) - set(births)
        for d in new:
            births[d] = round_no
        for d, owners in held.items():
            if len(owners) == 2:
                completions.setdefault(d, round_no)
        for x, y in combinations(sorted(held), 2):
            if x not in new and y not in new:
                continue
            if set(held[x]).isdisjoint(held[y]) and (x in completions or y in completions):
                recorded[x, y] = round_no
    assert births.keys() == completions.keys()
    return {d: (births[d], completions[d]) for d in births}, recorded


def date_classes(eligible, dates):
    """Only the unordered pair of (birth, completion) records enters this reading."""
    grouped = defaultdict(list)
    for x, y in eligible:
        grouped[tuple(sorted((dates[x], dates[y])))].append((x, y))
    return grouped


def unequal_partner_counts(eligible):
    """Use the list of eligible pairs decided together, before any later round."""
    counts = Counter((r, d) for pair, r in eligible.items() for d in pair)
    selected = {(x, y) for (x, y), r in eligible.items() if counts[r, x] != counts[r, y]}
    return selected, counts


def finished_pairs(knots):
    """Store the four check-count parities and the sign in the listed order."""
    held = holders(knots)
    assert all(len(ends) == 2 for ends in held.values())
    check_pairs = list(combinations(range(len(knots)), 2))
    bit = {pair: 1 << (i + 1) for i, pair in enumerate(check_pairs)}
    columns = {}
    support = {}
    for x, y in combinations(sorted(held), 2):
        a, b = held[x]
        c, d = held[y]
        if not set((a, b)).isdisjoint((c, d)):
            continue
        counts = sum(bit[tuple(sorted((u, v)))] for u, v in product((a, b), (c, d)))
        alternating = (a < c < b) != (a < d < b)
        columns[x, y] = counts | int(alternating)
        support[x, y] = sum(1 << k for k in (a, b, c, d))
    return columns, support


def signature(pairs, columns):
    return reduce(xor, (columns[p] for p in pairs), 0)


def all_date_selections(grouped, columns):
    """Each class either fails in full or commutes in full. Count distinct choices."""
    choices = [0]
    for pairs in grouped.values():
        column = signature(pairs, columns)
        choices += [value ^ column for value in choices]
    return choices


def word_swaps(knots, order, selected):
    """Cancel a distinction against its earlier occurrence in the product of checks."""
    word = []
    swaps = 0
    for k in order:
        for d in knots[k]:
            if d not in word:
                word.append(d)
                continue
            i = word.index(d)
            swaps += sum(tuple(sorted((d, other))) in selected for other in word[i + 1:])
            word.pop(i)
    assert not word
    return swaps


def check_pointwise_examples(start, knots, widths):
    """Verify archived growth and the exact holdings used for each positive example."""
    stage = forbid.supports_of(start)
    for before, after in zip(widths, widths[1:]):
        assert len(stage) == before
        stage, status, _ = forbid.grown(stage, "parity", "ordinary")
        assert status == "funded" and len(stage) == after
        assert [sorted(k) for k in stage] == [sorted(k) for k in knots[:after]]
    assert all(len(owners) == 2 for owners in holders(stage).values())


def check_relabelling(knots, widths, selected):
    """Reverse distinction names, within-round knot listings, and each knot's listing."""
    names = sorted(holders(knots))
    rename = dict(zip(names, reversed(names)))
    relabelled = []
    previous = 0
    for width in widths:
        for knot in reversed(knots[previous:width]):
            relabelled.append(tuple(rename[d] for d in reversed(knot)))
        previous = width
    _, eligible = read_rounds(relabelled, widths)
    rebuilt, _ = unequal_partner_counts(eligible)
    assert rebuilt == {tuple(sorted((rename[x], rename[y]))) for x, y in selected}


def check_odd_witness(knots, selected, columns, support):
    """Use integer counts, literal word cancellation and every whole-choice subset."""
    check_counts = []
    for a, b in combinations(range(len(knots)), 2):
        check_counts.append(sum(tuple(sorted((x, y))) in selected for x, y in product(knots[a], knots[b])))
    assert all(n % 2 == 0 for n in check_counts)
    swaps = Counter(word_swaps(knots, order, selected) for order in permutations(range(len(knots))))
    assert all(number % 2 == 1 for number in swaps)
    whole = Counter()
    for mask in range(1 << len(knots)):
        pairs = [p for p, owners in support.items() if owners & mask == owners]
        if pairs:
            val = signature(pairs, columns)
            if val < 2:
                whole["odd" if val else "even"] += 1
    assert not whole["odd"]
    return {
        "all check counts by value": dict(sorted(Counter(check_counts).items())),
        "all orders by literal word swaps": dict(sorted(swaps.items())),
        "knot subsets checked": 1 << len(knots),
        "nonempty commuting whole choices, even": whole["even"],
        "nonempty commuting whole choices, odd": whole["odd"],
    }


def read_target():
    starts = json.loads((ENGINE / "starts.json").read_text())
    with gzip.open(PRIOR / "population_rows.jsonl.gz", "rt") as stream:
        target = [row for row in map(json.loads, stream)
                  if row["population"] == "census starts" and row["birth choices attain odd"]
                  and not row["whole-choice sets by sign and size"]["odd"]]
    with (PRIOR / "birth_later.jsonl").open() as stream:
        later = {row["census start index"]: row for row in map(json.loads, stream)}
    assert len(later) == 106
    assert len({r["start index"] for r in target}) == len(target) == 986
    return starts, target, later


def main():
    starts, target, later = read_target()
    tallies = defaultdict(Counter)
    witnesses = []
    distinct_even = None
    for row in target:
        index, round_no = row["start index"], row["rounds"]
        if round_no == 1:
            knots, widths = first_round_closure(starts[index])
        else:
            prior = later[index]
            assert prior["any odd birth choice"] and not prior["odd whole-choice sets"]
            knots, widths = prior["finished holdings"], prior["knots by round"]
        dates, eligible = read_rounds(knots, widths)
        assert len(eligible) == row["locally decidable pairs"]
        if round_no > 1:
            assert set(eligible) == {tuple(pair) for pair in prior["birth-eligible pairs"]}
        columns, support = finished_pairs(knots)
        assert len(columns) == row["unheld pairs"] and eligible.keys() <= columns.keys()
        if round_no == 1:
            assert eligible.keys() == columns.keys()

        grouped = date_classes(eligible, dates)
        values = all_date_selections(grouped, columns)
        selected, counts = unequal_partner_counts(eligible)
        val = signature(selected, columns)
        tally = tallies[round_no]
        tally["closures"] += 1
        tally["four dates, distinct choices including empty"] += len(values)
        tally["four dates, nonempty commuting even choices"] += values.count(0) - 1
        tally["four dates, closures with a nonempty commuting even choice"] += values.count(0) > 1
        tally["four dates, odd commuting choices"] += values.count(1)
        tally["unequal partner counts, nonempty"] += bool(selected)
        tally["unequal partner counts, nonempty commuting"] += bool(selected) and val < 2
        tally["unequal partner counts, odd commuting"] += val == 1

        if index == 61:
            check_pointwise_examples(starts[index], knots, widths)
            loose_start = {d for d, when in dates.items() if when == (0, 1)}
            completed_at_close = {d for d, when in dates.items() if when[1] == round_no}
            other = {pair for pair in eligible if loose_start.intersection(pair)}
            closing = {pair for pair in eligible if completed_at_close.intersection(pair)}
            assert other and signature(other, columns) == 0 and signature(closing, columns) >= 2
            distinct_even = {
                "census start index": index,
                "start": "Four knots. One meets each of the other three, which each have two loose distinctions.",
                "knots by round": widths,
                "eligible pairs by unordered date class": [
                    {"dates": key, "pairs": len(pairs)} for key, pairs in sorted(grouped.items())
                ],
                "eligible pairs involving a distinction loose at the start": len(other),
                "its check counts of odd parity": (signature(other, columns) >> 1).bit_count(),
                "its sign": "even",
                "closing knot's pairs": len(closing),
                "closing knot's check counts of odd parity": (signature(closing, columns) >> 1).bit_count(),
            }
        if val == 1:
            check_pointwise_examples(starts[index], knots, widths)
            check_relabelling(knots, widths, selected)
            witness = {
                "census start index": index,
                "knots by round": widths,
                "eligible pairs": len(eligible),
                "pairs selected by unequal partner counts": len(selected),
                **check_odd_witness(knots, selected, columns, support),
            }
            if index == 5088:
                closing = {p for p in eligible if any(dates[d][1] == round_no for d in p)}
                witness.update({
                    "start": "One knot meets four others in a chain, with a loose distinction at that knot and each chain end.",
                    "finished holdings": knots,
                    "per-round eligible partner counts": [
                        [r, d, n] for (r, d), n in sorted(counts.items())
                    ],
                    "pairs selected": sorted(selected),
                    "closing knot's pairs": len(closing),
                    "closing knot's check counts of odd parity": (signature(closing, columns) >> 1).bit_count(),
                })
            witnesses.append(witness)

    assert distinct_even is not None
    return {
        "weighting": "One vote per census start whose closure admits an odd birth choice and has no odd whole-choice set. Distinct unions are counted separately within each closure.",
        "inputs": [
            "The whole-choice referee's population_rows.jsonl.gz supplies the 986 start indices.",
            "Its birth_later.jsonl supplies later holdings and widths. First-round holdings follow from the archived start and A3. The four odd examples and the first date-only example were grown again with forbid.py.",
        ],
        "four dates": "For each eligible pair use the unordered pair of its distinctions' (birth, completion) rounds. Exhaust every union of classes present at each closure, including the empty choice. This includes rules that vary by a global histogram but treat pairs with the same dates alike within a closure.",
        "why this exhausts four-date rules": "At one closure, two eligible pairs with the same input must receive the same declaration. At round one the only possible classes are two initially complete distinctions, or one initially complete and one initially loose. Their unions give the empty choice, the start knots' whole choice, the closing knot's pairs and the closure's whole choice. Some coincide when a class is empty.",
        "unequal partner counts": "In each decision round, select an eligible pair exactly when its distinctions occur in different numbers of eligible pairs decided that round. Selection uses only that round's roster, with no holder identities, knot order, future information, sign test or use of the start index.",
        "information used": "The second reading can recognize a distinction appearing in multiple eligible pairs. It uses their incidences, which the four dates of a single pair omit. The rule is chosen after the study and need not give commuting checks on other closures.",
        "relabelling": "A relabelling permutes list entries while preserving the number of occurrences of each transported distinction. The inequality therefore selects exactly the transported pairs. The four positive examples were also checked with all distinction names reversed and with the orders within every birth round and every knot reversed.",
        "scope": "The zero count for four-date readings is finite and specific to the 986 census closures. Other closed patterns and all other selection rules on the eligibility roster were not exhausted.",
        "counts by closing round": {r: dict(tallies[r]) for r in sorted(tallies)},
        "counts over all 986": {key: sum(t[key] for t in tallies.values()) for key in tallies[1]},
        "date-only commuting example distinct from the closing knot's pairs": distinct_even,
        "odd examples with unequal partner counts": witnesses,
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
