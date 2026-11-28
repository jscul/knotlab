"""Replay ordinary parity growth and read each closure under the four readings.

The five-knot starts are connected and give each distinction one or two holders.
This module uses only the standard library and takes the holds from its caller.
"""

from collections import Counter, defaultdict
from itertools import combinations


def _holders(knots):
    holders = defaultdict(list)
    for knot, distinctions in enumerate(knots):
        for distinction in distinctions:
            holders[distinction].append(knot)
    return holders


def _members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def _groups(meetings, live):
    """Extend maximal pair-compatible sets, then apply the common-knot veto."""
    candidate_pairs = [pair for pair in combinations(live, 2)
                       if meetings[pair[0]] & meetings[pair[1]]]
    compatible = defaultdict(int)
    for first, second in candidate_pairs:
        compatible[first] |= 1 << second
        compatible[second] |= 1 << first

    # At each step every compatible set including the next knot extends an
    # intersection with a maximal compatible set of the knots seen so far.
    maximal = {0}
    for knot in live:
        if not compatible[knot]:
            continue
        intersections = {group & compatible[knot] for group in maximal}
        extensions = []
        for group in sorted(intersections, key=int.bit_count, reverse=True):
            if not any(group & other == group for other in extensions):
                extensions.append(group)
        maximal = ({group for group in maximal if group not in intersections}
                   | {group | (1 << knot) for group in extensions})

    # Losing all common knots survives supersets, so the maximal sets above
    # contain all maximal groups that pass the veto.
    large_groups = []
    covered_pairs = set()
    for mask in maximal:
        if mask.bit_count() < 3:
            continue
        group = tuple(_members(mask))
        common = meetings[group[0]]
        for knot in group[1:]:
            common &= meetings[knot]
        if not common:
            large_groups.append(group)
            covered_pairs.update(combinations(group, 2))
    return sorted(large_groups) + [pair for pair in candidate_pairs if pair not in covered_pairs]


def grow_start(start):
    """Return outcome, finished knot holdings, and the birth round of each knot."""
    knots = list(start)
    rounds = [0] * len(start)
    next_distinction = 1 + max(d for knot in start for d in knot)
    current_round = 0

    while True:
        holders = _holders(knots)
        meetings = [0] * len(knots)
        loose = defaultdict(list)
        for distinction, owners in holders.items():
            if len(owners) == 1:
                loose[owners[0]].append(distinction)
            else:
                first, second = owners
                meetings[first] |= 1 << second
                meetings[second] |= 1 << first
        if not loose:
            outcome = "grown closed" if current_round else "initially closed"
            break

        live = sorted(loose)
        groups = _groups(meetings, live)
        uses = Counter(parent for group in groups for parent in group)
        if any(uses[parent] > len(loose[parent]) for parent in live):
            outcome = "stalled"
            break
        if current_round == 4:
            outcome = "growing"
            break
        # Leftover loose distinctions each give one separate one-parent birth.
        groups += [(parent,) for parent in live for _ in range(len(loose[parent]) - uses[parent])]
        if len(knots) + len(groups) > 40:
            outcome = "cut"
            break

        rosters = {parent: iter(loose[parent]) for parent in live}
        inputs = [tuple(next(rosters[parent]) for parent in group) for group in groups]
        current_round += 1
        rounds.extend([current_round] * len(groups))
        # In a connected pattern, a sum of old parity checks supported only
        # on loose distinctions must use all old knots. A single birth takes
        # all loose distinctions, and its own check is therefore implied.
        if len(groups) == 1:
            knots.append(inputs[0])
            continue

        # The only meetings of a newborn are with its parents. Every newborn
        # is live here, since each needs at least one fresh distinction.
        newborns = range(len(knots), len(knots) + len(groups))
        meetings.extend(sum(1 << parent for parent in group) for group in groups)
        demand = Counter(knot for group in _groups(meetings, newborns) for knot in group)
        for newborn, incoming in zip(newborns, inputs, strict=True):
            fresh_count = max(demand[newborn], 3 - len(incoming), 1)
            fresh = tuple(range(next_distinction, next_distinction + fresh_count))
            knots.append(incoming + fresh)
            next_distinction += fresh_count

    return outcome, tuple(knots), tuple(rounds)


def _alternates(first, second):
    low, high = sorted(first)
    return sum(low < knot < high for knot in second) == 1


def _counts(pairs, holders):
    return Counter(tuple(sorted((a, b))) for x, y in pairs for a in holders[x] for b in holders[y])


def _read_selection(pairs, holders):
    return sum(_alternates(holders[x], holders[y]) for x, y in pairs) % 2


def _columns(holders, knot_count):
    """Return every unheld pair, its four-holder mask and its commutation/sign column."""
    cross_bits = {pair: 1 << (1 + index) for index, pair in enumerate(combinations(range(knot_count), 2))}
    columns = {}
    for x, y in combinations(sorted(holders), 2):
        first, second = holders[x], holders[y]
        roster = set(first + second)
        if len(roster) == 4:
            mask = sum(1 << knot for knot in roster)
            column = sum(cross_bits[tuple(sorted((a, b)))] for a in first for b in second)
            columns[x, y] = mask, column | _alternates(first, second)
    return columns


def _attains_odd(columns):
    """Test for a dependence of the coverage columns with odd sign."""
    basis = {}
    for column in columns:
        while column > 1 and column.bit_length() in basis:
            column ^= basis[column.bit_length()]
        if column == 1:
            return True
        if column:
            basis[column.bit_length()] = column
    return False


def _whole_choice(knot_count, columns):
    """Check every knot subset and retain inclusion minima of either sign."""
    by_support = defaultdict(int)
    for support, column in columns.values():
        by_support[support] ^= column
    if not by_support:
        return "none", 0

    active_knots = 0
    for support in by_support:
        active_knots |= support
    # Knots in no unheld pair can be inserted in any qualifying subset.
    # They never occur in an inclusion minimum.
    multiplier = 1 << (knot_count - active_knots.bit_count())
    minima = []
    count = 0
    odd_minimal = odd_nonminimal = False
    subset = 0
    while True:
        signature = 0
        has_pair = False
        for support, column in by_support.items():
            if support & subset == support:
                has_pair = True
                signature ^= column
        if has_pair and signature in (0, 1):
            count += 1
            if any(subset & minimal == minimal for minimal in minima):
                odd_nonminimal |= bool(signature)
            else:
                minima.append(subset)
                odd_minimal |= bool(signature)
        if subset == active_knots:
            break
        subset = (subset - active_knots) & active_knots

    category = "none"
    if odd_minimal:
        category = "odd minimal"
    elif odd_nonminimal:
        category = "odd nonminimal only"
    return category, count * multiplier


def _commuting_sign(pairs, holders):
    odd_counts = sum(amount % 2 for amount in _counts(pairs, holders).values())
    return odd_counts, _read_selection(pairs, holders) if not odd_counts else None


def _check_adjacent_orders(pairs, holders, knot_count, sign):
    for first in range(knot_count - 1):
        order = list(range(knot_count))
        order[first], order[first + 1] = order[first + 1], order[first]
        moved = {d: tuple(order[k] for k in pair) for d, pair in holders.items()}
        if _read_selection(pairs, moved) != sign:
            return False
    return True


def _check_clock_formulas(holders, parents, selections, n0, commutes, sign):
    start_meetings = Counter((a, b) for a, b in holders.values() if b < n0)
    degrees = Counter(knot for pair in start_meetings for knot in pair
                      for _ in range(start_meetings[pair]))
    direct = _counts(selections, holders)
    expected = Counter()
    for p in parents:
        for u in range(n0):
            if u != p:
                pair = tuple(sorted((p, u)))
                contribution = degrees[u] - start_meetings[pair]
                expected[pair] += contribution
                expected[u, n0] += contribution
    results = {"item 3 agrees": direct == expected, "newborn meets every start knot": len(parents) == n0}
    if len(parents) == n0:
        parities = {degrees[u] % 2 for u in range(n0)}
        predicted_commutes = parities == {0} or (parities == {1} and n0 % 2 == 0)
        results["item 4 commuting condition agrees"] = commutes == predicted_commutes
        if commutes:
            correction = n0 * (n0 - 1) // 2 if parities == {1} else 0
            results["item 4 sign agrees"] = sign == (start_meetings.total() + correction) % 2
    return results


def read_start(start):
    """Return the frozen row's readings, with parent count at round-one closures."""
    outcome, knots, knot_round = grow_start(start)
    rounds = knot_round[-1]
    row = {"outcome": outcome, "rounds": rounds}
    if outcome != "grown closed":
        return row

    holders = _holders(knots)
    columns = _columns(holders, len(knots))
    # Eligibility is decided when the second of the two distinctions first
    # exists. At that round at least one already has both its holders.
    decisions = defaultdict(list)
    for x, y in columns:
        a, b = holders[x]
        c, d = holders[y]
        decision = max(knot_round[a], knot_round[c])
        if knot_round[b] <= decision or knot_round[d] <= decision:
            decisions[decision].append((x, y))
    eligible = [pair for pairs in decisions.values() for pair in pairs]
    closing = [pair for pair in eligible if any(knot_round[holders[d][1]] == rounds for d in pair)]
    partner_reading = []
    for pairs in decisions.values():
        partners = Counter(d for pair in pairs for d in pair)
        partner_reading.extend((x, y) for x, y in pairs if partners[x] != partners[y])

    category, count = _whole_choice(len(knots), columns)
    births = knot_round.count(rounds)
    row.update({"knots": len(knots), "closing births": births,
                "attains odd": _attains_odd(columns[pair][1] for pair in eligible),
                "whole-choice category": category, "whole-choice sets": count,
                "K": {"pairs": len(closing)},
                "eligible-partner reading": {"pairs": len(partner_reading)}})
    parents = []
    if rounds == 1 and births == 1:
        parents = [a for a, b in holders.values() if b == len(start)]
        row["parents"] = len(parents)
    if closing:
        odd_counts, sign = _commuting_sign(closing, holders)
        commutes = odd_counts == 0
        row["K"].update({"commutes": commutes, "sign": sign, "pairs of knots at an odd count": odd_counts,
                         "order independent": _check_adjacent_orders(closing, holders, len(knots), sign)
                         if commutes else None})
        if parents:
            row.update(_check_clock_formulas(holders, parents, closing, len(start), commutes, sign))
    if partner_reading:
        odd_counts, sign = _commuting_sign(partner_reading, holders)
        row["eligible-partner reading"].update({"commutes": odd_counts == 0, "sign": sign})
    return row
