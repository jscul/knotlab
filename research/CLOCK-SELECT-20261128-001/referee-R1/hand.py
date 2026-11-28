"""Check the hand arguments on literal choices, arbitrary knot subsets and named fixtures."""

from collections import Counter, defaultdict
from itertools import combinations, islice, permutations, product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1] / "FORBID-EDITS-20261126-001"


def pair(x, y):
    return (x, y) if x < y else (y, x)


def holder_lists(knots):
    occurrences = defaultdict(list)
    for holder, knot in enumerate(knots):
        assert len(knot) == len(set(knot))
        for d in knot:
            occurrences[d].append(holder)
    return occurrences


def start_holding(n, meetings, loose_counts):
    knots = [[] for _ in range(n)]
    for d, (u, v) in enumerate(meetings):
        knots[u].append(d)
        knots[v].append(d)
    d = len(meetings)
    for u, count in enumerate(loose_counts):
        for _ in range(count):
            knots[u].append(d)
            d += 1
    return tuple(map(tuple, knots))


def add_closing_knot(start):
    loose = tuple(d for d, owners in holder_lists(start).items() if len(owners) == 1)
    return start + (loose,)


def complete_cells(knots):
    holders = holder_lists(knots)
    assert all(len(owners) == 2 for owners in holders.values())
    masks = {d: sum(1 << k for k in owners) for d, owners in holders.items()}
    return {(a, b): masks[a] | masks[b] for a, b in combinations(sorted(masks), 2)
            if masks[a] & masks[b] == 0}


def count_at_knot_pairs(knots, selected):
    """Multiply the two checks literally, counting each failing constituent pair."""
    return {(u, v): sum(pair(x, y) in selected for x in knots[u] for y in knots[v])
            for u, v in combinations(range(len(knots)), 2)}


def word_cost(knots, selected, order):
    """Cancel both occurrences of each distinction in the concatenated list."""
    word = [d for k in order for d in knots[k]]
    interchanges = 0
    while word:
        first = word.pop(0)
        second_position = word.index(first)
        interchanges += sum(pair(first, d) in selected for d in word[:second_position])
        word.pop(second_position)
    return interchanges % 2


def whole_choice_masks(cells, selected, n):
    """Examine every knot subset as a possible source of exactly the selected cells."""
    mandatory = 0
    for cell in selected:
        mandatory |= cells[cell]
    extra = {holders for cell, holders in cells.items() if cell not in selected}
    return [mask for mask in range(1 << n) if mask & mandatory == mandatory
            and all(mask & holders != holders for holders in extra)]


def read_round_one(knots):
    n = len(knots) - 1
    holders = holder_lists(knots)
    cells = complete_cells(knots)
    selected = {cell for cell, mask in cells.items() if mask >> n}
    old = set(cells) - selected
    closing = set(knots[n])
    assert all(len(owners) == 2 for owners in holders.values())
    parents = {p for p in range(n) if set(knots[p]) & closing}
    assert len(parents) == len(closing)
    meetings = Counter(tuple(owners) for d, owners in holders.items() if d not in closing)
    degrees = [sum(m for owners, m in meetings.items() if u in owners) for u in range(n)]
    start = holder_lists(knots[:-1])
    old_meetings = [d for d in sorted(start) if len(start[d]) == 2]
    assert old == {(a, b) for a, b in combinations(old_meetings, 2) if set(start[a]).isdisjoint(start[b])}
    direct = count_at_knot_pairs(knots, selected)
    predicted = {}
    for u in range(n):
        predicted[u, n] = sum(degrees[u] - meetings[pair(u, p)] for p in parents if p != u)
    for u, v in combinations(range(n), 2):
        shared = meetings[u, v]
        predicted[u, v] = ((degrees[v] - shared) * (u in parents) +
                           (degrees[u] - shared) * (v in parents))
    assert direct == predicted
    all_counts = count_at_knot_pairs(knots, set(cells))
    old_counts = count_at_knot_pairs(knots, old)
    assert all(all_counts[p] == count + old_counts[p] for p, count in direct.items())
    orders = tuple(range(n + 1))
    cost = word_cost(knots, selected, orders)
    assert cost == (word_cost(knots, set(cells), orders) ^ word_cost(knots, old, orders))
    odd_counts = {k: total for k, total in direct.items() if total % 2}
    masks = whole_choice_masks(cells, selected, n + 1)
    if len(parents) >= 2:
        assert bool(masks) == (not old)
    else:
        p, = parents
        internal = {p} | {u for meeting in meetings if p not in meeting for u in meeting}
        inside = sum(1 << u for u in internal)
        unavoidable_old = {cell for cell in old if cells[cell] & inside == cells[cell]}
        assert bool(masks) == (not unavoidable_old)
        if all(degrees[u] > meetings[pair(p, u)] for u in range(n) if u != p):
            assert bool(masks) == (not old)
        if not odd_counts:
            assert cost == 0
    if len(parents) == n:
        common = len({d % 2 for d in degrees}) == 1
        assert (not odd_counts) == (common and (degrees[0] % 2 == 0 or n % 2 == 0))
        if not odd_counts:
            expected = sum(meetings.values()) + (degrees[0] % 2) * (n * (n - 1) // 2)
            assert cost == expected % 2
    return cells, selected, old, masks, odd_counts, cost


def read_decisions(stages):
    """Visit the actual decision round of each pair, including ineligible decisions."""
    seen = set()
    eligible = set()
    last_birth = None
    by_round = {}
    for r, knots in enumerate(stages):
        owners = holder_lists(knots)
        fresh = set(owners) - seen
        if fresh:
            last_birth = r
        decided = set()
        for a in fresh:
            for b in owners:
                if a == b or set(owners[a]) & set(owners[b]):
                    continue
                if len(owners[a]) == 2 or len(owners[b]) == 2:
                    decided.add(pair(a, b))
        by_round[r] = decided
        eligible.update(decided)
        seen.update(fresh)
    assert last_birth == len(stages) - 2
    assert not by_round[len(stages) - 1]
    old = holder_lists(stages[-2])
    new = holder_lists(stages[-1])
    assert set(old) == set(new) and all(len(owners) == 2 for owners in new.values())
    now_complete = {d for d in old if len(old[d]) == 1}
    selected = {cell for cell in eligible if now_complete.intersection(cell)}
    last = by_round[last_birth]
    if len(stages) == 2:
        assert last == set(complete_cells(stages[-1]))
        assert selected == read_round_one(stages[-1])[1]
    else:
        assert selected == last
    return {"round": len(stages) - 1, "last birth round": last_birth,
            "eligible pairs": len(eligible), "last-decision pairs": len(last),
            "closing pairs": len(selected)}


def grow(start, grow_once):
    stages = [start]
    while any(len(s) == 1 for s in holder_lists(stages[-1]).values()):
        assert len(stages) <= 4
        next_stage, status, _ = grow_once(stages[-1], "parity", "ordinary")
        assert status == "funded"
        stages.append(tuple(map(tuple, next_stage)))
    return stages


def qualifying_sets(knots, cells):
    counts = Counter()
    for mask in range(1 << len(knots)):
        choice = {cell for cell, owners in cells.items() if mask & owners == owners}
        if choice and all(c % 2 == 0 for c in count_at_knot_pairs(knots, choice).values()):
            counts[word_cost(knots, choice, range(len(knots)))] += 1
    return {"even": counts[0], "odd": counts[1]}


def describe(knots, exhaust_orders=False):
    cells, selected, old, masks, odd, cost = read_round_one(knots)
    base = tuple(range(len(knots)))
    orders = permutations(base) if exhaust_orders else [base, base[::-1], base[::2] + base[1::2]]
    costs = Counter(word_cost(knots, selected, order) for order in orders)
    if not odd:
        assert set(costs) == {cost}
    elif exhaust_orders:
        assert set(costs) == {0, 1}
    return {"start meetings": sum(len(s) == 2 for s in holder_lists(knots[:-1]).values()),
            "closing parents": sorted({u for u in base[:-1] if set(knots[u]) & set(knots[-1])}),
            "start whole-choice pairs": len(old), "whole-closure pairs": len(cells),
            "closing pairs": len(selected), "whole-choice rosters equal to K": len(masks),
            "odd counts": [[*p, c] for p, c in sorted(odd.items())],
            "commutes": not odd, "sign": None if odd else cost,
            "word costs by order": {"even": costs[0], "odd": costs[1]},
            "whole-choice sets": qualifying_sets(knots, cells)}


def abstract_checks(n, largest_multiplicity, limit=None):
    """All labelled meetings in the stated range, including empty and disconnected holdings."""
    possible = list(combinations(range(n), 2))
    choices = product(range(largest_multiplicity + 1), repeat=len(possible))
    parent_sets = [p for size in range(1, n + 1) for p in combinations(range(n), size)]
    totals = Counter()
    for multiplicities in islice(choices, limit):
        meetings = [meeting for meeting, m in zip(possible, multiplicities) for _ in range(m)]
        for parents in parent_sets:
            start = start_holding(n, meetings, [int(u in parents) for u in range(n)])
            _, selected, old, masks, odd, _ = read_round_one(add_closing_knot(start))
            totals["parent choices"] += 1
            totals["one parent"] += len(parents) == 1
            totals["K has a whole-choice roster"] += bool(masks)
            totals["whole-choice roster despite disjoint start meetings"] += bool(masks and old)
            totals["empty K"] += not selected
            totals["rosters equal to a nonempty noncommuting K"] += bool(masks and selected and odd)
            totals["all parents"] += len(parents) == n
            totals["all parents with a commuting K"] += len(parents) == n and not odd
    return dict(totals)


def parity_projection_at(start, distinction):
    holders = holder_lists(start)
    assert set(holders) == set(range(len(holders)))
    masks = [sum(1 << d for d in knot) for knot in start]
    states = [word for word in range(1 << len(holders))
              if all((word & mask).bit_count() % 2 == 0 for mask in masks)]
    return {"allowed states": len(states), "loose distinction values":
            sorted({(word >> distinction) & 1 for word in states})}


def main():
    sys.path.insert(0, str(ARCHIVE))
    from forbid import grown

    starts = json.loads((ARCHIVE / "starts.json").read_text())
    out = {"abstract checks": {}, "census fixtures": {}, "hand-built rings": {},
           "all-odd controls under ordinary growth": {}}
    for i in (17, 22, 61, 2422, 5088):
        n, mult, loose = starts[i]
        meetings = [(a, b) for a, b, count in mult for _ in range(count)]
        stages = grow(start_holding(n, meetings, loose), grown)
        detail = {"start": starts[i], "decisions": read_decisions(stages)}
        if len(stages) == 2:
            detail["round-one check"] = describe(stages[-1], exhaust_orders=True)
        out["census fixtures"][str(i)] = detail
    at_17 = out["census fixtures"]["17"]["round-one check"]
    assert (at_17["closing pairs"], at_17["sign"]) == (3, 1)
    three_knots = start_holding(3, list(combinations(range(3), 2)), [1, 1, 1])
    four_knots = add_closing_knot(three_knots)
    reader_pairs = read_round_one(four_knots)[1]
    assert all(len(set(knot).intersection(reader)) == 1 for reader in reader_pairs for knot in four_knots)
    assert len({d for reader in reader_pairs for d in reader}) == 2 * len(reader_pairs)
    at_17["three readers, one distinction of each at every knot"] = sorted(reader_pairs)
    at_22 = out["census fixtures"]["22"]["round-one check"]
    assert at_22["start whole-choice pairs"] == 0 and len(at_22["odd counts"]) == 4
    at_5088 = out["census fixtures"]["5088"]["round-one check"]
    assert at_5088["closing pairs"] == 13
    assert at_5088["odd counts"] == [[1, 4, 3], [1, 5, 7], [2, 3, 3], [2, 5, 7], [3, 5, 3], [4, 5, 3]]
    assert at_5088["whole-choice sets"] == {"even": 0, "odd": 0}

    for n in range(3, 9):
        meetings = [(j, (j + 1) % n) for j in range(n)]
        start = start_holding(n, meetings, [1] * n)
        result = describe(add_closing_knot(start))
        assert (result["closing pairs"], result["sign"]) == (n * (n - 2), n % 2)
        out["hand-built rings"][str(n)] = result
    assert out["hand-built rings"]["5"]["whole-choice sets"] == {"even": 0, "odd": 0}

    ring = [(j, (j + 1) % 5) for j in range(5)]
    controls = {"six mutually meeting start knots": list(combinations(range(6), 2)),
                "ring of five and one start knot meeting all five": ring + [(j, 5) for j in range(5)]}
    for label, meetings in controls.items():
        stages = grow(start_holding(6, meetings, [1] * 6), grown)
        assert len(stages) == 2
        detail = describe(stages[-1], exhaust_orders=True)
        assert detail["commutes"] and detail["sign"] != len(meetings) % 2
        detail["decisions"] = read_decisions(stages)
        out["all-odd controls under ordinary growth"][label] = detail

    census_unary = Counter()
    for n, mult, loose in starts:
        if sum(loose) != 1:
            continue
        meetings = [(a, b) for a, b, count in mult for _ in range(count)]
        start = start_holding(n, meetings, loose)
        assert all(len(knot) >= 3 for knot in start) and max(count for _, _, count in mult) <= 2
        _, selected, old, masks, odd, _ = read_round_one(add_closing_knot(start))
        assert selected and bool(masks) == (not old)
        census_unary["census starts with one loose distinction"] += 1
        census_unary["has two disjoint start meetings"] += bool(old)
        census_unary["K has a whole-choice roster"] += bool(masks)
        census_unary["K has a nonempty commuting whole-choice roster"] += bool(masks and not odd)
    out["one-parent census check from the start roster"] = dict(census_unary)

    meetings = [(0, 1)] * 3 + [(0, 2)] + [(2, 3)] * 4
    unary = start_holding(4, meetings, [1, 0, 0, 0])
    stages = grow(unary, grown)
    assert len(stages) == 2
    boundary = describe(stages[-1], exhaust_orders=True)
    assert boundary["start whole-choice pairs"] == 12 and boundary["closing pairs"] == 4
    assert boundary["commutes"] and boundary["sign"] == 0
    masks = read_round_one(stages[-1])[3]
    assert masks == [sum(1 << u for u in (0, 2, 3, 4))]
    boundary["realizing subset"] = [0, 2, 3, 4]
    boundary["start projection"] = parity_projection_at(unary, len(meetings))
    assert boundary["start projection"]["loose distinction values"] == [0]
    out["one-parent counterexample under ordinary growth with larger multiplicities"] = boundary

    empty_start = start_holding(3, [(0, 1)] * 3 + [(0, 2)] * 3, [1, 0, 0])
    empty_stages = grow(empty_start, grown)
    assert len(empty_stages) == 2
    empty = describe(empty_stages[-1], exhaust_orders=True)
    assert empty["closing pairs"] == 0 and empty["word costs by order"] == {"even": 24, "odd": 0}
    assert empty["whole-choice sets"] == {"even": 0, "odd": 0}
    out["empty choice under ordinary growth with tripled meetings"] = empty
    for n, m in ((3, 2), (4, 2), (5, 1)):
        out["abstract checks"][f"{n} start knots, multiplicities 0 to {m}"] = abstract_checks(n, m)
    (HERE / "hand.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
