"""One full-history interruption and literal omissions on the eight-birth witness."""

import argparse
import importlib.util
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "WHICH-CHOICE-20261212-001/combination/replay.py"
SPEC = importlib.util.spec_from_file_location("physical_growth", SOURCE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)
PHYSICAL = R.POLICY.physical
OLD = PHYSICAL.PRIOR.PRIOR
RAW = OLD.PHYSICAL.PHYS.raw_agreement
SEED = OLD.PREVIOUS.MATCHED
ROWS = (*OLD.BASE, *OLD.TAIL)
B, C = tuple(range(51, 57)), tuple(range(57, 63))
F, G = tuple(range(75, 81)), tuple(range(81, 87))
RECEIPT4, RECEIPT8 = tuple(range(63, 69)), tuple(range(87, 93))
EXTRAS = R.fresh(101)


def at_slot(n, pair):
    return R.step(f"original birth {n}", pair, 45+6*(n-1))


def try_write(state, birth):
    if set(birth.pair) <= state.live:
        return R.attempt(state, birth)
    return state.attempt(birth)


def check_group_exchange(state, group):
    # Each unspent output name occurs just in its own producing knot.
    # All permutations of that group fix every other physical distinction.
    rows = {r for r in state.roster if set(group) & set(r)}
    assert len(rows) == 1 and set(group) <= set(next(iter(rows)))


def watch(state, groups, literal_all=False):
    if state is None:
        return {"status": "cut unavailable"}
    names = set(groups[0] + groups[1])
    if not names <= state.live:
        return {"status": "names unavailable", "names": sorted(names - state.live)}
    for group in groups:
        check_group_exchange(state, group)
    pairs = list(product(*groups)) if literal_all else [(groups[0][0], groups[1][0])]
    observed = []
    for pair in pairs:
        child, receipt = R.attempt(state, R.step("watched meeting", pair, 200))
        observed.append(child is not None)
    assert len(set(observed)) == 1
    return {"status": "read", "offers": 36*observed[0], "K1_K2_K3": receipt["whole_K1_K2_K3"],
            "named_pair_trials": len(pairs)}


def try_pair(state, pair):
    _, receipt = try_write(state, R.step("control pair", pair, 200))
    return receipt


def parity_support(state, group):
    if not set(group) <= state.live:
        return None
    d, missing = R.missing_diagram(state)
    assert not d.both(missing, d.weight(group, (0, 6)))
    return [p for p in (0, 1) if d.both(missing, d.parity(group, p))]


def replay(state, inputs, omit=(), extra=None):
    """Keep all birth slots, including skipped ones, and never reuse their labels."""
    states = {0: state}
    receipts = []
    for n, pair in enumerate(inputs, 1):
        birth = at_slot(n, pair)
        if n in omit:
            receipts.append({"slot": n, "omitted_row": birth.row})
        else:
            state, receipt = try_write(state, birth)
            receipts.append({"slot": n, **receipt})
            if state is None:
                break
        states[n] = state
        if n == 4 and extra is not None:
            state, receipt = try_write(state, extra)
            receipts.append({"slot": "insertion", **receipt})
            if state is None:
                break
            states["after_insertion"] = state
    return states, receipts


def kept(states):
    return {"before_birth4": watch(states.get(3), (B, C), True),
            "at_slot4": watch(states.get(4), (B, C), True),
            "before_birth8": watch(states.get(7), (F, G), True),
            "at_slot8": watch(states.get(8), (F, G), True)}


def named_controls(starts, shared):
    out = {}
    for label, inputs, omit, want in (
        ("baseline", ROWS, (), ((36, 0, 36, 0), (36, 36, 36, 36))),
        ("omit4", ROWS, (4,), ((36, 36, 36, 36), (36, 36, 36, 36))),
        ("omit8", ROWS, (8,), ((36, 0, 36, 36), (36, 36, 36, 36))),
        ("omit4_and_8", ROWS, (4, 8), ((36, 36, 36, 36), (36, 36, 36, 36))),
        ("exchange_42_and_47", OLD.EXCHANGE + OLD.TAIL, (), ((36, 36, 36, 36), (36, 36, 36, 36))),
    ):
        records = []
        for start, expected in zip(starts, want):
            states, written = replay(start, inputs, omit)
            assert 8 in states
            for s in states.values():
                RAW(s)
            observations = kept(states)
            assert tuple(row["offers"] for row in observations.values()) == expected
            if label == "baseline":
                # Change either member of each watched proposal to a name born
                # in the loss itself. The previously isolated side still refuses.
                observations["fresh_pairs_after_4"] = [try_pair(states[4], p) for p in ((RECEIPT4[0], C[0]), (B[0], RECEIPT4[0]))]
                observations["fresh_pairs_after_8"] = [try_pair(states[8], p) for p in ((RECEIPT8[0], G[0]), (F[0], RECEIPT8[0]))]
                for key in ("fresh_pairs_after_4", "fresh_pairs_after_8"):
                    assert [trial["status"] for trial in observations[key]] == (
                        ["written", "refused"] if expected[1] == 0 else ["written", "written"])
            records.append({"physical_steps": written, **observations})
        out[label] = records

    out["fixed_parent_double_orders"] = []
    for first, second in (((43, 44), (47, 48)), ((47, 48), (43, 44))):
        inputs = (*ROWS[:3], first, *ROWS[4:])
        extra = R.step("second fixed-parent double", second, EXTRAS[0])
        batch = []
        for start in starts:
            states, written = replay(start, inputs, extra=extra)
            assert 8 in states
            observations = kept(states)
            observations["after_both_doubles"] = watch(states["after_insertion"], (B, C), True)
            assert all(x["offers"] == 36 for x in observations.values())
            batch.append({"physical_steps": written, **observations})
        out["fixed_parent_double_orders"].append(batch)

    for prior, retained, omitted in shared:
        assert tuple(r for r in retained.roster if r != at_slot(4, ROWS[3]).row) == omitted.roster
        assert prior.roster == omitted.roster
    return out


def suffix(state):
    """Record the first failed suffix write, if any, and its actual cause."""
    paid, blocked, cuts = 0, None, {}
    for slot, pair in enumerate(ROWS[4:], 5):
        state, receipt = try_write(state, at_slot(slot, pair))
        if state is None:
            blocked = {"slot": slot, **receipt}
            break
        assert receipt["whole_K1_K2_K3"] == [True, True, True]
        paid += 1
        if slot in (7, 8):
            cuts[slot] = watch(state, (F, G))
    return {"paid_suffix_steps": paid, "first_blocked_step": blocked,
            "before_birth8": cuts.get(7), "after_birth8": cuts.get(8)}


def intervention(omitted, pair, actual):
    birth = R.step("intervening birth", pair, EXTRAS[0])
    counterfactual, receipt = try_write(omitted, birth)
    record = {"omitted_insertion": receipt, "live_B_parities_with_4": parity_support(actual, B),
              "with_4_after_insertion": watch(actual, (B, C)), "with_4_suffix": suffix(actual)}
    if counterfactual is not None:
        assert tuple(r for r in actual.roster if r != at_slot(4, ROWS[3]).row) == counterfactual.roster
        record.update(live_B_parities_without_4=parity_support(counterfactual, B),
                      without_4_after_insertion=watch(counterfactual, (B, C)),
                      without_4_suffix=suffix(counterfactual))
    else:
        assert receipt["status"] == "unavailable" and set(receipt["unavailable_names"]) <= set(RECEIPT4)
    return record


def complete_menu(state):
    d, h = R.missing_diagram(state)
    reader = R.FIRST.READER
    offered = reader.meeting_pairs(d, h, state.live)
    parts = reader.components(state.live, offered)
    assert offered == {pair for part in parts for pair in combinations(part, 2)}
    return offered, [len(part) for part in parts]


def count_late(key, records):
    result = []
    for arm in records:
        tail = arm.get(key, {})
        before, after = tail.get("before_birth8"), tail.get("after_birth8")
        if not (before and after):
            return None
        assert before["offers"] == 36
        result.append(after["offers"])
    return tuple(result)


def interruptions(shared, pilot):
    post = tuple(r[1] for r in shared)
    menus = [complete_menu(t) for t in post]
    assert post[0].live == post[1].live and len(post[0].live) == 48
    pairs = ((44, 48), (49, 50), (63, 64), (51, 56), (21, 27)) if pilot else tuple(combinations(sorted(post[0].live), 2))
    count, surviving, kept_groups = Counter(), Counter(), Counter()
    records = {}
    for pair in pairs:
        birth = R.step("intervening birth", pair, EXTRAS[0])
        trials = [try_write(t, birth) for t in post]
        legal = tuple(child is not None for child, _ in trials)
        assert legal == tuple(pair in menu[0] for menu in menus)
        count[f"XY_{int(legal[0])}_XX_{int(legal[1])}"] += 1
        if not legal[0]:
            continue
        assert legal[1]
        arms = [intervention(o, pair, child) for (_, _, o), (child, _) in zip(shared, trials)]
        retained = count_late("with_4_suffix", arms)
        omitted = count_late("without_4_suffix", arms)
        keeps_c = not set(pair) & set(B+C)
        label = "no_actual_suffix" if retained is None else "omission_unavailable" if omitted is None else "matched"
        count[label] += 1
        if label == "matched":
            comparison = f"{retained[0]}/{retained[1]} -> {omitted[0]}/{omitted[1]}"
            surviving[comparison] += 1
            if keeps_c:
                kept_groups[comparison] += 1
        records[",".join(map(str, pair))] = {"keeps_B_and_C": keeps_c,
                                            "after8_with_4": retained, "after8_without_4": omitted,
                                            "arms_XY_XX": arms}

    # Fixed controls include two surviving-name interruptions and an unavailable receipt.
    for pair, want in (("44,48", (0, 36)), ("49,50", (36, 36)), ("63,64", None)):
        assert records[pair]["after8_without_4"] == want
    if not pilot:
        assert len(pairs) == 1128 and sum(count[k] for k in count if k.startswith("XY_")) == len(pairs)
        assert count["XY_1_XX_1"] == len(records)
        assert sum(surviving.values()) == count["matched"]
        assert sum(count[k] for k in ("no_actual_suffix", "omission_unavailable", "matched")) == len(records)
    return {"all_live_names": sorted(post[0].live), "full_menu_sizes_XY_XX": [len(m[0]) for m in menus],
            "full_component_sizes_XY_XX": [m[1] for m in menus], "pairs_checked": len(pairs),
            "counted_outcomes": dict(count), "surviving_late_comparisons": dict(surviving),
            "surviving_comparisons_keeping_B_and_C": dict(kept_groups), "actual_XY_insertions": records}


def sampling_scope(shared):
    xy = shared[0][1]
    offered, _ = complete_menu(xy)
    inside = {n for n in xy.live if 39 <= n < 69}
    selected = [p for p in offered if set(p) <= inside]
    degree = Counter(n for pair in offered for n in pair)
    first_name = sum(sum(Fraction(1, degree[n]) for n in pair)/len(xy.live) for pair in selected)
    pairs = Fraction(len(selected), len(offered))
    return {"Q_and_descendant_names": len(inside), "inside_only_offers": len(selected),
            "full_seed_offers": len(offered), "conditional_probability_of_an_inside_only_draw_at_this_cut": {
                "uniform_first_name": str(first_name), "uniform_legal_pairs": str(pairs)}}


def run(pilot):
    initial = SEED.start()
    starts = [PHYSICAL.State.initial(tape) for tape in initial.tapes]
    shared = []
    for state in starts:
        cuts, _ = replay(state, ROWS[:4])
        omitted, _ = replay(state, ROWS[:4], omit=(4,))
        shared.append((cuts[3], cuts[4], omitted[4]))
    result = {"intervening_birth": interruptions(shared, pilot), "sampling_scope": sampling_scope(shared)}
    if not pilot:
        result["named_controls"] = named_controls(starts, shared)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2))
