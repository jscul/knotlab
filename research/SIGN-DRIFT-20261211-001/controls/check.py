#!/usr/bin/env python3
"""Small, independent physical-row checkpoints for the sign drift."""

import argparse
from collections import Counter, defaultdict, deque
from decimal import Decimal, getcontext
from fractions import Fraction
from functools import lru_cache
import json
from math import factorial
from pathlib import Path

import physical as P


METRICS = ("distance", "feasibility", "counts_centered_distance", "counts_centered_feasibility",
           "feasibility_centered_distance", "feasibility_centered_feasibility")
ZERO = (0,) * len(METRICS)
SIGN_MASKS_Q = tuple(P.canonical(1 << j) for j in range(24))
getcontext().prec = 36


def parity(word):
    return word.bit_count() % 2


@lru_cache(maxsize=4096)
def as_decimal(x):
    z = Fraction(x)
    return Decimal(z.numerator) / Decimal(z.denominator)


def certified_z():
    lo = sum(Fraction((-1)**k, factorial(k)) for k in range(42))
    hi = lo + Fraction(1, factorial(42))
    approx = as_decimal((lo + hi) / 2)
    assert max(abs(Fraction(approx) - lo), abs(Fraction(approx) - hi)) < Fraction(1, 10**35)
    return approx


def distances(sources):
    remaining = [-1] * 65536
    waiting = deque(sorted(sources))
    for word in waiting:
        remaining[word] = 0
    while waiting:
        word = waiting.popleft()
        for move in SIGN_MASKS_Q:
            combined = word ^ move
            if remaining[combined] < 0:
                remaining[combined] = remaining[word] + 1
                waiting.append(combined)
    assert min(remaining) == 0
    return remaining


def word_counts(signs):
    count = Counter(P.projection(x) for x in P.floor_states(signs))
    return tuple(count[a] for a in range(16))


class Scores:
    def __init__(self, bases, gauges, rests):
        self.bases = bases
        self.gauges = gauges
        hidden = tuple(P.GAUGES_Q[x] for x in range(256) if x & P.HELD_MASK == 0)
        self.hidden_rep = tuple(min(q ^ g for g in hidden) for q in range(65536))
        self.tables = {q: word_counts(P.physical_word(q)) for q in set(bases)}
        goals = (set(), set())
        for q in rests:
            for g in P.GAUGES_Q[:128]:
                shifted = q ^ g
                counts = self.read(shifted)
                for which in (0, 1):
                    if all(bool(n) == (parity(a) == which) for a, n in enumerate(counts)):
                        goals[which].add(shifted)
        assert len(goals[0]) == len(goals[1]) and goals[0].isdisjoint(goals[1])
        self.goals = goals
        self.distance = tuple(distances(goal) for goal in goals)
        for sample in (0, 4, 91, 1857, 32768, 65535, *list(rests)[:8]):
            actual = P.physical_word(sample)
            assert self.read(sample) == word_counts(actual)
            for labels, layers in zip(goals, self.distance):
                def physical_cost(other):
                    changed = actual ^ P.physical_word(other)
                    return sum(min(c, 3 - c) for c in ((changed >> (3 * i) & 7).bit_count() for i in range(8)))
                assert min(map(physical_cost, labels)) == layers[sample]

    @lru_cache(maxsize=16384)
    def read(self, q):
        values = self.tables[self.bases[q]]
        shift = self.gauges[q]
        return tuple(values[a ^ shift] for a in range(16))

    def raw(self, law, clamped):
        counts = self.read(law)
        excluded = {a for word in clamped for a in (word >> 1, (word >> 1) ^ 7)}
        remaining = tuple(a for a in range(8) if a not in excluded)
        feasibility = sum(int(counts[(a << 1) | parity(a)] > 0) - int(counts[(a << 1) | (parity(a) ^ 1)] > 0)
                          for a in remaining)
        return self.distance[1][law] - self.distance[0][law], Fraction(feasibility, len(remaining))

    def value(self, q, clamped):
        return self._value(self.hidden_rep[q], clamped)

    @lru_cache(maxsize=32768)
    def _value(self, q, clamped):
        physical = q ^ P.GAUGES_Q[P.lift(clamped[-1])]
        original = self.raw(physical, clamped)
        counts = self.read(physical)
        wanted = tuple(counts[x ^ flip] for x in clamped for flip in (0, 1))
        correct_counts, correct_feasibility = [], []
        for g in range(16):
            shifted = physical ^ P.GAUGES_Q[P.lift(g)]
            table = self.read(shifted)
            got = tuple(table[x ^ flip] for x in clamped for flip in (0, 1))
            if tuple(bool(x) for x in got) == tuple(bool(x) for x in wanted):
                value = self.raw(shifted, clamped)
                correct_feasibility.append(value)
                if got == wanted:
                    correct_counts.append(value)
        mean = lambda choices, at: Fraction(sum(x[at] for x in choices), len(choices))
        match_counts = tuple(a - mean(correct_counts, at) for at, a in enumerate(original))
        match_feasible = tuple(a - mean(correct_feasibility, at) for at, a in enumerate(original))
        return (*original, *match_counts, *match_feasible)


def exact_position(probability, score, clamped):
    answer = list(ZERO)
    for q, mass in probability.items():
        for i, value in enumerate(score.value(q, clamped)):
            answer[i] += mass * value
    return tuple(answer)


def exact_drift(probability, score, clamped, sign):
    polynomial = [list(ZERO) for _ in range(3)]
    for q, mass in probability.items():
        before = score.value(q, clamped)
        for w, attempt, exponent in P.proposals(q, sign):
            for i, after in enumerate(score.value(w, clamped)):
                polynomial[exponent][i] += mass * attempt * (after - before[i])
    return tuple(tuple(coeff) for coeff in polynomial)


def propagate(weights, z, frozen):
    output = defaultdict(Decimal)
    powers = (Decimal(1), z, z * z)
    for q, mass in weights.items():
        outgoing = Decimal(0)
        for sign in ((False,) if frozen else (False, True)):
            for child, share, k in P.proposals(q, sign):
                moved = mass * as_decimal(share) * powers[k] / 2
                output[child] += moved
                outgoing += moved
        assert outgoing - mass < Decimal("1e-32")
        if mass > outgoing:
            output[q] += mass - outgoing
    assert abs(sum(output.values()) - 1) < Decimal("1e-28")
    return output


def numeric_position(weights, score, clamped):
    answer = [Decimal(0) for _ in METRICS]
    for q, mass in weights.items():
        for k, value in enumerate(score.value(q, clamped)):
            answer[k] += mass * as_decimal(value)
    return tuple(answer)


def numeric_probe(weights, score, clamped, z):
    answer = [Decimal(0) for _ in METRICS]
    powers = (Decimal(1), z, z * z)
    for q, mass in weights.items():
        before = score.value(q, clamped)
        for w, share, k in P.proposals(q, True):
            moved = mass * as_decimal(share) * powers[k]
            for i, after in enumerate(score.value(w, clamped)):
                answer[i] += moved * as_decimal(after - before[i])
    return tuple(answer)


def grade_histogram(probability):
    histogram = Counter()
    for q, mass in probability.items():
        histogram[P.energy(q)] += mass
    return dict(sorted(histogram.items()))


def states_report(weights, score, clamped, z, zero):
    endpoint = numeric_position(weights, score, clamped)
    return {"endpoint": endpoint, "net_since_start": tuple(a - b for a, b in zip(endpoint, zero)),
            "next_sign_attempt": numeric_probe(weights, score, clamped, z),
            "above_envelope": sum(value for q, value in weights.items() if P.energy(q) > 4)}


def uniform_start_controls(laws, weights):
    assert P.start_physical(laws, 0, all_gauges=True) == weights
    for c in range(16):
        assert P.start_physical(laws, c) == weights
    sizes = Counter(len(states) for states in laws.values())
    return {"law_floor_sizes": dict(sorted(sizes.items())), "literal_states_after_forcing": len(weights),
            "literal_grade_masses_after_forcing": grade_histogram(weights),
            "above_envelope": sum(mass for q, mass in weights.items() if P.energy(q) > 4)}


def exact_single_row(q, battery, initial):
    physical = P.physical_word(q)
    w, eligible, _ = P.grade(physical)
    rows = {}
    for sign in (False, True):
        moves = [1 << index for index in range(24) if eligible >> index & 1] if sign else [P.NAME_SITES[p] for p in P.FREE]
        entries = []
        for mask in moves:
            new = P.canonical(physical ^ mask)
            after = P.energy(new)
            entries.append({"site_mask": mask, "proposed_q": new, "new_grade": after,
                            "accept_z_exponent": max(0, (after - w) // 2) if after <= 4 else None})
        rows["sign" if sign else "state"] = entries
    drift = exact_drift({q: Fraction(1)}, battery, (0,), True)
    return {"q": q, "physical_literals": [physical >> (3 * i) & 7 for i in range(8)], "grade": w,
            "eligible_sign_mask": eligible, "initial_mass": initial.get(q, 0), **rows,
            "completion_counts_correct_clamp": battery.read(q),
            "raw_metrics_by_clamp": {str(c): battery.value(q, (c,)) for c in (0, 1, 2, 3)},
            "next_sign_polynomial_correct_clamp": drift}


def shuffled_reduction(weights, score, z):
    def mask_output(word, i):
        return word >> (7 - i) & 1

    reference = sum(parity(i) << (7 - i) for i in range(8))
    alphabet = [word for word in range(256) if word.bit_count() == 4]
    support = sorted(set(score.hidden_rep[q] for q in weights))
    picked = [support[i * (len(support) - 1) // 127] for i in range(128)]
    for q in picked:
        base = score.value(q, (0,))
        for c in range(16):
            factor = 1 - 2 * parity(c)
            assert score.value(q, (c,)) == tuple(factor * v for v in base)
    endpoint = {e: numeric_position(weights, score, (e,)) for e in (0, 1)}
    probe = {e: numeric_probe(weights, score, (e,), z) for e in (0, 1)}
    for table in (endpoint, probe):
        assert all(abs(a + b) < Decimal("1e-28") for a, b in zip(table[0], table[1]))
        for shuffled in alphabet:
            wrong = (shuffled ^ reference).bit_count()
            actual = [sum(table[parity(x) ^ mask_output(shuffled, x)][k] for x in range(8)) / 8 for k in range(len(METRICS))]
            predicted = tuple(((8 - wrong) * a + wrong * b) / 8 for a, b in zip(table[0], table[1]))
            assert all(abs(a - b) < Decimal("1e-28") for a, b in zip(actual, predicted))
    return {"balanced_shuffles_by_wrong_examples": dict(sorted(Counter((word ^ reference).bit_count() for word in alphabet).items())),
            "fixed_state_clamp_covariance_checks": len(picked) * 16}


def clamp_checks(weights, clamped):
    source, target = clamped
    ret = defaultdict(Decimal)
    for q, mass in weights.items():
        switched = P.switch(q, source, target)
        assert switched ^ P.GAUGES_Q[P.lift(target)] == q ^ P.GAUGES_Q[P.lift(source)]
        ret[switched] += mass
    assert len(ret) == len(weights)
    return ret


def filter_controls(initial, score):
    results = {}
    for label, exclusive in (("correct_feasible", False), ("only_correct_feasible", True)):
        outcomes = []
        for strength in range(4):
            tilted = {}
            for q, weight in initial.items():
                words = score.read(q)
                match = words[0] > 0 and (not exclusive or words[1] == 0)
                tilted[q] = weight * (1 + strength * match)
            normalization = sum(tilted.values())
            means = tuple(x / normalization for x in exact_position(tilted, score, (0,)))
            outcomes.append({"strength": strength, "normalization": normalization, "expectation": means})
        results[label] = outcomes
    return results


def centering_variation(score, clamped):
    hidden = tuple(P.GAUGES_Q[x] for x in range(256) if x & P.HELD_MASK == 0)
    representatives = [q for q in range(65536) if all(q <= (q ^ g) for g in hidden)]
    assert len(representatives) == 4096
    counts, witnesses = [0] * 4, {}
    effective_clamp = P.GAUGES_Q[P.lift(clamped[-1])]
    for law in representatives:
        computed = score.value(law ^ effective_clamp, clamped)
        for i, value in enumerate(computed[2:]):
            if value:
                counts[i] += 1
                witnesses.setdefault(METRICS[2 + i], {"physical_law_q": law, "metric": value})
    return {"hidden_quotient_laws": len(representatives), "nonzero_residuals_by_metric": counts, "witnesses": witnesses}


def individual_controls(initial, score, later, z):
    hidden_gauges = tuple(P.GAUGES_Q[x] for x in range(256) if x & P.HELD_MASK == 0)
    positive = sorted(set(score.hidden_rep[q] for q in score.goals[0]))
    assert len(positive) == 16
    correct_clamps = tuple(2 * x + parity(x) for x in range(8))
    parity_table = sum(parity(x) << (7 - x) for x in range(8))
    balanced = [table for table in range(256) if table.bit_count() == 4]
    probes = []
    for goal in (positive[0], positive[-1]):
        wrong_goal = goal ^ P.GAUGES_Q[P.lift(1)]
        positive_literals = tuple(P.physical_word(goal ^ mask) for mask in hidden_gauges)
        negative_literals = tuple(P.physical_word(wrong_goal ^ mask) for mask in hidden_gauges)

        @lru_cache(None)
        def direct(q):
            old = P.physical_word(q)

            def cost(target):
                change = old ^ target
                return sum(((change >> (3 * i)) & 7) not in (0, 7) for i in range(8))

            return min(map(cost, negative_literals)) - min(map(cost, positive_literals))

        @lru_cache(None)
        def across_inputs(q):
            return tuple(direct(score.hidden_rep[q ^ P.GAUGES_Q[P.lift(clamp)]]) for clamp in correct_clamps)

        endpoints = [Fraction(0)] * 8
        polynomial_by_input = [[Fraction(0) for _ in range(3)] for _ in range(8)]
        for q, mass in initial.items():
            before = across_inputs(score.hidden_rep[q])
            for x, entry in enumerate(before):
                endpoints[x] += mass * entry
            for w, share, k in P.proposals(q, True):
                after = across_inputs(score.hidden_rep[w])
                for x, (a, b) in enumerate(zip(after, before)):
                    if a != b:
                        polynomial_by_input[x][k] += mass * share * (a - b)
        assert endpoints == [0] * 8
        drift = [sum(column) / 8 for column in zip(*polynomial_by_input)]
        tables = defaultdict(list)
        for table in balanced:
            wrong = tuple(x for x in range(8) if (table ^ parity_table) >> (7 - x) & 1)
            contrast = tuple(sum((polynomial_by_input[x][k] for x in wrong), Fraction(0)) / 4 for k in range(3))
            tables[len(wrong)].append((format(table, "08b"), contrast))
        assert tuple(sum(d[k] for group in tables.values() for _, d in group) / len(balanced) for k in range(3)) == tuple(drift)
        witness = next(((wrong, group[0], next(item for item in group if item[1] != group[0][1]))
                        for wrong, group in sorted(tables.items()) if len({d for _, d in group}) > 1), None)
        later_changes = [Decimal(0)] * 8
        later_endpoints = [Decimal(0)] * 8
        powers = (Decimal(1), z, z * z)
        for q, mass in later.items():
            before = across_inputs(score.hidden_rep[q])
            for x, value in enumerate(before):
                later_endpoints[x] += mass * value
            for w, share, k in P.proposals(q, True):
                after = across_inputs(score.hidden_rep[w])
                moved = mass * as_decimal(share) * powers[k]
                for x, (a, b) in enumerate(zip(after, before)):
                    if a != b:
                        later_changes[x] += moved * (a - b)
        probes.append({"positive_class": goal, "endpoint": sum(endpoints) / 8, "next_sign_polynomial": drift,
                       "next_sign_polynomial_by_correct_input": polynomial_by_input,
                       "contrast_polynomials_by_wrong_count": {n: len({d for _, d in group}) for n, group in sorted(tables.items())},
                       "same_wrong_count_single_shuffle_witness": witness,
                       "ordinary_five_attempts_endpoint_by_input": later_endpoints,
                       "ordinary_five_attempts_next_sign_by_input": later_changes})
    return probes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    z = certified_z()
    bases, gauges, representatives = P.orbit_index()
    laws = P.rest_representatives(representatives)
    score = Scores(bases, gauges, laws)
    init = P.start_physical(laws, 0)
    decimal_init = {q: as_decimal(mass) for q, mass in init.items()}
    zero = numeric_position(decimal_init, score, (0,))
    at_zero = exact_position(init, score, (0,))
    assert all(abs(a - as_decimal(b)) < Decimal("1e-28") for a, b in zip(zero, at_zero))
    exact0 = exact_drift(init, score, (0,), True)
    expected = tuple(sum(as_decimal(exact0[k][i]) * z**k for k in range(3)) for i in range(len(METRICS)))
    assert all(abs(a - b) < Decimal("1e-28") for a, b in zip(expected, numeric_probe(decimal_init, score, (0,), z)))
    record = {"rows": P.ROWS, "held_names": P.HELD, "free_names": P.FREE,
              "shortest_cycles_as_literal_masks": P.CYCLES, "metrics_order": METRICS,
              "canonical_goal_sets": [len(s) for s in score.goals], "uniform_start": uniform_start_controls(laws, init),
              "archive_spot_checks": P.old_checks(bases, laws),
              "initial_exact_metrics": at_zero, "initial_next_sign_polynomial_by_degree": exact0,
              "literal_row_examples": [exact_single_row(q, score, init) for q in sorted({
                  0, 1, 0x5555, min(init), max(init), *(next(q for q in init if P.energy(q) == w) for w in (0, 2, 4, 6))
              })],
              "filter_only": filter_controls(init, score)}
    lines, pair = {}, {}
    for frozen in (False, True):
        mode = "sign_stays" if frozen else "ordinary"
        weights = decimal_init
        lines[mode] = {0: states_report(weights, score, (0,), z, zero)}
        for h in range(1, 2 if args.pilot else 6):
            weights = propagate(weights, z, frozen)
            if h in (1, 5):
                lines[mode][h] = states_report(weights, score, (0,), z, zero)
            if h == 1:
                for target in (3, 2):
                    moved = clamp_checks(weights, (0, target))
                    after = propagate(moved, z, frozen)
                    init_pair = numeric_position({q: as_decimal(x) for q, x in P.start_physical(laws, target).items()},
                                                 score, (0, target))
                    tag = mode + "_0000_" + format(target, "04b")
                    pair[tag] = {"above_envelope_before_switch": lines[mode][h]["above_envelope"],
                                 "above_envelope_after_switch": sum(x for q, x in moved.items() if P.energy(q) > 4),
                                 "after_one_attempt_each": states_report(after, score, (0, target), z, init_pair)}
        if not frozen and not args.pilot:
            record["balanced_shuffle_check_at_five"] = shuffled_reduction(weights, score, z)
            record["individual_target_checks"] = individual_controls(init, score, weights, z)
    record.update(one_example=lines, two_examples=pair)
    if not args.pilot:
        record["centering_variation_full_census"] = {format(c[-1], "04b") + "_length_" + str(len(c)):
                                                    centering_variation(score, c) for c in ((0,), (0, 3))}
    if args.output:
        args.output.write_text(json.dumps(record, indent=2, default=str) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
