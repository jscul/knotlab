"""Matched choices with fixed old names and reports on common outputs only."""

import argparse
import importlib.util
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement
from pathlib import Path


HERE = Path(__file__).resolve().parent
COUNTS = HERE.parents[1] / "TWO-COUNTS-20261212-001"
OPENING = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))
SIX = tuple(range(39, 45))
SHORT_CASE = (((39, 40), (41, 45)), ((42, 46), (43, 51)), ((52, 53), (54, 55), (47, 48)), ((63, 75), (69, 76)))
LONG_CASE = (((39, 40), (45, 46), (41, 42)), ((43, 51), (44, 57)), ((52, 53), (54, 55), (47, 48)), ((69, 81), (75, 82)))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FIRST = load("two_count_physical_reference", COUNTS / "first/check.py")
TREES = load("eight_name_incidence_tree", COUNTS / "tree/trees.py")
POLICY = FIRST.POLICY


def output(birth_index):
    return tuple(range(9 + 6 * birth_index, 15 + 6 * birth_index))


def trial(state, names, fresh):
    assert len(set(names)) == 2 and set(names) <= state.live
    candidate = POLICY.physical.Birth("trial", names, fresh)
    result, receipt = state.attempt(candidate)
    verdict = result is not None
    assert receipt["whole_K1_K2_K3"] == [verdict, True, True], receipt
    return result, receipt


def write(state, names, fresh):
    new, receipt = trial(state, names, fresh)
    assert new is not None, receipt
    return new, receipt


def attach_seed(prefix):
    state = POLICY.seed()
    receipts = []
    for n, names in enumerate(prefix):
        state, receipt = write(state, names, output(n))
        receipts.append(receipt)
    return state, receipts


def missing_diagram(state):
    d = FIRST.DIAGRAM()
    return d, d.negate(state.dd.copy_to(state.allowed, d))


def independent_spectators(state, spectators):
    d, h = missing_diagram(state)
    divisions = [h, h]
    for n in sorted(state.live):
        side = int(n in spectators)
        divisions[side] = d.hide(divisions[side], n)
    assert d.both(*divisions) == h
    return d, divisions[1]


def report_tests(state, reports, extra, spectators=None):
    d, h = missing_diagram(state)
    every = [trial(state, p, extra[0])[1] for p in reports]
    answers = [r["whole_K1_K2_K3"][0] for r in every]
    assert answers == [POLICY.joint(d, h, [p]) for p in reports]
    result = {"individual": every, "individual_answers": answers}
    if len(reports) == 2:
        joint = POLICY.joint(d, h, reports)
        assert all(answers)
        sequential = []
        for order in (reports, reports[::-1]):
            at, first = write(state, order[0], extra[0])
            next_state, second = trial(at, order[1], extra[1])
            assert (next_state is not None) == joint
            sequential.append([first, second])
        result.update(joint=joint, sequential=sequential)
    else:
        joint = answers[0]
    if spectators is not None:
        d, active = independent_spectators(state, spectators)
        assert POLICY.joint(d, active, reports) == joint
        assert [POLICY.joint(d, active, [p]) for p in reports] == answers
        result["independent_spectators_removed"] = sorted(spectators)
    return result


def replay(prefix, branches, common, reports, spectators=None, controls=False):
    state, earlier = attach_seed(prefix)
    branch_inputs = set(branches[0]) | set(branches[1])
    assert len(branch_inputs) == 4 and branch_inputs <= state.live
    common_old = state.live - branch_inputs
    d, h = missing_diagram(state)
    assert not POLICY.joint(d, h, branches)
    arms, states = [], []
    last_write = len(prefix) + 1 + len(common)
    for index, picked in enumerate(branches):
        n = len(prefix)
        # Branch-only names are distinct across arms. A common birth has one name map in both.
        branch_fresh = output(n) if index == 0 else output(last_write + 100)
        child, receipt = write(state, picked, branch_fresh)
        other, refused = trial(child, branches[1 - index], output(n + 1))
        assert other is None
        common_fresh = set()
        common_receipts = []
        for k, names in enumerate(common, n + 1):
            assert set(names) <= common_old | common_fresh
            child, item = write(child, names, output(k))
            common_receipts.append(item)
            common_fresh.update(output(k))
        assert all(set(mark) <= common_fresh & child.live for mark in reports)
        marks = report_tests(child, reports, (output(last_write), output(last_write + 1)), spectators)
        arms.append({"actual_choice": receipt, "rival_still_live_but_refused": refused,
                     "common_births": common_receipts, "common_old_still_live": sorted(child.live & common_old),
                     "reports": marks})
        states.append(child)
    result = {"prefix": earlier, "common_old": sorted(common_old), "branches": arms}
    if controls:
        first, second = (FIRST.measurements(s)[0] for s in states)
        common_entries = [p for p in combinations(sorted(states[0].live & states[1].live), 2)]
        differences = [p for p in common_entries if first.value(*p) != second.value(*p)]
        assert differences
        marked_names = sorted(set().union(*map(set, reports)))
        result["common_name_measurements"] = {"pairs_compared": len(common_entries), "different": len(differences),
                                              "first_example": [differences[0], first.value(*differences[0]), second.value(*differences[0])],
                                              "on_report_names": [(p, first.value(*p), second.value(*p))
                                                                  for p in combinations(marked_names, 2)]}
        for ordinal, names in enumerate(common, len(prefix) + 1):
            state, _ = write(state, names, output(ordinal))
        extra = output(last_write), output(last_write + 1)
        result["withheld_choice"] = report_tests(state, reports, extra, spectators)
        result["permuted_literal_trials"] = renamed_reports(states, reports, extra)
    return result, states


def renamed_reports(states, reports, extra):
    """Permute old names and common outputs by one non-order-preserving map."""
    largest = max(n for state in states for row in state.roster for n in row)

    def rename(names):
        return tuple(largest + 1 - n for n in names)

    checks = []
    for state in states:
        names = rename(state.roster[0])
        d = FIRST.DIAGRAM()
        allowed = d.weight(names, POLICY.physical.WRITER.PHYSICAL)
        renamed = POLICY.physical.State((names,), frozenset(names), d, allowed)
        for row in state.roster[1:]:
            renamed, _ = write(renamed, rename(row[:2]), rename(row[2:]))
        test = report_tests(renamed, tuple(rename(p) for p in reports), tuple(rename(p) for p in extra))
        original, horizon = missing_diagram(state)
        answer = test["joint"] if len(reports) == 2 else test["individual_answers"][0]
        assert answer == POLICY.joint(original, horizon, reports)
        checks.append(answer)
    return checks


def targeted(pilot):
    state, receipts = attach_seed(OPENING[:3] if pilot else OPENING)
    if pilot:
        d, h = missing_diagram(state)
        sample = sorted(state.live)[:4]
        tested = [(p, POLICY.joint(d, h, [p])) for p in combinations(sample, 2)]
        for p, expected in tested:
            _, receipt = trial(state, p, output(len(receipts)))
            assert receipt["whole_K1_K2_K3"][0] == expected
        return {"pilot_births": len(receipts), "physical_and_missing_list_checks": len(tested)}
    spectators = state.live - set(SIX)
    d, active = independent_spectators(state, spectators)
    assert active == d.weight(SIX, (2, 4))
    main, _ = short_case(SHORT_CASE, spectators, controls=True)
    assert [record["reports"]["joint"] for record in main["branches"]] == [True, False]
    assert main["withheld_choice"]["joint"]
    corroboration, _ = short_case(LONG_CASE, spectators, controls=True)
    assert corroboration["withheld_choice"]["joint"]
    return {"rivals_before_two_preparations": early_from_six(state, spectators),
            "short_witness": main, "three_preparations": corroboration, "advisor": advisor()}


def early_from_six(seed, spectators):
    # Permuting the six carries every possible first input to the one replayed here.
    after, _ = write(seed, SIX[:2], output(len(OPENING)))
    rows = []
    for state in (seed, after):
        d, active = independent_spectators(state, spectators)
        all_pairs = list(combinations(sorted(state.live - spectators), 2))
        assert all(POLICY.joint(d, active, [p]) for p in all_pairs)
        disjoint = [(p, q) for p, q in combinations(all_pairs, 2) if not set(p).intersection(q)]
        assert all(POLICY.joint(d, active, [p, q]) for p, q in disjoint)
        rows.append({"individual_offers": len(all_pairs), "jointly_legal_disjoint_pair_sets": len(disjoint)})
    return rows


def short_case(case, spectators, controls):
    prep, fork, common, reports = case
    result, states = replay(OPENING + prep, fork, common, reports, spectators, controls)
    assert len({b["reports"]["joint"] for b in result["branches"]}) == 2
    return result, states


def advisor():
    path = HERE.parents[1] / "OLD-MEETS-NEW-20261212-001/replay/results.json"
    reference = json.loads(path.read_text())["registered_history"]["physical_birth_checks"]
    prefix = tuple(tuple(item["inputs"]) for item in reference[:13])
    fork = ((4, 75), (76, 81))
    common = ((21, 22), (23, 24), (25, 26))
    reports = ((93, 99), (100, 105))
    result, states = replay(prefix, fork, common, reports, controls=True)
    assert [record["reports"]["joint"] for record in result["branches"]] == [False, True]
    before, _ = attach_seed(prefix)
    parities = []
    for picked in fork:
        after, _ = write(before, picked, output(13))
        d, h = missing_diagram(after)
        parities.append([i for i in (0, 1) if d.both(h, d.parity(tuple(range(21, 27)), i))])
    assert parities == [[0], [0, 1]]
    result["selected_six_parities"] = parities
    # Pay only the first report. Its rival is non-destructive until the second birth is attempted.
    rerun = []
    for state in states:
        state, _ = write(state, reports[0], output(17))
        group = tuple(range(105, 111))
        assert set(group) <= state.live
        for k in range(3):
            state, _ = write(state, group[2*k:2*k+2], output(18 + k))
        report = (output(18)[0], output(19)[0]), (output(19)[1], output(20)[0])
        rerun.append(report_tests(state, report, (output(21), output(22))))
    assert [r["joint"] for r in rerun] == [False, True]
    result["one_further_common_transfer"] = rerun
    return result


@lru_cache(maxsize=4096)
def menu(tree):
    entries, _ = TREES.measure(tree)
    return frozenset(p for p, entry in entries.items() if TREES.legal(entry))


def fits(widths, *moves):
    demand = Counter(n for p in moves for n in p)
    return all(widths[n] >= count for n, count in demand.items())


def spend(widths, *moves):
    remain = list(widths)
    for a, b in moves:
        remain[a] -= 1
        remain[b] -= 1
    assert min(remain) >= 0
    return tuple(remain)


def expand(layer):
    children = {}
    for state, tape in layer.values():
        for p in sorted(menu(state)):
            after = TREES.birth(state, *p)
            children.setdefault(TREES.tree_code(after), (after, tape + (p,)))
    return children


def candidate_forks(tree):
    offers = sorted(menu(tree))
    successors = {p: TREES.birth(tree, *p) for p in offers}
    for i, x in enumerate(offers):
        later = menu(successors[x])
        for y in offers[i:]:
            if y not in later and fits(tree[0], x, y):
                yield x, y, successors[x], successors[y]


def score(left, right, shared, first_new, joint, tally):
    lm, rm = menu(left), menu(right)

    def fresh(moves):
        return [p for p in sorted(moves) if min(p) >= first_new and fits(shared, p)]

    if not joint:
        difference = fresh(lm ^ rm)
        tally["individual_types_compared"] += len(fresh(lm | rm))
        if difference:
            return (difference[0],)
        return None
    for p, q in combinations_with_replacement(fresh(lm & rm), 2):
        if not fits(shared, p, q):
            continue
        tally["joint_types_compared"] += 1
        left_joint = q in menu(TREES.birth(left, *p))
        right_joint = q in menu(TREES.birth(right, *p))
        if left_joint != right_joint:
            return p, q
    return None


def continuation(left, right, shared, first_new, remaining, joint, tally, cuts):
    if remaining == 0:
        tally["matched_endpoints"] += 1
        reports = score(left, right, shared, first_new, joint, tally)
        if reports:
            return (), reports
        return None
    key = left, right, shared, remaining
    if key in cuts:
        return None
    cuts.add(key)
    tally["matched_internal_prefixes"] += 1
    for p in sorted(menu(left) & menu(right)):
        if not fits(shared, p):
            continue
        result = continuation(TREES.birth(left, *p), TREES.birth(right, *p), spend(shared, p) + (6,),
                              first_new, remaining - 1, joint, tally, cuts)
        if result:
            rest, reports = result
            return (p, *rest), reports
    return None


def named_case(prefix, branches, common, reports):
    pools = [list(range(1, 9))]

    def choose(p):
        return tuple(sorted(pools[n].pop(0) for n in p))

    before = []
    for n, p in enumerate(prefix):
        before.append(choose(p))
        pools.append(list(output(n)))
    rivals = [choose(p) for p in branches]
    pools.append([])
    after = []
    for n, p in enumerate(common, len(prefix) + 1):
        after.append(choose(p))
        pools.append(list(output(n)))
    proposals = [choose(p) for p in reports]
    return tuple(before), tuple(rivals), tuple(after), tuple(proposals)


def search(bound, started_at, mode):
    joint = mode == "joint"
    minimum = 3 if joint else 2
    levels = [{TREES.tree_code(TREES.SEED): (TREES.SEED, ())}]
    rows = []
    for length in range(started_at, bound + 1):
        longest_start = length - 1 - minimum
        while len(levels) <= longest_start:
            levels.append(expand(levels[-1]))
        for before in range(longest_start + 1):
            n = length - before - 1
            row = Counter()
            rows.append(row)
            row.update(total_births=length, shared_births_before_choice=before, common_births_after_choice=n)
            for tree, tape in levels[before].values():
                row["reachable_prefix_shapes"] += 1
                for x, y, left, right in candidate_forks(tree):
                    row["rival_classes"] += 1
                    shared = spend(tree[0], x, y) + (0,)
                    result = continuation(left, right, shared, before + 2, n, joint, row, set())
                    if result:
                        common, reports = result
                        witness, _ = replay(*named_case(tape, (x, y), common, reports), controls=True)
                        row["stop_on_witness"] = 1
                        return {"mode": mode, "first_total": started_at, "in_scope_levels": rows, "witness": witness}
    return {"mode": mode, "first_total": started_at, "in_scope_levels": rows, "witness": None}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=("target", "individual", "joint"), default="target")
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--first-total", type=int, default=3)
    p.add_argument("--last-total", type=int)
    a = p.parse_args()
    if a.mode == "target":
        result = targeted(a.pilot)
    else:
        if a.last_total is None or a.last_total < a.first_total:
            p.error("specify a last total at least as large as the first")
        result = search(a.last_total, a.first_total, a.mode)
    print(json.dumps(result, indent=2, default=str))
