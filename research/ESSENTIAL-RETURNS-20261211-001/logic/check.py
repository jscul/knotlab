"""Replay the allowed-state proof on the specified finite restrictions.

From the repository root:
PYTHONPATH=tools .venv/bin/python -B research/ESSENTIAL-RETURNS-20261211-001/logic/check.py
"""

import argparse
import json
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
from subprocess import run
from sys import executable
from time import monotonic

from knotlab.knots import check_knot
from knotlab.relations import Relation
from pysat.solvers import Solver


WORDS = tuple(product((0, 1), repeat=3))
MIXED = frozenset(WORDS[1:-1])
PARTNERS = ((1, 2), (0, 2), (0, 1))

PRODUCT_MEETINGS = {"AB": ("V", "A", "B"), "BA": ("V", "B", "A")}
COUNTER_MOVES = {
    "H": (1, 0), "V": (0, 1), "D": (1, 1), "R": (1, -1), "A": (1, 1), "B": (1, 3),
}
COUNTER_MEETINGS = {
    "VDR": ("V", "D", "R"), "RHV": ("R", "H", "V"), **PRODUCT_MEETINGS,
}
COUNTER_START = (("H", 0, 0), ("D", 0, 0), ("V", 1, 0), ("A", 1, 0))
RETURN_MOVES = {
    "H": (1, 0), "V": (0, 1), "A": (1, 3), "B": (1, 9),
    "G0": (3, 15), "G1": (3, 21), "P0": (0, 1), "P1": (0, 1),
    "Q0": (0, 1), "Q1": (0, 1), "R0": (1, -5), "R1": (1, -7),
}
RETURN_MEETINGS = {
    **PRODUCT_MEETINGS,
    "GVP0": ("G0", "V", "P0"), "GVP1": ("G1", "V", "P1"),
    "XPQ0": ("B", "P0", "Q0"), "XPQ1": ("A", "P1", "Q1"),
    "QGR0": ("Q0", "G0", "R0"), "QGR1": ("Q1", "G1", "R1"),
    "RHV0": ("R0", "H", "V"), "RHV1": ("R1", "H", "V"),
}
RETURN_START = (("H", 0, 0), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14))


def link_knots(left, right):
    return tuple((left[slot], right[a], right[b]) for slot, (a, b) in enumerate(PARTNERS))


def status(sign, odd):
    return tuple(sign ^ (slot == odd) for slot in range(3))


def is_mixed(word):
    return len(set(word)) > 1


@dataclass(frozen=True)
class Occurrence:
    inputs: tuple
    output: tuple
    private: tuple
    links: tuple
    crossings: tuple
    knots: tuple


class Medium:
    """Construct the physical constraints independently of the closure scan."""

    def __init__(self, name, width, height):
        self.name = name
        if name == "counter":
            moves, meetings, seeds = COUNTER_MOVES, COUNTER_MEETINGS, COUNTER_START
            doubled = {"H"}
        else:
            assert name == "returns"
            moves, meetings, seeds = RETURN_MOVES, RETURN_MEETINGS, RETURN_START
            doubled = set(moves)
        self.blocks = {}
        self.sign = {}
        self.odd = {}
        self.parts = {}
        self.stream_links = []
        self.meetings = {}
        self.stream_knots = []
        sites = tuple(product(range(width), range(height)))
        for i, j in sites:
            for kind in moves:
                if name == "counter":
                    sign = (j + (kind in {"D", "R", "A", "B"})) % 2
                    odd = 1 if kind == "H" else 1 + j % 2
                else:
                    sign = int(kind in {"H", "V", "P0", "P1", "Q0", "Q1"})
                    odd = 1
                self.put_block((kind, i, j), sign, odd)
        for i, j in sites:
            for kind, (di, dj) in moves.items():
                left, right = (kind, i, j), (kind, i + di, j + dj)
                if right not in self.blocks:
                    continue
                if kind in doubled:
                    middle = (f"{kind}.middle", i, j)
                    self.put_block(middle, 1 - self.sign[left], 2)
                    self.put_stream_link(left, middle)
                    self.put_stream_link(middle, right)
                else:
                    self.put_stream_link(left, right)
        self.exterior = frozenset(self.blocks)
        for i, j in sites:
            for label, (a, b, c) in meetings.items():
                self.put_meeting((label, i, j), (a, i, j), (b, i, j), (c, i, j))
        self.seeds = tuple(seed for seed in seeds if seed in self.exterior)
        self.stream_knots.extend(self.blocks[seed] for seed in self.seeds)

    def distinction(self, part):
        name = len(self.parts) + 1
        self.parts[name] = part
        return name

    def put_block(self, block, sign, odd):
        assert block not in self.blocks
        self.blocks[block] = tuple(self.distinction(part) for part in range(3))
        self.sign[block] = sign
        self.odd[block] = odd

    def put_stream_link(self, left, right):
        assert self.sign[left] != self.sign[right]
        assert self.odd[left] != self.odd[right]
        self.stream_links.append((left, right))
        self.stream_knots.extend(link_knots(self.blocks[left], self.blocks[right]))

    def put_meeting(self, key, first, second, output):
        assert self.sign[first] != self.sign[second] == self.sign[output]
        name, i, j = key
        x, y, z = ((f"{name}.{port}", i, j) for port in ("x", "y", "z"))
        p, q, r, qq, rr, pp = (self.distinction(part) for part in (0, 1, 2, 1, 2, 0))
        self.blocks[x], self.blocks[y], self.blocks[z] = (p, q, r), (p, qq, rr), (pp, qq, rr)
        self.sign[x], self.sign[y], self.sign[z] = (
            1 - self.sign[first], 1 - self.sign[second], 1 - self.sign[output],
        )
        links = ((first, x), (second, y), (z, output))
        crossings = ((pp, q, rr), (pp, qq, r))
        knots = crossings + tuple(knot for a, b in links
                                  for knot in link_knots(self.blocks[a], self.blocks[b]))
        self.meetings[key] = Occurrence((first, second), output, (x, y, z), links, crossings, knots)

    def physical(self, intervention=None, mode=None):
        """Yield a triple and the letters whose uniform words it rejects."""
        for knot in self.stream_knots:
            yield knot, (0, 1)
        for key, meeting in self.meetings.items():
            chosen = key == intervention
            if chosen and mode == "whole":
                continue
            first = meeting.inputs[0]
            erased = meeting.crossings[2 - self.odd[first]]
            for knot in meeting.knots:
                if chosen and knot == erased:
                    if mode == "one":
                        continue
                    assert mode == "polarity"
                    yield knot, (1 - self.sign[first],)
                else:
                    yield knot, (0, 1)

    def close(self, intervention=None, mode=None):
        """Least closure, keeping the individual inner blocks for comparison."""
        links = list(self.stream_links)
        rules = []
        for key, meeting in self.meetings.items():
            if key == intervention and mode == "whole":
                continue
            links.extend(meeting.links)
            if key != intervention:
                x, y, z = meeting.private
                rules.append((x, y, z))
        made = set(self.seeds)
        while True:
            after = made | {b for a, b in links if a in made}
            after |= {z for x, y, z in rules if x in made and y in made}
            if after == made:
                return made
            made = after


def local_certificate():
    """Exhaustively check completion statuses, private readings and polarity."""
    first, second, output = ((3 * n, 3 * n + 1, 3 * n + 2) for n in range(3))
    p, q, r, qq, rr, pp = range(9, 15)
    private = ((p, q, r), (p, qq, rr), (pp, qq, rr))
    crossings = ((pp, q, rr), (pp, qq, r))
    links = (link_knots(first, private[0]) + link_knots(second, private[1])
             + link_knots(private[2], output))
    cases = 0
    statuses = (None, 1, 2)
    for sign, place, first_mixed, second_odd, output_odd in product(
        (0, 1), (1, 2), (False, True), statuses, statuses,
    ):
        ext = (status(sign, place if first_mixed else None)
               + status(1 - sign, second_odd) + status(1 - sign, output_odd))
        readings = {mode: [] for mode in ("intact", "one", "polarity", "wrong_crossing")}
        gone = 2 - place
        for inner in product((0, 1), repeat=6):
            value = ext + inner
            if not all(is_mixed(tuple(value[n] for n in knot)) for knot in links):
                continue
            core = tuple(tuple(value[n] for n in knot) for knot in crossings)
            row = tuple(not is_mixed(tuple(value[n] for n in block)) for block in private)
            if all(map(is_mixed, core)):
                readings["intact"].append(row)
            if is_mixed(core[1 - gone]):
                readings["one"].append(row)
                if core[gone] != (1 - sign,) * 3:
                    readings["polarity"].append(row)
            if is_mixed(core[gone]):
                readings["wrong_crossing"].append(row)
        an_input_all_equal = not first_mixed or second_odd is None
        intact = output_odd is not None or an_input_all_equal
        assert bool(readings["intact"]) == intact
        assert readings["one"] and readings["polarity"]
        assert bool(readings["wrong_crossing"]) == intact
        for mode, rows in readings.items():
            if rows:
                actual = tuple(any(row[n] for row in rows) for n in range(3))
                expected = (not first_mixed, second_odd is None,
                            mode in ("one", "polarity") or an_input_all_equal)
                assert actual == expected, (sign, place, first_mixed, second_odd, output_odd, mode, actual)
        cases += 1
    return cases


def clauses(physical):
    """Translate each physical triple to its positive and negative clauses."""
    return [tuple(n if letter == 0 else -n for n in knot)
            for knot, forbidden_letters in physical for letter in forbidden_letters]


def source_test(parts, physical):
    """Check all constructed finite-change witnesses from the same solution."""
    split = {n: int(part == 2) for n, part in parts.items()}
    incident = defaultdict(list)
    for k, (knot, forbidden_letters) in enumerate(physical):
        assert {parts[n] for n in knot} == {0, 1, 2}
        assert tuple(split[n] for n in knot) in MIXED
        for n in knot:
            incident[n].append(k)
    maximum = 0
    for n, part in parts.items():
        flips = {n}
        if part == 2:
            flips.update(a for k in incident[n] for a in physical[k][0] if parts[a] == 0)
        affected = {k for a in flips for k in incident[a]}
        assert all(tuple(split[a] ^ (a in flips) for a in physical[k][0]) in MIXED for k in affected)
        maximum = max(maximum, len(flips))
    return maximum


def word_set(solver, block):
    return frozenset(word for word in WORDS
                     if solver.solve(assumptions=[n if v else -n for n, v in zip(block, word)]))


def word_text(rows):
    return sorted("".join(str(int(letter)) for letter in row) for row in rows)


def verdict(rows):
    report = check_knot(Relation(("a", "b", "c"), rows), ("a", "b"), "c")
    return [report.binding, report.loss_on_erasure, report.coexistence]


def check_expected_readings(medium, solver, made):
    """Check every individual projection with exact unsatisfiability and witnesses."""
    for key in sorted(made):
        assert not solver.solve(assumptions=[-n for n in medium.blocks[key]]), (medium.name, key)
    # Complement symmetry gives the other uniform word. For each group, use one
    # witness assignment to certify all its unmade blocks simultaneously.
    exterior = []
    for key in sorted(medium.exterior):
        word = status(medium.sign[key], medium.odd[key] if key in made else None)
        exterior.extend(n if v else -n for n, v in zip(medium.blocks[key], word))
    assert solver.solve(assumptions=exterior), medium.name
    # A meeting's three inner blocks overlap, so pin one port per occurrence
    # at a time. Distinct meetings have disjoint private distinctions.
    for port in range(3):
        inner = [meeting.private[port] for meeting in medium.meetings.values()]
        all_equal = [n if medium.sign[key] else -n
                     for key in inner if key not in made for n in medium.blocks[key]]
        assert solver.solve(assumptions=exterior + all_equal), (medium.name, port)


def compare(medium, expected, intervention=None, mode=None, read=()):
    physical = tuple(medium.physical(intervention, mode))
    knots = {tuple(sorted(knot)) for knot, _ in physical}
    assert len(knots) == len(physical)
    if intervention:
        original = {tuple(sorted(knot)) for knot, _ in medium.physical()}
        meeting = medium.meetings[intervention]
        removed = original - knots
        if mode == "whole":
            assert removed == {tuple(sorted(knot)) for knot in meeting.knots}
        if mode == "one":
            first = meeting.inputs[0]
            assert removed == {tuple(sorted(meeting.crossings[2 - medium.odd[first]]))}
        if mode == "polarity":
            assert not removed and len(clauses(physical)) == 2 * len(original) - 1
        assert knots <= original
    maximum = source_test(medium.parts, physical)
    with Solver(name="glucose4", bootstrap_with=clauses(physical)) as solver:
        assert solver.solve()
        if expected is not None:
            # Non-polarity controls are complement-symmetric. The shared split
            # witnesses give all six mixed words, so a zero-word query suffices.
            try:
                check_expected_readings(medium, solver, expected)
            except AssertionError as exc:
                raise AssertionError((medium.name, intervention, mode, exc.args)) from exc
        explicit = {key: word_set(solver, medium.blocks[key]) for key in read}
    return {"physical_knots": len(knots), "largest_source_change": maximum}, explicit


def knotlab_raw(medium, target, descendant):
    """Use knotlab's own exhaustive witness quantification on a raw finite piece."""
    meeting = medium.meetings[target]
    assert set(meeting.inputs) <= set(medium.seeds)
    assert (meeting.output, descendant) in medium.stream_links
    initial = [*meeting.knots, *(medium.blocks[key] for key in meeting.inputs)]
    initial.extend(link_knots(medium.blocks[meeting.output], medium.blocks[descendant]))
    marked = meeting.crossings[2 - medium.odd[meeting.inputs[0]]]
    results = {}
    for mode in ("intact", "one", "polarity"):
        physical = [(knot, (0, 1)) for knot in initial if knot != marked or mode == "intact"]
        if mode == "polarity":
            sign = medium.sign[meeting.inputs[0]]
            physical.append((marked, (1 - sign,)))
        cnf = clauses(physical)
        visible = tuple(f"v{n}" for n in medium.blocks[descendant])
        all_names = {f"v{abs(n)}" for clause in cnf for n in clause}
        witnesses = sorted(all_names - set(visible))
        encoded = "; ".join(" ".join(f"{'~' if n < 0 else ''}v{abs(n)}" for n in clause) for clause in cnf)
        completed = run([executable, "-B", "-m", "knotlab", "check", "--cnf", encoded,
                         "--loops", *visible[:2], "--contact", visible[2],
                         "--witnesses", *witnesses, "--json"],
                        capture_output=True, text=True, check=True)
        report = json.loads(completed.stdout)
        rows = set(report["allowed"])
        expected = {"intact": MIXED, "one": frozenset(WORDS),
                    "polarity": MIXED | {(medium.sign[descendant],) * 3}}[mode]
        assert rows == set(word_text(expected)), (mode, rows)
        results[mode] = {"allowed": sorted(rows),
                         "K1_K2_K3": [report[key] for key in ("binding", "loss_on_erasure", "coexistence")]}
    return results


COUNTER_CASES = (
    (("AB", 1, 0), (("B", 2, 3), ("A", 2, 3), ("B", 4, 9)), (("A", 1, 0), ("A", 4, 3), ("V", 4, 0))),
    (("BA", 2, 3), (("A", 3, 4), ("A", 4, 5), ("B", 4, 5)), (("B", 2, 3), ("B", 4, 9), ("V", 4, 0))),
)
RETURN_CASES = (
    (("AB", 1, 5), (("B", 2, 14), ("A", 2, 14), ("V", 2, 0), ("V", 4, 0), ("A", 4, 20)),
     (("V", 1, 0), ("A", 1, 5), ("A", 4, 14))),
    (("BA", 2, 14), (("A", 3, 17), ("A", 4, 20), ("V", 4, 0), ("B", 4, 20)),
     (("V", 2, 0), ("B", 2, 14), ("A", 4, 14))),
)


def reading_changes(medium, cases):
    baseline = medium.close()
    baseline_pulses = {i for kind, i, j in baseline if kind == "V" and j == 0}
    assert baseline_pulses == {1, 2, 4}
    reads = {block for selected, later, keep in cases
             for block in (medium.meetings[selected].output, *later, *keep)}
    intact, intact_words = compare(medium, baseline, read=sorted(reads))
    records = []
    unused = ("AB", 3, 0)
    assert not (baseline & set(medium.meetings[unused].inputs))
    unused_checks = {}
    for mode in ("one", "whole"):
        expected = medium.close(unused, mode)
        assert expected == baseline
        unused_checks[mode], _ = compare(medium, expected, unused, mode)
    for selected, later, keep in cases:
        meeting = medium.meetings[selected]
        altered = (meeting.output, *later)
        assert set((*altered, *keep, *meeting.inputs)) <= baseline
        one = medium.close(selected, "one")
        whole = medium.close(selected, "whole")
        assert one & medium.exterior == whole & medium.exterior
        assert set(altered) <= baseline - one
        assert set((*keep, *meeting.inputs)) <= one
        expected_pulses = {i for i in baseline_pulses if medium.name == "counter" or i <= selected[1]}
        assert {i for kind, i, j in one if kind == "V" and j == 0} == expected_pulses
        results = {}
        projected = {}
        for mode, made in (("one", one), ("whole", whole)):
            stats, rows = compare(medium, made, selected, mode, read=(*altered, *keep))
            assert all(intact_words[key] == MIXED and rows[key] == frozenset(WORDS) for key in altered)
            assert all(rows[key] == intact_words[key] == MIXED for key in keep)
            results[mode] = {**stats, "exterior_blocks_gaining_all_equal_words": len((baseline - made) & medium.exterior)}
            projected[mode] = rows[meeting.output]
        reverse = ("BA" if selected[0] == "AB" else "AB", *selected[1:])
        reverse_checks = {}
        for mode in ("one", "whole"):
            complement = medium.close(reverse, mode)
            ports = medium.meetings[reverse].private
            assert baseline - complement == (set(ports) if mode == "whole" else {ports[2]})
            reverse_checks[mode], _ = compare(medium, complement, reverse, mode)
        _, wrong = compare(medium, None, selected, "polarity", read=(meeting.output, later[0]))
        for key, row in wrong.items():
            assert row == MIXED | {(medium.sign[key],) * 3}
        records.append({
            "selected": selected, "output": meeting.output, "descendants_read": later,
            "made_readings_preserved": keep, "physical_cut_index": 3 - medium.odd[meeting.inputs[0]],
            "intact_output_words": word_text(intact_words[meeting.output]),
            "cut_output_words": word_text(projected["one"]),
            "output_K1_K2_K3": {"intact": verdict(intact_words[meeting.output]), "cut": verdict(projected["one"])},
            "pulse_indices_after_cut": sorted(expected_pulses),
            "one": results["one"], "whole": results["whole"],
            "omitting_reciprocal_only_changes_its_private_readings": reverse_checks,
            "wrong_polarity_words": {str(block): word_text(words) for block, words in wrong.items()},
        })
    return {
        "registered_blocks": len(medium.blocks), "distinctions": len(medium.parts),
        "intact": intact, "unused_omission_changes_no_reading": unused_checks, "cases": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("local", "counter", "returns"))
    args = parser.parse_args()
    start = monotonic()
    results = {"local_completion_cases": local_certificate()}
    if args.only in (None, "counter"):
        medium = Medium("counter", 5, 10)
        results["counter"] = reading_changes(medium, COUNTER_CASES)
        results["counter"]["raw_knotlab_descendant"] = knotlab_raw(medium, ("AB", 1, 0), ("B", 2, 3))
    if args.only in (None, "returns"):
        medium = Medium("returns", 5, 22)
        results["returns"] = reading_changes(medium, RETURN_CASES)
    results["seconds"] = round(monotonic() - start, 3)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
