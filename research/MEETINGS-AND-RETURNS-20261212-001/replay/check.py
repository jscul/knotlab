"""Read offers by exact projection after two matched choices of partners."""

import argparse
import json
import sys
from functools import cache
from itertools import combinations, product
from pathlib import Path
from subprocess import run

from pysat.solvers import Solver


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram


PHYSICAL = (0, 1, 3, 5, 7, 8)
FORBIDDEN = tuple(row for row in product((0, 1), repeat=8) if sum(row) not in PHYSICAL)
SIX_WORDS = tuple(product((0, 1), repeat=6))
X, Y, Z = tuple(range(4, 9)), tuple(range(10, 15)), tuple(range(15, 21))
ARM_NAMES = ("two_crosses", "two_doubles")
FORKS = (((X[0], Y[0]), (X[1], Y[1])), ((X[0], X[1]), (Y[0], Y[1])))


class Tape:
    def __init__(self):
        self.roster = [tuple(range(1, 9))]
        self.live = set(self.roster[0])
        self.last = 8
        self.dd = Diagram()
        self.allowed = self.dd.weight(self.live, PHYSICAL)
        self.stages = []
        self.record("seed")

    def copy(self):
        other = Tape.__new__(Tape)
        other.roster = self.roster.copy()
        other.live = self.live.copy()
        other.last = self.last
        other.dd = Diagram()
        other.allowed = self.dd.copy_to(self.allowed, other.dd)
        other.stages = self.stages.copy()
        return other

    def record(self, label):
        assert self.allowed not in (0, 1)
        assert all(self.dd.hide(self.allowed, n) == 1 for n in self.live)
        assert len(self.live) == 4 * len(self.roster) + 4
        self.stages.append({"label": label, "knots": len(self.roster), "available": len(self.live),
                            "missing": (1 << len(self.live)) - self.dd.count(self.allowed, self.live),
                            "K1_K2_K3": [True, True, True]})

    def projection(self, pair, pins=None):
        a, b = pair
        assert a != b and {a, b} <= self.live
        fresh = tuple(range(self.last + 1, self.last + 7))
        row = (*pair, *fresh)
        d = Diagram()
        old = self.dd.copy_to(self.allowed, d)
        old = fixed(d, old, pins or {})
        new = d.both(old, d.weight(row, PHYSICAL))
        after = d.hide(d.hide(new, a), b)
        assert after != 0
        return d, after, row

    def add(self, pair, label):
        d, outcome, row = self.projection(pair)
        assert outcome != 1, (label, pair, self.stages[-1])
        self.dd = Diagram()
        self.allowed = d.copy_to(outcome, self.dd)
        self.roster.append(row)
        fresh = row[2:]
        self.live = (self.live - set(pair)) | set(fresh)
        self.last += 6
        self.record(label)
        return fresh

    def offers(self, scope):
        scope = sorted(scope)
        assert set(scope) <= self.live
        d = Diagram()
        old = self.dd.copy_to(self.allowed, d)
        missing = d.negate(old)
        result = set()
        for i, j in combinations(scope, 2):
            left0, left1 = d.fix(missing, i, 0), d.fix(missing, i, 1)
            if any(d.both(d.fix(left0, j, b), d.fix(left1, j, 1 - b)) for b in (0, 1)):
                result.add((i, j))
        return result


def fixed(diagram, root, pins):
    for n, x in pins.items():
        root = diagram.fix(root, n, x)
    return root


def both_add(arms, pair, label):
    a, b = tuple(tape.add(pair, label) for tape in arms)
    assert a == b
    return a


def compare(arms, first, second, expected):
    """Compare every across-group pair by cofactors and one by physical conjoin."""
    scope = set(first) | set(second)
    tests = {tuple(sorted((a, b))) for a in first for b in second}
    outcomes = []
    pair = (first[0], second[0])
    for tape, intended in zip(arms, expected):
        scope_offers = tape.offers(scope)
        matched = tests & scope_offers
        if intended is not None:
            assert matched == (tests if intended else set()), (pair, intended, len(matched))
        d, value, row = tape.projection(pair)
        verdict = (value != 1, all(d.hide(value, n) == 1 for n in (tape.live - set(pair)) | set(row[2:])), True)
        assert verdict == (tuple(sorted(pair)) in matched, True, True)
        outcomes.append({"cross_group_offers": len(matched), "possible_across_group_pairs": len(tests),
                         "trial_K1_K2_K3": verdict})
    return {"one_literal_pair": pair, **dict(zip(ARM_NAMES, outcomes))}


def initial(reversed_cross=False):
    tape = Tape()
    assert tape.add((1, 2), "seed double") == tuple(range(9, 15))
    assert tape.add((3, 9), "first cross") == Z
    arms = tape.copy(), tape.copy()
    pairs = (((X[0], Y[1]), (X[1], Y[0])), FORKS[1]) if reversed_cross else FORKS
    for tape, (a, b) in zip(arms, pairs):
        tape.add(a, "repartnering write 1")
        tape.add(b, "repartnering write 2")
    assert arms[0].live == arms[1].live
    return arms


def fork_receipt(arms):
    assert len(arms[0].live) == 24
    receipts = []
    for tape in arms:
        literal = {pair for pair in combinations(sorted(tape.live), 2) if tape.projection(pair)[1] != 1}
        assert literal == tape.offers(tape.live)
        receipts.append(literal)
    assert receipts[0] == receipts[1] == set(combinations(sorted(arms[0].live), 2))
    count_a, count_b = (a.stages[-1]["missing"] for a in arms)
    assert count_a != count_b
    renamed = initial(reversed_cross=True)[0]
    d = Diagram()
    assert renamed.dd.copy_to(renamed.allowed, d) == arms[0].dd.copy_to(arms[0].allowed, d)
    return {"complete_common_offer_count": len(receipts[0]), "all_offers_tested_by_physical_conjoin": True,
            "missing_counts_in_arm_order": [count_a, count_b], "coordinate_permutations_cannot_match": True,
            "crossed_matching_with_reversed_Y_inputs_has_same_reading": True}


def first_round(arms, substitute=False):
    immediate_before = compare(arms, (X[2],), (Z[0],), (True, True))
    C = both_add(arms, (X[2], Z[0]), "common X-Z")
    later = Z[1:3] if substitute else X[3:]
    D = both_add(arms, later, "substitute Z double" if substitute else "common last X pair")
    return C, D, {"legal_first_common_use": immediate_before,
                  "fresh_pair_offer": compare(arms, C, D, (True, True) if substitute else (False, True))}


def missing_words(tape, group):
    d = Diagram()
    hole = d.negate(tape.dd.copy_to(tape.allowed, d))
    return {w for w in SIX_WORDS if fixed(d, hole, dict(zip(group, w)))}


def group_state(arms, D):
    reports = []
    for tape, weights in zip(arms, ((2, 4), (1, 2, 3, 4, 5))):
        missed = missing_words(tape, D)
        assert missed == {w for w in SIX_WORDS if sum(w) in weights}
        allowed = [w for w in SIX_WORDS if fixed(tape.dd, tape.allowed, dict(zip(D, w)))]
        assert len(allowed) == 64
        reports.append({"all_unconditional_physical_words": len(allowed), "missing_word_projection_size": len(missed),
                         "possible_missing_weights": sorted({sum(w) for w in missed})})
    return dict(zip(ARM_NAMES, reports))


@cache
def canonical_slice(absent):
    labels = [f"x{j}" for j in range(6)]
    clauses = "; ".join(" ".join(f"{'~' if b else ''}{x}" for x, b in zip(labels, w)) for w in sorted(absent))
    result = json.loads(run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", clauses, "--loops",
                             *labels[:-1], "--contact", labels[-1], "--json"], capture_output=True, text=True, check=True).stdout)
    assert set(result["allowed"]) == {"".join(map(str, w)) for w in SIX_WORDS if w not in absent}
    verdict = [result[k] for k in ("binding", "loss_on_erasure", "coexistence")]
    assert verdict == [True, True, True]
    return verdict


def cases_of_slice(arms, D):
    """Find pins with specified six-name slices by intersecting all 64 actual cofactors."""
    d = Diagram()
    outside = sorted(arms[0].live - set(D))
    assert set(outside) == arms[1].live - set(D)
    predicates = []
    counts = []
    for tape in arms:
        root = d.negate(tape.dd.copy_to(tape.allowed, d))
        rows = [fixed(d, root, dict(zip(D, w))) for w in SIX_WORDS]
        exact = [d.all(s if 0 < sum(w) < 6 and sum(w) % 2 == p else d.negate(s)
                       for s, w in zip(rows, SIX_WORDS)) for p in (0, 1)]
        assert not d.both(*exact)
        assert d.either(*exact) == d.any(rows)
        even, odd = [d.count(r, outside) for r in exact]
        counts.append({"even_slice": even, "odd_slice": odd, "nothing_missing": (1 << len(outside)) - even - odd})
        predicates.append(exact)
    assert predicates[0][0] and not predicates[0][1] and predicates[1][0] and predicates[1][1]
    common = d.both(predicates[0][0], predicates[1][0])
    contexts = []
    verdicts = []
    for i, p, root in ((0, 0, common or predicates[0][0]), (1, 0, common or predicates[1][0]), (1, 1, predicates[1][1])):
        pins = dict(zip(outside, map(int, d.example(root, outside))))
        tape = arms[i]
        clauses = [[(-n if b else n) for n, b in zip(row, w)] for row in tape.roster for w in FORBIDDEN]
        with Solver(name="cadical153", bootstrap_with=clauses) as solver:
            absent = {w for w in SIX_WORDS if not solver.solve(assumptions=[n if b else -n for n, b in
                      (pins | dict(zip(D, w))).items()])}
        assert absent == {w for w in SIX_WORDS if 0 < sum(w) < 6 and sum(w) % 2 == p}
        verdicts.append(canonical_slice(frozenset(absent)))
        contexts.append(pins)
    receipt = {"common_even_context_exists": bool(common), "outside_names": outside, "all_context_counts": counts,
               "knotlab_K1_K2_K3_for_qualifying_six_name_slices": verdicts,
               "pin_ones_crosses_even_doubles_even_doubles_odd": [sorted(n for n, b in pin.items() if b) for pin in contexts]}
    return contexts, receipt


def stationary(arms, D, contexts=None):
    """Four common births using only the new six and its successors."""
    local = set(D)
    offered = []

    def observe(label):
        a, b = [tape.offers(local) for tape in arms]
        offered.append({"after": label, "number_of_internal_names": len(local), "menus": [len(a), len(b)],
                        "identical": a == b, "only_after_two_doubles": sorted(b - a), "only_after_two_crosses": sorted(a - b)})
        if contexts is not None:
            d = Diagram()
            even = [fixed(d, tape.dd.copy_to(tape.allowed, d), pins) for tape, pins in zip(arms, contexts)]
            assert even[0] == even[1]
            offered[-1]["even_conditioned_physical_readings_equal"] = True

    def step(pair, label):
        assert set(pair) <= local
        fresh = both_add(arms, pair, label)
        local.difference_update(pair)
        local.update(fresh)
        observe(label)
        return fresh

    observe("begin with last six")
    E = step(D[:2], "open internal six")
    step((D[2], E[0]), "internal first cross")
    before = compare(arms, (D[4],), E[2:], (True, True))
    W = step((D[3], E[1]), "internal second cross")
    division = compare(arms, D[4:], W, (False, True))
    V = step(D[4:], "internal last pair")
    assert all(x["identical"] for x in offered[:3]) and not any(x["identical"] for x in offered[3:])
    receipt = {"internal_offers": offered, "survivors_could_cross_before_division": before,
               "survivor_crosses_after_division": division,
               "fresh_pair_offer": compare(arms, W, V, (False, True)), "last_group_missing_projection": group_state(arms, V)}
    if contexts is not None:
        pair = (W[0], V[0])
        pinned_trials = [arms[0].projection(pair, contexts[0])[1] != 1,
                         arms[1].projection(pair, contexts[1])[1] != 1,
                         arms[1].projection(pair, contexts[2])[1] != 1]
        assert pinned_trials == [False, False, True]
        receipt["same_fresh_pair_with_even_even_odd_slices"] = pinned_trials
    return V, receipt


def two_plus_two(arms, C):
    before = compare(arms, Y[2:], (C[0],), (True, True))
    E = both_add(arms, (Y[2], C[0]), "second outer cross Y-C")
    F = both_add(arms, Y[3:], "second outer last Y pair")
    return {"legal_crosses_before_second_division": before, "second_fresh_pair_offer": compare(arms, E, F, (False, True))}


def actual_use(arms, F, G, comparison, force_doubles=False):
    offer = compare(arms, F, G, comparison)
    first = []
    U = None
    for permitted, tape in zip(comparison, arms):
        crosses = permitted and not force_doubles
        p = ((F[0], G[0]), (F[1], G[1])) if crosses else (F[:2], G[:2])
        chosen = tape.add(p[0], "actual-use choice 1")
        tape.add(p[1], "actual-use choice 2")
        if U is None:
            U = chosen
        assert chosen == U
        first.append(p)
    assert arms[0].live == arms[1].live
    before = compare(arms, F[2:], U, (True, True))
    both_add(arms, (F[2], U[0]), "actual-use common cross 1")
    W = both_add(arms, (F[3], U[1]), "actual-use common cross 2")
    V = both_add(arms, F[4:], "actual-use common last pair")
    inverse = tuple(not v for v in comparison)
    receipt = {"initial_offer": offer, "physical_inputs_taken": first, "common_crosses_offered_after_both_choices": before,
               "fresh_pair_offer": compare(arms, W, V, (True, True) if force_doubles else inverse)}
    return W, V, receipt


def copy_arms(arms):
    return tuple(t.copy() for t in arms)


def histories(arms):
    return {label: {"roster": tape.roster, "prefixes": tape.stages} for label, tape in zip(ARM_NAMES, arms)}


def study(pilot):
    arms = initial()
    receipt = fork_receipt(arms)
    C, D, first = first_round(arms)
    data = {"repartnering": receipt, "first_difference": first, "last_group_before_internal_round": group_state(arms, D)}
    if pilot:
        return data | {"tested_histories": histories(arms)}
    interior = copy_arms(arms)
    pins, context = cases_of_slice(interior, D)
    V, block = stationary(interior, D, pins)
    _, repetition = stationary(interior, V)
    data.update({"matched_pins": context, "internal_only_first_block": block, "internal_only_repetition": repetition,
                 "internal_histories": histories(interior)})
    outer = copy_arms(arms)
    data["two_plus_two"] = two_plus_two(outer, C)
    data["two_plus_two_histories"] = histories(outer)
    substitute = initial()
    C0, _, replaced_first = first_round(substitute, substitute=True)
    data["first_output_test_equal_after_substitution"] = replaced_first
    data["second_difference_with_equal_first_output_test"] = two_plus_two(substitute, C0)
    data["substitute_histories"] = histories(substitute)
    consumed = copy_arms(arms)
    doubles = copy_arms(arms)
    F1, G1, data["taking_first_offer_where_legal"] = actual_use(consumed, C, D, (False, True))
    _, _, data["taking_later_offer_where_legal"] = actual_use(consumed, F1, G1, (True, False))
    _, _, data["always_double_control"] = actual_use(doubles, C, D, (False, True), force_doubles=True)
    data["actual_use_histories"] = histories(consumed)
    data["doubles_control_histories"] = histories(doubles)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    options = parser.parse_args()
    print(json.dumps(study(options.pilot), indent=2))
