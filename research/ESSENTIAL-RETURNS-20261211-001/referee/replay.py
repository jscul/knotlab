"""Independent reachability and allowed-state checks for the two frozen media."""

import argparse
import json
from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import product

from pysat.solvers import Solver


Block = tuple[str, int, int]
Cut = tuple[str, int, int]


@dataclass(frozen=True)
class Medium:
    advance: dict[str, tuple[int, int]]
    meet: dict[str, tuple[str, str, str]]
    seeds: tuple[Block, ...]
    middle: frozenset[str]


SWITCHES = {"makeB": ("V", "A", "B"), "makeA": ("V", "B", "A")}
SEPARATE = Medium(
    {"H": (1, 0), "D": (1, 1), "R": (1, -1), "V": (0, 1), "A": (1, 1), "B": (1, 3)},
    SWITCHES | {"toR": ("V", "D", "R"), "toV": ("R", "H", "V")},
    (("H", 0, 0), ("D", 0, 0), ("V", 1, 0), ("A", 1, 0)),
    frozenset({"H"}),
)


def coupled_medium():
    advance = {"H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9)}
    meet = dict(SWITCHES)
    for e, kind in enumerate("BA"):
        g, p, q, r = (f"{name}{e}" for name in "GPQR")
        rise = 5 + 2 * e
        advance |= {g: (3, 3 * rise), p: (0, 1), q: (0, 1), r: (1, -rise)}
        meet |= {f"to{p}": (g, "V", p), f"to{q}": (kind, p, q),
                 f"to{r}": (q, g, r), f"via{r}": (r, "H", "V")}
    seeds = (("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14))
    return Medium(advance, meet, seeds, frozenset(advance))


COUPLED = coupled_medium()


def closure(medium, max_i, max_j, cut=None, added_seeds=(), omitted=()):
    seeds = medium.seeds + added_seeds
    waiting = deque(seeds)
    made = set(seeds)
    excluded = set(omitted) | {cut}
    by_input = defaultdict(list)
    for rule, (left, right, output) in medium.meet.items():
        by_input[left].append((rule, right, output))
        by_input[right].append((rule, left, output))

    def add(block):
        if block not in made:
            made.add(block)
            waiting.append(block)

    while waiting:
        kind, i, j = waiting.popleft()
        di, dj = medium.advance[kind]
        if i + di <= max_i and 0 <= j + dj <= max_j:
            add((kind, i + di, j + dj))
        for rule, other, output in by_input[kind]:
            if (rule, i, j) not in excluded and (other, i, j) in made:
                add((output, i, j))
    return made


def switches_at(n, u, base, slope, difference):
    i = 1 << n
    j = base + slope * (i - 1) + difference * u
    arrival = "B" if n and u >= i // 2 else "A"
    result = "A" if arrival == "B" else "B"
    return ((f"make{result}", i, j), (f"make{arrival}", i, j))


def selected_return(n):
    i = 1 << n
    u = ((2 * i if n % 2 else i) - 1) // 3
    return switches_at(n, u, 5, 3, 6)


def expected_feedback(order, base, slope, difference, removed=None, last_pulse=None):
    """Generate predicted feedback blocks from binary digits, bypassing rules."""
    for n in range(order + 1):
        i = 1 << n
        if last_pulse is not None and n > last_pulse:
            break
        width = min(i, (1 << order) - i + 1)
        if n == last_pulse:
            width = (1 << order) - i + 1
        for u in range(i):
            for bit, kind in enumerate("AB"):
                if removed is not None:
                    cut_n, cut_u, cut_bit = removed
                    modulus = 1 << (cut_n + 1)
                    if n == cut_n and u == cut_u and bit == cut_bit:
                        continue
                    if n > cut_n and u % modulus == cut_u + (cut_bit << cut_n):
                        continue
                j = base + slope * (i - 1) + difference * u
                for offset in range(width):
                    yield (kind, i + offset, j + (slope + difference * bit) * offset)


def feedback(made):
    return {block for block in made if block[0] in ("A", "B")}


def pulse_starts(made):
    return {i for kind, i, j in made if kind == "V" and j == 0}


def feedback_firsts(medium, made):
    firsts = set()
    for kind, i, j in feedback(made):
        di, dj = medium.advance[kind]
        if (kind, i - di, j - dj) not in made:
            firsts.add((kind, i, j))
    return firsts


def check_firsts(medium, made, order, base, slope, difference):
    expected = {("A", 1, base)}
    for n in range(order + 1):
        for u in range(1 << n):
            (rule, i, j), _ = switches_at(n, u, base, slope, difference)
            expected.add((rule[-1], i, j))
    assert feedback_firsts(medium, made) == expected
    return len(expected)


def check_separate(order):
    max_i = 1 << order
    max_j = 3 * max_i + 2
    baseline = closure(SEPARATE, max_i, max_j)
    assert feedback(baseline) == set(expected_feedback(order, 0, 1, 2))
    assert pulse_starts(baseline) == {1 << n for n in range(order + 1)}
    firsts = check_firsts(SEPARATE, baseline, order, 0, 1, 2)
    cases = [(n, u) for n in range(3) for u in range(1 << n) if n < order]
    if order > 4:
        cases.extend([(4, 3), (4, 11)])
    records = []
    for n, u in cases:
        cut, reverse = switches_at(n, u, 0, 1, 2)
        after = closure(SEPARATE, max_i, max_j, cut)
        expected = expected_feedback(order, 0, 1, 2, removed=(n, u, int(cut[0] == "makeB")))
        assert feedback(after) == set(expected)
        assert after - feedback(after) == baseline - feedback(baseline)
        assert closure(SEPARATE, max_i, max_j, reverse) == baseline
        records.append({"cut": cut, "lost_blocks": len(baseline - after)})
    return {"feedback_firsts": firsts, "cuts_and_same_index_reverse_controls": records}


def check_coupled(order):
    max_i = 1 << order
    max_j = 9 * max_i + 5
    baseline = closure(COUPLED, max_i, max_j)
    assert feedback(baseline) == set(expected_feedback(order, 5, 3, 6))
    assert pulse_starts(baseline) == {1 << n for n in range(order + 1)}
    firsts = check_firsts(COUPLED, baseline, order, 5, 3, 6)
    records = []
    for n in range(order):
        cut, reverse = selected_return(n)
        i = 1 << n
        u = (cut[2] - (3 * i + 2)) // 6
        after = closure(COUPLED, max_i, max_j, cut)
        expected = expected_feedback(order, 5, 3, 6, removed=(n, u, int(cut[0] == "makeB")), last_pulse=n)
        assert feedback(after) == set(expected)
        assert pulse_starts(after) == {1 << m for m in range(n + 1)}
        births = feedback_firsts(COUPLED, after)
        assert len(births) == (i << 1) - 1
        assert all(block[1] <= i for block in births)
        assert closure(COUPLED, max_i, max_j, reverse) == baseline
        records.append({"cut": cut, "pulse_starts": sorted(pulse_starts(after)), "feedback_firsts": len(births)})
    n = 1
    i = 1 << n
    unrelated, _ = switches_at(n, 0, 5, 3, 6)
    after = closure(COUPLED, max_i, max_j, unrelated)
    expected = expected_feedback(order, 5, 3, 6, removed=(n, 0, 1))
    assert pulse_starts(after) == pulse_starts(baseline)
    assert feedback(after) == set(expected)
    return {"feedback_firsts": firsts, "cuts_and_same_index_reverse_controls": records,
            "off_branch_cut": unrelated, "off_branch_lost_blocks": len(baseline - after)}


def check_equal_gaps():
    gun = Medium(
        SEPARATE.advance | {"G": (1, 0)},
        SWITCHES | {"toR": ("V", "G", "R"), "toV": ("R", "H", "V")},
        (("H", 0, 0), ("G", 0, 2), ("V", 1, 0), ("A", 1, 0)),
        frozenset({"H", "G"}),
    )
    cut = ("makeB", 5, 4)
    baseline = closure(gun, 17, 55)
    after = closure(gun, 17, 55, cut)
    assert pulse_starts(after) == set(range(1, 18, 2))
    assert baseline - after == {("B", 5, 4), ("B", 6, 7)}
    assert ("B", 7, 10) in feedback_firsts(gun, after)
    return {"cut": cut, "recovered_at": ("B", 7, 10), "lost_blocks": 2}


class ClauseMedium:
    def __init__(self, medium, max_i, max_j, cut=None, retained=None):
        self.ids = {}
        self.clauses = []
        self.phases = {}
        self.odd_places = {}
        primary = lambda key: key[0] in medium.advance
        positions = list(product(range(max_i + 1), range(max_j + 1)))
        for kind, (di, dj) in medium.advance.items():
            for i, j in positions:
                if medium is COUPLED:
                    phase = int(kind in ("H", "V") or kind[0] in "PQ")
                    odd = 1
                else:
                    phase = (j + int(kind in ("D", "R", "A", "B"))) % 2
                    shift = cut[2] % 2 if cut is not None else 0
                    odd = 1 if kind == "H" else 1 + ((j + shift if kind == "V" else i) % 2)
                self.phases[(kind, i, j)] = phase
                self.odd_places[(kind, i, j)] = odd
        for kind, (di, dj) in medium.advance.items():
            for i, j in positions:
                start, end = (kind, i, j), (kind, i + di, j + dj)
                if end not in self.phases:
                    continue
                if kind in medium.middle:
                    middle = ("middle", kind, i, j)
                    self.phases[middle] = 1 - self.phases[start]
                    self.odd_places[middle] = 3 - self.odd_places[start]
                    self.link(start, middle)
                    self.link(middle, end)
                else:
                    self.link(start, end)
                assert self.odd_places[start] != self.odd_places[end] or kind in medium.middle
        for rule, (source1, source2, output) in medium.meet.items():
            for i, j in positions:
                target = (rule, i, j)
                left, right, out = ((kind, i, j) for kind in (source1, source2, output))
                assert self.phases[right] == self.phases[out] == 1 - self.phases[left]
                p, q, r, pp, qq, rr = [self.name((target, slot)) for slot in range(6)]
                self.wire(self.block(left), (p, q, r))
                self.wire(self.block(right), (p, qq, rr))
                self.wire((pp, qq, rr), self.block(out))
                self.nae((pp, q, rr))
                self.nae((pp, qq, r), retained if target == cut else "both")
                if target == cut:
                    self.deleted_triple = (pp, qq, r)
        for block in medium.seeds:
            self.nae(self.block(block))
        self.primaries = [key for key in self.phases if primary(key)]

    def name(self, key):
        if key not in self.ids:
            self.ids[key] = len(self.ids) + 1
        return self.ids[key]

    def block(self, key):
        return tuple(self.name((key, slot)) for slot in range(3))

    def nae(self, triple, retained="both"):
        if retained in ("both", "positive"):
            self.clauses.append(triple)
        if retained in ("both", "negative"):
            self.clauses.append(tuple(-value for value in triple))

    def link(self, left, right):
        assert self.phases[left] != self.phases[right]
        self.wire(self.block(left), self.block(right))

    def wire(self, left, right):
        for slot in range(3):
            self.nae((left[slot], *(right[other] for other in range(3) if other != slot)))


def projection(solver, names):
    return ["".join(map(str, bits)) for bits in product((0, 1), repeat=3)
            if solver.solve(assumptions=[name if bit else -name for name, bit in zip(names, bits)])]


def compare_states(medium, max_i, max_j, cut, retained=None):
    net = ClauseMedium(medium, max_i, max_j, cut, retained)
    expected = closure(medium, max_i, max_j, cut)
    certificate = []
    for block in net.primaries:
        value = net.phases[block]
        odd = net.odd_places[block] if block in expected else -1
        certificate.extend(name if value ^ (slot == odd) else -name
                           for slot, name in enumerate(net.block(block)))
    with Solver(name="cadical153", bootstrap_with=net.clauses) as solver:
        assert solver.solve(assumptions=certificate)
        for block in expected:
            bits = list(net.block(block))
            assert not solver.solve(assumptions=bits)
            assert not solver.solve(assumptions=[-bit for bit in bits])
        return len(expected), len(net.primaries)


def check_polarities(medium, max_i, max_j, cut):
    rule, i, j = cut
    output = (rule[-1], i, j)
    records = {}
    for retained, words in (("both", 6), ("positive", 7), ("negative", 7), (None, 8)):
        net = ClauseMedium(medium, max_i, max_j, cut, retained)
        with Solver(name="cadical153", bootstrap_with=net.clauses) as solver:
            record = {"cut_triple": projection(solver, net.deleted_triple),
                      "product": projection(solver, net.block(output))}
            assert all(len(items) == words for items in record.values())
            if retained == "positive":
                assert "000" not in record["cut_triple"] and "111" not in record["product"]
            if retained == "negative":
                assert "111" not in record["cut_triple"] and "000" not in record["product"]
            records[retained or "none"] = record
    return records


def check_states(order):
    max_i = 1 << order
    separate_cut, separate_reverse = switches_at(0, 0, 0, 1, 2)
    coupled_cut, coupled_reverse = selected_return(0)
    coupled_later_cut, _ = selected_return(1)
    coupled_off_cut, _ = switches_at(1, 0, 5, 3, 6)
    results = {}
    for name, medium, height, cases in (
        ("separate", SEPARATE, 3 * max_i + 2, (None, separate_cut, separate_reverse)),
        ("coupled", COUPLED, 9 * max_i + 5, (None, coupled_cut, coupled_reverse, coupled_later_cut, coupled_off_cut)),
    ):
        comparisons = [(case, *compare_states(medium, max_i, height, case)) for case in cases]
        polarities = check_polarities(medium, max_i, height, cases[1])
        results[name] = {"bounds_inclusive": (max_i, height), "cut_made_and_tested": comparisons,
                         "projections_by_retained_clause": polarities}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order", type=int, default=8)
    parser.add_argument("--sat-order", type=int, default=3)
    args = parser.parse_args()
    if args.order < 2 or args.sat_order < 1:
        parser.error("order must be at least 2 and SAT order at least 1")
    result = {"closure_through_i": 1 << args.order,
              "separate": check_separate(args.order), "coupled": check_coupled(args.order),
              "equal_gaps": check_equal_gaps(), "allowed_states": check_states(args.sat_order)}
    print(json.dumps(result, indent=2))
