"""Replay physical eight-name knots and count exact missing-word fibers.

The decision diagrams encode truth over the physical names. Each birth
conjoins the literal new constraint and existentially forgets its payments.
Small controls also expand the joint assignments with a separate bitset
implementation. No study modules or compressed missing-word rules are used.
"""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from functools import cache
from itertools import combinations, combinations_with_replacement
from math import comb
from pathlib import Path
import json


class Decisions:
    """Reduced ordered Boolean decision diagrams, with physical name order."""

    def __init__(self):
        self.nodes = [(float("inf"), 0, 0), (float("inf"), 1, 1)]
        self.unique = {}
        self.conjunctions = {}
        self.negations = {0: 1, 1: 0}

    def node(self, name, zero, one):
        if zero == one:
            return zero
        key = name, zero, one
        index = self.unique.setdefault(key, len(self.nodes))
        if index == len(self.nodes):
            self.nodes.append(key)
        return index

    def negate(self, node):
        if node not in self.negations:
            name, zero, one = self.nodes[node]
            result = self.node(name, self.negate(zero), self.negate(one))
            self.negations[node] = result
            self.negations[result] = node
        return self.negations[node]

    def branches_at(self, node, name):
        current, zero, one = self.nodes[node]
        return (zero, one) if current == name else (node, node)

    def conjoin(self, left, right):
        if left == 0 or right == 0:
            return 0
        if left == 1 or left == right:
            return right
        if right == 1:
            return left
        key = min(left, right), max(left, right)
        if key not in self.conjunctions:
            name = min(self.nodes[left][0], self.nodes[right][0])
            left0, left1 = self.branches_at(left, name)
            right0, right1 = self.branches_at(right, name)
            self.conjunctions[key] = self.node(
                name, self.conjoin(left0, right0), self.conjoin(left1, right1)
            )
        return self.conjunctions[key]

    def forget(self, node, hidden):
        @cache
        def project(index):
            if index < 2:
                return index
            name, zero, one = self.nodes[index]
            zero, one = project(zero), project(one)
            if name in hidden:
                return self.negate(self.conjoin(self.negate(zero), self.negate(one)))
            return self.node(name, zero, one)

        return project(node)

    def shares_word_after_flip(self, node, flipped):
        """Does the same exterior assignment work before and after the flips?"""
        @cache
        def shared(left, right):
            if left == 0 or right == 0:
                return False
            if left == 1 or right == 1:
                return True
            name = min(self.nodes[left][0], self.nodes[right][0])
            left0, left1 = self.branches_at(left, name)
            right0, right1 = self.branches_at(right, name)
            if name in flipped:
                right0, right1 = right1, right0
            return shared(left0, right0) or shared(left1, right1)

        return shared(node, node)

    def split_on(self, split_name):
        """Return a cached map from a function to its two cofactors."""
        @cache
        def split(index):
            name, zero, one = self.nodes[index]
            if name >= split_name:
                return self.branches_at(index, split_name)
            zero0, zero1 = split(zero)
            one0, one1 = split(one)
            return self.node(name, zero0, one0), self.node(name, zero1, one1)

        return split

    def knot(self, names):
        assert len(names) == 8
        assert tuple(sorted(set(names))) == names

        @cache
        def rows(position, ones):
            if position == 8:
                return int(ones % 2 == 1 or ones in (0, 8))
            return self.node(names[position], rows(position + 1, ones), rows(position + 1, ones + 1))

        return rows(0, 0)

    def word_count(self, node, names):
        positions = {name: position for position, name in enumerate(names)}

        @cache
        def count(index, start):
            if index < 2:
                return index << (len(names) - start)
            name, zero, one = self.nodes[index]
            position = positions[name]
            return (count(zero, position + 1) + count(one, position + 1)) << (position - start)

        return count(node, 0)

    def witness(self, node, names):
        if node == 0:
            return None
        word = []
        for name in names:
            zero, one = self.branches_at(node, name)
            word.append("0" if zero else "1")
            node = zero or one
        assert node == 1
        return "".join(word)


@dataclass(frozen=True)
class Knot:
    paid: tuple[int, ...]
    issued: tuple[int, ...]

    @property
    def names(self):
        return self.paid + self.issued


@dataclass(frozen=True)
class Stage:
    knots: tuple[Knot, ...]
    live: tuple[int, ...]
    allowed: int

    @property
    def payments(self):
        return tuple(knot.paid for knot in self.knots[1:])


def seed(diagrams):
    names = tuple(range(1, 9))
    return Stage((Knot((), names),), names, diagrams.knot(names))


def birth(diagrams, stage, pair):
    assert len(pair) == 2 and pair[0] < pair[1] and set(pair).issubset(stage.live)
    start = stage.knots[-1].issued[-1] + 1
    issued = tuple(range(start, start + 6))
    knot = Knot(pair, issued)
    allowed = diagrams.forget(diagrams.conjoin(stage.allowed, diagrams.knot(knot.names)), pair)
    live = tuple(name for name in stage.live if name not in pair) + issued
    return Stage(stage.knots + (knot,), live, allowed)


def exact_parts(diagrams, stage):
    missing = diagrams.negate(stage.allowed)
    assert missing and stage.allowed
    assert all(not diagrams.shares_word_after_flip(missing, (name,)) for name in stage.live)
    partners = {name: set() for name in stage.live}
    for left, right in combinations(stage.live, 2):
        if diagrams.shares_word_after_flip(missing, (left, right)):
            partners[left].add(right)
            partners[right].add(left)
    remaining = set(stage.live)
    parts = []
    reconstructed = 1
    while remaining:
        first = min(remaining)
        part = partners[first] | {first}
        assert len(part) >= 2 and part.issubset(remaining)
        assert all(partners[name] | {name} == part for name in part)
        remaining -= part
        factor = diagrams.forget(missing, set(stage.live) - part)
        reconstructed = diagrams.conjoin(reconstructed, factor)
        parts.append((tuple(sorted(part)), factor))
    assert reconstructed == missing
    return parts, partners


def closures(stage):
    """Form the least issue-closed sets, retaining any crossings as evidence."""
    for root, knot in enumerate(stage.knots[1:], start=1):
        members = set(knot.issued)
        inside = []
        crossings = []
        for index, later in enumerate(stage.knots[root + 1:], start=root + 1):
            paid_here = len(members.intersection(later.paid))
            if paid_here == 1:
                crossings.append({"birth": index, "paid_inside": next(name for name in later.paid if name in members),
                                  "paid_outside": next(name for name in later.paid if name not in members),
                                  "issued_outside": later.issued})
            if paid_here == 2:
                inside.append(index)
                members.update(later.issued)
        yield root, members, tuple(inside), crossings


def fiber_rows(diagrams, roots, inside):
    """All distinct residual functions and parity, with multiplicities and words."""
    rows = {(roots, 0): (1, "")}
    for name in inside:
        split = diagrams.split_on(name)
        updated = {}
        for (functions, parity), (count, word) in rows.items():
            for bit, subfunctions in enumerate(zip(*(split(function) for function in functions))):
                key = subfunctions, parity ^ bit
                previous_count, previous_word = updated.get(key, (0, word + str(bit)))
                updated[key] = previous_count + count, min(previous_word, word + str(bit))
        rows = updated
    assert sum(count for count, _ in rows.values()) == 1 << len(inside)
    return rows


def fibers(diagrams, relation, inside, outside):
    rows = fiber_rows(diagrams, (relation,), inside)
    grouped = {}
    for ((function,), parity), (count, witness) in rows.items():
        entry = grouped.setdefault(function, {"inside_counts_by_parity": [0, 0], "inside_words": [None, None]})
        entry["inside_counts_by_parity"][parity] = count
        entry["inside_words"][parity] = witness
    for function, entry in grouped.items():
        entry["size"] = diagrams.word_count(function, outside)
        entry["outside_word"] = diagrams.witness(function, outside)
    nonempty_by_parity = [
        sum(function != 0 and entry["inside_counts_by_parity"][parity] > 0
            for function, entry in grouped.items())
        for parity in (0, 1)
    ]
    assert sum(entry["size"] * sum(entry["inside_counts_by_parity"]) for entry in grouped.values()) == diagrams.word_count(
        relation, tuple(sorted(inside + outside))
    )
    return {
        "inside_names": inside,
        "outside_names": outside,
        "nonempty_count": len(grouped) - int(0 in grouped),
        "including_empty_count": len(grouped),
        "nonempty_count_by_parity": nonempty_by_parity,
        "all_count_by_parity": [
            count + int(0 in grouped and grouped[0]["inside_counts_by_parity"][parity] > 0)
            for parity, count in enumerate(nonempty_by_parity)
        ],
        "fibers": sorted(grouped.values(), key=lambda entry: (entry["size"], str(entry["inside_words"]))),
    }


def physical_side(diagrams, knots, retained):
    allowed = 1
    names = set()
    for knot in knots:
        allowed = diagrams.conjoin(allowed, diagrams.knot(knot.names))
        names.update(knot.names)
    return diagrams.forget(allowed, names - set(retained))


def pair_reading(diagrams, stage, root, inside_births, inside, outside):
    """Evaluate the proof's A(s) and rejoin it with B(o) literally."""
    inside_knots = {root, *inside_births}
    paid = stage.knots[root].paid
    reading = physical_side(diagrams, (stage.knots[i] for i in sorted(inside_knots)), paid + inside)
    complement = physical_side(diagrams, (knot for i, knot in enumerate(stage.knots) if i not in inside_knots), paid + outside)
    rejoined = diagrams.forget(diagrams.conjoin(reading, complement), paid)
    masks = Counter()
    nonempty_masks = Counter()
    unexpected = []
    rows = fiber_rows(diagrams, (diagrams.negate(stage.allowed), reading), inside)
    for ((outside_function, pairs), parity), (count, word) in rows.items():
        split_first = diagrams.split_on(paid[0])(pairs)
        pair_word = "".join(str(value) for node in split_first for value in diagrams.split_on(paid[1])(node))
        assert len(pair_word) == 4 and set(pair_word) <= {"0", "1"}
        masks[pair_word] += count
        if outside_function != 0:
            nonempty_masks[pair_word] += count
            expected = "0110" if (len(inside_knots) + parity) % 2 else "1001"
            if pair_word != expected:
                unexpected.append({"inside_word": word, "outside_word": diagrams.witness(outside_function, outside), "A": pair_word, "expected": expected})
    return {
        "literal_side_rejoin_agrees": rejoined == stage.allowed,
        "A_counts_all": dict(sorted(masks.items())),
        "A_counts_nonempty": dict(sorted(nonempty_masks.items())),
        "nonempty_A_counterexamples": unexpected,
    }


def inspect(diagrams, stage, part_data):
    parts, _ = part_data
    issued_at = {name: index for index, knot in enumerate(stage.knots) for name in knot.issued}
    inspection = {"payments": stage.payments, "parts": [names for names, _ in parts], "closed": [], "crossed": []}
    missing = diagrams.negate(stage.allowed)
    for root, members, inside_births, crossings in closures(stage):
        inside = tuple(name for name in stage.live if name in members)
        outside = tuple(name for name in stage.live if name not in members)
        issuers = tuple(issued_at[name] for name in stage.knots[root].paid)
        category = "different_issuers" if issuers[0] != issuers[1] else "seed" if issuers[0] == 0 else "same_issued_six"
        whole = fibers(diagrams, missing, inside, outside)
        if crossings:
            inspection["crossed"].append({
                "root": root, "root_issuers": issuers, "inside_births": inside_births,
                "crossings": crossings, "whole": whole,
            })
            continue
        factor_fibers = []
        for names, factor in parts:
            inside_part = tuple(name for name in names if name in members)
            if inside_part:
                outside_part = tuple(name for name in names if name not in members)
                factor_fibers.append(fibers(diagrams, factor, inside_part, outside_part))
        inspection["closed"].append({
            "root": root,
            "root_issuers": issuers,
            "root_category": category,
            "inside_births": inside_births,
            "whole": whole,
            "parts": factor_fibers,
            **pair_reading(diagrams, stage, root, inside_births, inside, outside),
        })
    return inspection


def representative_pairs(stage, partners):
    """One live pair per pair of issuances, with its exact multiplicity."""
    live = set(stage.live)
    groups = [tuple(name for name in knot.issued if name in live) for knot in stage.knots]
    groups = [group for group in groups if group]
    for left, right in combinations_with_replacement(groups, 2):
        if left == right:
            if len(left) < 2:
                continue
            pair, multiplicity = left[:2], comb(len(left), 2)
        else:
            pair, multiplicity = (left[0], right[0]), len(left) * len(right)
        if pair[1] in partners[pair[0]]:
            yield pair, multiplicity


def census(diagrams, stage, depth, named_multiplicity=1):
    part_data = exact_parts(diagrams, stage)
    observation = inspect(diagrams, stage, part_data)
    observation["named_multiplicity"] = named_multiplicity
    yield observation
    if len(stage.payments) < depth:
        for pair, multiplicity in representative_pairs(stage, part_data[1]):
            yield from census(diagrams, birth(diagrams, stage, pair), depth, named_multiplicity * multiplicity)


def bit_planes(names):
    bytes_per_plane = (1 << len(names)) // 8
    planes = {}
    for position, name in enumerate(names):
        if position < 3:
            pattern = bytes(((0xAA, 0xCC, 0xF0)[position],))
        else:
            run = 1 << (position - 3)
            pattern = b"\x00" * run + b"\xff" * run
        planes[name] = int.from_bytes(pattern * (bytes_per_plane // len(pattern)), "little")
    return planes, (1 << (1 << len(names))) - 1


def assignment_control(diagrams, stage, inspection):
    """Exhaust the joint assignments, putting exterior bits below paid bits."""
    hidden = tuple(sorted(name for knot in stage.knots for name in knot.paid))
    names = stage.live + hidden
    planes, universe = bit_planes(names)
    allowed = universe
    for knot in stage.knots:
        odd, all_zero, all_one = 0, universe, universe
        for name in knot.names:
            odd ^= planes[name]
            all_zero &= universe ^ planes[name]
            all_one &= planes[name]
        allowed &= odd | all_zero | all_one
    slots = (1 << len(stage.live)) // 8
    expanded_bytes = memoryview(allowed.to_bytes(slots << len(hidden), "little"))
    expanded = 0
    for start in range(0, len(expanded_bytes), slots):
        expanded |= int.from_bytes(expanded_bytes[start:start + slots], "little")
    del planes, expanded_bytes, universe, allowed

    live_planes, live_universe = bit_planes(stage.live)

    @cache
    def materialize(index):
        if index < 2:
            return live_universe if index else 0
        name, zero, one = diagrams.nodes[index]
        ones = live_planes[name]
        return (ones & materialize(one)) | ((live_universe ^ ones) & materialize(zero))

    assert expanded == materialize(stage.allowed)
    readings = inspection["closed"] + inspection["crossed"]
    for reading in readings:
        checked = direct_fibers(stage.live, expanded, reading["whole"]["inside_names"], reading["whole"]["outside_names"])
        expected = sorted((fiber["size"], *fiber["inside_counts_by_parity"]) for fiber in reading["whole"]["fibers"])
        assert checked == expected
    return {
        "joint_assignments": 1 << len(names), "exterior_words": 1 << len(stage.live),
        "missing": (1 << len(stage.live)) - expanded.bit_count(), "fiber_readings_agree": len(readings),
    }


def direct_fibers(names, allowed, inside, outside):
    """Permute a literal truth table and deduplicate the packed missing rows."""
    from numpy import frombuffer, packbits, unpackbits

    word_count = 1 << len(names)
    bits = unpackbits(frombuffer(allowed.to_bytes(word_count // 8, "little"), dtype="uint8"), bitorder="little")
    axes = tuple(len(names) - 1 - names.index(name) for name in inside + outside)
    rows = bits.reshape((2,) * len(names)).transpose(axes).reshape(1 << len(inside), 1 << len(outside))
    packed = packbits(rows == 0, axis=1, bitorder="little")
    groups = {}
    for word, row in enumerate(packed):
        counts = groups.setdefault(row.tobytes(), [0, 0])
        counts[word.bit_count() % 2] += 1
    return sorted((int.from_bytes(row, "little").bit_count(), *counts) for row, counts in groups.items())


def read_named(log, diagrams, stage, name, tape, run_assignment_control=False):
    for index in range(len(tape) + 1):
        part_data = exact_parts(diagrams, stage)
        row = inspect(diagrams, stage, part_data)
        if run_assignment_control and index == len(tape):
            row["assignment_control"] = assignment_control(diagrams, stage, row)
        log.append(row)
        if index < len(tape):
            pair = tape[index]
            if pair[1] not in part_data[1][pair[0]]:
                raise ValueError(f"illegal payment {pair} at {name} after {stage.payments}")
            stage = birth(diagrams, stage, pair)
    return stage


TAPES = {
    "seed": (),
    "first_issuance": ((1, 2),),
    "same_issued_six_inside": ((1, 2), (9, 10), (15, 16)),
    "cross_seed_remainder_inside": ((1, 2), (3, 9), (15, 16)),
    "cross_two_issued_sixes": ((1, 2), (9, 10), (11, 15)),
    "cross_two_issued_sixes_inside": ((1, 2), (9, 10), (11, 15), (21, 22), (3, 4)),
    "cross_two_issued_sixes_outside_then_inside": ((1, 2), (9, 10), (11, 15), (3, 4), (21, 22)),
    "split_closed_issuance": ((1, 2), (9, 10), (11, 15), (16, 21), (17, 22), (18, 23)),
    "births_in_separated_parts": ((1, 2), (9, 10), (11, 15), (16, 21), (17, 22), (18, 23), (19, 20), (3, 4), (45, 46)),
}


def summarize(observations):
    depths = Counter()
    named_depths = Counter()
    strata = Counter()
    whole_counts = Counter()
    part_counts = Counter()
    study_eligible = Counter()
    crossed_counts = Counter()
    multis = 0
    counterexamples = []
    crossed_same_parity_disagreements = []
    for row in observations:
        depth = len(row["payments"])
        depths[depth] += 1
        named_depths[depth] += row.get("named_multiplicity", 1)
        for closed in row["closed"]:
            strata[closed["root_category"] + ("_with_inside" if closed["inside_births"] else "_without_inside")] += 1
            multis += len(closed["parts"]) > 1
            whole = closed["whole"]
            for fiber, counts in [(whole, whole_counts)] + [(part, part_counts) for part in closed["parts"]]:
                counts[f"{fiber['nonempty_count']}/{fiber['including_empty_count']}"] += 1
                if max(fiber["nonempty_count_by_parity"]) > 1 or fiber["nonempty_count"] > 2:
                    counterexamples.append({"payments": row["payments"], "root": closed["root"], "reading": fiber})
            for part in closed["parts"]:
                if closed["inside_births"] and part["outside_names"]:
                    study_eligible[f"{part['nonempty_count']}/{part['including_empty_count']}"] += 1
            if not closed["literal_side_rejoin_agrees"] or closed["nonempty_A_counterexamples"]:
                counterexamples.append({"payments": row["payments"], "closed_side_claim": closed})
        for crossed in row["crossed"]:
            whole = crossed["whole"]
            crossed_counts[f"{whole['nonempty_count']}/{whole['including_empty_count']}"] += 1
            if max(whole["nonempty_count_by_parity"]) > 1:
                crossed_same_parity_disagreements.append({"payments": row["payments"], "root": crossed["root"]})
    return {
        "prefixes_by_births": dict(depths), "named_prefixes_by_births": dict(named_depths),
        "strata": dict(strata), "whole_nonempty_including_empty": dict(whole_counts),
        "part_nonempty_including_empty": dict(part_counts),
        "part_study_eligible_nonempty_including_empty": dict(study_eligible),
        "closed_issuances_spanning_multiple_parts": multis,
        "counterexamples": counterexamples,
        "crossed_least_closure_nonempty_including_empty": dict(crossed_counts),
        "crossed_least_closure_nonempty_same_parity_disagreements": crossed_same_parity_disagreements,
    }


def order_control(named_tapes):
    """Check the same cross-root read with its next inside/outside births swapped."""
    names = ("cross_two_issued_sixes_inside", "cross_two_issued_sixes_outside_then_inside")
    if not all(name in named_tapes for name in names):
        return None
    before, after = [next(closed for closed in named_tapes[name][-1]["closed"] if closed["root"] == 3) for name in names]
    renaming = {name: name + 6 for name in range(27, 33)} | {name: name - 6 for name in range(33, 39)}
    before_whole, after_whole = before["whole"], after["whole"]
    for side in ("inside_names", "outside_names"):
        assert sorted(renaming.get(name, name) for name in before_whole[side]) == list(after_whole[side])
    assert before_whole["fibers"] == after_whole["fibers"]
    assert before["A_counts_all"] == after["A_counts_all"]
    return {"root": 3, "tapes": names, "renaming": renaming, "same_literal_fibers": True}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, default=4, help="census depth excluding the seed")
    parser.add_argument("--output", type=Path, help="write all raw rows and counts to a fresh output")
    parser.add_argument("--pilot", action="store_true", help="skip the longer tapes")
    arguments = parser.parse_args()

    diagrams = Decisions()
    grouped = list(census(diagrams, seed(diagrams), arguments.depth))
    result = {"census": grouped, "named_tapes": {}, "census_nodes": len(diagrams.nodes), "controls": {}}
    for name, tape in TAPES.items():
        if arguments.pilot and len(tape) > 3:
            continue
        diagrams = Decisions()
        rows = []
        stage = read_named(rows, diagrams, seed(diagrams), name, tape, run_assignment_control=len(tape) <= 3)
        result["named_tapes"][name] = rows
        if name == "first_issuance":
            inside = (9, 10, 11)
            outside = tuple(name for name in stage.live if name not in inside)
            result["subset_of_first_issuance"] = fibers(diagrams, diagrams.negate(stage.allowed), inside, outside)
        if name == "split_closed_issuance":
            rejected = birth(diagrams, stage, (3, 19))
            assert rejected.allowed == 1
            result["controls"]["cross_part_proposed_payment"] = {"tape": name, "proposed_pair": (3, 19), "missing_words": 0}
    result["controls"]["independent_birth_order"] = order_control(result["named_tapes"])
    named = [row for rows in result["named_tapes"].values() for row in rows]
    result["summaries"] = {"census": summarize(grouped), "named_tapes": summarize(named)}
    if arguments.output:
        with arguments.output.open("x") as output:
            json.dump(result, output, separators=(",", ":"))
            output.write("\n")
    print(json.dumps(result["summaries"], indent=2))


if __name__ == "__main__":
    main()
