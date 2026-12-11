"""Check published legal prefixes and the full candidate-maker exchange."""

import argparse
import importlib.util
import json
import sys
from itertools import product
from pathlib import Path
from random import Random
from time import monotonic

from pysat.solvers import Solver


def load(relative, module_name):
    directory = Path(__file__).resolve().parents[2] / "PRODUCT-HELPER-20261211-001"
    spec = importlib.util.spec_from_file_location(module_name, directory / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


TRACE = load("referee/replay.py", "challenge_prior_trace")
READ = load("finite/reader.py", "challenge_unmarked_reader")
WIDTH = load("width/check.py", "challenge_knotlab_tools")
BITS2 = tuple(product((0, 1), repeat=2))
BITS3 = tuple(product((0, 1), repeat=3))


def clause_list(knots):
    return [tuple(sign * n for n in sorted(knot)) for knot in knots for sign in (1, -1)]


def pins(names, word):
    return tuple(n if value else -n for n, value in zip(names, word, strict=True))


def complement(word):
    return tuple(1 - v for v in word)


def projection(solver, names):
    """One representative per complementary pair, exact for these physical knots."""
    rows = set()
    for suffix in product((0, 1), repeat=len(names) - 1):
        row = (0, *suffix)
        if solver.solve(assumptions=pins(names, row)):
            rows.update((row, complement(row)))
    return rows


def earlier(trace, stop):
    names = [trace.a, trace.name(("H", 1, 0))]
    for n in range(stop.bit_length() - 1):
        p = 1 << n
        e, j, selected = TRACE.selected(p)
        names.append(trace.name(selected))
        names.extend(trace.name((f"R{e}", p + i, j - (5 + 2 * e) * i))
                     for i in (1, 2) if i < p)
    return (*names, trace.name(("H", stop, 0)))


def check_writes(before, new, core):
    history = list(before)
    known = set().union(*history) if history else {1, 2}
    for c, u, fresh in new:
        assert {c, u} <= known and fresh not in known
        if history:
            reading = READ.read_knots(history, seed_count=core)
            assert frozenset((c, u)) in reading.pairs, (c, u, fresh)
        history.append((c, u, fresh))
        known.add(fresh)
    return history


def offer_control(sequence, core, h, x, p):
    reading = READ.read_knots(sequence, seed_count=core)
    preferred = frozenset((h, x))
    other = frozenset((h, p))
    assert len(reading.assignments) == 1 and preferred in reading.pairs and other not in reading.pairs
    return reading.pairs


def allowed_local(a, v):
    return tuple((u, d, out) for u, d, out in BITS3
                 if len({u, d, v}) > 1 and len({d, a, out}) > 1)


def verify_joint(before, after, old, a, v, y, g, dx, dp, x, p, makers):
    """Exact cylinder test, followed by a two-copy local extension."""
    before_sets = {frozenset(row) for row in before}
    after_sets = {frozenset(row) for row in after}
    assert after_sets - before_sets == makers and before_sets <= after_sets
    earlier_names = set().union(*before_sets)
    assert set((*old, v, y, g)) <= earlier_names
    assert not ({dx, dp, x, p} & earlier_names)
    assert len(set((*old, v, y, g, dx, dp, x, p))) == len(old) + 7
    swap = {y: g, g: y, dx: dp, dp: dx, x: p, p: x}
    assert {frozenset(swap.get(n, n) for n in knot) for knot in makers} == makers
    context = (*old, v)
    assert context[0] == a
    with Solver(name="glucose4", bootstrap_with=clause_list(before_sets)) as solver:
        old_plus_v = projection(solver, context)
        checked_y_g = 0
        for row in old_plus_v:
            if row[0]:
                continue
            fixed = pins(context, row)
            for yz in BITS2:
                assert solver.solve(assumptions=(*fixed, *pins((y, g), yz))), (row, yz)
                checked_y_g += 1

    # No other knot mentions the four new distinctions. Together with
    # the cylinder just checked, this counts the exact whole relation.
    joint_count = sum(len(allowed_local(row[0], row[-1])) ** 2 for row in old_plus_v)
    joint_names = (*context, y, g, dx, dp, x, p)
    enumerated = len(joint_names) <= 17
    if enumerated:
        with Solver(name="glucose4", bootstrap_with=clause_list(after_sets)) as solver:
            actual = projection(solver, joint_names)
        predicted = {(*context_row, u, w, d, e, r, s)
                     for context_row in old_plus_v
                     for u, d, r in allowed_local(context_row[0], context_row[-1])
                     for w, e, s in allowed_local(context_row[0], context_row[-1])}
        assert actual == predicted
        index = [joint_names.index(swap.get(n, n)) for n in joint_names]
        assert {tuple(row[i] for i in index) for row in actual} == actual
        assert len(actual) == joint_count
    return old_plus_v, {"joint_width_including_private_names": len(joint_names),
                        "exact_joint_allowed_words": joint_count,
                        "four_Y_G_settings_checked_up_to_complement": checked_y_g,
                        "full_joint_enumeration": enumerated}


def local_checks(solver, a, v, y, g, dx, dp, x, p):
    canonical = {}
    for label, other, private, output in (("X", y, dx, x), ("P", g, dp, p)):
        reading = (a, v, other, output)
        words = projection(solver, reading)
        assert set(product((0, 1), repeat=4)) - words == {(0, 1, 1, 0), (1, 0, 0, 1)}
        report = WIDTH.knotlab_words(words, reading)
        triples = []
        for names in ((v, other, private), (private, a, output)):
            states = projection(solver, names)
            assert states == TRACE.MIXED
            flags = WIDTH.knotlab_words(states, names)
            assert flags["K1_K2_K3"] == [True, True, True]
            triples.append(flags)
        assert report["K1_K2_K3"] == [True, True, True]
        canonical[label] = {"four_name": report, "physical_knots": triples}
    return canonical


def premise_test(solver, old, v, y, g):
    """Test both signs, with no rival premise and with each rival input."""
    results = []
    for a in (0, 1):
        fixed = pins(old, (a,) + (1 - a,) * (len(old) - 1))
        both = []
        for own, rival in ((y, g), (g, y)):
            force = []
            for premise in (None, v, rival):
                assumptions = fixed if premise is None else (*fixed, premise if not a else -premise)
                assert solver.solve(assumptions=assumptions)
                force.append([not solver.solve(assumptions=(*assumptions, -n if not a else n))
                              for n in (v, own)])
            both.append(force)
        assert both[0] == both[1]
        results.append({"value_of_a": a, "forced_shared_V_and_other_input": both[0]})
    return results


def compare(trace, core, count, full_history):
    e, j, x_block = TRACE.selected(count)
    p_block = (f"P{e}", count, j)
    x_birth, p_birth = trace.birth[x_block], trace.birth[p_block]
    assert x_birth.mode == p_birth.mode == "meet"
    shared, = set(x_birth.inputs) & set(p_birth.inputs)
    assert shared == ("V", count, j)
    y_block, = set(x_birth.inputs) - {shared}
    g_block, = set(p_birth.inputs) - {shared}
    h, x, p, v, y, g = [trace.name(block) for block in (("H", count, 0), x_block, p_block, shared, y_block, g_block)]
    dx, dp = x_birth.knots[0][-1], p_birth.knots[0][-1]
    before = [knot for knot in full_history if max(knot) < dx]
    after = [knot for knot in full_history if max(knot) <= p]
    makers = {frozenset(knot) for knot in (*x_birth.knots, *p_birth.knots)}
    assert len(before) + 4 == len(after)
    assert after[len(before):] == [*x_birth.knots, *p_birth.knots]
    offers = offer_control(after, core, h, x, p)

    # Reverse the two legal completions without changing any distinction.
    opposite_order = check_writes(before, (*p_birth.knots, *x_birth.knots), core)
    assert offer_control(opposite_order, core, h, x, p) == offers
    # Also permute actual distinction identities, row positions and row order.
    names = sorted(set().union(*after))
    rng = Random(20261211 + count + core)
    mapping = dict(zip(names, rng.sample(names, len(names))))
    renamed = [tuple(mapping[n] for n in reversed(knot)) for knot in reversed(after)]
    assert offer_control(renamed, core, mapping[h], mapping[x], mapping[p]) == {
        frozenset(mapping[n] for n in pair) for pair in offers
    }

    left, right = earlier(trace, count // 2), earlier(trace, count)
    old = tuple(dict.fromkeys((*left, *right)))
    old_plus_v, joint = verify_joint(before, after, old, trace.a, v, y, g, dx, dp, x, p, makers)
    old_rows = {row[:-1] for row in old_plus_v}
    assert len(old_rows) == {4: 104, 8: 960, 16: 7904}[count]
    for reading in (left, right):
        indices = [old.index(n) for n in reading]
        projected = {tuple(row[i] for i in indices) for row in old_rows}
        forbidden = (0, *(1 for _ in range(len(reading) - 2)), 0)
        assert set(product((0, 1), repeat=len(reading))) - projected == {forbidden, complement(forbidden)}

    with Solver(name="glucose4", bootstrap_with=clause_list(after)) as solver:
        local = local_checks(solver, trace.a, v, y, g, dx, dp, x, p)
        tests = premise_test(solver, old, v, y, g)
    if count == 4:
        joint_names = (*old, v, y, g, dx, dp, x, p)
        with (Solver(name="glucose4", bootstrap_with=clause_list(after)) as original,
              Solver(name="glucose4", bootstrap_with=clause_list(renamed)) as relabeled):
            assert projection(original, joint_names) == projection(relabeled, tuple(mapping[n] for n in joint_names))

    return {"start_knots": core, "T": count, "knots_at_stage": len(after),
            "earlier_readings_on_actual_names": [left, right],
            "old_union_allowed_words": len(old_rows), "old_union_plus_V_allowed_words": len(old_plus_v),
            "eligible_H_pair": [h, x], "refused_H_pair": [h, p], "offers_total": len(offers),
            "exchange": [[y, g], [dx, dp], [x, p]], "shared_V": v, **joint,
            "local_knotlab": local, "matched_rival_premise_tests": tests}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    before = monotonic()
    counts = (4,) if args.pilot else (4, 8, 16)
    cases = []
    for core in (5, 6):
        trace = TRACE.Trace(cyclic=core == 5).line(counts[-1].bit_length())
        e, j, _ = TRACE.selected(counts[-1])
        last = trace.name((f"P{e}", counts[-1], j))
        full = sorted((knot for knot in trace.raw if max(knot) <= last), key=max)
        assert check_writes([], full, core) == full
        cases.extend(compare(trace, core, count, full) for count in counts)
    print(json.dumps({"cases": cases, "seconds": round(monotonic() - before, 3)}, indent=2))


if __name__ == "__main__":
    main()
