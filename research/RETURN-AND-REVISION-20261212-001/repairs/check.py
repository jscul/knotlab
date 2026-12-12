"""Physical controls for the first-use repair and the two chain challenges."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
import sys

from pysat.card import ITotalizer
from pysat.solvers import Solver

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram, physical_read


def words(arity):
    return tuple(product((0, 1), repeat=arity))


def admissible(bits):
    count = sum(bits)
    return count in (0, len(bits)) or count % 2 == 1


def distance(a, b):
    return sum(x != y for x, y in zip(a, b))


def first_use():
    all_six = words(6)
    missing = tuple(bits for bits in all_six if not admissible(bits))
    successors = {
        bits for bits in words(10) if not any(admissible(inputs + bits[:4])
                                            and admissible(inputs + bits[4:])
                                            for inputs in words(2))
    }
    assert len(missing) == 30 and len(successors) == 432
    minimums = Counter()
    omitted_minimums = Counter()
    example = None
    for pair in combinations(range(6), 2):
        retained = tuple(i for i in range(6) if i not in pair)
        feasible = {}
        for revised in all_six:
            if not admissible((0, 1) + revised):
                continue
            old_inputs = tuple(revised[i] for i in pair)
            kept = tuple(revised[i] for i in retained)
            choices = tuple(fresh for fresh in all_six
                            if admissible(old_inputs + fresh) and kept + fresh in successors)
            if choices:
                feasible[revised] = choices[0]
        assert len(feasible) == 28
        for original in missing:
            cost = min(distance(original, revised) for revised in feasible)
            minority_pair = len({original[i] for i in retained}) == 1
            assert cost == 2 * minority_pair
            minimums[cost] += 1
            omitted = min(sum(original[i] != revised[i] for i in retained) for revised in feasible)
            omitted_minimums[omitted] += 1
            if original == (1, 1, 0, 0, 0, 0) and pair == (0, 1):
                revised = (0, 1, 1, 0, 0, 0)
                assert distance(original, revised) == 2 and revised in feasible
                example = {"old": original, "new_old_letters": revised,
                           "used_names_zero_based": pair, "fresh": feasible[revised],
                           "old_names_changed_zero_based": (0, 2)}
    assert minimums == {0: 420, 2: 30}
    assert omitted_minimums == {0: 420, 1: 30}
    return {"minimum_costs": minimums, "costs_if_spent_inputs_are_omitted": omitted_minimums,
            "post_use_missing_words": len(successors), "representative": example}


class Reading(Diagram):
    def physical_knot(self, names):
        count = len(names)
        assert count in (6, 8)
        return self.weight(names, (0, *range(1, count, 2), count))


def exposed(rows):
    counts = Counter(n for row in rows for n in row)
    assert set(counts.values()) <= {1, 2}
    return tuple(sorted(n for n, count in counts.items() if count == 1))


def check_binding(dd, rows):
    names = exposed(rows)
    allowed = physical_read(dd, rows, names)
    assert allowed not in (0, 1)
    assert all(dd.hide(allowed, n) == 1 for n in names)
    return dd.negate(allowed)


def compact_reading(rows):
    scratch, retained = Reading(), Reading()
    missing = scratch.copy_to(check_binding(scratch, rows), retained)
    return retained, missing


def add(rows, inputs):
    assert len(inputs) == 2 and set(inputs) <= set(exposed(rows))
    start = max(max(row) for row in rows) + 1
    row = (*inputs, *range(start, start + 6))
    rows.append(row)
    return row


def chain(middle):
    effective_rows = [tuple(range(3, 9))]
    bridge_pairs = []
    sides = []
    prev = effective_rows[0]
    for i in range(middle + 1):
        bridge = prev[-6:-4]
        bridge_pairs.append(bridge)
        prev = add(effective_rows, bridge)
        if i < middle:
            live_side = prev[-4:]
            a = add(effective_rows, live_side[:2])
            b = add(effective_rows, (live_side[2], a[2]))
            c = add(effective_rows, (live_side[3], a[3]))
            sides.append((a, b, c))
    return effective_rows, bridge_pairs, sides


def physical_rows(rows):
    return [(1, 2, *rows[0]), *rows[1:]]


def clauses_for(rows, rename):
    for row in rows:
        for bits in words(len(row)):
            if not admissible(bits):
                yield [rename(n) * (-1 if b else 1) for n, b in zip(row, bits)]


def signs(values):
    return [n if bit else -n for n, bit in values.items()]


class Clauses:
    def __init__(self, maximum):
        self.maximum = maximum
        self.rows = []

    def variable(self):
        self.maximum += 1
        return self.maximum

    def add_physical(self, effective, rename):
        self.rows.extend(clauses_for(physical_rows(effective), rename))
        self.rows.extend([[-rename(1)], [rename(2)]])

    def xor(self, left, right):
        target = self.variable()
        for bits in words(3):
            if sum(bits) % 2:
                self.rows.append([n * (-1 if b else 1) for n, b in zip((left, right, target), bits)])
        return target

    def add_reading(self, dd, root, rename):
        one = self.variable()
        self.rows.append([one])
        ids = {0: -one, 1: one}
        for index in dd.reachable(root):
            name, lo, hi = dd.nodes[index]
            on_this = self.variable()
            rank, low, high = rename(name), ids[lo], ids[hi]
            self.rows.extend([[rank, -on_this, low], [rank, on_this, -low],
                              [-rank, -on_this, high], [-rank, on_this, -high]])
            ids[index] = on_this
        self.rows.append([ids[root]])


def identity(name):
    return name


def physical_model(rows, dd, missing, bridges):
    model = Clauses(max(max(row) for row in rows))
    model.add_physical(rows, identity)
    if missing is not None:
        model.add_reading(dd, missing, identity)
    parities = [model.xor(*pair) for pair in bridges]
    return model, parities


def as_word(bits):
    return "".join(str(int(bit)) for bit in bits)


def parities_supported(model, parities):
    answers = []
    with Solver(name="cadical153", bootstrap_with=model.rows) as solver:
        for bits in words(len(parities)):
            if solver.solve(assumptions=signs(dict(zip(parities, bits)))):
                answers.append(as_word(bits))
    return sorted(answers)


def monotone(len_word):
    return sorted("0" * zeros + "1" * (len_word - zeros) for zeros in range(len_word + 1))


def copy_reading(model, rows, dd, missing, bridges, rename):
    model.add_physical(rows, rename)
    model.add_reading(dd, missing, rename)
    return [model.xor(*(rename(n) for n in pair)) for pair in bridges]


def check_unique_parities(rows, dd, missing, bridges):
    cap = max(max(row) for row in rows)
    model = Clauses(2 * cap)

    def renamed(n):
        return n + cap

    left = copy_reading(model, rows, dd, missing, bridges, identity)
    right = copy_reading(model, rows, dd, missing, bridges, renamed)
    for n in exposed(rows):
        model.rows.extend([[-n, renamed(n)], [n, -renamed(n)]])
    model.rows.append([model.xor(a, b) for a, b in zip(left, right)])
    with Solver(name="cadical153", bootstrap_with=model.rows) as solver:
        assert not solver.solve()


def assignment(solver):
    return {abs(v): int(v > 0) for v in solver.get_model()}


def pinned_projected(rows, values):
    with Solver(name="cadical153", bootstrap_with=clauses_for(rows, identity)) as solver:
        return solver.solve(assumptions=signs(values))


def check_two_completions(rows, trial, current_model, current_p, trial_model, trial_p, wanted):
    pair, new = trial[-1][:2], trial[-1][2:]
    after_live = set(exposed(trial))
    result = {}
    with (Solver(name="cadical153", bootstrap_with=trial_model.rows) as after,
          Solver(name="cadical153", bootstrap_with=current_model.rows) as before):
        for label in wanted:
            assert after.solve(assumptions=signs(dict(zip(trial_p, map(int, label)))))
            actual = assignment(after)
            visible = {n: actual[n] for n in sorted(after_live)}
            assert not pinned_projected(trial, visible)
            old_exterior = {n: value for n, value in visible.items() if n not in new}
            parities = []
            compatible_inputs = []
            for inputs in words(2):
                if not admissible(inputs + tuple(visible[n] for n in new)):
                    continue
                pinned = old_exterior | dict(zip(pair, inputs))
                assert not pinned_projected(rows, pinned)
                assert before.solve(assumptions=signs(pinned))
                seen = assignment(before)
                p = as_word(seen[v] for v in current_p)
                assert p in wanted
                for ident in current_p:
                    opposite = -ident if seen[ident] else ident
                    assert not before.solve(assumptions=[*signs(pinned), opposite])
                parities.append(p)
                compatible_inputs.append(as_word(inputs))
            assert sorted(parities) == wanted and len(compatible_inputs) == 2
            result[label] = {"post_available_ones": [n for n, b in visible.items() if b],
                             "new_word_in_birth_order": as_word(visible[n] for n in new),
                             "two_prior_completions": list(zip(compatible_inputs, parities))}
    return result


def repair_costs(rows, trial, old_dd, old_missing, new_dd, new_missing, bridges, states, allowed_after):
    left_max = max(max(row) for row in rows)
    right_max = max(max(row) for row in trial)
    model = Clauses(left_max + right_max)

    def renamed(n):
        return n + left_max

    starts = copy_reading(model, rows, old_dd, old_missing, bridges, identity)
    ends = copy_reading(model, trial, new_dd, new_missing, bridges, renamed)
    names = tuple(sorted({n for row in physical_rows(rows) for n in row}))
    changes = [model.xor(n, renamed(n)) for n in names]
    result = {}
    with ITotalizer(lits=changes, ubound=len(changes), top_id=model.maximum) as cardinality:
        with Solver(name="cadical153", bootstrap_with=model.rows + cardinality.cnf.clauses) as solver:
            for label in states:
                pinned = signs(dict(zip(starts, map(int, label))))
                assert solver.solve(assumptions=pinned)
                lower = min(distance(label, target) for target in allowed_after)
                bad, good = lower - 1, len(changes)
                while good - bad > 1:
                    threshold = (good + bad) // 2
                    if solver.solve(assumptions=[*pinned, -cardinality.rhs[threshold]]):
                        good = threshold
                    else:
                        bad = threshold
                assumptions = pinned + ([-cardinality.rhs[good]] if good < len(changes) else [])
                assert solver.solve(assumptions=assumptions)
                chosen = assignment(solver)
                actual = [n for n in names if chosen[n] != chosen[renamed(n)]]
                reached = as_word(chosen[n] for n in ends)
                assert len(actual) == good and reached in allowed_after
                if good:
                    assert not solver.solve(assumptions=[*pinned, -cardinality.rhs[good - 1]])
                assert (good == 0) == (label in allowed_after)
                result[label] = {"minimum_old_changes": good, "after_parity": reached,
                                 "changed_names": actual, "bridge_only_lower_bound": lower}
    return result


def analyze_chain(size, endpoint_control=False):
    rows, bridges, sides = chain(size)
    for i in range(1, len(rows)):
        check_binding(Reading(), rows[:i])
    dd, missing = compact_reading(rows)
    current_model, current_p = physical_model(rows, dd, missing, bridges)
    states = parities_supported(current_model, current_p)
    assert states == monotone(len(bridges))
    check_unique_parities(rows, dd, missing, bridges)

    if endpoint_control:
        assert size == 1
        section_names = (rows[0][2], sides[0][1][2], rows[-1][2])
        challenges = {f"sections_{a}_{b}": ((section_names[a], section_names[b]), (a, b))
                      for a, b in combinations(range(3), 2)}
    else:
        assert size >= 2
        challenges = {f"between_sides_{i}_{i + 1}": ((sides[i - 1][1][2], sides[i][1][2]), (i, i + 1))
                      for i in sorted({1, size - 1})}

    results = {}
    for name, (pair, zeros) in challenges.items():
        after = rows.copy()
        new = add(after, pair)
        td, next_missing = compact_reading(after)
        next_model, next_p = physical_model(after, td, next_missing, bridges)
        offered = parities_supported(next_model, next_p)
        wanted = [label for label in states if label.count("0") in zeros]
        assert offered == wanted
        result = repair_costs(rows, after, dd, missing, td, next_missing, bridges, states, offered)
        results[name] = {"raw_birth": new, "ready_bridge_parities_after": offered,
                         "minimum_repair_by_old_parity": result,
                         "literal_completions": check_two_completions(
                             rows, after, current_model, current_p, next_model, next_p, wanted
                         )}

    unconditioned, unconditioned_p = physical_model(rows, None, None, bridges)
    without_preparedness = parities_supported(unconditioned, unconditioned_p)
    assert len(without_preparedness) == 1 << len(bridges)
    same_side_trial = rows.copy()
    same_side = add(same_side_trial, sides[0][1][2:4])
    cd, within_missing = compact_reading(same_side_trial)
    within_model, within_p = physical_model(same_side_trial, cd, within_missing, bridges)
    within_parities = parities_supported(within_model, within_p)
    assert within_parities == states
    mandatory = {label: max(r["minimum_repair_by_old_parity"][label]["minimum_old_changes"]
                            for r in results.values()) for label in states}
    return {"effective_rows": rows, "physical_entry_pins": {1: 0, 2: 1},
            "bridge_pairs": bridges, "ready_bridge_parities_before": states,
            "same_side_control": {"birth": same_side, "ready_bridge_parities_after": within_parities},
            "vectors_feasible_when_missing_exterior_is_not_required": without_preparedness,
            "minimum_over_old_parity_of_largest_challenge_minimum": min(mandatory.values()),
            "largest_challenge_minimum_by_old_parity": mandatory, "challenges": results}


def full_embedding(size):
    prior = [tuple(range(1, 9))]
    late = add(prior, (1, 2))
    for i in range(4):
        add(prior, (3 + i, late[2 + i]))
    entering = late[-2:]
    shift = max(max(row) for row in prior) - 2

    def renamed(n):
        return entering[n - 1] if n in (1, 2) else n + shift

    local, _, sides = chain(size)
    if size:
        challenge = add(local, (local[0][2], sides[0][1][2]))
    else:
        local = local[:1]  # A short embedding for the pilot.
        challenge = None

    rest_live = set(exposed(prior)) - set(entering)
    dd = Reading()
    earlier = check_binding(dd, prior)
    context = earlier
    for n in entering:
        context = dd.hide(context, n)
    assert earlier == dd.both(context, dd.parity(entering, 1))

    stage_results = {}
    for length in sorted({1, len(local) - bool(challenge), len(local)}):
        prefix = local[:length]
        original = tuple(tuple(renamed(n) for n in row) for row in physical_rows(prefix))
        reading = tuple(tuple(renamed(n) for n in row) for row in prefix)
        whole = (*prior, *original)
        outside = rest_live | set(exposed(reading))
        assert outside == set(exposed(whole))
        local_dd, missing = compact_reading(reading)
        scratch = Reading()
        old_rest = dd.copy_to(context, scratch)
        actual = check_binding(scratch, whole)
        product_root = scratch.both(old_rest, local_dd.copy_to(missing, scratch))
        assert actual == product_root
        stage_results[length] = {"physical_knots": len(whole), "available_names": len(outside),
                                 "product_missing_words": scratch.count(actual, outside)}

    # The same outside assignment admits a physically feasible old and revised
    # assignment throughout this branch with the released inputs exactly 01.
    local_dd, last = compact_reading(local)
    with Solver(name="cadical153", bootstrap_with=clauses_for(prior, identity)) as solver:
        in_pins = [-entering[0], entering[1]]
        assert solver.solve(assumptions=in_pins)
        older_assignment = assignment(solver)
    shifted = Clauses(max(renamed(n) for row in physical_rows(local) for n in row))
    shifted.rows.extend(clauses_for(prior, identity))
    shifted.rows.extend([lit] for lit in signs(older_assignment))
    shifted.add_physical(local, renamed)
    shifted.add_reading(local_dd, last, renamed)
    with Solver(name="cadical153", bootstrap_with=shifted.rows) as solver:
        assert solver.solve()
        model = assignment(solver)
        before = local[:-1] if challenge else local
        bd, before_missing = compact_reading(before)
        assert bd.evaluate(before_missing, {n: model[renamed(n)] for n in exposed(before)})
    return {"entering_pair": entering, "physical_rows_before_launch": prior,
            "challenge": tuple(renamed(n) for n in challenge) if challenge else None,
            "exact_factor_checks": stage_results}


def main(pilot):
    if pilot:
        return {"first_use": first_use(), "chains": {2: analyze_chain(2)},
                "physical_embedding": full_embedding(0)}
    return {"first_use": first_use(),
            "chains": {n: analyze_chain(n) for n in (2, 4, 6)},
            "endpoint_control": analyze_chain(1, endpoint_control=True),
            "physical_embedding": full_embedding(1)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(main(parser.parse_args().pilot), sort_keys=True, separators=(",", ":")))
