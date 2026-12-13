"""Literal paired histories for alternating availability after a competing birth."""

import argparse
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("physical_replacement_replay", HERE.parent / "combination/replay.py")
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)
LABELS = ("-", "X", "Y", "XY")


def write_all(state, births):
    receipts = []
    for birth in births:
        state, receipt = R.write(state, birth)
        receipts.append(receipt)
    return state, receipts


def offers(pairs, r):
    assert len(set(pairs[0] + pairs[1])) == 4
    return tuple(R.step(letter, names, 6000 + 24*r + 6*i) for i, (letter, names) in enumerate(zip("XY", pairs)))


def initial(kind):
    if kind == "asymmetric":
        state, rows = R.opening()
        h = R.step("double", (39, 40), 45)
        j = R.step("cross", (41, 45), 51)
        state, appended = write_all(state, (h, j))
        forks = offers(((42, 46), (43, 51)), 0)
        return state, rows + appended, h.output[1:], j.output, forks

    crossed = ((3, 9), (4, 10), (5, 11)) if kind == "main" else ((3, 9), (4, 15), (5, 21))
    inputs = ((1, 2), *crossed)
    state, rows = R.opening(inputs)
    if kind == "main":
        h, j = R.fresh(15), R.fresh(21)
    else:
        assert kind == "short"
        h, j = R.fresh(9)[1:], R.fresh(15)[1:]
    return state, rows, h, j, offers(((6, h[0]), (7, j[0])), 0)


def common_plan(kind, r, h, j, old_fork):
    scheduled = []

    def make(role, *names):
        birth = R.step(role, names, 1000 + 60*r + 6*len(scheduled))
        scheduled.append(birth)
        return birth.output

    if kind == "asymmetric" and r == 1:
        a = make("A", h[1], j[1])
        b = make("B", j[2], a[0])
        w = make("W", h[2], h[3])
        v = make("V", j[3], j[4])
        f = make("F", a[1], b[0])
        t = make("T", a[2], b[1])
    elif kind == "short":
        assert r == 1
        f = make("F", h[1], j[1])
        w = make("W", h[2], h[3])
        v = make("V", j[2], j[3])
        t = None
    else:
        f = make("F", h[1], j[1])
        t = make("T", h[2], j[2])
        w = make("W", h[4], h[5])
        v = make("V", j[4], j[5])
    current = offers(((w[0], f[0]), (v[0], t[0] if t else f[1])), r)
    prior_private = {n for b in old_fork for n in b.pair + b.output}
    assert all(prior_private.isdisjoint(b.pair) for b in scheduled)
    created = {n for b in scheduled for n in b.output}
    assert all(set(trial.pair) <= created for trial in current)
    return scheduled, current, f, t


def verdict(state, fork, allowed):
    """Check every local subset and both orders, retaining matching endpoint states."""
    d, h = R.missing_diagram(state)
    ready = {0: state}
    outcomes = {"available_masks": [LABELS[g] for g in sorted(allowed)], "singly": [], "both_orders": []}
    for i, trial in enumerate(fork):
        mask = 1 << i
        child, receipt = R.attempt(state, trial)
        good = child is not None
        assert good == (mask in allowed) == R.POLICY.joint(d, h, [trial.pair]), (trial.pair, allowed)
        if good:
            ready[mask] = child
        outcomes["singly"].append(receipt["whole_K1_K2_K3"])
    assert R.POLICY.joint(d, h, [x.pair for x in fork]) == (3 in allowed)
    for i, j in ((0, 1), (1, 0)):
        status = [outcomes["singly"][i]]
        after_first = ready.get(1 << i)
        after_both = None
        if after_first is not None:
            after_both, receipt = R.attempt(after_first, fork[j])
            status.append(receipt["whole_K1_K2_K3"])
        assert (after_both is not None) == (3 in allowed)
        if after_both is not None:
            if 3 in ready:
                assert R.exact_equality(ready[3], after_both)
            else:
                ready[3] = after_both
        outcomes["both_orders"].append(status)
    assert ready.keys() == allowed
    return ready, outcomes


def candidate_receipt(fork):
    return {trial.role: {"pair": trial.pair, "fresh": trial.output} for trial in fork}


def exchanged_roles(h, j, fork):
    a, b = (trial.pair[0] for trial in fork)
    return {a: b, b: a, **dict(zip(h, j)), **dict(zip(j, h))}


def rename_physical(state, permutation):
    renamed = R.POLICY.seed()
    assert set(permutation.get(n, n) for n in state.roster[0]) == renamed.live
    for row in state.roster[1:]:
        example = tuple(permutation.get(n, n) for n in row)
        moved = R.POLICY.physical.Birth("role exchange", example[:2], example[2:])
        renamed, _ = R.write(renamed, moved)
    return renamed


def examine_starts(kind, state, h, j, fork):
    d, missing = R.missing_diagram(state)
    classes = R.FIRST.READER.exchange_classes(d, missing, state.live)
    widths = {n: len(g) for g in classes for n in g}
    subjects = [sorted(widths[n] for n in offer.pair) for offer in fork]
    if kind == "asymmetric":
        assert subjects == [[3, 5], [3, 6]]
    outcome = {"exchange_class_sizes": sorted(map(len, classes)), "widths_at_fork": subjects}
    if kind in ("main", "short"):
        assert R.exact_equality(state, rename_physical(state, exchanged_roles(h, j, fork)))
        outcome["whole_relation_has_X_Y_exchange_before_initial_choice"] = True
    return outcome


def postchoice_sizes(beginning, kind):
    if kind != "asymmetric":
        return {}
    exteriors = {13, 14, *range(15, 39)}
    counts = []
    for mask in (1, 2):
        state = beginning[mask]
        d, h = R.missing_diagram(state)
        active, spare = h, h
        for n in sorted(state.live):
            if n in exteriors:
                active = d.hide(active, n)
            else:
                spare = d.hide(spare, n)
        assert h == d.both(active, spare)
        active_mass = d.count(active, state.live - exteriors)
        spare_mass = d.count(spare, exteriors)
        mass = d.count(h, state.live)
        assert mass == active_mass * spare_mass
        counts.append({"acting_part_missing_words": active_mass, "independent_spare_missing_words": spare_mass,
                       "full_missing_words": mass})
    assert [c["acting_part_missing_words"] for c in counts] == [53808, 55800]
    assert counts[0]["independent_spare_missing_words"] == counts[1]["independent_spare_missing_words"]
    return {"postchoice_cardinalities": counts}


def forced_replay(kind, start, h, j, fork, length, checks):
    beginning, checked = verdict(start, fork, {0, 1, 2})
    histories = {}
    short_endpoints = []
    for initial_choice in (1, 2):
        without, with_choice = start, beginning[initial_choice]
        previous, chosen = fork, initial_choice
        hh, jj = h, j
        cuts = []
        for r in range(1, length + 1):
            writes, current, hh, jj = common_plan(kind, r, hh, jj, previous)
            after, actual = write_all(with_choice, writes)
            if kind == "short":
                short_endpoints.append(after)
            omitted, control = write_all(without, writes)
            last = previous[chosen-1]
            restored_late, _ = R.write(omitted, last)
            assert R.exact_equality(after, restored_late)
            sole = 3 ^ chosen
            child, checked_actual = verdict(after, current, {0, sole})
            both, checked_omitted = verdict(omitted, current, {0, 1, 2, 3})
            assert set(last.pair) <= both[3].live
            too_late, refusal = R.attempt(both[3], last)
            assert too_late is None
            cuts.append({"round": r, "immediate_predecessor": last.pair, "common_writes": actual,
                         "same_writes_with_predecessor_withheld": control, "proposals": candidate_receipt(current),
                         "actual": checked_actual, "withheld": checked_omitted,
                         "late_predecessor_after_both": refusal["whole_K1_K2_K3"],
                         "taking_predecessor_after_common_writes_has_same_full_relation": True,
                         "actual_forced_use": LABELS[sole] if r <= checks else None})
            without, with_choice = after, child[sole]
            previous, chosen = current, sole
        histories[LABELS[initial_choice]] = cuts
    result = {"initial_candidates": candidate_receipt(fork), "initial": checked, "sequences": histories,
              **postchoice_sizes(beginning, kind)}
    if kind == "short":
        writes, current, _, _ = common_plan(kind, 1, h, j, fork)
        shared, w, v = [birth.output for birth in writes]
        permutation = exchanged_roles(h, j, fork)
        permutation.update({shared[0]: shared[1], shared[1]: shared[0], **dict(zip(w, v)), **dict(zip(v, w))})
        x, y = [birth.output for birth in fork]
        permutation.update({**dict(zip(x, y)), **dict(zip(y, x))})
        assert tuple(permutation[n] for n in current[0].pair) == current[1].pair
        assert R.exact_equality(rename_physical(short_endpoints[0], permutation), short_endpoints[1])
        result["short_outcomes_equivalent_if_exchange_the_two_report_roles"] = True
    return result


def all_subsets(start, h, j, initial_fork, depth):
    """Enumerate accepted prefixes of subset requests and test all four masks at their next cut."""
    endpoints, first = verdict(start, initial_fork, {0, 1, 2})
    branches = {(mask,): state for mask, state in endpoints.items()}
    totals = []
    old_fork = initial_fork
    expected_totals = (8, 21, 55, 144)
    for r in range(1, depth + 1):
        common, current, h, j = common_plan("main", r, h, j, old_fork)
        old_fork = current
        later = {}
        rows = []
        for history, state in branches.items():
            after, _ = write_all(state, common)
            allowed = {mask for mask in range(4) if not mask & history[-1]}
            endings, tested = verdict(after, current, allowed)
            rows.append({"requests_before_round": [LABELS[n] for n in history], **tested})
            for mask, final in endings.items():
                later[history + (mask,)] = final
        assert len(later) == expected_totals[r-1]
        totals.append({"round": r, "input_histories": len(branches), "admitted_histories": len(later),
                       "all_profiles_with_the_initial_fork": 4**(r+1),
                       "candidates": candidate_receipt(current), "tested_prefixes": rows})
        branches = later
    return {"initial": first, "subsets_through_round": totals}


def run(pilot, depth):
    results = {}
    cases = (("main", 1, 1),) if pilot else (("main", 5, 4), ("asymmetric", 2, 1), ("short", 1, 0))
    for kind, length, actual in cases:
        state, written, h, j, trials = initial(kind)
        marks = examine_starts(kind, state, h, j, trials)
        results[kind] = {"preparation": written, **marks, **forced_replay(kind, state, h, j, trials, length, actual)}
        if kind == "main":
            results["subsets"] = all_subsets(state, h, j, trials, 1 if pilot else depth)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--subsets-through", type=int, choices=(2, 3, 4), default=4)
    args = parser.parse_args()
    print(json.dumps(run(args.pilot, args.subsets_through), indent=2))
