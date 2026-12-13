"""Replace both old senders and test what their descendants can actually pay."""

import argparse
import importlib.util
import json
import sys
from itertools import chain
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "COMBINE-CHOICES-20261212-001/direct_replay/check.py"
SPEC = importlib.util.spec_from_file_location("grown_sender_replay", SOURCE)
D = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(D)
P, R = D.P, D.R
BIRTH, STATE = R.POLICY.physical.Birth, R.POLICY.physical.State
SCALE = 128


def lift(names):
    return tuple(n*SCALE for n in names)


def lifted_birth(birth):
    return BIRTH(birth.role, lift(birth.pair), lift(birth.output))


def lifted_state(state):
    """Order-preserving renaming leaves room beside each pair for descendants."""
    d = R.FIRST.DIAGRAM()
    roots = {0: 0, 1: 1}
    for node in state.dd.reachable(state.allowed):
        n, lo, hi = state.dd.nodes[node]
        roots[node] = d.node(n*SCALE, roots[lo], roots[hi])
    live = frozenset(lift(state.live))
    renamed = STATE(tuple(lift(row) for row in state.roster), live, d, roots[state.allowed])
    assert d.count(renamed.allowed, live) == state.dd.count(state.allowed, state.live)
    return renamed


def ready(word, held):
    state, resources, _ = P.opening(0)
    incoming, prepared = 0, None
    reports = []
    for k, letter in enumerate(word, 1):
        raw = int(letter)
        public = k if k <= 3 else None
        state, resources, prepared, _ = D.comparison(state, resources, k, incoming, raw, public,
                                                      prebuilt=prepared, hold_now=held and k == 1,
                                                      held=held and k > 1)
        incoming ^= raw
        if public is not None:
            reports.append(incoming)
        if k == 1:
            old = prepared
            report_row = None if held else state.roster[-1]
    assert incoming == 0 and len(word) == 4
    delayed = D.plan_for(resources, 5)
    state, _ = P.consecutive(state, (*delayed.pre, delayed.marker))
    assert len(state.live) == 776 - 4*int(held)
    return lifted_state(state), delayed, old, reports, lift(report_row) if report_row is not None else None


def paired_blocks(names):
    assert len(names) % 2 == 0
    return tuple(zip(names[::2], names[1::2]))


def replace_senders(state, old, terminals_only=False):
    proposals = tuple(tuple(lift(g) for g in (sender.root.output[:2], sender.root.output[4:],
                      *(b.output[:2] + b.output[4:] for b in sender.growth[:-1]), sender.tip))
                      for sender in old)
    if terminals_only:
        proposals = tuple(groups[-1:] for groups in proposals)
    terminal, common, private, tip_origins, skipped = [], [], [], [], []
    for v, groups in enumerate(proposals):
        for g in groups:
            present = set(g) & state.live
            if not present:
                assert not terminals_only and g == lift(old[v].root.output[:2])
                skipped.append(g)
                continue
            assert len(present) == len(g)
            if g == lift(old[v].tip):
                steps = terminal
            elif g == lift(old[v].root.output[:2]):
                steps = private
            else:
                steps = common
            steps.extend((pair, R.step(f"replace old pair on side {v}", pair, pair[0]+1)) for pair in paired_blocks(g))
        tip_origins.append(lift(old[v].tip[:2]))
    tapes = [*terminal, *common, *private]
    spent = set(chain.from_iterable(pair for pair, _ in tapes))
    assert len(spent) == 2*len(tapes) and len(tapes) == (6 if terminals_only else 23)
    assert len(skipped) == len(private) == (0 if terminals_only else 1)
    assert len(terminal) == 6 and len(common) == (0 if terminals_only else 16)
    if not terminals_only:
        old_names = {n*SCALE for sender in old for b in (sender.root, *sender.growth) for n in b.output}
        assert spent == old_names & state.live
    shared, _ = P.consecutive(state, (birth for _, birth in (*terminal, *common)))
    first, _ = P.consecutive(shared, (birth for _, birth in private))
    first_births = dict(tapes)
    fresh = set(chain.from_iterable(b.output for b in first_births.values()))
    assert first.live == (state.live - spent) | fresh
    tips = tuple(first_births[p].output[0] for p in tip_origins)
    recipe = {"first_doubles": [{"from": pair, "to": birth.output} for pair, birth in tapes],
              "unavailable_original_pair": skipped,
              "private_pair_spent_last": private[0][0] if private else None,
              "old_names_spent": sorted(spent), "fresh_name_count": len(fresh)}
    return shared, first, first_births, tips, recipe


def replace_fresh(state, first_births, tips):
    second = [R.step("replace first-wave pair", pair, b.output[0]+6+6*i)
              for b in first_births.values() for i, pair in enumerate(paired_blocks(b.output))]
    spent = set(chain.from_iterable(b.output for b in first_births.values()))
    fresh = set(chain.from_iterable(b.output for b in second))
    assert len(fresh) == 6*len(second) and spent.isdisjoint(fresh)
    end, _ = P.consecutive(state, second)
    assert end.live == (state.live - spent) | fresh
    descendants = {b.pair[0]: b.output[0] for b in second}
    recipe = {"double_count": len(second), "names_spent": len(spent), "fresh_name_count": len(fresh),
              "second_doubles": [{"from": b.pair, "to": b.output} for b in second]}
    return end, tuple(descendants[n] for n in tips), recipe


def trial(state, raw, donor_names, expected, joint):
    options = tuple(BIRTH(f"pay from replacement for {v}", (donor_names[v], SCALE*raw[v].pair[1]),
                          lift(raw[v].output)) for v in (0, 1))
    return options, P.test_two(state, *options, expected, joint)


def build_next_senders(state, plan, public):
    for v, root in enumerate(plan.pre[6:8]):
        growth = [R.step(f"next sender {v} double {i}", (root.output[0]+6*(i-1)+2, root.output[0]+6*(i-1)+3),
                         root.output[0]+6*i) for i in range(1, 2*public+3+v)]
        state, _ = P.consecutive(state, map(lifted_birth, (root, *growth)))
    return state


def copies(state, plan, a, b):
    receipts = []
    for options, value in zip(plan.copies, (a, b, a, b)):
        state, receipt = D.physical_choice(state, tuple(map(lifted_birth, options)), value, D.sole(value))
        receipts.append(receipt)
    return state, receipts


def finish(state, plan, proposal, value):
    state, input_receipt = R.write(state, proposal)
    state, _ = copies(state, plan, 0, value)
    state, _ = P.consecutive(state, map(lifted_birth, chain.from_iterable(plan.two_gates)))
    for options, v in zip(plan.to_last_gate, (0, 1-value)):
        state, _ = D.physical_choice(state, tuple(map(lifted_birth, options)), v, D.sole(v))
    state, _ = P.consecutive(state, map(lifted_birth, plan.last_gate))
    next_plan = D.plan_for(plan.keep, 6)
    state = build_next_senders(state, next_plan, public=4)
    state, result = D.physical_choice(state, tuple(map(lifted_birth, plan.reports)), value, D.sole(value))
    result_cut = len(state.live)

    # Use the actual paid report in both A deliveries of the following comparison.
    state, _ = P.consecutive(state, map(lifted_birth, (*next_plan.pre[:6], *next_plan.pre[8:], next_plan.marker)))
    state, _ = D.physical_choice(state, tuple(map(lifted_birth, next_plan.input_pair)), 0, [True, True])
    state, used = copies(state, next_plan, value, 0)
    return state, {"paid_from_new_sender": input_receipt, "sole_final_result": result, "names_after_result": result_cut,
                   "following_uses_of_paid_result": used[::2], "names_after_uses": len(state.live)}


def withheld_delayed_payment(state, plan, proposal, value):
    # Keep the same two immediate uses of incoming 0 before asking for B's two copies.
    a_uses = [lifted_birth(plan.copies[i][0]) for i in (0, 2)]
    without, _ = P.consecutive(state, a_uses)
    paid, _ = R.write(state, proposal)
    with_value, _ = P.consecutive(paid, a_uses)
    first, second = [tuple(map(lifted_birth, plan.copies[i])) for i in (1, 3)]
    return P.conflict_after_omission(without, with_value, first, second, value)


def trace(word, held=False, pilot=False):
    state, plan, old, reports, withheld_row = ready(word, held)
    v = reports[0]
    expected = [True, True] if held else D.sole(v)
    _, reference = trial(state, plan.input_pair, tuple(SCALE*c.tip[0] for c in old), expected, held)
    shared, first, first_births, tips, recipe = replace_senders(state, old, terminals_only=pilot)
    _, after_first = trial(first, plan.input_pair, tips, expected, held)
    if pilot:
        return {"original": reference, "first_trial_after_terminal_doubles": after_first}
    _, after_common = trial(shared, plan.input_pair, tips, expected, held)

    second, tips, second_recipe = replace_fresh(first, first_births, tips)
    assert set(recipe["old_names_spent"]).isdisjoint(second.live)
    options, after_second = trial(second, plan.input_pair, tips, expected, held)
    _, changed_slots = trial(second, plan.input_pair, tuple(t+1 for t in tips), expected, held)
    spectator_pair = lift((60, 61))  # The untouched receipt of the opening payment.
    spectator, spectator_receipt = R.write(second, R.step("double opening receipt", spectator_pair, spectator_pair[0]+1))
    _, spectator_trial = trial(spectator, plan.input_pair, tips, expected, held)
    chosen = v if held else after_second["individual"].index(True)
    endpoint, continued = finish(second, plan, options[chosen], chosen)
    alternative = None
    if held:
        _, alternative = finish(second, plan, options[1-v], 1-v)
    result = {"original": reference, "first_replacement": recipe, "after_22_common_doubles": after_common,
              "after_23_doubles": after_first, "second_replacement": second_recipe, "after_69_further_doubles": after_second,
              "second_slot_control": changed_slots,
              "opening_receipt_control": {"extra_write": spectator_receipt, "delayed_trials": spectator_trial},
              "continued_using_retained_choice": continued, "continuation_using_opposed_choice_after_omission": alternative,
              "withheld_delayed_payment_B_deliveries": None if held else withheld_delayed_payment(second, plan, options[chosen], chosen),
              "at_second_comparison_live_count": len(second.live), "first_three_reports": reports}
    return result, endpoint.roster, withheld_row


def run(pilot):
    if pilot:
        return trace("1100", pilot=True)
    out = {}
    for word in ("1100", "0110"):
        complete, roster, early = trace(word)
        omitted, held_roster, _ = trace(word, held=True)
        assert roster.count(early) == 1 and tuple(row for row in roster if row != early) == held_roster
        assert complete["first_replacement"] == omitted["first_replacement"]
        assert complete["second_replacement"] == omitted["second_replacement"]
        out[word] = {"complete": complete, "one_report_omitted": omitted, "only_physical_row_omitted": early}
    a, b = [case["complete"] for case in out.values()]
    for cut in ("original", "after_22_common_doubles", "after_23_doubles", "after_69_further_doubles"):
        assert a[cut]["proposals"] == b[cut]["proposals"]
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pilot", action="store_true")
    mode.add_argument("--case", choices=("1100", "0110"))
    parser.add_argument("--omit", action="store_true", help="with --case, omit the first public report")
    args = parser.parse_args()
    if args.omit and args.case is None:
        parser.error("--omit requires --case")
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    result = trace(args.case, held=args.omit)[0] if args.case else run(args.pilot)
    print(json.dumps(result, indent=2))
