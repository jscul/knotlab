"""Check eight-name launches, separate choices, and literal allowed words."""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass
from functools import cache
from itertools import combinations, product
from pathlib import Path
from subprocess import run
from time import monotonic

from pysat.solvers import Solver


OLD = Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay" / "diagram.py"
SPEC = importlib.util.spec_from_file_location("live_reading_exact_diagram", OLD)
PHYSICAL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PHYSICAL)


def eight_allowed(weight):
    return weight == 0 or weight == 8 or weight % 2 == 1


class Diagram(PHYSICAL.Diagram):
    def physical_knot(self, names):
        assert len(set(names)) == 8
        return self.weight(names, tuple(n for n in range(9) if eight_allowed(n)))


def sat_words(roster, shown=None):
    clauses = [tuple(-n if bit else n for n, bit in zip(knot, word))
               for knot in roster for word in product((0, 1), repeat=8) if not eight_allowed(sum(word))]
    if shown is None:
        return Solver(name="cadical153", bootstrap_with=clauses)
    with Solver(name="cadical153", bootstrap_with=clauses) as solver:
        return {word for word in product((0, 1), repeat=len(shown)) if solver.solve(
            assumptions=[n if bit else -n for n, bit in zip(shown, word)])}


def pair_can_write(logic, missing, first, second):
    """Find whether both corners of one diagonal are missing at a fixed residue."""
    def at_inputs(root, x, y):
        while logic.nodes[root][0] in (first, second):
            name, low, high = logic.nodes[root]
            root = high if (x if name == first else y) else low
        return root

    def has_pair(y):
        @cache
        def above(left, right):
            left = at_inputs(left, 0, y)
            right = at_inputs(right, 1, 1 - y)
            if left == 0 or right == 0:
                return False
            if left == right == 1:
                return True
            a, lo_a, hi_a = logic.nodes[left]
            b, lo_b, hi_b = logic.nodes[right]
            if a < b:
                lo_b = hi_b = right
            elif b < a:
                lo_a = hi_a = left
            return above(lo_a, lo_b) or above(hi_a, hi_b)

        found = above(missing, missing)
        above.cache_clear()
        return found

    return has_pair(0) or has_pair(1)


@dataclass(frozen=True)
class Factor:
    groups: tuple
    parity: int

    @property
    def names(self):
        return tuple(n for group in self.groups for n in group)

    def missing(self, logic):
        mixed = logic.all(logic.weight(group, range(1, len(group))) for group in self.groups)
        return logic.both(mixed, logic.parity(self.names, self.parity))


class Roster:
    def __init__(self):
        self.knots = [tuple(range(1, 9))]
        self.last = 8

    def available(self):
        counts = PHYSICAL.occurrences(self.knots)
        assert set(counts.values()) <= {1, 2}
        current = tuple(sorted(n for n, count in counts.items() if count == 1))
        assert len(current) == 4 * len(self.knots) + 4
        return current

    def read(self, observed=None):
        logic = Diagram()
        seen = self.available() if observed is None else observed
        allowed = PHYSICAL.physical_read(logic, {frozenset(k) for k in self.knots}, seen)
        return logic, allowed

    def trial(self, first, second, expected):
        assert first != second and {first, second} <= set(self.available())
        logic, allowed = self.read()
        missing = logic.negate(allowed)
        assert pair_can_write(logic, missing, first, second) == expected
        fresh = tuple(range(self.last + 1, self.last + 7))
        knot = (first, second, *fresh)
        seen = (set(self.available()) - {first, second}) | set(fresh)
        actual = PHYSICAL.physical_read(logic, self.knots + [knot], seen)
        assert actual != 0 and (actual != 1) == expected
        verdict = [actual != 1, all(logic.hide(actual, n) == 1 for n in seen), actual != 0]
        assert verdict == [expected, True, True]
        return knot, {"pair": (first, second), "width_after_trial": len(seen), "K1_K2_K3": verdict,
                      "excluded_after_trial": logic.count(logic.negate(actual), seen)}

    def birth(self, first, second):
        row, _ = self.trial(first, second, True)
        self.knots.append(row)
        self.last += 6
        return row[2:]

    def omissions(self):
        shown = self.available()
        indices = list(range(len(self.knots)))
        for index in indices:
            remaining = self.knots[:index] + self.knots[index + 1:]
            assert PHYSICAL.physical_read(Diagram(), remaining, shown) == 1
        return {"knots": len(self.knots), "omitted_one_at_a_time": [k + 1 for k in indices], "all_words": True}

    def checkpoint(self):
        logic, allowed = self.read()
        hole = logic.negate(allowed)
        shown = self.available()
        assert hole != 0 and allowed != 0
        assert logic.both(hole, logic.parity(shown, len(self.knots) % 2)) == 0
        return logic, hole, shown


class Construction:
    def __init__(self):
        self.physical = Roster()
        self.parts = (Factor((self.physical.knots[0],), 0),)
        self.stages = []
        self.record("eight-name seed", every_pair=True)

    def record(self, label, every_pair=True):
        logic, hole, seen = self.physical.checkpoint()
        names = sorted(n for part in self.parts for n in part.names)
        assert names == list(seen)
        assert hole == logic.all(part.missing(logic) for part in self.parts), label
        legal = {tuple(sorted(p)) for part in self.parts for p in combinations(part.names, 2)}
        tested = 0
        if every_pair:
            for a, b in combinations(seen, 2):
                assert pair_can_write(logic, hole, a, b) == ((a, b) in legal), (label, a, b)
                tested += 1
        self.stages.append({"label": label, "physical_knots": len(self.physical.knots), "width": len(seen),
                            "missing": logic.count(hole, seen), "predicted_legal_pairs": len(legal),
                            "all_pair_verdicts_checked": tested,
                            "parts": [{"groups": p.groups, "parity": p.parity} for p in self.parts]})

    def owner(self, name):
        region, = (part for part in self.parts if name in part.names)
        return region

    def replace(self, old, children):
        self.parts = tuple(part for part in self.parts if part != old) + children

    def open(self, group, label, every_pair=True):
        region = self.owner(group[0])
        assert region == Factor((group,), 0) and len(group) in (6, 8)
        new = self.physical.birth(*group[:2])
        self.replace(region, (Factor((group[2:], new), 1),))
        self.record(label, every_pair)
        return group[2:], new

    def cross(self, left, right, label, every_pair=True):
        region = self.owner(left)
        assert region == self.owner(right)
        l, r = (next(g for g in region.groups if n in g) for n in (left, right))
        assert l != r and min(len(l), len(r)) >= 3
        keep = [g for g in region.groups if g not in (l, r)]
        keep.extend((tuple(i for i in l if i != left), tuple(i for i in r if i != right)))
        released = [Factor((g,), 1) for g in keep if len(g) == 2]
        new = self.physical.birth(left, right)
        moving = Factor(tuple(g for g in keep if len(g) > 2) + (new,), (region.parity + 1 + len(released)) % 2)
        self.replace(region, (*released, moving))
        self.record(label, every_pair)
        return new

    def use_pair(self, group, label, every_pair=True):
        region = self.owner(group[0])
        assert region == Factor((group,), 1) and len(group) == 2
        new = self.physical.birth(*group)
        self.replace(region, (Factor((new,), 0),))
        self.record(label, every_pair)
        return new


def knotlab_words(words, show):
    labels = [f"v{n}" for n in show]
    forbidden = set(product((0, 1), repeat=len(show))) - words
    clauses = "; ".join(" ".join(f"{'~' if bit else ''}{name}" for name, bit in zip(labels, word))
                       for word in sorted(forbidden))
    output = run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", clauses, "--loops",
                  *labels[:-1], "--contact", labels[-1], "--json"], text=True, capture_output=True, check=True)
    result = json.loads(output.stdout)
    assert set(result["allowed"]) == {"".join(map(str, word)) for word in words}
    return [result[key] for key in ("binding", "loss_on_erasure", "coexistence")]


def exhaustive_small(roster, canonical=False):
    names = roster.available()
    words = sat_words(roster.knots, names)
    diagram, allowed = roster.read()
    found = {row for row in product((0, 1), repeat=len(names)) if diagram.evaluate(allowed, dict(zip(names, row)))}
    assert found == words
    result = {"width": len(names), "allowed": len(words), "excluded": (1 << len(names)) - len(words)}
    if canonical:
        verdict = knotlab_words(words, names)
        assert verdict == [True, True, True]
        result["knotlab_K1_K2_K3"] = verdict
    return result


def e6_slice(roster, child):
    logic, allowed = roster.read()
    observed = roster.available()
    missing_word = logic.example(logic.negate(allowed), observed)
    fixed = dict(zip(observed, map(int, missing_word)))
    restricted = allowed
    for n in set(observed) - set(child):
        restricted = logic.fix(restricted, n, fixed[n])
    assert logic.negate(restricted) == logic.weight(child, (2, 4))
    small = sat_words(roster.knots, child)
    assert len(small) == 64 and knotlab_words(small, child) == [False, True, True]
    return {"names": child, "unconditional_allowed": len(small), "unconditional_K1_K2_K3": [False, True, True],
            "missing_with_complement_fixed": logic.count(logic.negate(restricted), child),
            "fixed_complement": [[n, bit] for n, bit in fixed.items() if n not in child]}


def seed_to_launch(writer, every=True):
    one = writer.physical
    early = [exhaustive_small(one, canonical=True)]
    first, second = writer.open(tuple(range(1, 9)), "seed written on two names", every)
    early.append(exhaustive_small(one))
    for i in range(4):
        writer.cross(first[i], second[i], f"seed route cross {i + 1}", every)
    launched = writer.use_pair(first[4:], "seed route launches E6", every)
    return launched, early, second[4:]


def make_children(writer, launch, label, opened=None, every=True, final_menu=False):
    roster = writer.physical
    a, b = writer.open(launch, f"{label} write 1", every) if opened is None else opened
    c = writer.cross(a[0], b[0], f"{label} write 2", every)
    _, before_a = roster.trial(a[2], c[5], True)
    writer.cross(a[1], b[1], f"{label} write 3 releases pair A", every)
    _, after_a = roster.trial(a[2], c[5], False)
    e = writer.cross(b[2], c[0], f"{label} write 4", every)
    _, before_b = roster.trial(b[4], e[5], True)
    writer.cross(b[3], c[1], f"{label} write 5 releases pair B", every)
    _, after_b = roster.trial(b[4], e[5], False)
    e6_a = writer.use_pair(a[2:], f"{label} write 6 launches child A", every)
    e6_b = writer.use_pair(b[4:], f"{label} write 7 launches child B", every or final_menu)
    return (e6_a, e6_b), {"released_pairs": (a[2:], b[4:]), "released_e6": (e6_a, e6_b),
                         "A_cross_before_and_after_release": (before_a, after_a),
                         "B_cross_before_and_after_release": (before_b, after_b)}


def extension(old, names, roster):
    logic = Diagram()
    p = PHYSICAL.physical_read(logic, old, names)
    q = PHYSICAL.physical_read(logic, roster.knots, names)
    assert p == q
    return {"initial_knots": len(old), "later_knots": len(roster.knots), "measured_names": len(names),
            "allowed_at_both": logic.count(p, names)}


def source(roster):
    n = sorted(PHYSICAL.occurrences(roster.knots))
    with sat_words(roster.knots) as solver:
        for changed in (None, *n):
            assert solver.solve(assumptions=[v if v == changed else -v for v in n])
    return {"solution": "all zero", "distinct_names": len(n), "maximum_changes": 1}


def word_from_groups(visible, groups, ones):
    positives = {n for group, weight in zip(groups, ones) for n in group[:weight]}
    assert set(visible) == {n for group in groups for n in group}
    return {n: int(n in positives) for n in visible}


def constant_controls():
    roster = Roster()
    old = roster.knots[0][2:]
    latest = roster.birth(1, 2)
    next_six = roster.birth(*latest[:2])
    four = latest[2:]
    names = roster.available()
    logic, read = roster.read()
    assert logic.negate(read) != Factor((old, four, next_six), 0).missing(logic)
    word = word_from_groups(names, (old, four, next_six), (2, 0, 2))
    assert not logic.evaluate(read, word)
    final_six = roster.birth(four[0], next_six[0])
    names = roster.available()
    groups = (old, four[1:], next_six[1:], final_six)
    want = [((2, 0, 2, 1), False), ((1, 0, 2, 2), True)]
    controls = []
    logic, read = roster.read()
    with sat_words(roster.knots) as solver:
        for weights, expected in want:
            word = word_from_groups(names, groups, weights)
            found = solver.solve(assumptions=[n if bit else -n for n, bit in word.items()])
            assert found == expected == logic.evaluate(read, word)
            controls.append({"group_weights": weights, "allowed": expected,
                             "word": "".join(str(word[n]) for n in names)})
    return {"constant_four_witness_missing": True, "groups_with_constant_triple": groups,
            "physical_knots": len(roster.knots), "observed_names": names, "controls": controls}


def newest_only(writes):
    roster = Roster()
    head = roster.knots[0]
    left = []
    for _ in range(writes):
        left.append(head[2:])
        head = roster.birth(*head[:2])
    diagram, missing, seen = roster.checkpoint()
    alone = Factor((*left, head), (len(roster.knots) - 1) % 2).missing(diagram)
    assert diagram.both(alone, diagram.negate(missing)) == 0
    total = 0
    for a, b in combinations(seen, 2):
        assert pair_can_write(diagram, missing, a, b)
        total += 1
    return {"writes": writes, "width": len(seen), "all_mixed_subfamily_exists": True,
            "every_pair_offered": total, "nontrivial_product_of_missing_words_impossible": True}


def execute(pilot, stress):
    begin = monotonic()
    writer = Construction()
    roster = writer.physical
    initial = (tuple(roster.knots), roster.available())
    launch, smallest, other = seed_to_launch(writer)
    _, initial_refusal = roster.trial(other[0], launch[0], False)
    cut_seed = roster.omissions()
    completion_counts = [sum(eight_allowed(x + y + sum(bits)) for bits in product((0, 1), repeat=6))
                         for x, y in product((0, 1), repeat=2)]
    assert completion_counts == [33, 32, 32, 33]
    records = {"small_literal_checks": smallest, "completion_counts_for_00_01_10_11": completion_counts,
               "seed_launch": launch, "seed_launch_refusal": initial_refusal,
               "seed_route_cuts": cut_seed, "constant_controls": constant_controls()}
    if pilot:
        records["newest_only_control"] = newest_only(4)
    else:
        before_template = (tuple(roster.knots), roster.available())
        kids, template = make_children(writer, launch, "first family")
        template["cuts_at_both_launches"] = roster.omissions()
        _, template["refused_between_children"] = roster.trial(kids[0][0], kids[1][0], False)
        template["conditional_and_unconditional_reads"] = e6_slice(roster, kids[0])
        records["seven_write_template"] = template
        before_uses = (tuple(roster.knots), roster.available())
        first_open = writer.open(kids[0], "first child used")
        assert writer.owner(kids[1][0]) == Factor((kids[1],), 0)
        second_open = writer.open(kids[1], "second child used")
        records["both_children_used"] = (first_open, second_open)
        records["both_children_used_cuts"] = roster.omissions()
        if stress:
            grand_a, through_a = make_children(writer, kids[0], "first child", opened=first_open, every=False)
            assert writer.owner(second_open[0][0]).groups == second_open
            grand_b, through_b = make_children(writer, kids[1], "second child", opened=second_open, every=False,
                                                final_menu=True)
            assert all(writer.owner(part[0]) == Factor((part,), 0) for part in (*grand_a, *grand_b))
            _, refused = roster.trial(grand_a[0][0], grand_b[0][0], False)
            records["four_grandchildren"] = {"from_first": through_a, "from_second": through_b,
                                              "refused_across_descents": refused, "cuts": roster.omissions()}
        records["earlier_readings_persist"] = [extension(*point, roster) for point in (initial, before_template, before_uses)]
        records["newest_only_control"] = newest_only(12 if stress else 8)
    records["common_source"] = source(roster)
    records["physical_prefixes"] = writer.stages
    records["seconds"] = round(monotonic() - begin, 3)
    status = Path("/proc/self/status").read_text().splitlines()
    records["peak_kib"] = int(next(row.split()[1] for row in status if row.startswith("VmHWM:")))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--pilot", action="store_true")
    modes.add_argument("--stress", action="store_true")
    args = parser.parse_args()
    print(json.dumps(execute(args.pilot, args.stress), indent=2))


if __name__ == "__main__":
    main()
