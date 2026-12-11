"""Compare literal allowed states after substituting the earlier arrival at 4."""

import argparse
import importlib.util
import json
import resource
import sys
from itertools import product
from pathlib import Path
from time import monotonic

from pysat.solvers import Solver


def load(relative, name):
    base = Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001"
    spec = importlib.util.spec_from_file_location(name, base / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


TRACE = load("referee/replay.py", "rival_original_trace")
READ = load("finite/reader.py", "rival_original_offers")
WIDTH = load("width/check.py", "rival_canonical_word_check")


def guide_v(count):
    _, j, _ = TRACE.selected(count)
    return ("V", count, j)


def returned(count, distance):
    e, j, _ = TRACE.selected(count)
    return (f"R{e}", count + distance, j - distance * (5 + 2 * e))


def guide_q(count):
    e, j, _ = TRACE.selected(count)
    return (f"Q{e}", count, j)


def clauses(rows):
    return [tuple(s * n for n in knot) for knot in rows for s in (1, -1)]


def pins(names, word):
    return tuple(name if bit else -name for name, bit in zip(names, word, strict=True))


def words_text(rows):
    return ["".join(map(str, row)) for row in sorted(rows)]


def allowed_words(solver, names, fixed=()):
    return frozenset(row for row in product((0, 1), repeat=len(names))
                     if solver.solve(assumptions=[*fixed, *pins(names, row)]))


def opposite(rows):
    return frozenset(tuple(1 - bit for bit in word) for word in rows)


def observation(count):
    """The ordered lists of the closed hidden-product check."""
    early = (("H", 1, 0), ("A", 1, 5), *(guide_v(p) for p in (1, 2, 4) if p <= count))
    interior = tuple(returned(p, index) for p in (1, 2, 4, 8, 16, 32) if p < count
                     for index in (1, 2) if index < p)
    return (*early, *interior, ("H", count + 1, 0), returned(count, 1), ("H", count + 2, 0))


def expected_at_zero(words):
    return frozenset(word for word in words if
                     not (all(word[:-3]) and not word[-3])
                     and not (word[-3:] == (1, 1, 0)))


def validate_original(rows, trace, core):
    known = {trace.a, trace.b}
    for i, (u, v, fresh) in enumerate(rows):
        assert {u, v} <= known and fresh not in known
        assert fresh == i + 3
        if i:
            read = READ.read_knots(rows[:i], seed_count=core)
            assert read.error is None and frozenset((u, v)) in read.pairs, (core, i, (u, v))
        known.add(fresh)
    final = READ.read_knots(rows, seed_count=core)
    typed, = final.assignments
    assert typed.signals == {name: block for block, name in trace.names.items() if name in known}
    return len(rows) - 1


def replace(knot, original, substitute):
    assert original in knot and substitute not in knot and original != knot[-1]
    assert substitute < knot[-1]
    return tuple(substitute if name == original else name for name in knot)


def compare_offers(rows, core, first, altered):
    prefix = [knot for knot in rows if max(knot) < first[-1]]
    reading = READ.read_knots(prefix, seed_count=core)
    assert reading.error is None and len(reading.assignments) == 1
    actual_pair, refused = frozenset(first[:2]), frozenset(altered[:2])
    assert actual_pair in reading.pairs and refused not in reading.pairs
    action = READ.action_on_pair(*actual_pair, reading.assignments[0])
    assert action is not None
    return {"original": sorted(actual_pair), "refused": sorted(refused),
            "original_offer_count": len(reading.pairs), "action": action.action, "target": action.target}


def variants(trace, rows, core):
    _, _, x = TRACE.selected(4)
    v, arrival = trace.birth[x].inputs
    back, _ = trace.birth[arrival].inputs
    advance = TRACE.shifted(x)
    assert v == guide_v(4)
    assert trace.birth[advance].inputs == (x, arrival)
    assert TRACE.shifted(back) == arrival
    meeting_first = trace.birth[x].knots[0]
    advance_first = trace.birth[advance].knots[0]
    earlier = trace.name(back)
    arriving = trace.name(arrival)
    changes_b = {meeting_first: replace(meeting_first, arriving, earlier)}
    changes_c = {**changes_b, advance_first: replace(advance_first, arriving, earlier)}
    copies = {}
    for version, edits in (("A", {}), ("B", changes_b), ("C", changes_c)):
        edited = [edits.get(row, row) for row in rows]
        assert len(set(edited)) == len(rows)
        assert set().union(*edited) == set().union(*rows)
        assert set(edited) - set(rows) == set(edits.values())
        assert set(rows) - set(edited) == set(edits)
        assert all(len(set(k)) == 3 for k in edited)
        assert all(trace.b not in k or trace.a in k and max(k) <= 2 + core for k in edited)
        copies[version] = (edited, edits)
    roles = {"arrival": arrival, "pred": back, "meeting_product": x, "first_advance": advance}
    offers = {"meeting": compare_offers(rows, core, meeting_first, changes_b[meeting_first]),
              "first_advance": compare_offers(rows, core, advance_first, changes_c[advance_first])}
    return copies, roles, offers


def compare_omission(raw, knots, names, excluded, anchor_signs, expected_release):
    outcomes = []
    for erased in knots:
        assert raw.count(erased) == 1
        surviving = [row for row in raw if row != erased]
        with Solver(name="glucose4", bootstrap_with=clauses(surviving)) as solver:
            signs_by_word = [[sign for sign, fixed in enumerate(anchor_signs)
                              if solver.solve(assumptions=[*fixed, *pins(names, word)])]
                             for word in excluded]
            absolute = [solver.solve(assumptions=pins(names, word)) for word in excluded]
            assert absolute == [bool(signs) for signs in signs_by_word]
        assert absolute == [expected_release, expected_release], (erased, absolute)
        outcomes.append(signs_by_word)
    assert len(outcomes) == 2 and outcomes[0] == outcomes[1]
    return {"released": expected_release, "knots_tested_separately": knots,
            "accepting_anchor_values_in_excluded_word_order": outcomes[0]}


def comparison(trace, copies, roles, count):
    observed = observation(count)
    names = tuple(trace.name(block) for block in observed)
    assert len(set(names)) == len(names) == 2 * (count.bit_length() - 1) + 5
    words = frozenset(product((0, 1), repeat=len(names)))
    expected0 = expected_at_zero(words)
    expected1 = opposite(expected0)
    expected = expected0 | expected1
    excluded = tuple(sorted(words - expected))
    assert len(excluded) == 2 and all(x != y for x, y in zip(*excluded, strict=True))
    anchors = ((-trace.a, trace.b), (trace.a, -trace.b))
    by_copy = {}
    canonical = None
    for label, (raw, edits) in copies.items():
        with Solver(name="glucose4", bootstrap_with=clauses(raw)) as solver:
            at_zero = allowed_words(solver, names, anchors[0])
            assert at_zero == expected0, (count, label, words_text(expected0 - at_zero)[:4],
                                          words_text(at_zero - expected0)[:4])
            # The raw clauses are complement symmetric. The other original
            # name occurs only in start knots, so any equal-anchor solution
            # also extends with that other name opposite the first.
            at_one = opposite(at_zero)
            if count <= 8:
                assert allowed_words(solver, names, anchors[1]) == at_one
                assert WIDTH.projection(solver, names) == at_zero | at_one
            else:
                assert all(not solver.solve(assumptions=pins(names, word)) for word in excluded)
        assert at_zero | at_one == expected
        if canonical is None:
            canonical = WIDTH.knotlab_words(at_zero | at_one, names)
            assert canonical["K1_K2_K3"] == [True, True, True]
        selected = []

        def by_output(which, verdict):
            written = tuple(edits.get(row, row) for row in trace.birth[which].knots)
            return compare_omission(raw, written, names, excluded, anchors, verdict)

        for p in (1, 2, 4, 8, 16, 32):
            if p > count:
                break
            _, _, x = TRACE.selected(p)
            selected.append({"p": p, "product": by_output(x, True),
                             "H_use": by_output(("H", p + 1, 0), True),
                             "Q_use": by_output(guide_q(p), False)})
        arrival_released = label == "A" or (label == "B" and count > 4)
        by_copy[label] = {
            "fixed_a_words": [len(at_zero), len(at_one)],
            "unconditioned_words": len(at_zero | at_one), "selected_uses": selected,
            "arrival_omission": by_output(roles["arrival"], arrival_released),
            "predecessor_omission": by_output(roles["pred"], True),
        }
    for forgotten in range(len(names)):
        shadow = {row[:forgotten] + row[forgotten + 1:] for row in expected}
        assert len(shadow) == 1 << (len(names) - 1)
    opened = WIDTH.knotlab_words(words, names)
    assert opened["K1_K2_K3"] == [False, True, True]
    return {"T": count, "observed_blocks_in_order": observed, "observed_actual_names": names,
            "width": len(names), "direct_enumeration_of_both_anchor_values": count <= 8,
            "intact_knotlab": canonical, "released_knotlab": opened, "copies": by_copy}


def replay(core, targets):
    maximum = max(targets)
    trace = TRACE.Trace(cyclic=core == 5).line(max(4, maximum.bit_length()))
    _, _, x = TRACE.selected(4)
    last = max(trace.name(("H", maximum + 2, 0)), trace.name(TRACE.shifted(x)))
    rows = sorted((knot for knot in trace.raw if max(knot) <= last), key=max)
    valid_writes = validate_original(rows, trace, core)
    copies, roles, offers = variants(trace, rows, core)
    arrival = trace.name(roles["arrival"])
    uses_of_arrival = {label: [row for row in raw if arrival in row and max(row) > arrival]
                       for label, (raw, _) in copies.items()}
    assert [len(uses_of_arrival[label]) for label in "ABC"] == [2, 1, 0]
    results = [comparison(trace, copies, roles, t) for t in targets]
    return {"start": core, "physical_knots_kept": len(rows), "original_legal_prefixes_checked": valid_writes,
            "intervention_blocks": roles, "intervention_names": {k: trace.name(v) for k, v in roles.items()},
            "original_offer_checks": offers,
            "later_knots_using_arrival": uses_of_arrival,
            "changed_knots": {label: list(edits.items()) for label, (_, edits) in copies.items()},
            "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    began = monotonic()
    results = [replay(core, (4,) if args.pilot else (4, 8, 16, 32))
               for core in ((5,) if args.pilot else (5, 6))]
    status = Path("/proc/self/status").read_text().splitlines()
    peak = next(int(line.split()[1]) for line in status if line.startswith("VmHWM:"))
    print(json.dumps({"starts": results, "seconds": round(monotonic() - began, 3),
                      "address_space_cap_bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
                      "peak_resident_kib": peak}, indent=2))


if __name__ == "__main__":
    main()
