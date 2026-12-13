"""Literal replay of the grown old sender in two matched calculations."""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass, replace
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("sequential_parity", HERE.parent / "parity_replay/check.py")
P = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(P)
R = P.R


def plan_for(resources, k):
    plan = P.make_plan(resources, k)
    first = 1000 + 400 * k

    def name(n):
        if not first <= n < first + 400:
            return n
        group, slot = divmod(n - first, 6)
        return 10000 * k + 128 * group + slot

    def named(birth):
        return R.step(birth.role, tuple(map(name, birth.pair)), name(birth.output[0]))

    def births(items):
        return tuple(map(named, items))

    return replace(plan, pre=births(plan.pre), marker=named(plan.marker), input_pair=births(plan.input_pair),
                   copies=tuple(map(births, plan.copies)), two_gates=tuple(map(births, plan.two_gates)),
                   to_last_gate=tuple(map(births, plan.to_last_gate)), last_gate=births(plan.last_gate),
                   reports=births(plan.reports), keep=tuple(tuple(map(name, g)) for g in plan.keep),
                   ten=tuple(map(name, plan.ten)))


@dataclass(frozen=True)
class Chain:
    root: object
    growth: tuple

    @property
    def tip(self):
        return self.growth[-1].output

    def live_groups(self, state):
        return tuple(tuple(n for n in birth.output if n in state.live) for birth in (self.root, *self.growth))

    def live_names(self, state):
        return sorted(n for group in self.live_groups(state) for n in group)


def prepare_chains(state, next_plan, j):
    chains, receipts = [], []
    for v, root in enumerate(next_plan.pre[6:8]):
        depth = 2*j + 2 + v
        assert 6*depth < 128
        growth = []
        newest = root.output
        for step in range(1, depth + 1):
            birth = R.step(f"report {j} sender {v} double {step}", newest[2:4], root.output[0] + 6*step)
            growth.append(birth)
            newest = birth.output
        state, taken = P.consecutive(state, (root, *growth))
        chain = Chain(root, tuple(growth))
        assert len(chain.live_names(state)) == 6 + 4*depth
        chains.append(chain)
        receipts.append({"value": v, "depth": depth, "root_inputs": root.pair, "root_output": root.output,
                         "tip": chain.tip, "writes": taken})
    return state, tuple(chains), receipts


def physical_choice(state, options, value, expected):
    attempts = [R.attempt(state, option) for option in options]
    observed = [child is not None for child, _ in attempts]
    if expected is not None:
        assert observed == expected, ([option.role for option in options], expected, observed)
    child = attempts[value][0]
    assert child is not None, (value, [receipt for _, receipt in attempts])
    return child, {"options": [b.pair for b in options], "observed": observed,
                   "paid_value": value, "trials": [receipt for _, receipt in attempts]}


def sole(v):
    return [v == 0, v == 1]


def mixed(d, group):
    return d.weight(group, range(1, len(group)))


def sender_table(d, groups):
    conditions = [mixed(d, groups[-1])]
    for i, group in enumerate(groups[:-1]):
        suffix = [n for later in groups[i+1:] for n in later]
        parity = (len(groups)-2-i) % 2
        conditions.append(d.either(mixed(d, group), d.parity(suffix, parity)))
    return d.all(conditions)


def detached_test(state, chain):
    d, missing = R.missing_diagram(state)
    names = set(chain.live_names(state))
    inside, local = R.FIRST.project(d, missing, names)
    outside, rest = R.FIRST.project(d, missing, state.live - names)
    assert d.both(inside.copy_to(local, d), outside.copy_to(rest, d)) == missing
    parity = len(chain.growth) % 2
    assert local == inside.both(sender_table(inside, chain.live_groups(state)), inside.parity(names, parity))
    pivot = chain.tip[0]
    assert all(R.POLICY.joint(inside, local, [(pivot, n)]) for n in names - {pivot})
    return {"names": sorted(names), "size": len(names), "parity": parity,
            "independent_and_connected": True}


def release_test(before, after, chain):
    groups = chain.live_groups(before)
    d, missing = R.missing_diagram(before)
    inside, guarded = R.FIRST.project(d, missing, set(chain.live_names(before)))
    assert guarded == sender_table(inside, groups)
    shortened = chain.live_groups(after)
    assert shortened == (*groups[:-1], groups[-1][1:])
    d, missing = R.missing_diagram(after)
    inside, local = R.FIRST.project(d, missing, set(chain.live_names(after)))
    assert local == inside.all(mixed(inside, g) for g in shortened)
    pair = shortened[0]
    rest, exterior = R.FIRST.project(d, missing, after.live - set(pair))
    assert d.both(d.weight(pair, (1,)), rest.copy_to(exterior, d)) == missing
    return {"guarded_group_sizes": list(map(len, groups)), "released_group_sizes": list(map(len, shortened)),
            "now_separate_opposite_pair": pair}


def test_input(state, raw, bank, value, held):
    proposals = tuple(R.POLICY.physical.Birth(raw[v].role, (bank[v].tip[0], raw[v].pair[1]), raw[v].output)
                      for v in (0, 1))
    assert all(p.pair[1] == g.pair[1] and p.output == g.output for p, g in zip(proposals, raw))
    assert len(set(n for b in proposals for n in b.pair)) == 4
    called = P.test_two(state, *proposals, [True, True] if held else sole(value), held)
    no_old_names = P.test_two(state, *raw, [True, True], False)
    child, decision = physical_choice(state, proposals, value, [True, True] if held else sole(value))

    d, missing = R.missing_diagram(state)
    tips = []
    for v, chain in enumerate(bank):
        assert set(chain.tip) <= state.live
        assert all(R.FIRST.READER.exchangeable(d, missing, chain.tip[0], n) for n in chain.tip[1:])
        second_slot = R.step("same terminal six, slot two", (chain.tip[1], raw[v].pair[1]), 90000 + 6*v)
        alternative, receipt = R.attempt(state, second_slot)
        assert (alternative is not None) == (held or v == value)
        tips.append({"value": v, "tip": chain.tip, "slots_interchangeable": True, "second_slot_trial": receipt})

    pins = []
    root_pair = bank[value].root.output[4:]
    assert set(root_pair) <= state.live and set(root_pair).isdisjoint(proposals[value].pair)
    for bit in (0, 1):
        constrained = R.pin(d, missing, dict.fromkeys(root_pair, bit))
        expected = R.reverse_write(d, constrained, proposals[value].pair, proposals[value].output)
        assert constrained and not expected
        pins.append({"names": root_pair, "common_bit": bit, "missing_words_exist": True,
                     "delivery_works": False})

    return child, {"old_proposals": called, "ordinary_triple_proposals_on_same_targets": no_old_names,
                   "births_beyond_seed_before_both": len(state.roster)-1,
                   "live_count_before_both": len(state.live),
                   "selected": decision, "tips": tips, "equal_root_pair_controls": pins,
                   "active_sender_before_and_after_use": release_test(state, child, bank[value])}


def comparison(state, resources, k, a, b, public, prebuilt=None, delayed=None, hold_now=False, held=False):
    plan = plan_for(resources, k)
    before = len(state.roster)
    first_preparation = plan.pre
    if prebuilt is not None:
        assert tuple(chain.root for chain in prebuilt) == plan.pre[6:8]
        first_preparation = (*plan.pre[:6], *plan.pre[8:])
    board, _ = P.consecutive(state, (*first_preparation, plan.marker))
    if delayed is None:
        d, missing = R.missing_diagram(board)
        joint = R.POLICY.joint(d, missing, [b.pair for b in plan.input_pair])
        assert not joint
        board, raw = physical_choice(board, plan.input_pair, b, [True, True])
        raw["joint_before_either"] = joint
    else:
        board, raw = test_input(board, plan.input_pair, delayed, b, held)
        intact_triple = resources[0][3:]
        assert len(intact_triple) == 3 and set(intact_triple) <= board.live
    copied = []
    for options, v in zip(plan.copies, (a, b, a, b)):
        board, receipt = physical_choice(board, options, v, None if held else sole(v))
        copied.append(receipt)
    if prebuilt is not None and not held:
        assert set(prebuilt[a].root.output[:2]).isdisjoint(board.live)
        assert set(prebuilt[1-a].root.output[:2]) <= board.live
        assert all(set(ch.tip) <= board.live for ch in prebuilt)

    board, _ = P.consecutive(board, (*plan.two_gates[0], *plan.two_gates[1]))
    for options, v in zip(plan.to_last_gate, (a & b, (1-a) & (1-b))):
        board, _ = physical_choice(board, options, v, None if held else sole(v))
    board, _ = P.consecutive(board, plan.last_gate)

    made, writes = None, None
    if public is not None:
        next_plan = plan_for(plan.keep, k+1)
        board, made, writes = prepare_chains(board, next_plan, public)
    end, report = physical_choice(board, plan.reports, a ^ b, None if held else sole(a ^ b))
    if hold_now:
        assert public == 1
        end = board
        report["withheld"] = True
    if delayed is not None:
        assert set(intact_triple) <= end.live
        raw["triple_still_live_at_final_payment"] = intact_triple
    growth = (4*public + 7) if public is not None else 0
    assert len(end.roster) - before == 33 - 2*int(prebuilt is not None) + growth - int(hold_now)
    return end, plan.keep, made, {"comparison": k, "public_report": public, "input": raw,
                                  "immediate_uses": copied, "chains_born_before_report": writes,
                                  "report": report, "births_beyond_seed": len(end.roster)-1,
                                  "live_count": len(end.live)}


def trace(word, held=False, pilot=False):
    state, resources, _ = P.opening(0)
    banks, reports, result = {}, [], []
    a, prebuilt = 0, None
    for k, letter in enumerate(word, 1):
        b = int(letter)
        public = k if k <= 3 else None
        state, resources, made, receipt = comparison(state, resources, k, a, b, public, prebuilt=prebuilt,
                                                    hold_now=held and k == 1, held=held and k > 1)
        result.append(receipt)
        a ^= b
        if public:
            reports.append(a)
            banks[public] = made
        prebuilt = made
        if pilot and k == 2:
            independent = detached_test(state, banks[1][1-reports[0]])
            return {"comparisons": result, "first_disabled_sender": independent}
        if k == 3:
            assert a == 0 and len(state.live) == 600 - 4*int(held)
    assert a == 0 and len(state.live) == 724 - 4*int(held)
    old = banks[1]
    for v, chain in enumerate(old):
        expected = 6 + 4*len(chain.growth) - 2*int(v == reports[0])
        assert len(chain.live_names(state)) == expected
    sizes = [len(ch.live_names(state)) for ch in old]
    disabled = None if held else detached_test(state, old[1-reports[0]])
    state, _, _, final = comparison(state, resources, 5, 0, reports[0], 4, delayed=old, held=held)
    assert len(state.live) == 948 - 4*int(held)
    return {"inputs": word, "first_report_withheld": held, "first_three_report_values_on_kept_tape": reports,
            "comparisons_through_intermediate": result, "old_sender_sizes_before_extra_comparison": sizes,
            "old_disabled_part_before_extra_comparison": disabled, "extra_comparison": final}, state.roster


def run(pilot):
    if pilot:
        return trace("1100", pilot=True)
    cases = {}
    for word in ("1100", "0110"):
        intact, full_roster = trace(word)
        withheld, reduced_roster = trace(word, held=True)
        report1 = intact["comparisons_through_intermediate"][0]["report"]
        payment = report1["trials"][report1["paid_value"]]
        row = payment["inputs"] + payment["fresh_output"]
        assert full_roster.count(row) == 1 and tuple(r for r in full_roster if r != row) == reduced_roster
        cases[word] = {"intact": intact, "with_first_report_withheld": withheld,
                       "sole_removed_physical_row": row}
    first, second = [case["intact"]["extra_comparison"] for case in cases.values()]
    assert first["input"]["old_proposals"]["proposals"] == second["input"]["old_proposals"]["proposals"]
    assert first["report"]["options"] == second["report"]["options"]
    assert [p["report"]["paid_value"] for p in (first, second)] == [1, 0]
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 5000))
    print(json.dumps(run(args.pilot), indent=2))
