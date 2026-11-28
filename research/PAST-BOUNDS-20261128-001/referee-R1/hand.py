"""The round-one parent argument and its exact checks.

Let h be the sole closing birth, P its k parents, m(u,v) the number of start
distinctions shared by u and v, and d(u) their total at u. A birth takes one
loose distinction from each parent. Since closure leaves none loose, these
were all the loose distinctions. K pairs h's distinction from p with every
start meeting avoiding p. Write W for all disjoint pairs of meetings within
a stated set of knots. At round one the whole closure's W partitions into
the start knots' W and K. All these pairs were eligible at birth because
at least one member was already shared.

At two parents p,q the K cross count is d(p)+d(q)-2m(p,q). At a parent p
and non-parent u it is d(u)-m(p,u). Thus commutation forces all parent
degrees to have one parity and m(p,u) to have the parity of d(u) for every
parent. In the order h, then the parents, then the non-parents, a meeting
contributes one sign change per parent strictly between its holders.

With one parent the sign count vanishes. With two, put p before q. Only
meetings from p to a non-parent contribute. Their combined parity equals
the sum of the non-parent degree parities. This is even because the total
degree is even and the two parent degrees have the same parity.

With three parents a non-parent of odd degree would meet all three parents,
which vetoes their group. All its multiplicities to parents are therefore
even. Each parent degree is even by the total-degree identity. The three
parent-pair multiplicities have one parity. Only the pair of the first and
last parent can contribute a sign change. If it is odd, the newborn and the
three parents meet once at each pair, and their whole choice closes odd.

With four parents the sole non-parent's degree has its own parity four times,
so it and all its multiplicities are even. Each parent has degree parity t.
Number the parents 0 through 3 in their part of the knot order. An internal
meeting i<j contributes j-i-1. Modulo two the total is the number of internal
meetings plus t(0+1+2+3), hence has D's parity since precisely four input
distinctions were loose. If odd, exactly three parent pairs have odd counts.
One or five such pairs on four knots would mix degree parities. The three
either join three parents mutually (degrees 0,2,2,2) or join one parent to
each of the others (1,1,1,3). In the former case the three parents with h
have odd whole choice. In the latter case all odd start meetings share one
parent, so disjoint start meetings contribute even multiplicity to every
cross count and to the sign. The entire closure's W then closes odd with K.
This excludes four-parent targets with odd K at every D.

At D=13 specifically, there are nine start meetings. The non-parent w needs
at least three places, all in doubled meetings, and cannot meet all four
parents. It therefore meets two or three parents. A parent missing w must
meet a second parent, and those two need a common parent. This gives three
mutually meeting parents. The fourth must meet one of them for its pair
with the parent missing w to have a common knot. Thus at least four parent
pairs meet. Three doubled meetings at w leave only three meetings elsewhere.
Two doubled meetings at w leave five. Five singly meeting parent pairs would
mix degree parities, so four pairs meet, with one doubled. Three of the pairs
join three parents mutually. The fourth joins the remaining parent to one of
the three. This last pair has no common parent, so both meet w. Equal parent
degree parities allow the doubled pair to be just this last pair (alpha)
or the pair of the two parents missing w (beta).

With five parents all start degrees share a parity, hence all are even.
The same ordered count is the number of start meetings, D-5, modulo two.
An odd K without an odd whole choice forbids three mutually meeting parents
all of whose meetings have odd counts, since with h their W would be odd.
On the five parents the odd meetings have even degrees, so partition into
cycles by following unused meetings until a cycle closes and removing it.
An odd number of meetings demands an odd cycle, which here must use all five.
Any further odd meeting would join three parents mutually. Thus the odd
meetings form a ring of five. The literal witness checks all 64 choices on
these parity data. Doubled meetings leave all their cross parities and signs
unchanged. At D=14 the remaining two doubled meetings must give every two
parents a common knot. Each repairs two consecutive pairs on the ring.
Another consecutive pair can gain a common knot through both new meetings
only when they share a knot. In that placement they repair all five consecutive
pairs, and the other pairs already have a common knot. Rotations give a
single start up to relabelling. At D=16 one more doubled meeting on a
previously unused pair keeps all pair tests and all parity conclusions.
"""

import json
from collections import Counter
from functools import cache, reduce
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, permutations
from operator import xor
from pathlib import Path
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
START = tuple(range(5))
NEWBORN = 5
PAIRS = tuple(combinations(START, 2))
CHECKS = tuple(combinations(range(6), 2))
POSITIONS = {pair: i for i, pair in enumerate(PAIRS)}

# At a one-birth closure, each parent has one loose distinction and all other
# start knots have none. Labels 0 through 4 name the start knots, 5 the newborn.
ALPHA = {(0, 1): 2, (0, 2): 2, (1, 2): 2, (1, 3): 1, (1, 4): 1, (3, 4): 1}
BETA = {(0, 1): 2, (0, 2): 2, (1, 2): 1, (1, 3): 1, (1, 4): 1, (3, 4): 2}
KNOWN = {(0, 1): 1, (0, 2): 1, (0, 3): 2, (0, 4): 2, (1, 3): 1, (2, 4): 1, (3, 4): 1}


class Cell(NamedTuple):
    distinctions: tuple
    holders: int
    cross: int
    cost: int


def mask(items):
    return sum(1 << i for i in items)


def labels(bits, n):
    return [i for i in range(n) if bits & (1 << i)]


def subsets(bits):
    current = bits
    while current:
        yield current
        current = (current - 1) & bits
    yield 0


def parents_of(k):
    return tuple(range(5 - k, 5))


def literal_holders(meetings, parents):
    old = [p for p in PAIRS for _ in range(meetings.get(p, 0))]
    return old + [(p, NEWBORN) for p in parents]


def cells_of(holders):
    cells = []
    for i, j in combinations(range(len(holders)), 2):
        (a, b), (u, v) = holders[i], holders[j]
        if len({a, b, u, v}) != 4:
            continue
        cross = {tuple(sorted((s, t))) for s in (a, b) for t in (u, v)}
        alternating = (a < u < b < v) or (u < a < v < b)
        cells.append(Cell((i, j), mask((a, b, u, v)),
                          mask(CHECKS.index(pair) for pair in cross), int(alternating)))
    return cells


def read(cells):
    """Return odd cross counts and alternation parity in knot order 0 through 5."""
    cross = sign = 0
    for cell in cells:
        cross ^= cell.cross
        sign ^= cell.cost
    return cross, sign


def whole_subsets(cells):
    kinds = Counter()
    odd = []
    for bits in range(64):
        whole = [c for c in cells if c.holders & bits == c.holders]
        cross, sign = read(whole)
        if not whole:
            kind = "empty"
        elif cross:
            kind = "fails commutation"
        else:
            kind = "odd" if sign else "even"
        kinds[kind] += 1
        if kind == "odd":
            odd.append(labels(bits, 6))
    return dict(kinds), odd


def neighbours(support):
    result = [set() for _ in START]
    for i, (a, b) in enumerate(PAIRS):
        if support & (1 << i):
            result[a].add(b)
            result[b].add(a)
    return result


def connected(adjacent):
    seen = {0}
    while True:
        more = seen.union(*(adjacent[i] for i in seen))
        if more == seen:
            return len(seen) == len(START)
        seen = more


def group_conditions(adjacent, parents):
    pair_test = all(adjacent[p] & adjacent[q] for p, q in combinations(parents, 2))
    veto_passes = len(parents) < 3 or not set.intersection(*(adjacent[p] for p in parents))
    return pair_test, veto_passes


def occurrence_masks(meetings):
    present = mask(i for i, p in enumerate(PAIRS) if meetings.get(p, 0))
    odd = mask(i for i, p in enumerate(PAIRS) if meetings.get(p, 0) % 2)
    return present, odd


@cache
def reduced_read(k, odd_meetings):
    """Doubled copies cancel in every cross parity and fixed-order sign.

    An odd sign certifies that at least one cell exists. This reduction by
    itself cannot count nonempty even whole choices.
    """
    parents = parents_of(k)
    meetings = {pair: 1 for i, pair in enumerate(PAIRS) if odd_meetings & (1 << i)}
    cells = cells_of(literal_holders(meetings, parents))
    closing = [c for c in cells if c.holders & (1 << NEWBORN)]
    cross, sign = read(closing)
    odd_whole = whole_subsets(cells)[1] if (cross, sign) == (0, 1) else []
    return cross, sign, odd_whole


def parity_cases():
    table = {}
    for k in range(1, 6):
        parents = parents_of(k)
        others = set(START) - set(parents)
        counts = Counter()
        for odd in range(1 << len(PAIRS)):
            adjacent = neighbours(odd)
            degree = [len(row) % 2 for row in adjacent]
            count_test = (len({degree[p] for p in parents}) == 1 and all(
                int(p in adjacent[u]) == degree[u] for p in parents for u in others
            ))
            cross, sign, whole = reduced_read(k, odd)
            assert count_test == (cross == 0)
            counts["odd-multiplicity patterns"] += 1
            if cross:
                continue
            counts["K commutes, allowing empty"] += 1
            if sign:
                counts["K odd before the veto"] += 1
            # A non-parent meeting every parent oddly forces the common-knot
            # veto. A passing parity pattern can still be vetoed after doubling.
            if k >= 3 and any(set(parents) <= adjacent[u] for u in others):
                continue
            if sign:
                counts["K odd after excluding a forced veto"] += 1
                if not whole:
                    counts["of those, without an odd whole choice"] += 1
            if k <= 2:
                assert sign == 0
            elif k == 3:
                assert all(not adjacent[p] & others for p in parents)
                meetings = [int(q in adjacent[p]) for p, q in combinations(parents, 2)]
                assert set(meetings) == {sign}
                if sign:
                    assert sorted((*parents, NEWBORN)) in whole
            elif k == 4:
                assert not adjacent[0]
                assert sign == (odd.bit_count() + k) % 2
                if sign:
                    counts_on_parents = sorted(len(adjacent[p]) for p in parents)
                    counts[str(counts_on_parents)] += 1
                    if counts_on_parents == [0, 2, 2, 2]:
                        three = [p for p in parents if adjacent[p]]
                        assert sorted((*three, NEWBORN)) in whole
                    else:
                        assert counts_on_parents == [1, 1, 1, 3]
                        assert list(range(6)) in whole
            else:
                assert degree == [0] * 5 and sign == odd.bit_count() % 2
                if sign:
                    five_ring = connected(adjacent) and all(len(row) == 2 for row in adjacent)
                    assert (not whole) == five_ring
        table[k] = dict(counts)
    return table


def five_ring_placements():
    """A five-knot ring already has five single meetings and five loose distinctions."""
    ring = {pair for pair, number in KNOWN.items() if number == 1}
    assert len(ring) == 5
    missing = sorted(set(PAIRS) - ring)
    counts = Counter()
    for doubled in combinations(missing, 2):
        meetings = dict.fromkeys(ring, 1)
        meetings.update(dict.fromkeys(doubled, 2))
        support, odd = occurrence_masks(meetings)
        pair_ok, veto_ok = group_conditions(neighbours(support), START)
        share = bool(set(doubled[0]) & set(doubled[1]))
        counts["placements of two doubled meetings"] += 1
        counts["the two doubled meetings share a knot"] += int(share)
        counts["all pairs have a common knot"] += int(pair_ok)
        assert veto_ok and pair_ok == share and reduced_read(5, odd) == (0, 1, [])
    return {
        "weighting": "One vote per pair of additional doubled meetings on the fixed labelled ring; cyclic relabelling takes any sharing placement to any other.",
        **counts,
    }


def relabellings(parents):
    transformations = []
    for image in permutations(START):
        if {image[i] for i in parents} != set(parents):
            continue
        new_bits = [1 << POSITIONS[tuple(sorted((image[a], image[b])))] for a, b in PAIRS]
        change = [0] * (1 << len(PAIRS))
        for value in range(1, len(change)):
            low = value & -value
            change[value] = change[value ^ low] | new_bits[low.bit_length() - 1]
        transformations.append(change)
    return transformations


def start_cases():
    """One representative per five-knot start, with the parent set fixed by its loose counts."""
    by_size = {d: {} for d in (13, 14)}
    four_parent = Counter()
    found = set()
    for k in range(1, 6):
        parents = parents_of(k)
        changes = relabellings(parents)
        for d in by_size:
            by_size[d][k] = Counter()
        for present in range(1 << len(PAIRS)):
            if any(t[present] < present for t in changes):
                continue
            adjacent = neighbours(present)
            if not connected(adjacent):
                continue
            symmetries = [t for t in changes if t[present] == present]
            pair_ok, veto_ok = group_conditions(adjacent, parents)
            for odd in subsets(present):
                d = k + 2 * present.bit_count() - odd.bit_count()
                if d not in by_size or any(t[odd] < odd for t in symmetries):
                    continue
                odd_degree = neighbours(odd)
                if any(2 * len(adjacent[u]) - len(odd_degree[u]) + (u in parents) < 3 for u in START):
                    continue
                cross, sign, whole = reduced_read(k, odd)
                if k == 4 and d == 13:
                    four_parent["one loose per proposed parent, none at the fifth"] += 1
                    four_parent["these passing the pair condition"] += int(pair_ok)
                    four_parent["these passing the pair condition and veto"] += int(pair_ok and veto_ok)
                    four_parent["K commutes before either group test"] += int(cross == 0)
                    if pair_ok and veto_ok and not cross:
                        four_parent["ordinary one-birth closures with commuting K"] += 1
                        found.add((present, odd))
                if not (pair_ok and veto_ok):
                    continue
                counts = by_size[d][k]
                counts["one-birth closures"] += 1
                counts["K commutes"] += int(not cross)
                counts["K odd"] += int(not cross and sign)
                counts["K odd and no odd whole choice"] += int(not cross and sign and not whole)
        if k == 4:
            expected = {
                min((t[present], t[odd]) for t in changes)
                for present, odd in (occurrence_masks(ALPHA), occurrence_masks(BETA))
            }
            assert found == expected and len(found) == 2
    return by_size, dict(four_parent)


def word_cost(supports, order, selected):
    """Cancel equal distinctions in the literal check word."""
    word = [d for knot in order for d in supports[knot]]
    cost = 0
    while word:
        first = word.pop(0)
        other = word.index(first)
        cost ^= sum(tuple(sorted((first, d))) in selected for d in word[:other]) % 2
        word.pop(other)
    return cost


def archived_growth():
    path = HERE.parents[1] / "FORBID-EDITS-20261126-001" / "forbid.py"
    spec = spec_from_file_location("permitted_growth", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.grown


def fixture(meetings, k, grow):
    parents = parents_of(k)
    present, odd_meetings = occurrence_masks(meetings)
    adjacent = neighbours(present)
    assert connected(adjacent) and all(group_conditions(adjacent, parents))
    holdings = literal_holders(meetings, parents)
    supports = tuple(tuple(i for i, holders in enumerate(holdings) if h in holders) for h in range(6))
    # Adding the start laws cancels every meeting twice and gives exactly
    # the proposed newborn's inputs. Its sole group has no following demand.
    assert reduce(xor, map(mask, supports[:5])) == mask(supports[-1])
    actual, status, births = grow(supports[:5], "parity", "ordinary")
    assert status == "funded" and len(births) == 1
    assert births[0]["parents"] == parents and births[0]["f"] == 0
    assert actual == supports

    cells = cells_of(holdings)
    closing = [c for c in cells if c.holders & (1 << NEWBORN)]
    cross, sign = read(closing)
    start_whole = [c for c in cells if not (c.holders & (1 << NEWBORN))]
    subset_counts, odd_sets = whole_subsets(cells)
    selected = {c.distinctions for c in closing}
    signs_in_orders = Counter(word_cost(supports, order, selected) for order in permutations(range(6)))
    assert (cross, sign) == (0, 1) and signs_in_orders == {1: 720}
    assert reduced_read(k, odd_meetings) == (cross, sign, odd_sets)

    def choice_value(choice):
        odd_cross, cost = read(choice)
        return {"pairs": len(choice), "odd cross pairs": odd_cross.bit_count(),
                "sign": cost if not odd_cross else None}

    return {
        "start distinctions": len(holdings),
        "start meetings [knot, knot, multiplicity]": [[a, b, m] for (a, b), m in sorted(meetings.items())],
        "parents each with one loose distinction": list(parents),
        "possible common knots for each parent pair": [
            [a, b, sorted(adjacent[a] & adjacent[b])] for a, b in combinations(parents, 2)],
        "start meeting counts by knot": [sum(u in meeting for meeting in holdings[:-k]) for u in START],
        "ordinary growth": {"round": 1, "births": len(births), "fresh distinctions": births[0]["f"],
                            "newborn parity implied by the sum of start laws": True},
        "K": choice_value(closing),
        "K integer counts [knot, knot, cross count]": [
            [a, b, sum(bool(c.cross & (1 << i)) for c in closing)] for i, (a, b) in enumerate(CHECKS)],
        "K by word cancellation in all orders": dict(signs_in_orders),
        "start whole choice": choice_value(start_whole),
        "entire closure whole choice": choice_value(cells),
        "all 64 knot subsets": subset_counts,
        "odd whole-choice subsets": odd_sets,
        "attains odd at birth": True,   # K itself, since every start meeting was already held twice.
    }


def main():
    by_size, four = start_cases()
    grow = archived_growth()
    sixteen = "16-distinction control with two new meetings between knots 1 and 2"
    fixtures = {
        "alpha": fixture(ALPHA, 4, grow),
        "beta": fixture(BETA, 4, grow),
        "14-distinction witness": fixture(KNOWN, 5, grow),
        sixteen: fixture({**KNOWN, (1, 2): 2}, 5, grow),
    }
    assert [1, 3, 4, 5] in fixtures["alpha"]["odd whole-choice subsets"]
    assert list(range(6)) in fixtures["beta"]["odd whole-choice subsets"]
    for name, pair_count in (("14-distinction witness", 27), (sixteen, 33)):
        assert fixtures[name]["K"]["pairs"] == pair_count and not fixtures[name]["odd whole-choice subsets"]
    result = {
        "round-one counts, by number of start distinctions then parents": by_size,
        "round-one weighting": "One vote per start up to relabelling; a closing birth takes the sole loose distinction of each parent.",
        "four-parent 13-distinction premises, same weighting": four,
        "four-parent 13-distinction survivors equal the two named fixtures up to relabelling": True,
        "parity test": "For each parent count, the parents are fixed labels. All 1,024 subsets of the ten possible odd start meetings get one vote each. No start arity or group condition is required except the explicitly indicated forced veto.",
        "abstract counts by number of parents": parity_cases(),
        "14-distinction placements on the required ring of five odd meetings": five_ring_placements(),
        "fixture labels": "0 through 4 are start knots and 5 is the newborn. The fixture check counts literal copies of each distinction.",
        "fixtures": fixtures,
    }
    (HERE / "hand.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
