"""Exact common-start recovery for all three one-middle challenges."""

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import reduce
import importlib.util
from itertools import combinations
import json
from operator import xor
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


PRIOR = Path(__file__).resolve().parents[2] / "RETURN-AND-REVISION-20261212-001" / "repairs" / "check.py"
spec = importlib.util.spec_from_file_location("revision_checks", PRIOR)
revision = importlib.util.module_from_spec(spec)
spec.loader.exec_module(revision)
Clauses = revision.Clauses
add = revision.add
allowed = revision.admissible
bits = revision.words
read = revision.compact_reading
live_names = revision.exposed
physical_rows = revision.physical_rows
solution = revision.assignment
letters = revision.as_word


@dataclass
class Reading:
    effective: list
    dd: object
    missing: int


def fixture():
    old, bridges, sides = revision.chain(1)
    dd, missing = read(old)
    markers = (old[0][2], sides[0][1][2], old[-1][2])
    trials = {}
    for a, b in combinations(range(3), 2):
        rows = old.copy()
        add(rows, (markers[a], markers[b]))
        dd_next, missing_next = read(rows)
        trials[str(a) + str(b)] = Reading(rows, dd_next, missing_next)
    return Reading(old, dd, missing), trials, bridges, markers


def all_names(rows):
    return tuple(sorted({n for row in physical_rows(rows) for n in row}))


def state(cnf, rows, odd_only=False):
    ids = {name: cnf.variable() for name in all_names(rows)}
    if odd_only:
        for row in physical_rows(rows):
            cnf.rows.extend([ids[n] * (-1 if x else 1) for n, x in zip(row, word)]
                            for word in bits(8) if sum(word) % 2 == 0)
        cnf.rows.extend(([-ids[1]], [ids[2]]))
    else:
        cnf.add_physical(rows, ids.__getitem__)
    return ids


def constrain_readiness(cnf, reading, ids, ready=True):
    root = reading.missing if ready else reading.dd.negate(reading.missing)
    cnf.add_reading(reading.dd, root, ids.__getitem__)


def limit_changes(cnf, old, new, allowance):
    assert set(old) <= set(new)
    flips = [cnf.xor(var, new[name]) for name, var in old.items()]
    budget = CardEnc.atmost(lits=flips, bound=allowance, top_id=cnf.maximum,
                           encoding=EncType.seqcounter)
    cnf.rows.extend(budget.clauses)
    cnf.maximum = max(cnf.maximum, budget.nv)


def values(model, ids):
    return {name: model[var] for name, var in ids.items()}


def ensure_physical(rows, values, odd_only=False):
    assert (values[1], values[2]) == (0, 1)
    for row in physical_rows(rows):
        word = tuple(values[n] for n in row)
        assert allowed(word) and (not odd_only or sum(word) % 2 == 1)


def ready(reading, values):
    return reading.dd.evaluate(reading.missing, values)


def row_summary(before, states, reading, allowance, odd_only):
    old = before
    records = []
    for seen in states:
        ensure_physical(reading.effective, seen, odd_only)
        changes = sorted(n for n in old if old[n] != seen[n])
        assert len(changes) <= allowance
        exceptions = [i for i, row in enumerate(physical_rows(reading.effective))
                      if sum(seen[n] for n in row) in (0, 8)]
        is_ready = ready(reading, seen)
        pinned = {n: seen[n] for n in live_names(reading.effective)}
        assert is_ready != revision.pinned_projected(reading.effective, pinned)
        records.append({"old_or_already_introduced_names_changed": changes,
                        "physical_constant_rows_zero_based": exceptions,
                        "ones": sorted(n for n, bit in seen.items() if bit),
                        "ready": is_ready})
        old = seen
    assert records[-1]["ready"]
    return records


def bounded_recovery(old, trials, allowance, wait, odd_only=False):
    cnf = Clauses(0)
    initial = state(cnf, old.effective, odd_only)
    constrain_readiness(cnf, old, initial)
    series = {}
    for name, reading in trials.items():
        previous = initial
        series[name] = []
        for _ in range(wait + 1):
            current = state(cnf, reading.effective, odd_only)
            limit_changes(cnf, previous, current, allowance)
            series[name].append(current)
            previous = current
        constrain_readiness(cnf, reading, previous)
    with Solver(name="cadical153", bootstrap_with=cnf.rows) as solver:
        if not solver.solve():
            return None
        model = solution(solver)

    start = values(model, initial)
    ensure_physical(old.effective, start, odd_only)
    assert ready(old, start)
    return {
        "initial_ones": [name for name, bit in start.items() if bit],
        "each_response_from_the_same_start": {
            pair: row_summary(start, [values(model, stage) for stage in ids], trials[pair],
                              allowance, odd_only)
            for pair, ids in series.items()
        },
    }


def backward_and_switch_check(old, trials, bridges):
    def feasible(reading):
        cnf, aliases = revision.physical_model(reading.effective, reading.dd, reading.missing, bridges)
        return revision.parities_supported(cnf, aliases)

    before = feasible(old)
    after = {}
    for pair, reading in trials.items():
        after[pair] = feasible(reading)
        cnf = Clauses(0)
        ids = state(cnf, reading.effective)
        constrain_readiness(cnf, reading, ids)
        constrain_readiness(cnf, old, ids, ready=False)
        with Solver(name="cadical153", bootstrap_with=cnf.rows) as solver:
            assert not solver.solve()

    assert before == ["00", "01", "11"]
    assert after == {"01": ["01", "11"], "02": ["00", "11"], "12": ["00", "01"]}
    assert all(any(vector not in allowed_after for allowed_after in after.values()) for vector in before)
    return {"available_before": before, "after_each_draw": after,
            "terminal_recovers_old_readiness": True}


def one_change_control(old):
    # By this local component invariant no number of valid one-change moves
    # can alter either bridge parity between ready endpoints.
    all_eight = bits(8)
    possible = {word for word in all_eight if allowed(word)}
    remaining = possible.copy()
    components = []
    while remaining:
        seen = {min(remaining)}
        pending = list(seen)
        while pending:
            word = pending.pop()
            for i in range(8):
                near = (*word[:i], 1 ^ word[i], *word[i + 1:])
                if near in possible and near not in seen:
                    seen.add(near)
                    pending.append(near)
        remaining.difference_update(seen)
        components.append(seen)
    hist = Counter(map(len, components))
    assert hist == {1: 112, 9: 2}
    tip = old.effective[-1][-6:]
    assert old.dd.both(old.missing, old.dd.weight(tip, (0, 6))) == 0
    for group in components:
        both_values_visible = [word for word in group if sum(word[-6:]) not in (0, 6)]
        assert len({sum(word[:2]) % 2 for word in both_values_visible}) <= 1
    root_words = [word for word in possible if word[:2] == (0, 1)]
    for a, b in combinations(root_words, 2):
        assert revision.distance(a, b) != 1
    return {"local_one_change_component_sizes": hist, "fixed_opposite_root_words": len(root_words),
            "tip_bridge_parity_constant_within_components_on_mixed_tip_exteriors": True}


def no_exception_control(old, trials, bridges, pilot):
    cases = {}
    for name, reading in {"before": old, **trials}.items():
        roster = physical_rows(reading.effective)
        scope = all_names(reading.effective)
        incidence = {n: sum(1 << i for i, row in enumerate(roster) if n in row) for n in scope}
        updates = {}
        for count in (1, 2, 3):
            changes = [selection for selection in combinations(scope[2:], count)
                       if reduce(xor, (incidence[n] for n in selection)) == 0]
            assert all(len(set(selection).intersection(bridge)) in (0, 2)
                       for selection in changes for bridge in bridges)
            updates[count] = len(changes)
        cases[name] = updates
    waits = (0,) if pilot else (0, 1, 2)
    tested = (2,) if pilot else (2, 3, 4)
    trials_by_budget = {}
    for budget in tested:
        query_waits = waits if budget < 4 else (0,)
        trials_by_budget[budget] = {
            wait: bounded_recovery(old, trials, budget, wait, odd_only=True) is not None
            for wait in query_waits
        }
        assert all(ok == (budget == 4) for ok in trials_by_budget[budget].values())
    return {"parity_preserving_moves_by_number_of_changed_names": cases,
            "common_start_sat_by_allowance_and_wait": trials_by_budget,
            "minimum_worst_wait_by_allowance": {b: "infinity" if b < 4 else 0 for b in range(5)}}


def canonical_witness(old, trials, markers):
    assert markers == (5, 21, 33)
    start_ones = {2, 5, 6, 10, 17, 22, 27, 33, 34}
    initial = {n: int(n in start_ones) for n in all_names(old.effective)}
    ensure_physical(old.effective, initial)
    assert ready(old, initial)
    history = {}
    for pair, reading in trials.items():
        fresh = reading.effective[-1][2:]
        first = initial | dict(zip(fresh, (1, 1, 0, 0, 0, 0)))
        if pair == "02":
            first.update({10: 0, 33: 0})
            next_step = first | {13: 1, 21: 1}
            assert not ready(reading, first)
            assert sum(first[n] for n in reading.effective[1]) == 0
            history[pair] = [first, next_step]
        else:
            history[pair] = [first]
    records = {pair: row_summary(initial, states, trials[pair], 2, False)
               for pair, states in history.items()}
    return initial, history, {"initial_ones": sorted(start_ones), "responses": records}


def replay_outside_birth(trial, full_local_steps):
    # First release two separated pairs in the ordinary physical roster.
    prior = [tuple(range(1, 9))]
    first = add(prior, (1, 2))
    for i in range(4):
        add(prior, (3 + i, first[2 + i]))
    entering, outside = first[-2:], (7, 8)
    pd, prior_missing = read(prior)
    for first_pair in (entering, outside):
        rest = prior_missing
        for name in first_pair:
            rest = pd.hide(rest, name)
        assert prior_missing == pd.both(rest, pd.parity(first_pair, 1))
    with Solver(name="cadical153", bootstrap_with=revision.clauses_for(prior, revision.identity)) as solver:
        assert solver.solve(assumptions=[-entering[0], entering[1]])
        earlier = solution(solver)

    shift = max(max(row) for row in prior) - 2

    def to_whole(name):
        return entering[name - 1] if name in (1, 2) else name + shift

    local_after = [tuple(to_whole(n) for n in row) for row in physical_rows(trial.effective)]
    whole_before = [*prior, *local_after[:-1]]
    whole_after = [*prior, *local_after]
    full = whole_after.copy()
    outside_row = add(full, outside)
    assert not (set(outside_row) & {n for row in local_after for n in row})
    stages = {}
    for label, rows in (("before_challenge", whole_before), ("after_challenge", whole_after),
                        ("after_outside_birth", full)):
        dd, missing = read(rows)
        stages[label] = {"physical_knots": len(rows),
                         "missing_words_on_the_full_exterior": dd.count(missing, live_names(rows))}

    older_rest = read([*prior, outside_row])
    rest_dd, rest_missing = older_rest
    for name in entering:
        rest_missing = rest_dd.hide(rest_missing, name)
    moved_local_dd, moved_local = read([tuple(to_whole(n) for n in row) for row in trial.effective])
    full_dd, full_missing = read(full)
    assert full_missing == full_dd.both(rest_dd.copy_to(rest_missing, full_dd),
                                       moved_local_dd.copy_to(moved_local, full_dd))

    actual_inputs = tuple(earlier[n] for n in outside)
    fresh = next(word for word in bits(6) if allowed(actual_inputs + word))
    extra_values = dict(zip(outside_row[2:], fresh))
    for local_values in full_local_steps:
        whole_values = earlier | {to_whole(n): v for n, v in local_values.items()} | extra_values
        assert all(allowed(tuple(whole_values[n] for n in row)) for row in full)
    return {"outside_birth": outside_row, "local_marker_draw": local_after[-1][:2],
            "outside_fresh_word": letters(fresh), "stages": stages,
            "full_missing_product_checked_after_outside_birth": True}


def charge_the_fresh_names(old, hard_trial, initial):
    fresh = hard_trial.effective[-1][2:]
    introduced = initial | dict.fromkeys(fresh, 1)
    altered = introduced | {fresh[0]: 0}
    ensure_physical(hard_trial.effective, introduced)
    ensure_physical(hard_trial.effective, altered)
    allowed_followup = {}
    for budget in (0, 1):
        cnf = Clauses(0)
        ids = (state(cnf, old.effective), state(cnf, hard_trial.effective),
               state(cnf, hard_trial.effective))
        limit_changes(cnf, ids[0], ids[1], 0)
        limit_changes(cnf, ids[1], ids[2], budget)
        for mapping, assignment in zip(ids, (initial, introduced, altered)):
            cnf.rows.extend([mapping[n] if bit else -mapping[n]] for n, bit in assignment.items())
        with Solver(name="cadical153", bootstrap_with=cnf.rows) as solver:
            allowed_followup[budget] = solver.solve()
    assert allowed_followup == {0: False, 1: True}
    return {"first_birth_old_name_changes": 0, "initially_free_six": letters(introduced[n] for n in fresh),
            "later_name_changed": fresh[0], "satisfiable_by_followup_allowance": allowed_followup}


def main(pilot):
    old, trials, bridges, markers = fixture()
    canonical_initial, canonical_states, canonical = canonical_witness(old, trials, markers)
    tested = (2,) if pilot else range(5)
    proposed = {0: "infinity", 1: "infinity", 2: 1, 3: 1, 4: 0}
    results = {}
    for allowance in tested:
        queries = (0, 1, 2) if allowance <= 1 else (0, 1)
        by_wait = {}
        first = None
        for wait in queries:
            outcome = bounded_recovery(old, trials, allowance, wait)
            by_wait[wait] = outcome is not None
            if outcome is not None and first is None:
                first = (wait, outcome)
        if first is None:
            assert proposed[allowance] == "infinity"
        else:
            assert first[0] == proposed[allowance]
        results[allowance] = {"finite_common_start_sat_by_wait": by_wait,
                              "minimum_worst_wait": proposed[allowance],
                              "first_witness": None if first is None else first[1]}
    result = {
        "physical_rows_before_challenge": physical_rows(old.effective),
        "markers_in_section_order": markers, "bridge_names": bridges,
        "recoveries": results,
        "one_change_components": one_change_control(old),
        "bridge_vectors": backward_and_switch_check(old, trials, bridges),
        "odd_only_physical_rows": no_exception_control(old, trials, bridges, pilot),
        "explicit_common_start": canonical,
    }
    if not pilot:
        result["outside_birth_replay"] = replay_outside_birth(trials["02"], canonical_states["02"])
        result["fresh_names_charge_control"] = charge_the_fresh_names(old, trials["02"], canonical_initial)
        chosen_with_notice = {name: bounded_recovery(old, {name: reading}, 0, 0) is not None
                              for name, reading in trials.items()}
        assert all(chosen_with_notice.values())
        result["can_start_ready_immediately_with_notice_and_zero_allowance"] = chosen_with_notice
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(main(parser.parse_args().pilot), sort_keys=True, separators=(",", ":")))
