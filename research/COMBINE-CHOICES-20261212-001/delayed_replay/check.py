"""Physical replay of the first delayed use of a paid result."""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "unordered_replay/check.py"
SPEC = importlib.util.spec_from_file_location("physical_order_replay", SOURCE)
U = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(U)
R = U.R


@dataclass(frozen=True)
class Bank:
    flags: tuple
    cross_source: tuple
    bit: int
    occurrence: int


def by_label(operations):
    return {op.role.split('.', 1)[1]: op for op in operations}


def head_groups(operations):
    roles = by_label(operations)
    flags = tuple(roles[f"flag{v}"].selected.output for v in (0, 1))
    i = roles["A_I"].selected.output
    return roles, flags, i


def require_actual_result(record, result_label, expected):
    assert record["status"] == "complete", record
    assert not record["anomalies"] and not record["rivals_never_live_after_payment"], record
    result = next(r for r in record["decisions_at_payment"] if r["role"] == result_label)
    assert result["paid_value"] == expected and result["rival"]["whole_K1_K2_K3"] == [False, True, True]


def ordinary(state, resources, a, b, n):
    ops, following = U.round_plan(resources, a, b, n)
    roles, flags, i = head_groups(ops)
    save = None
    if n > 1:
        receipt = resources[4]
        save = R.step(f"{n}.save_K", (i[1], receipt[1]), 1000 + 400*n + 312)
        extra = U.Operation(f"{n}.save_K", (save,), 0)
        place = ops.index(roles["K_a"]) + 1
        ops.insert(place, extra)
    assert len(ops) == 51 + int(save is not None)
    after, record = U.execute(state, ops, "first")
    require_actual_result(record, f"{n}.result", a ^ b)
    assert after is not None
    bank = Bank(flags, save.output, a, n-1) if save is not None else None
    if save is not None:
        assert set(flags[a][2:]) | set(flags[1-a]) | set(save.output) <= after.live
    assert not set(flags[a][:2]) & after.live
    return after, following, bank, {"entered_value": a, "new_input": b, "result_value": a ^ b,
                                    "saved_cross": {"inputs": save.pair, "outputs": save.output} if save else None,
                                    "replay": record}


def bank_at_clean_cut(state, bank):
    assert all(set(f[2:]) <= state.live for f in bank.flags) and set(bank.cross_source) <= state.live
    d, h = R.missing_diagram(state)
    disabled = bank.flags[1-bank.bit]
    assert set(disabled) <= state.live
    local, exterior = h, h
    for n in sorted(state.live):
        if n in disabled:
            exterior = d.hide(exterior, n)
        else:
            local = d.hide(local, n)
    independent_even = d.weight(disabled, (2, 4))
    assert local == independent_even and d.both(local, exterior) == h
    reads = []
    for v, flag in enumerate(bank.flags):
        proposed = [R.step("clean-cut old bank query", (flag[2+i], bank.cross_source[i]), 47000 + 6*(2*v+i)) for i in range(2)]
        receipts = []
        for step in proposed:
            made, receipt = R.attempt(state, step)
            assert (made is not None) == (v == bank.bit)
            receipts.append(receipt)
        assert R.POLICY.joint(d, h, [b.pair for b in proposed]) == (v == bank.bit)
        reads.append(receipts)
    return {"value_at_old_receipt": bank.bit, "live_reserved_cross_output": bank.cross_source,
            "independent_even_disabled_flag": disabled, "read_both_saved_slots": reads}


def delayed_suffix(resources, intermediate, old):
    """Reuse the exact 51-plan suffix, substituting its declared source slots."""
    full, _ = U.round_plan(resources, intermediate, 0, 5)
    head = full[:6]
    _, current_flags, spare_i = head_groups(head)
    current_k = head[-1].selected.output
    template, _ = U.round_plan(resources, intermediate, old.bit, 5)
    roles, template_flags, _ = head_groups(template)
    mapping = dict(zip(roles["K_a"].selected.output, current_k))
    mapping.update(zip(roles["K_b"].selected.output, old.cross_source))
    for v in (0, 1):
        mapping.update(zip(template_flags[v][:2], current_flags[v][:2]))
        mapping.update(zip(roles[f"B{v}"].selected.output[1:3], old.flags[v][2:4]))
    mapping.update(zip(roles["S"].selected.output[2:4], spare_i[2:4]))
    suffix = []
    generated = set()
    for op in template[13:]:
        for candidate in op.options:
            assert set(candidate.pair) <= set(mapping) | generated
        options = tuple(R.POLICY.physical.Birth(b.role, tuple(mapping.get(n, n) for n in b.pair), b.output)
                        for b in op.options)
        suffix.append(U.Operation(op.role, options, op.value))
        generated.update(op.selected.output)
    assert len(suffix) == 38
    return head, suffix, current_flags, spare_i[2:4]


def use_delayed(state, resources, intermediate, source):
    head, suffix, current_flags, spare = delayed_suffix(resources, intermediate, source)
    final, report = U.execute(state, head + suffix, "first")
    require_actual_result(report, "5.result", intermediate ^ source.bit)
    stages = by_label(suffix)
    decided = {p["role"]: p for p in report["decisions_at_payment"]}
    delayed_readings = []
    for k in range(1, 3):
        op = stages[f"Q{k}star"]
        assert [b.pair[0] for b in op.options] == [f[k+1] for f in source.flags]
        assert op.value == source.bit
        receipt = decided[op.role]
        assert receipt["rival"]["whole_K1_K2_K3"] == [False, True, True]
        delayed_readings.append({"role": op.role, "paid_pair": op.selected.pair,
                                 "refused_pair": op.options[1-op.value].pair, "trial": receipt})
        now = stages[f"P{k}"]
        assert [b.pair[0] for b in now.options] == [f[k-1] for f in current_flags]
        assert now.value == intermediate
    assert final is not None
    result = stages["result"]
    return {"source_occurrence": source.occurrence, "source_value": source.bit, "intermediate": intermediate,
            "true_final_offer_value": intermediate ^ source.bit, "old_source_deliveries": delayed_readings,
            "current_spare_I3_I4": spare, "final_proposals_in_order_zero_one": [b.pair for b in result.options],
            "paid_final_proposal": result.selected.pair, "replay": report}


def trace(word, substitute):
    state, resources, opener = U.opening(0)
    ordinary_rounds, memories = [], {}
    a = 0
    for n, letter in enumerate(word, 1):
        state, resources, bank, record = ordinary(state, resources, a, int(letter), n)
        memories[n-1] = bank
        a ^= int(letter)
        ordinary_rounds.append(record)
    assert a == 0 and len(word) == 3
    cut = {"completed_value": a, "births_beyond_seed": len(state.roster)-1, "available_names": len(state.live),
           "still_waiting_r1": bank_at_clean_cut(state, memories[1])}
    after, resources, present, interim = ordinary(state, resources, a, 0, 4)
    expected = 1 if word == "110" else 0
    delayed = use_delayed(after, resources, 0, memories[1])
    assert delayed["true_final_offer_value"] == expected
    result = {"opening": opener, "first_three_rounds": ordinary_rounds, "clean_cut_three": cut,
              "intermediate_with_new_input_zero": interim, "delayed_bank_of_r1": delayed}
    if substitute:
        current = use_delayed(after, resources, 0, present)
        assert current["source_occurrence"] == 3 and current["true_final_offer_value"] == 0
        result["substituting_bank_of_current_r3"] = current
    return result


def run(pilot, substitute):
    if pilot:
        state, resources, _ = U.opening(0)
        after, following, _, first = ordinary(state, resources, 0, 1, 1)
        _, _, _, second = ordinary(after, following, 1, 1, 2)
        return {"one_use_r0": first, "ordinary_round_with_duplicate": second}
    histories = {word: trace(word, substitute) for word in ("110", "011")}
    return {"histories": histories, "same_new_input_at_four": 0,
            "delayed_answers_differ": len({v["delayed_bank_of_r1"]["true_final_offer_value"] for v in histories.values()}) == 2}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--skip-substitute", action="store_true")
    args = parser.parse_args()
    # The retained full physical relations can exceed 1,000 named distinctions.
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 5000))
    print(json.dumps(run(args.pilot, not args.skip_substitute), indent=2))
