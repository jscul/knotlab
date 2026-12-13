"""Physical replay of one internal loss and its separate subsequent losses."""

import argparse
import importlib.util
import json
import sys
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
OLDER = HERE.parents[1] / "FREE-CAUSE-20261212-001"
SPEC = importlib.util.spec_from_file_location("preceding_branch_replay", OLDER / "branch_check/check.py")
BRANCH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BRANCH)
CUBE, BASE, R = BRANCH.CUBE, BRANCH.BASE, BRANCH.R


@dataclass(frozen=True)
class Terminal:
    side: str
    number: int
    q: tuple
    a: object
    b: object
    g: object

    @property
    def ten(self):
        return self.q[2:] + self.a.output


def make_terminal(path, number, q):
    base, offset = divmod(q[0], 100)
    assert offset in (6, 12)
    start = 100 * base + (54 if offset == 6 else 72)
    a = R.step(f"first terminal double {number}", q[:2], start)
    b = R.step(f"second terminal double {number}", q[2:4], start + 6)
    g = R.step(f"terminal loss {number}", (a.output[0], b.output[0]), start + 12)
    return Terminal(path[0], number, q, a, b, g)


def pair_trial(state, pair, expected):
    result = BASE.try_pair(state, pair)
    assert result["status"] == expected, (pair, result, expected)
    if expected != "unavailable":
        assert result["whole_K1_K2_K3"] == [expected == "written", True, True], result
    return result


def omissions(actual, omitted, missing):
    assert actual.roster.count(missing.row) == 1
    assert tuple(row for row in actual.roster if row != missing.row) == omitted.roster
    assert set(missing.output) <= actual.live
    assert not set(missing.output) & omitted.live
    assert set(missing.pair) <= omitted.live


def permission_parts(state):
    d, missing = R.missing_diagram(state)
    reader = R.FIRST.READER
    offers = reader.meeting_pairs(d, missing, state.live)
    parts = tuple(map(frozenset, reader.components(state.live, offers)))
    assert offers == {pair for part in parts for pair in combinations(sorted(part), 2)}
    return parts


def local_factor(state, names):
    names = set(names)
    assert names <= state.live
    d, missing = R.missing_diagram(state)
    local, word = R.FIRST.project(d, missing, names)
    other, outside = R.FIRST.project(d, missing, state.live - names)
    assert missing == d.both(local.copy_to(word, d), other.copy_to(outside, d))
    return local, word


def mixed_factor(state, groups, parity):
    names = tuple(n for group in groups for n in group)
    local, word = local_factor(state, names)
    expected = local.all([local.parity(names, parity), *(local.weight(g, range(1, len(g))) for g in groups)])
    assert word == expected
    return local.count(word, names)


def entrance_support(state, terminal, want):
    d, word = R.missing_diagram(state)
    assert set(terminal.ten) <= state.live
    found = [s for s in (0, 1) if d.both(word, d.parity(terminal.ten, 1 - s))]
    assert found == want, (terminal.number, found, want)
    return found


def high_private_parts(state, cell, parts):
    b, _, _, p, s, t, w, j = (step.output for step in cell.preparation)
    pair = p[4:]
    other = b[5:] + s[1:] + t[1:] + w[1:] + j + cell.high.output
    assert len(other) == 28 and frozenset(other) in parts and frozenset(pair) in parts
    assert mixed_factor(state, (pair,), 1) == 2
    return {"high_inputs": cell.high.pair, "opposite_pair": pair, "remaining_private_part": other}


def setup(height):
    seed, opening_receipts = R.opening()
    q = R.fresh(39)
    assert mixed_factor(seed, (q,), 0) == 30
    outside = CUBE.block(q, 0)
    nodes, _, ends = BRANCH.catalogue(outside.next_source, height)
    root = nodes[""]
    terms = [make_terminal(path, i, group) for i, (path, group) in enumerate(ends.items(), 1)]
    reserved = terms[-1]
    spare_c = outside.other_six
    s = root.preparation[4].output
    s_prep = R.step("prepay root private S", s[:2], 1154)
    c_prep = R.step("prepay outside collateral C", spare_c[:2], 1054)
    reserved_cross = R.step("cross Q3 and A1 in reserved terminal", (reserved.q[2], reserved.a.output[0]),
                            reserved.g.output[-1] + 1)
    preps = (*outside.preparation, *BRANCH.preparations(nodes, "early", None),
             *(t.a for t in terms), reserved_cross, c_prep, s_prep)
    before, _ = CUBE.write_all(seed, preps)
    actual, e_paid = R.write(before, outside.high)
    omissions(actual, before, outside.high)

    tracked = reserved.a.output[1:] + reserved_cross.output
    e_watch = spare_c[2], tracked[0]
    initial_e = {"before": pair_trial(before, e_watch, "written"),
                 "after": pair_trial(actual, e_watch, "refused"),
                 "inputs_can_meet_tracked_group_before_e": [
                     pair_trial(before, (name, tracked[0]), "written") for name in outside.high.pair
                 ],
                 "new_e_receipt_internal_pair": pair_trial(actual, outside.high.output[:2], "written"),
                 "new_e_receipt_to_tracked_name": pair_trial(actual, (outside.high.output[0], tracked[0]), "refused")}

    c_groups = (spare_c[2:], c_prep.output)
    assert mixed_factor(actual, c_groups, 1) == 432
    initial_parts = permission_parts(actual)
    private = [high_private_parts(actual, cell, initial_parts) for cell in (outside, *(nodes[p] for p in nodes if p))]
    principal = next(part for part in initial_parts if tracked[0] in part)
    regular = set().union(*(set(t.ten) for t in terms[:-1]))
    reserved_groups = reserved.q[3:], reserved.a.output[1:], reserved_cross.output
    u = root.preparation[0].output[5]
    assert regular | {u} | set().union(*map(set, reserved_groups)) <= principal
    paid_info = {"opening_receipts": opening_receipts, "all_rows_from_seed_through_e": actual.roster,
                 "prepared_cell_rows": len(preps), "checked_first_loss": initial_e, "e_receipt": e_paid,
                 "principal_menu_after_e": sorted(principal), "principal_menu_size": len(principal),
                 "private_parts_after_each_paid_high": private,
                 "tracked_groups": [reserved.a.output[1:], reserved_cross.output]}
    return before, actual, outside.high, terms, reserved_groups, (s[2:], s_prep.output), u, initial_parts, paid_info


def observed_g(before, after, target, restored):
    ends = target.q[4:], target.a.output[1:]
    for state in (before, after):
        for group in ends:
            BASE.check_group_exchange(state, group)
    pair = ends[0][0], ends[1][0]
    return {"before_g": pair_trial(before, pair, "written"),
            "after_g": pair_trial(after, pair, "written" if restored else "refused"),
            "equivalent_named_offers_before_after": [10, 10 * restored]}


def later(actual, without_f, without_e, eligible, middle_pair, e, f):
    a, b = middle_pair
    same_half = a.side == b.side
    reports = []
    for target in eligible:
        direct = same_half and target.side != a.side
        support = [entrance_support(state, target, want) for state, want in zip(
            (actual, without_f, without_e), ([0], [0, 1], [0, 1] if direct else [0])
        )]
        before, receipts = zip(*(R.write(state, target.b) for state in (actual, without_f, without_e)))
        after, g_receipts = zip(*(R.write(state, target.g) for state in before))
        assert receipts[0] == receipts[1] == receipts[2] and g_receipts[0] == g_receipts[1] == g_receipts[2]
        actual, without_f, without_e = after
        omissions(actual, without_f, f)
        omissions(actual, without_e, e)
        names_still_here = set(target.ten) - set(target.b.pair)
        # Check the local double before the loss retains every offer on old survivors.
        local_dd, local_before = local_factor(before[0], names_still_here | set(target.b.output))
        local_names = names_still_here | set(target.b.output)
        assert len(R.FIRST.READER.meeting_pairs(local_dd, local_before, local_names)) == 91
        readings = [observed_g(x, y, target, want) for x, y, want in zip(before, after, (False, True, direct))]
        reports.append({"terminal": target.number, "side": target.side, "shortcut_e_to_g": direct,
                        "effective_entrance_actual_f_omitted_e_omitted": support,
                        "second_double": receipts[0], "g": g_receipts[0],
                        "actual_f_omitted_e_omitted": readings})
    return reports


def fresh_control(actual, omitted_f, omitted_e, target, e, f, touched):
    j = target.q[4], target.a.output[1]
    controls = {"new_f_receipt_can_meet_touched_terminal": pair_trial(actual, (f.output[0], touched.a.output[1]), "written"),
                "new_f_receipt_cannot_meet_target_terminal": pair_trial(actual, (f.output[0], j[0]), "refused"),
                "f_receipt_trial_when_f_is_omitted": pair_trial(omitted_f, (f.output[0], j[0]), "unavailable")}

    outside = R.step("pay a pair in e's own receipt", e.output[:2], 1060)
    _, e_cut = BASE.try_write(omitted_e, outside)
    assert e_cut["status"] == "unavailable"
    assert set(e_cut["unavailable_names"]) == set(outside.pair)
    traces = []
    states = []
    for state, restore in ((actual, False), (omitted_f, True)):
        after_outside, paid_outside = R.write(state, outside)
        before, double = R.write(after_outside, target.b)
        after, paid = R.write(before, target.g)
        states.append(after)
        traces.append({"outside_receipt_payment": paid_outside, "terminal_double": double, "terminal_cross": paid,
                       "watched_pair": observed_g(before, after, target, restore),
                       "fresh_g_receipt_to_A2": pair_trial(after, (target.g.output[0], j[1]), "written"),
                       "fresh_g_receipt_to_Q5": pair_trial(after, (target.g.output[0], j[0]), "written" if restore else "refused")})
    omissions(*states, f)
    controls["keeping_actual_use_of_e_receipt"] = {"target": target.number, "actual_f_omitted": traces,
                                                 "first_block_omitting_e": e_cut}
    return controls


def middle_test(prepared, pair_index):
    before_e, actual, e, terminals, reserved_groups, s_groups, u, pre_parts, _ = prepared
    a, b = (terminals[i - 1] for i in pair_index)
    assert a != b and terminals[-1] not in (a, b)
    same_half = a.side == b.side
    if same_half:
        opposite = [t for t in terminals if t.side != a.side]
        j = tuple(t.a.output[1] for t in opposite[:2])
    else:
        j = a.a.output[1], u

    f = R.step("first principal cross f", (a.q[2], b.q[2]), 10000)
    separated, paid = R.write(actual, f)
    omitted_e, held_paid = R.write(before_e, f)
    assert paid == held_paid
    omissions(separated, omitted_e, e)
    omissions(separated, actual, f)
    f_test = [pair_trial(state, j, expect) for state, expect in (
        (actual, "written"), (separated, "refused"), (before_e, "written"), (omitted_e, "written"))]

    eligible = [t for t in terminals[:-1] if t not in (a, b)]
    count_tens = len(eligible)
    assert count_tens == len(terminals) - 3
    parts = permission_parts(separated)
    ten_reads = []
    for t in eligible:
        assert frozenset(t.ten) not in pre_parts and frozenset(t.ten) in parts
        assert mixed_factor(separated, (t.q[2:], t.a.output), 1) == 432
        ten_reads.append({"terminal": t.number, "names": t.ten, "missing_words": 432, "internal_offers": 45})
    assert mixed_factor(separated, s_groups, 1) == 432
    s_part = frozenset(sum(s_groups, ()))
    assert s_part in parts and s_part not in pre_parts
    reserved_words = mixed_factor(separated, reserved_groups, 0)
    touched_24 = (set(a.ten + b.ten) - set(f.pair)) | set(f.output)
    assert len(touched_24) == 24 and touched_24 in parts
    local_factor(separated, touched_24)
    assert not any(len(p) == 6 and p not in pre_parts for p in parts)
    controls_at = next(t for t in eligible if not same_half or t.side != a.side)
    result = {"terminals_used_by_f": pair_index, "f": paid, "same_half": same_half,
              "e_to_f_actual_before_after_omitted_before_after": f_test,
              "new_regular_tens": ten_reads, "root_S_ten_missing_words": 432,
              "tracked_fourteen_missing_words": reserved_words, "touched_part_size": len(touched_24),
              "part_sizes_before_f": sorted(map(len, pre_parts)), "part_sizes_after_f": sorted(map(len, parts)),
              "no_new_standalone_six": True,
              "middle_and_final_fresh_trials": fresh_control(separated, actual, omitted_e, controls_at, e, f, a),
              "each_later_g_on_one_common_suffix": later(separated, actual, omitted_e, eligible, (a, b), e, f)}
    return result


def run(height):
    prepared = setup(height)
    other_half = 2 ** (height - 1) + 1
    return {"height": height, "terminals": 2**height, "shared_history": prepared[-1],
            "same_half_f": middle_test(prepared, (1, 2)),
            "cross_half_f": middle_test(prepared, (1, other_half))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="check both middle crosses on four terminals")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    print(json.dumps(run(2 if args.pilot else 3), indent=2))
