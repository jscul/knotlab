"""Replay the registered repeated choice on one whole history per start and order."""

import argparse
import importlib.util
import json
import resource
import sys
from collections import Counter
from pathlib import Path
from random import Random
from time import monotonic

from pysat.solvers import Solver


def import_replay(relative, name):
    path = Path(__file__).resolve().parents[1] / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


BASE = import_replay("replay/check.py", "prior_choice_replay")
BINDING = import_replay("relations.py", "ordered_pair_closure")
PRODUCT_HELPER = Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001" / "finite" / "reader.py"
READER_SPEC = importlib.util.spec_from_file_location("repeat_role_scoring", PRODUCT_HELPER)
READER = importlib.util.module_from_spec(READER_SPEC)
sys.modules[READER_SPEC.name] = READER
READER_SPEC.loader.exec_module(READER)


def earlier(trace, limit):
    names = [trace.a, trace.name(("H", 1, 0))]
    for n in range(limit.bit_length() - 1):
        p = 1 << n
        e, j, x = BASE.selected(p)
        names.append(trace.name(x))
        names.extend(trace.name((f"R{e}", p + i, j - i * (5 + 2 * e))) for i in (1, 2) if i < p)
    return (*names, trace.name(("H", limit, 0)))


def plan(trace, last, delayed):
    stop = trace.name(("H", last + 1, 0))
    chronological = sorted((row for row in trace.raw if max(row) <= stop), key=max)
    if not delayed:
        return chronological
    pull = {}
    moved = set()
    for count in (4, 8, 16):
        if count > last:
            break
        e, j, x = BASE.selected(count)
        step = 5 + 2 * e
        advance = 9 if x[0] == "B" else 3
        returns = [(f"R{e}", count + i, j - i * step) for i in range(1, count + 1)]
        product_advances = [(x[0], count + i, j + i * advance) for i in range(1, count + 1)]
        k = trace.birth[("H", count + 1, 0)].knots[0]
        ready = sorted((row for block in (*returns, *product_advances) for row in trace.birth[block].knots), key=max)
        assert not (set(ready) & moved) and len(ready) == 4 * count
        moved.update(ready)
        pull[k] = ready
    rows = []
    for row in chronological:
        if row not in moved:
            rows.extend(pull.get(row, ()))
            rows.append(row)
    assert len(rows) == len(set(rows)) and set(rows) == (set(chronological) | moved)
    return rows


def decode_roles(rows, start):
    scored = READER.read_knots(rows, seed_count=start)
    assert scored.error is None and len(scored.assignments) == 1
    return scored


def initialize(rows, lists):
    common, thirds, finishing, makers, pending = BASE.raw_makers(rows)
    assert not pending
    missing = BASE.prior_missing_words(rows, lists)
    a, old_outputs, initial, older = BASE.recover_requirements(lists, missing, common, thirds, finishing, makers)
    return a, set(older) | {initial}, old_outputs, missing


def verify_initial(a, roots, heads, roles):
    typed = roles.assignments[0]
    by_role = {role: name for name, role in typed.signals.items()}
    keys = (("A", 1, 5), BASE.selected(1)[2], BASE.selected(2)[2])
    assert roots == {by_role[key] for key in keys} and a == typed.a
    assert heads == tuple(by_role[("H", p, 0)] for p in (2, 4))


def locate_h(w, makers):
    last_common = None
    distance = 0
    while w in makers:
        u, v = tuple(makers[w])
        successive = [(old, new) for old, new in ((u, v), (v, u)) if old in makers.get(new, ())]
        assert len(successive) <= 1, ("two directly related input orientations", w)
        if not successive:
            break
        (last_common, w), = successive
        distance += 1
    assert last_common is not None, ("no directly related input", w)
    return last_common, distance


def evidence(a, s, makers):
    completed = set(makers)
    assert a not in completed
    implications = [(*inputs, end) for end, inputs in makers.items()]
    available = completed - s
    matches = BINDING.all_bindings(s, available, BINDING.closure_service(implications))
    return matches, BINDING.select(matches), len(available)


def decide(rows, a, s):
    common, _, finishing, makers, pending = BASE.raw_makers(rows)
    assert finishing == a and a in common
    matches, survivors, available = evidence(a, s, makers)
    answer = update = witness = head = distance = None
    assert len(survivors) <= 1, ("multiple surviving products", survivors)
    if survivors:
        c, = survivors
        witnesses = {w for w, end in matches if end == c}
        assert len(witnesses) == 1, ("unexpected successful extra names", c, witnesses)
        witness, = witnesses
        head, distance = locate_h(witness, makers)
        pair = frozenset((head, c))
        assert len(pair) == 2
        if any(pair <= set(row) for row in rows):
            update = c
            _, later, _ = evidence(a, s | {c}, makers)
            assert not later, ("another product immediately after updating", later)
        else:
            answer = pair
    return {"offer": answer, "update": update, "witness": witness, "head": head, "steps_to_H": distance,
            "available": available, "matches": matches, "survivors": survivors, "pending": pending}


def doubling(h):
    return h >= 4 and h & (h - 1) == 0


def standard_action(pair, reading):
    if pair is None:
        return None
    ir = reading.assignments[0]
    return READER.action_on_pair(*pair, ir)


def classify(action, reading):
    if action is None:
        return None
    kind, i, j = action.target
    typed = reading.assignments[0]
    if action.action == "advance":
        source = typed.signals[action.inputs[0]]
        if kind == "H":
            return "doubling_H" if doubling(source[1]) else "interior_H"
        if kind == "V" and j == 1 and source[1] >= 4:
            return "first_V"
        return None
    if kind == "V" and j == 0 and i >= 4:
        return "terminal_return"
    return None


def check_relabeling(decision, other, rename):
    for key in ("update", "witness", "head"):
        assert other[key] == (None if decision[key] is None else rename[decision[key]])
    for key in ("steps_to_H", "available"):
        assert other[key] == decision[key]
    for key in ("offer", "survivors"):
        expected = None if decision[key] is None else {rename[n] for n in decision[key]}
        assert other[key] == expected
    assert other["matches"] == {(rename[w], rename[c]) for w, c in decision["matches"]}
    assert other["pending"] == {rename[n]: {rename[v] for v in names} for n, names in decision["pending"].items()}


def check_physical_bindings(rows, a, roots, matches):
    with Solver(name="glucose4", bootstrap_with=BASE.formulas(rows)) as sat:
        for w, c in matches:
            BINDING.check_all_words(sat, (a, *sorted(roots), w, c))
    return len(matches)


def replay(start, last, delayed):
    trace = BASE.Trace(cyclic=start == 5).line(6)
    sequence = plan(trace, last, delayed)
    init = trace.name(("H", 4, 0)) - 2
    assert sequence[init - 1] == trace.birth[("H", 4, 0)].knots[-1]
    active = sequence[:init]
    known = set(active[0][:2])
    for i, row in enumerate(active):
        c, u, new = row
        assert {c, u} <= known and new not in known
        if i:
            reading = READER.read_knots(active[:i], seed_count=start)
            assert reading.error is None and frozenset((c, u)) in reading.pairs
        known.add(new)
    ir = decode_roles(active, start)
    lists = [earlier(trace, p) for p in (2, 4)]
    a, roots, heads, missing = initialize(active, lists)
    verify_initial(a, roots, heads, ir)
    initial_roots = sorted(roots)

    names = sorted(set().union(*sequence))
    rng = Random(20261211 + start + int(delayed))
    rename = dict(zip(names, rng.sample(names, len(names)), strict=True))

    def scramble(rows):
        result = [tuple(rename[n] for n in reversed(row)) for row in rows]
        rng.shuffle(result)
        return result

    aliased = [tuple(rename[n] for n in reversed(reading)) for reading in lists]
    alternate_initial = scramble(active)
    renamed_a, other_roots, alias_heads, other_missing = initialize(alternate_initial, aliased)
    assert renamed_a == rename[a] and other_roots == {rename[n] for n in roots}
    assert alias_heads == tuple(rename[n] for n in heads)
    assert [tuple(sorted(w[::-1] for w in pair)) for pair in missing] == [tuple(sorted(pair)) for pair in other_missing]
    verify_initial(renamed_a, other_roots, alias_heads, decode_roles(alternate_initial, start))

    tally = Counter()
    silences = Counter()
    updates = []
    chronology = set()
    finished_guide_counts = []
    preceding_action = None
    preceding_ir = ir
    for index in range(init, len(sequence) + 1):
        if index != init:
            ir = decode_roles(active, start)
        typed = ir.assignments[0]
        actual_categories = {pair: classify(standard_action(pair, ir), ir) for pair in ir.pairs}
        actual_guides = {pair for pair, category in actual_categories.items() if category == "doubling_H"}
        assert len(actual_guides) <= 1
        if not actual_guides:
            for category in ("interior_H", "terminal_return", "first_V"):
                if category in actual_categories.values():
                    silences[category] += 1
        result = decide(active, a, roots)
        other = decide(scramble(active), renamed_a, other_roots)
        check_relabeling(result, other, rename)
        tally["prefixes"] += 1
        tally["ordered_pairs"] += result["available"] * (result["available"] - 1)
        tally["positive_bindings"] += len(result["matches"])
        answer = result["offer"]
        assert actual_guides == (set() if answer is None else {answer}), (
            start, delayed, index, result, actual_guides, typed.signals,
        )
        tally["silences" if answer is None else "correct_offers"] += 1
        for p in (4, 8, 16):
            if p <= last and any(affair.target == BASE.selected(p)[2] for affair in typed.unfinished.values()):
                assert answer is None
                chronology.add(p)
        if result["update"] is not None:
            assert classify(preceding_action, preceding_ir) == "doubling_H"
            x = preceding_action.inputs[1]
            h = preceding_action.inputs[0]
            p = preceding_action.target[1] - 1
            assert result["update"] == x and result["head"] == h and answer is None
            e, j, x_block = BASE.selected(p)
            assert typed.signals[x] == x_block
            return_end = (f"R{e}", 2 * p, 0)
            advance = 9 if x_block[0] == "B" else 3
            used = set(typed.signals.values())
            challenge_ready = (return_end in used and (f"Q{e}", p, j) in used
                               and (x_block[0], p + 2, j + 2 * advance) in used)
            assert challenge_ready == delayed
            updates.append({"guide_count": p, "write": index, "H_pair": [h, x],
                            "steps_recovering_H": result["steps_to_H"], "S_size_after": len(roots) + 1,
                            "Q_terminal_R_and_two_X_advances_complete": challenge_ready})
            roots.add(result["update"])
            other_roots.add(other["update"])
        elif classify(preceding_action, preceding_ir) == "doubling_H":
            raise AssertionError(("missing update at claim", index))

        if index == len(sequence):
            assert answer is None and result["update"] is None
            break
        row = sequence[index]
        c, u, new = row
        assert {c, u} <= known and new not in known and frozenset((c, u)) in ir.pairs
        next_pair = frozenset((c, u))
        preceding_action = standard_action(next_pair, ir)
        if classify(preceding_action, ir) == "doubling_H":
            tally["positive_bindings_read_directly_on_knots"] += check_physical_bindings(active, a, roots, result["matches"])
        if preceding_action is None and any(n in typed.unfinished for n in next_pair):
            d, = (n for n in next_pair if n in typed.unfinished)
            target = typed.unfinished[d].target
            if target[0] == "H" and doubling(target[1] - 1):
                finished_guide_counts.append(target[1] - 1)
                assert answer is None
        preceding_ir = ir
        known.add(new)
        active.append(row)
    expected = [p for p in (4, 8, 16) if p <= last]
    assert [record["guide_count"] for record in updates] == expected == finished_guide_counts == sorted(chronology)
    expected_silences = {"terminal_return", "first_V"}
    if last > 4:
        expected_silences.add("interior_H")
    assert expected_silences <= set(silences)
    return {"start": start, "order": "delayed_H" if delayed else "ordinary", "initial_prefix_knots": init,
            "initial_S": initial_roots, "final_S_size": len(roots), "tallies_per_representation": dict(tally),
            "silences_with_other_offers": dict(silences), "updates": updates,
            "guide_product_claims_observed_before_finish": sorted(chronology),
            "finished_H_advances": finished_guide_counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    started = monotonic()
    last = 4 if args.pilot else 16
    histories = [replay(start, last, delayed) for start in ((5,) if args.pilot else (5, 6)) for delayed in (False, True)]
    status = Path("/proc/self/status").read_text().splitlines()
    resident = next(int(line.split()[1]) for line in status if line.startswith("VmHWM:"))
    print(json.dumps({"histories": histories, "seconds": round(monotonic() - started, 3),
                      "address_space_cap_bytes": resource.getrlimit(resource.RLIMIT_AS)[0],
                      "peak_resident_kib": resident}, indent=2))


if __name__ == "__main__":
    main()
