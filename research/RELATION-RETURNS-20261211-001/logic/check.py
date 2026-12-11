"""Read successive whole relations on the closed physical replay."""

import argparse
import importlib.util
import json
import sys
from itertools import product
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver


def load_module(relative, namespaced):
    directory = Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001"
    spec = importlib.util.spec_from_file_location(namespaced, directory / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


REPLAY = load_module("referee/replay.py", "closed_product_referee_replay")
WIDTH = load_module("width/check.py", "closed_product_width_check")
SHARED = (("H", 1, 0), ("A", 1, 5), ("V", 1, 5), ("V", 2, 14))
U = ("H", 3, 0)
GUARDS = (("R1", 3, 7), ("B", 4, 20), ("R0", 5, 15), ("R0", 6, 10))
HEADS = tuple(("H", i, 0) for i in range(4, 8))
COMMON_HEAD = ("H", 2, 0)


def cube(n):
    return frozenset(product((0, 1), repeat=n))


def complement_pair(n):
    word = (1,) * len(SHARED) + (0,) * (n - len(SHARED) - 1) + (1,)
    return {word, tuple(1 - v for v in word)}


def physical_clauses(raw):
    return [tuple(sign * n for n in knot) for knot in sorted(raw) for sign in (1, -1)]


def reading_clauses(names, rows):
    return [tuple(-n if v else n for n, v in zip(names, excluded))
            for excluded in sorted(cube(len(names)) - rows)]


def project(solver, names, assumptions=()):
    return frozenset(row for row in product((0, 1), repeat=len(names))
                     if solver.solve(assumptions=[*assumptions, *(n if v else -n for n, v in zip(names, row))]))


def anchors(trace, a):
    return (trace.a, -trace.b) if a else (-trace.a, trace.b)


def anchored_model(width, a, mode):
    def permitted(row):
        early = row[:len(SHARED)]
        tail = row[len(SHARED):-1]
        output = row[-1]
        if all(v != a for v in early) and tail[0] == a:
            return False
        if output != a or any(v == a for v in tail):
            return True
        if mode == "intact":
            return False
        return mode == "cut" or any(v != a for v in early)

    return frozenset(row for row in cube(width) if permitted(row))


def prefix(trace, head):
    """Keep exactly the first completion prefix of this chronological replay."""
    last = trace.name(head)
    raw = frozenset(knot for knot in trace.raw if max(knot) <= last)
    assert len(raw) == last - 2
    return raw


def observations(trace, depth):
    blocks = (*SHARED, U, *GUARDS[:depth + 1], HEADS[depth])
    names = tuple(trace.name(block) for block in blocks)
    assert len(set(names)) == len(names) and max(names) == names[-1]
    return blocks, names


def old_support(trace, head):
    """Collect every recorded operating knot in the head's ancestry."""
    waiting = [head]
    seen = set()
    erase = set()
    while waiting:
        block = waiting.pop()
        if block is None or block in seen:
            continue
        seen.add(block)
        if block in trace.birth:
            birth = trace.birth[block]
            waiting.extend(birth.inputs)
            erase.update(birth.knots)
    return erase


def verify_intact(trace, depth):
    blocks, names = observations(trace, depth)
    raw = prefix(trace, HEADS[depth])
    with Solver(name="glucose4", bootstrap_with=physical_clauses(raw)) as solver:
        rows = project(solver, names)
        assert rows == cube(len(names)) - complement_pair(len(names))
        for a in (0, 1):
            assert project(solver, names, anchors(trace, a)) == anchored_model(len(names), a, "intact")
    with Solver(name="glucose4", bootstrap_with=physical_clauses(trace.raw)) as solver:
        assert project(solver, names) == rows
    canonical = WIDTH.knotlab_words(rows, names)
    assert canonical["K1_K2_K3"] == [True, True, True]
    return rows, {
        "physical_knots_at_first_completion": len(raw),
        "observations_in_order": blocks,
        "distinction_completion_writes": [n - 2 for n in names],
        "knotlab": canonical,
    }


def verify_q_controls(trace, depth, old_rows):
    _, names = observations(trace, depth)
    raw = prefix(trace, HEADS[depth])
    targets = [("Q0", 1, 5), ("Q1", 2, 14), ("Q0", 4, 20)]
    checks = []
    for q in targets:
        for knot in trace.birth[q].knots:
            if knot not in raw:
                continue
            with Solver(name="glucose4", bootstrap_with=physical_clauses(raw - {knot})) as solver:
                assert project(solver, names) == old_rows
                for a in (0, 1):
                    assert project(solver, names, anchors(trace, a)) == anchored_model(len(names), a, "intact")
            checks.append(knot)
    return checks


def compare(trace, earlier, later, donors, reaches):
    _, old_names = observations(trace, earlier)
    _, names = observations(trace, later)
    raw = prefix(trace, HEADS[later])
    donor_clauses = reading_clauses(old_names, donors)
    assert len(donor_clauses) == 2 and len(names) > len(old_names)
    assert old_names[-1] < names[-1] and old_names[-1] not in names
    assert max(old_names[:-1]) < names[-1]
    old_full, full = cube(len(old_names)), cube(len(names))
    for index in range(len(old_names)):
        proper = frozenset(row[:index] + row[index + 1:] for row in donors)
        kept = old_names[:index] + old_names[index + 1:]
        assert proper == cube(len(kept)) and not reading_clauses(kept, proper)
    proper_clauses = reading_clauses(old_names[:-1], {row[:-1] for row in donors})

    failures = complement_pair(len(names))
    cut_reports = []
    for erased in trace.birth[HEADS[earlier]].knots:
        assert erased in raw
        remaining = raw - {erased}
        cut_clauses = physical_clauses(remaining)
        with Solver(name="glucose4", bootstrap_with=cut_clauses) as solver:
            assert project(solver, old_names) == old_full
            opened = project(solver, names)
            assert opened == full
            for a in (0, 1):
                assert project(solver, names, anchors(trace, a)) == anchored_model(len(names), a, "cut")
        with Solver(name="glucose4", bootstrap_with=cut_clauses + proper_clauses) as solver:
            assert project(solver, names) == full
        with Solver(name="glucose4", bootstrap_with=cut_clauses + donor_clauses) as solver:
            assert project(solver, old_names) == donors
            assert project(solver, names) == reaches
            for a in (0, 1):
                conditioned = project(solver, names, anchors(trace, a))
                assert conditioned == anchored_model(len(names), a, "relation_repaired")
                assert len(conditioned - anchored_model(len(names), a, "intact")) == 15
        with Solver(name="glucose4", bootstrap_with=physical_clauses(remaining | {erased})) as solver:
            assert project(solver, names) == reaches
            for a in (0, 1):
                assert project(solver, names, anchors(trace, a)) == anchored_model(len(names), a, "intact")
        cut_reports.append({"physical_knot": erased,
                            "earlier_and_later_free": [len(old_full), len(opened)],
                            "proper_part_repair_later_words": len(full),
                            "whole_relation_repair_later_words": len(reaches),
                            "physical_replacement_later_words": len(reaches)})

    context_cuts = []
    for erased in trace.birth[COMMON_HEAD].knots:
        with Solver(name="glucose4", bootstrap_with=physical_clauses(raw - {erased}) + donor_clauses) as solver:
            assert project(solver, old_names) == donors and project(solver, names) == full
            for word in failures:
                a = 1 - word[0]
                pins = tuple(n if v else -n for n, v in zip(names, word))
                donor_head_lit = old_names[-1] if a else -old_names[-1]
                assert solver.solve(assumptions=[*anchors(trace, a), *pins, donor_head_lit])
        context_cuts.append(erased)

    ancestry = old_support(trace, HEADS[earlier])
    assert set(trace.birth[COMMON_HEAD].knots) <= ancestry <= raw
    with Solver(name="glucose4", bootstrap_with=physical_clauses(raw - ancestry) + donor_clauses) as solver:
        assert project(solver, old_names) == donors and project(solver, names) == full
    opened_flags = WIDTH.knotlab_words(opened, names)
    assert opened_flags["K1_K2_K3"] == [False, True, True]
    anchored_counts = {mode: [len(anchored_model(len(names), a, mode)) for a in (0, 1)]
                      for mode in ("intact", "cut", "relation_repaired")}
    return {
        "donor_width": len(old_names), "recipient_width": len(names),
        "donor_clauses": donor_clauses, "two_erasures": cut_reports,
        "anchored_word_counts": anchored_counts,
        "common_context_cuts_failing_to_restore": context_cuts,
        "earlier_derivation_operating_knots_removed": len(ancestry),
        "later_words_when_that_context_is_removed": len(full),
        "opened_knotlab": opened_flags,
    }


def replay(cyclic, depths):
    trace = REPLAY.Trace(cyclic=cyclic).line(3)
    readings = [verify_intact(trace, depth) for depth in range(depths)]
    largest = prefix(trace, HEADS[depths - 1])
    with Solver(name="glucose4", bootstrap_with=physical_clauses(largest)) as solver:
        for knot in largest:
            assert project(solver, knot) == REPLAY.MIXED
    for depth, (rows, record) in enumerate(readings):
        record["irrelevant_Q_knots_checked"] = verify_q_controls(trace, depth, rows)
    comparisons = [
        compare(trace, old, new, readings[old][0], readings[new][0])
        for new in range(1, depths) for old in range(new)
    ]
    return {"written_knot_projections_checked": len(largest),
            "readings": [record for _, record in readings], "comparisons": comparisons}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    before = monotonic()
    result = {label: replay(cyclic, 2 if args.pilot else 4)
              for label, cyclic in (("five_knot_cycle", True), ("six_knot_initial_helper", False))}
    result["seconds"] = round(monotonic() - before, 3)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
