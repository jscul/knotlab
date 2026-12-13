"""Literal timing comparisons for the fixed 51-birth connection plan."""

import argparse
import importlib.util
import json
from dataclasses import dataclass
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "parity_replay/check.py"
SPEC = importlib.util.spec_from_file_location("ordered_parity_replay", SOURCE)
OLD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OLD)
R = OLD.R


@dataclass(frozen=True)
class Operation:
    role: str
    options: tuple
    value: int

    @property
    def selected(self):
        return self.options[self.value]


class Layout:
    def __init__(self, round_number):
        self.round = round_number
        self.first = 1000 + 400*round_number
        self.operations = []

    def put(self, label, *pairs, value=0):
        role = f"{self.round}.{label}"
        first = self.first + 6*len(self.operations)
        options = tuple(R.step(f"{role}/{i}", p, first) for i, p in enumerate(pairs))
        if len(pairs) == 2:
            assert len(set(pairs[0] + pairs[1])) == 4
        self.operations.append(Operation(role, options, value))
        return options[0].output


def opening(a):
    state, receipts = R.opening(OLD.OPENING)
    a1, a0 = R.fresh(27), R.fresh(33)
    # The actual receipt of either initial payment is matched by slot.
    options = (R.step("initial zero", (6, a0[0]), 60), R.step("initial one", (7, a1[0]), 60))
    state, receipt = R.write(state, options[a])
    other = R.step("initial rival", options[1-a].pair, 49000)
    assert R.attempt(state, other)[0] is None
    return state, (R.fresh(39), R.fresh(45), a1, a0, options[a].output), [*receipts, receipt]


def round_plan(resources, a, b, n):
    q, ell, a1, a0, za = resources
    layout = Layout(n)
    put = layout.put
    f = put("A_F", (a1[1], a0[1]))
    t = put("A_T", (a1[2], a0[2]))
    flags = put("flag0", a1[4:]), put("flag1", a0[4:])
    i = put("A_I", (f[0], t[0]))
    ka = put("K_a", (i[0], za[0]))

    u = put("U", (q[0], ell[0]))
    v = put("V", (q[1], ell[1]))
    s = put("S", (u[0], v[0]))
    b1 = put("B1", q[2:4])
    b0 = put("B0", q[4:])
    zb = put("raw", (s[1], b0[0]), (s[0], b1[0]), value=b)
    kb = put("K_b", (zb[0], ell[2]))

    h1, j1, h2, j2 = (put(label, (ka[k], kb[k])) for k, label in enumerate(("H1", "J1", "H2", "J2")))
    destinations = []
    for k, (h, j) in enumerate(((h1, j1), (h2, j2)), 1):
        targets = (j, h) if k == 1 else (h, j)
        p = put(f"P{k}", *((flags[v][k-1], targets[v][0]) for v in (0, 1)), value=a)
        qstar = put(f"Q{k}star", *((group[k], targets[v][1]) for v, group in enumerate((b0, b1))), value=b)
        destinations.append((p, qstar))

    def sector(k, h, j, spare):
        f = put(f"F{k}", (h[2], j[2]))
        t = put(f"T{k}", (spare, j[3]))
        w = put(f"W{k}", h[4:])
        v = put(f"V{k}", j[4:])
        return f, t, w, v

    def attach(k, p, qstar, f, t):
        d = put(f"D{k}", (p[0], qstar[0]))
        e = put(f"E{k}", (f[0], t[0]))
        output = put(f"K{k}", (d[0], e[0]))
        return d, e, output

    first_two = []
    for k, (h, j) in enumerate(((h1, j1), (h2, j2)), 1):
        f, t, w, v = sector(k, h, j, s[k+1])
        d, e, output = attach(k, *destinations[k-1], f, t)
        first_two.append((w, v, d, output))
    w1, v1, d1, k1 = first_two[0]
    w2, v2, _, k2 = first_two[1]
    h3 = put("H3", (k1[0], k2[0]))
    j3 = put("J3", (k1[1], k2[1]))
    p3 = put("P3", (w1[0], h3[0]), (v1[0], j3[0]), value=a & b)
    q3 = put("Q3star", (w2[0], h3[1]), (v2[0], j3[1]), value=(1-a) & (1-b))
    f3, t3, w3, v3 = sector(3, h3, j3, d1[1])
    d3, e3, k3 = attach(3, p3, q3, f3, t3)
    a_prime1 = put("next_A1", (k3[0], d3[1]))
    a_prime0 = put("next_A0", (k3[1], d3[2]))
    q_prime = put("next_Q", (k3[2], e3[1]))
    ell_prime = put("next_L", (k3[3], e3[2]))
    z_prime = put("result", (w3[0], a_prime0[0]), (v3[0], a_prime1[0]), value=a ^ b)
    assert len(layout.operations) == 51
    return layout.operations, (q_prime, ell_prime, a_prime1, a_prime0, z_prime)


def old_counterexample(a):
    state, group, _ = OLD.opening(a)
    plan = OLD.make_plan(group, 1)
    first, second, third = plan.pre[:3]
    one, _ = R.write(state, first)
    assert not set(plan.input_pair[0].pair) <= one.live
    assert set(plan.input_pair[1].pair) <= one.live
    early, common = R.write(one, second)
    d, h = R.missing_diagram(early)
    assert R.POLICY.joint(d, h, [b.pair for b in plan.input_pair])
    receipts = []
    final = []
    for order in (plan.input_pair, plan.input_pair[::-1]):
        after, paid = OLD.consecutive(early, order)
        actual, refused = R.attempt(after, third)
        assert actual is None and set(third.pair) <= after.live
        one, _ = R.write(early, order[0])
        restored, _ = R.write(one, third)
        actual, late_other = R.attempt(restored, order[1])
        assert actual is None
        receipts.append({"fourth_and_third_order_paid": paid, "later_third_cross_refused": refused,
                         "one_early_choice_then_third_cross_refuses_the_other": late_other})
        final.append(after)
    assert R.exact_equality(*final)
    return {"first_birth": first.pair, "second_birth": common, "raw_choices": [x.pair for x in plan.input_pair],
            "orders": receipts}


def attempt_if_live(state, birth):
    unavailable = sorted(set(birth.pair) - state.live)
    if unavailable:
        return None, {"unavailable_names": unavailable}
    fresh, receipt = R.attempt(state, birth)
    return fresh, {"whole_K1_K2_K3": receipt["whole_K1_K2_K3"]}


def ghost(op, ordinal, i):
    return R.step(f"rival of {op.role}", op.options[i].pair, 50000 + 12*ordinal + 6*i)


def mass(state):
    d, h = R.missing_diagram(state)
    return d.count(h, state.live)


def execute(initial, operations, mode, forced=()):
    todo = list(range(len(operations)))
    numbers = {op.role: i for i, op in enumerate(operations)}
    current = initial
    moves, decisions, refusals, anomalies = [], [], [], []
    pending = {}
    while todo:
        ready = [i for i in todo if set(operations[i].selected.pair) <= current.live]
        if len(moves) < len(forced):
            pos = numbers[forced[len(moves)]]
            if pos not in ready:
                return None, {"status": "forced input unavailable", "labels": moves, "blocked": forced[len(moves)]}
        elif not ready:
            return None, {"status": "no scheduled operation has live inputs", "labels": moves,
                          "blocked": [operations[i].role for i in todo]}
        else:
            pos = ready[0] if mode == "first" else ready[-1]
        todo.remove(pos)
        op = operations[pos]
        if len(op.options) == 2:
            other, verdict = attempt_if_live(current, op.options[1-op.value])
            decisions.append({"role": op.role, "before_move": len(moves), "paid_value": op.value, "rival": verdict})
            if other is not None and not op.role.endswith(".raw"):
                anomalies.append({"both_options_enabled_at_payment": op.role, "labels": moves[:]})
        took, receipt = attempt_if_live(current, op.selected)
        if took is None:
            return None, {"status": "selected physical trial refused", "role": op.role, "labels": moves,
                          "selected_pair": op.selected.pair, "trial": receipt, "anomalies_before_failure": anomalies}
        current = took
        moves.append(op.role)
        if len(op.options) == 2:
            pending[pos] = ghost(op, pos, 1-op.value)
        for p, rival in list(pending.items()):
            if set(rival.pair) <= current.live:
                rival_state, read = attempt_if_live(current, rival)
                refusals.append({"rival_of": operations[p].role, "tested_after": op.role, "pair": rival.pair, **read})
                if rival_state is not None:
                    anomalies.append({"rival_still_legal_after_payment": operations[p].role, "labels": moves[:]})
                del pending[p]
    return current, {"status": "complete", "labels": moves, "decisions_at_payment": decisions,
                     "rivals_tried_after_payment": refusals, "rivals_never_live_after_payment": [operations[i].role for i in pending],
                     "final_live": len(current.live), "final_missing_words": mass(current), "anomalies": anomalies}


def earliest(initial, operations):
    by_target = {n: i for i, op in enumerate(operations) for n in op.selected.output}
    assert len(by_target) == 6*len(operations) and set(by_target).isdisjoint(initial.live)
    ancestor = []
    for i, op in enumerate(operations):
        parents = {by_target[n] for n in op.selected.pair if n in by_target}
        assert all(p < i for p in parents)
        assert set(op.selected.pair) <= set(by_target) | initial.live
        ancestor.append(frozenset(parents).union(*(ancestor[p] for p in parents)))
    assert len({n for op in operations for n in op.selected.pair}) == 2*len(operations)
    cuts = {frozenset(): initial}

    def cut(before):
        if before not in cuts:
            last = max(before)
            prior = cut(before - {last})
            cuts[before], _ = R.write(prior, operations[last].selected)
        return cuts[before]

    observations = []
    for i, op in enumerate(operations):
        if len(op.options) != 2:
            continue
        minimal = []
        reads = []
        for trial in op.options:
            producers = {by_target[n] for n in trial.pair if n in by_target}
            before = frozenset(producers).union(*(ancestor[p] for p in producers))
            assert i not in before
            minimal.append(before)
            frame = cut(before)
            _, receipt = attempt_if_live(frame, trial)
            reads.append({"inputs": trial.pair, "prior_births": len(before), **receipt})
        shared = cut(minimal[0] | minimal[1])
        shared_reads = [attempt_if_live(shared, candidate) for candidate in op.options]
        d, h = R.missing_diagram(shared)
        both = R.POLICY.joint(d, h, [t.pair for t in op.options])
        outcomes = []
        for j, (child, _) in enumerate(shared_reads):
            if child is not None:
                _, receipt = attempt_if_live(child, ghost(op, i, 1-j))
                outcomes.append(receipt)
            else:
                outcomes.append(None)
        expected = [True, True] if op.role.endswith(".raw") else [op.value == 0, op.value == 1]
        a = [r.get("whole_K1_K2_K3", [None])[0] for r in reads]
        b = [child is not None for child, _ in shared_reads]
        ok = a == b == expected and not both and all(r is None or r.get("whole_K1_K2_K3", [None])[0] is False for r in outcomes)
        observations.append({"role": op.role, "each_option_at_its_earliest_cut": reads,
                             "first_common_cut_births": len(minimal[0] | minimal[1]), "both_individual_at_common_cut": b,
                             "joint_at_common_cut": both, "second_trial_in_both_orders": outcomes, "passed": ok})
    return observations


def raw_early_order(n, b):
    return [f"{n}.{p}" for p in ("U", "V", "S", f"B{b}", "raw", f"B{1-b}")]


def unlisted_rival(initial, ops, b):
    by_role = {op.role: op.selected for op in ops}
    early = raw_early_order(1, b)
    stage, _ = OLD.consecutive(initial, [by_role[label] for label in early[:4]])
    raw = next(op for op in ops if op.role == "1.raw")
    old_pair = by_role[early[-1]].pair
    new_pair = raw.options[1-b].pair[0], old_pair[0]
    unlisted = R.step("unlisted early rival", new_pair, 48000)
    after_raw, _ = R.write(stage, raw.selected)
    after_other, _ = R.write(stage, unlisted)
    barred, former = R.attempt(after_raw, unlisted)
    unavailable, report = R.attempt(after_other, raw.selected)
    assert barred is None and unavailable is None
    d, h = R.missing_diagram(after_raw)
    inside, outside = h, h
    for name in sorted(after_raw.live):
        if name in old_pair:
            outside = d.hide(outside, name)
        else:
            inside = d.hide(inside, name)
    assert inside == d.weight(old_pair, (1,)) and h == d.both(inside, outside)
    return {"raw_paid": raw.selected.pair, "unlisted_rival": new_pair,
            "raw_first_then_rival": former, "rival_first_then_raw": report,
            "remaining_Q_names_form_independent_opposite_pair_after_raw": old_pair}


def two_schedules(initial, ops, b):
    standard, canonical = execute(initial, ops, "first")
    other, shuffled = execute(initial, ops, "last", raw_early_order(1, b))
    result = {"canonical": canonical, "earliest_raw_then_newest_ready": shuffled}
    result["identical_endpoints"] = standard is not None and other is not None and R.exact_equality(standard, other)
    if standard is not None and other is not None:
        positions = {name: i for i, name in enumerate(canonical["labels"])}
        permutation = [positions[role] for role in shuffled["labels"]]
        result["reversed_order_pairs"] = sum(x > y for i, x in enumerate(permutation) for y in permutation[i+1:])
    return standard, result


def two_rounds(initial, first, a, b, further, next_reserves, standard):
    two, _ = round_plan(next_reserves, a ^ b, further, 2)
    canonical_end, canonical = execute(standard, two, "first")
    mixed, reordered = execute(initial, first + two, "last", raw_early_order(1, b))
    moves = reordered["labels"]
    if "1.result" in moves:
        early_next = [label for label in moves[:moves.index("1.result")] if label.startswith("2.")]
    else:
        early_next = []
    return {"sequential_second_round": canonical, "interleaved_both_rounds": reordered,
            "second_round_births_before_first_payment": early_next,
            "whole_named_endpoints_equal": canonical_end is not None and mixed is not None and R.exact_equality(canonical_end, mixed)}


def run(pilot, double_count):
    if pilot:
        initial, resources, _ = opening(0)
        ops, _ = round_plan(resources, 0, 1, 1)
        short = [op for op in ops if op.role in raw_early_order(1, 1)]
        _, outcome = execute(initial, short, "last", raw_early_order(1, 1))
        return {"33_birth_counterexample": old_counterexample(0), "51_birth_early_raw_pilot": outcome}
    results = {"33_birth_counterexamples": [old_counterexample(a) for a in (0, 1)], "51_birth_rounds": {}, "two_round_cases": {}}
    for a, b in product((0, 1), repeat=2):
        initial, resources, prep = opening(a)
        ops, next_reserves = round_plan(resources, a, b, 1)
        standard, joined = two_schedules(initial, ops, b)
        joined["opening"] = prep
        joined["early_unlisted_rival"] = unlisted_rival(initial, ops, b)
        if standard is not None:
            joined["minimal_producer_cuts"] = earliest(initial, ops)
            for further in (0, 1):
                if len(results["two_round_cases"]) < double_count:
                    later = two_rounds(initial, ops, a, b, further, next_reserves, standard)
                    results["two_round_cases"][f"{a}{b}{further}"] = later
        results["51_birth_rounds"][f"{a}{b}"] = joined
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--two-round-cases", type=int, choices=(0, 2, 4, 8), default=2)
    args = parser.parse_args()
    print(json.dumps(run(args.pilot, args.two_round_cases), indent=2))
