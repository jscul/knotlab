"""Conjoin and forget on matched sequences of actual competing choices."""

import argparse
import importlib.util
import json
from dataclasses import dataclass
from itertools import product
from math import prod
from pathlib import Path


HERE = Path(__file__).resolve().parent
COUNTS = HERE.parents[1] / "TWO-COUNTS-20261212-001"
OPENING = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))
ROOT = tuple(range(39, 45))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FIRST = load("two_count_physical_reference", COUNTS / "first/check.py")
POLICY = FIRST.POLICY


def fresh(first):
    return tuple(range(first, first + 6))


def step(role, pair, begin):
    return POLICY.physical.Birth(role, tuple(pair), fresh(begin))


def missing_diagram(state):
    d = FIRST.DIAGRAM()
    return d, d.negate(state.dd.copy_to(state.allowed, d))


def reverse_write(d, h, inputs, output):
    """Check the full missing table by the other two orientations of a paid pair."""
    a, b = inputs
    m00, m01, m10, m11 = (d.fix(d.fix(h, a, v), b, w) for v, w in product((0, 1), repeat=2))
    odd_pair = d.both(m01, m10)
    even_pair = d.both(m00, m11)
    return d.either(d.both(odd_pair, d.weight(output, (2, 4))),
                    d.both(even_pair, d.weight(output, (1, 3, 5))))


def attempt(state, birth):
    assert set(birth.pair) <= state.live
    child, receipt = state.attempt(birth)
    good = child is not None
    assert receipt["whole_K1_K2_K3"] == [good, True, True], receipt
    d, h = missing_diagram(state)
    expected = reverse_write(d, h, birth.pair, birth.output)
    actual = d.negate(child.dd.copy_to(child.allowed, d)) if good else 0
    assert expected == actual
    return child, receipt


def write(state, birth):
    child, receipt = attempt(state, birth)
    assert child is not None, receipt
    return child, receipt


def opening(tape=OPENING):
    state = POLICY.seed()
    receipts = []
    for n, pair in enumerate(tape):
        state, receipt = write(state, step("opening", pair, 9 + 6*n))
        receipts.append(receipt)
    return state, receipts


@dataclass(frozen=True)
class Plan:
    q: tuple[int, ...]
    prep: tuple
    rival: dict
    common: tuple
    v: tuple[int, ...]
    w: tuple[int, ...]


def make_plan(q, n):
    start = 1000 + 60*n
    h = step("H", q[:2], start)
    k = step("K", h.output[:2], start + 6)
    l = step("L", (h.output[2], k.output[0]), start + 12)
    m = step("M", (k.output[1], l.output[0]), start + 18)
    nn = step("N", (k.output[2], l.output[1]), start + 24)
    x = step("X", (k.output[3], q[2]), start + 30)
    y = step("Y", (k.output[4], m.output[0]), start + 48)
    v = step("V", q[3:5], start + 36)
    w = step("W", h.output[3:5], start + 42)
    assert len(set(x.pair + y.pair)) == 4
    hidden = set(x.pair + y.pair + x.output + y.output)
    assert hidden.isdisjoint(v.pair + w.pair)
    return Plan(q, (h, k, l, m, nn), {"X": x, "Y": y}, (v, w), v.output, w.output)


def pin(d, h, values):
    for n, bit in sorted(values.items()):
        h = d.fix(h, n, bit)
    return h


def modes(state, groups, values=None):
    """Read exact parity rows and require a full product of mixed slices at each exterior."""
    values = values or {}
    names = set().union(*map(set, groups))
    assert len(names) == 6*len(groups) and names <= state.live and not names.intersection(values)
    assert set(values) <= state.live
    d, h = missing_diagram(state)
    h = pin(d, h, values)
    found = {}
    for words in product((0, 1), repeat=len(groups)):
        row = d.all([h, *(d.parity(g, p) for g, p in zip(groups, words))])
        if not row:
            continue
        external = row
        for n in sorted(names):
            external = d.hide(external, n)
        free = d.all(d.weight(g, (1, 3, 5) if p else (2, 4)) for g, p in zip(groups, words))
        assert row == d.both(external, free), words
        found[''.join(map(str, words))] = d.count(row, state.live - set(values))
    assert found
    return found


def round_history(state, plan, chosen, delayed=False):
    receipts = []
    for birth in plan.prep:
        state, receipt = write(state, birth)
        receipts.append(receipt)
    alternatives = plan.rival
    for trial in alternatives.values():
        assert attempt(state, trial)[0] is not None
    collision = None
    if chosen and not delayed:
        state, receipt = write(state, alternatives[chosen])
        receipts.append(receipt)
        rival = alternatives["Y" if chosen == "X" else "X"]
        after, collision = attempt(state, rival)
        assert after is None
    for birth in plan.common:
        state, receipt = write(state, birth)
        receipts.append(receipt)
    if chosen and delayed:
        state, receipt = write(state, alternatives[chosen])
        receipts.append(receipt)
    return state, {"actual_births": receipts, "refused_original_rival": collision}


def prepare_readout(state, group, tag, begin):
    reads = [step(f"{tag}/double {k+1}", group[2*k:2*k+2], begin + 6*k) for k in range(3)]
    for trial in reads:
        state, _ = write(state, trial)
    a, b, c = [birth.output for birth in reads]
    trials = (step(f"{tag}/I", (a[0], c[0]), begin + 18), step(f"{tag}/J", (b[0], c[1]), begin + 24))
    return state, reads, trials


def both_orders(state, trials, settings, expected):
    orders = []
    for order in (trials, trials[::-1]):
        current, receipts = state, []
        for birth in order[:-1]:
            current, receipt = write(current, birth)
            receipts.append(receipt)
        after, receipt = attempt(current, order[-1])
        receipts.append(receipt)
        if after is None:
            assert not any(expected.values())
        else:
            d, h = missing_diagram(after)
            assert {q: bool(pin(d, h, setting or {})) for q, setting in settings.items()} == expected
        orders.append(receipts)
    return orders


def readout(state, g, tag, settings, expected):
    """Test the marked six with births using only three common fresh groups."""
    state, reads, trials = prepare_readout(state, g, tag, 20000)
    individual = [attempt(state, birth)[1] for birth in trials]
    assert all(r["whole_K1_K2_K3"][0] for r in individual)
    d, h = missing_diagram(state)
    for q, setting in settings.items():
        conditional = pin(d, h, setting or {})
        assert all(POLICY.joint(d, conditional, [r.pair]) for r in trials)
        assert POLICY.joint(d, conditional, [r.pair for r in trials]) == expected[q]
    return {"names": g, "preparations": [r.pair for r in reads], "proposals": [r.pair for r in trials],
            "individual_trials": individual, "both_orders": both_orders(state, trials, settings, expected),
            "joint_by_entrance": expected}


def exact_equality(a, b):
    d = FIRST.DIAGRAM()
    return a.live == b.live and a.dd.copy_to(a.allowed, d) == b.dd.copy_to(b.allowed, d)


def projections(rows):
    return tuple(sorted({row[i] for row in rows}) for i in range(len(next(iter(rows)))))


def archive_gate(entrance, history, bits):
    continued, *ws = bits
    assert len(ws) == len(history)
    return (all(w == 0 for w, mark in zip(ws, history) if mark == "X")
            and continued * prod(w for w, mark in zip(ws, history) if mark == "Y") <= entrance)


def collective_readout(state, marks, history, settings):
    proposals = []
    for i, (tag, g) in enumerate(marks):
        state, _, trials = prepare_readout(state, g, tag, 30000 + 30*i)
        proposals.append(trials)
    d, h = missing_diagram(state)
    conditional = {q: pin(d, h, values or {}) for q, values in settings.items()}
    demands = {}
    for request in product((0, 1), repeat=len(marks)):
        using = [trial.pair for together, two in zip(request, proposals) for trial in two[:1+together]]
        expected = {q: archive_gate(q, history, request) for q in settings}
        assert {q: POLICY.joint(d, row, using) for q, row in conditional.items()} == expected
        demands[''.join(map(str, request))] = expected
    minimal = tuple(trial for group, pair in zip("Y" + history, proposals) if group == "Y" for trial in pair)
    minimal_pairs = [trial.pair for trial in minimal]
    assert not POLICY.joint(d, conditional[0], minimal_pairs)
    assert all(POLICY.joint(d, conditional[0], minimal_pairs[:i] + minimal_pairs[i+1:]) for i in range(len(minimal)))
    outcome = both_orders(state, minimal, settings, {q: bool(q) for q in settings})
    return {"proposals": [[r.pair for r in two] for two in proposals], "demands": demands,
            "smallest_full_request_on_V_and_every_Y_record": minimal_pairs,
            "omitting_each_single_proposal_restores_permission_at_even_source": True, "both_orders": outcome}


def outcomes(state, marks, history, settings):
    groups = [g for _, g in marks]
    found = {}
    for q, setting in settings.items():
        rows = modes(state, groups, setting)
        expected = {''.join(map(str, bits)) for bits in product((0, 1), repeat=len(groups))
                    if archive_gate(q, history, bits)}
        assert rows.keys() == expected, (q, history, rows, expected)
        found[q] = rows
    tested = [readout(state, group, label, settings, {q: "1" in projections(rows)[i] for q, rows in found.items()})
              for i, (label, group) in enumerate(marks)]
    return {"joint_mode_masses": found, "marked_proposals": tested,
            "collective_requests": collective_readout(state, marks, history, settings)}


def trajectories(seed, source, settings, limit):
    branches = {"": (seed, source, ())}
    results = {}
    for depth in range(limit):
        further = {}
        for name, (state, entering, past_w) in sorted(branches.items()):
            plan = make_plan(entering, depth)
            for move in ("X", "Y"):
                new, receipts = round_history(state, plan, move)
                postponed, _ = round_history(state, plan, move, delayed=True)
                assert exact_equality(new, postponed)
                answer = name + move
                w = past_w + (plan.w,)
                marks = [("V", plan.v), *((f"W{i+1}", group) for i, group in enumerate(w))]
                results[answer] = {"last_round": receipts, "postponed_full_relation_equal": True,
                                   **outcomes(new, marks, answer, settings)}
                further[answer] = new, plan.v, w
        branches = further
    return results


def fixed_inputs():
    state, prefix = opening(OPENING[:1])
    q = fresh(9)
    externals = sorted(state.live - set(q))
    # On the first split, the two intact mixed sixes have opposite parities.
    settings = {0: dict(zip(externals, (1, 0, 0, 0, 0, 0))), 1: dict(zip(externals, (1, 1, 0, 0, 0, 0)))}
    plan = make_plan(q, 0)
    for i, setting in settings.items():
        assert list(modes(state, [q], setting)) == [str(i)]
    withheld, receipt = round_history(state, plan, None)
    rows = {i: modes(withheld, [plan.v, plan.w], setting) for i, setting in settings.items()}
    reads = [readout(withheld, g, tag, settings, {i: "1" in projections(r)[k] for i, r in rows.items()})
             for k, (tag, g) in enumerate((("V", plan.v), ("W", plan.w)))]
    for letter, choice in plan.rival.items():
        late, _ = write(withheld, choice)
        early, _ = round_history(state, plan, letter)
        assert exact_equality(late, early)
    return {"opening": prefix, "fixed_exteriors": settings, "histories": trajectories(state, q, settings, 3),
            "withheld": {"modes": rows, "literal": receipt, "reports": reads}}


def run(pilot):
    initial, prefix = opening()
    assert list(modes(initial, [ROOT])) == ["0"]
    histories = trajectories(initial, ROOT, {0: None}, 1 if pilot else 3)
    result = {"opening": prefix, "histories": histories}
    if not pilot:
        result["fixed_input_controls"] = fixed_inputs()
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    print(json.dumps(run(p.parse_args().pilot), indent=2))
