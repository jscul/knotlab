"""Measure and reconstruct physical trees of invariant four-place restrictions."""

import argparse
import importlib.util
import json
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
COUNTS = HERE.parents[1] / "TWO-COUNTS-20261212-001"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FIRST = load("two_count_physical_reference", COUNTS / "first/check.py")
ORIENTATION = load("two_count_orientation_rule", COUNTS / "orientation/check.py")
HALF = F(1, 2)
BITS3 = tuple(product((0, 1), repeat=3))


@dataclass(frozen=True)
class Part:
    names: tuple
    probe: int
    odds: F
    flip_share: F
    marginal: F
    modes: tuple[int, int]


def common_weight(a, b, h):
    return h[FIRST.pair(a.probe, b.probe)] / (2 * a.flip_share * b.flip_share)


def pair_slacks(a, b, h):
    k = common_weight(a, b, h)
    parity = ((1 - a.marginal) + a.marginal / a.odds) / (1 + b.odds) - k
    one_zero = a.marginal / a.odds + b.marginal / b.odds - 2 * k
    return parity, one_zero


def four_slack(parts, h):
    a, b, c = [p.odds for p in parts]
    weights = {(i, j): 2 * (p.odds * q.odds - F(1, 3)) / (p.odds + q.odds - 2)
               for (i, p), (j, q) in combinations(enumerate(parts), 2)}
    charge = [sum(w for ij, w in weights.items() if i in ij) / (2 * p.odds) - 1 for i, p in enumerate(parts)]
    assert min(a, b, c) > 1
    return 1 + sum(v * p.marginal for v, p in zip(charge, parts)) - sum(
        w * common_weight(parts[i], parts[j], h) for (i, j), w in weights.items())


def combine(parts, d):
    a, b, c = odds = [p.odds for p in parts]
    even = 1 + a * b + a * c + b * c
    odd = a + b + c
    inferred = []
    for p in parts:
        odd_marginal = p.odds / odd
        even_marginal = p.odds * (odd - p.odds) / even
        inferred.append((p.marginal - odd_marginal) / (even_marginal - odd_marginal))
    assert len(set(inferred)) == 1
    pz = inferred[0]
    if not 0 < pz < 1:
        return None

    def words(weight):
        return d.any(d.all(p.modes[i] for p, i in zip(parts, bits)) for bits in BITS3 if sum(bits) in weight)

    first = parts[0]
    name_set = tuple(sorted(n for p in parts for n in p.names))
    return Part(name_set, first.probe, even / odd, first.flip_share * (1 + odd - first.odds) / odd,
                pz, (words((1,)), words((0, 2))))


def close_pair(parts, d):
    a, b = parts
    equal = a.odds * b.odds / (1 + a.odds * b.odds)
    if a.marginal == b.marginal == equal:
        choices = ((0, 0), (1, 1))
    elif (a.marginal, b.marginal) == (a.odds / (a.odds + b.odds), b.odds / (a.odds + b.odds)):
        choices = ((0, 1), (1, 0))
    else:
        return None
    return d.any(d.both(a.modes[i], b.modes[j]) for i, j in choices), choices


def reduce_parts(parts, h, d):
    if len(parts) == 2:
        closed = close_pair(parts, d)
        if closed:
            root, settings = closed
            return root, [{"last_two_parts": [p.names for p in parts], "permitted_settings": settings}]
        return None

    pair_tests = [pair_slacks(a, b, h) for a, b in combinations(parts, 2)]
    assert all(a >= 0 and b >= 0 for a, b in pair_tests)
    triples = [(indexes, four_slack([parts[i] for i in indexes], h)) for indexes in combinations(range(len(parts)), 3)]
    assert all(slack >= 0 for _, slack in triples)
    for indexes, slack in triples:
        if slack != 0:
            continue
        selected = [parts[i] for i in indexes]
        merged = combine(selected, d)
        if merged is None:
            continue
        rest = [p for i, p in enumerate(parts) if i not in indexes]
        result = reduce_parts(rest + [merged], h, d)
        if result:
            root, steps = result
            return root, [{"input_parts": [p.names for p in selected], "new_modes_odds": merged.odds,
                           "new_mode_one_share": merged.marginal, "new_probe_gain": merged.flip_share,
                           "P_and_Q_equalities_among_candidate_pairs": [sum(pair[i] == 0 for pair in pair_tests) for i in range(2)],
                           "T_candidate_slacks": sorted(Counter(s for _, s in triples).items()),
                           "T_accepted_slack": slack}, *steps]
    return None


def recover(measured):
    """The seed, birth names, factor counts and physical diagram are not inputs."""
    components = ORIENTATION.components(measured.names, lambda i, j: measured.value(i, j)[0] < HALF)
    d = FIRST.DIAGRAM()
    factors, evidence = [], []
    orient = ORIENTATION.predict(measured.names, measured.values)
    h = {p: 2 * (x.equal_overlap + x.unequal_overlap) for p, x in orient.items()}
    for component in components:
        groups = ORIENTATION.components(component, lambda i, j: measured.value(i, j)[0] == 0)
        if any(len(g) != 6 or measured.value(*g[:2])[1] <= HALF for g in groups):
            return None, {"reason": "mixed_six_condition_failed", "transposition_class_sizes": list(map(len, groups))}
        parts = [Part(g, g[0], F(16, 15), F(1), 16 - 30 * measured.value(*g[:2])[1],
                      (d.weight(g, (2, 4)), d.weight(g, (1, 3, 5)))) for g in groups]
        if len(parts) < 2 or any(not 0 < p.marginal < 1 for p in parts):
            return None, {"reason": "tested_T_reduction_requires_multiple_parts_with_both_modes"}
        reductions = reduce_parts(parts, h, d)
        if reductions is None:
            return None, {"reason": "no_complete_T_reduction"}
        factor, steps = reductions
        factors.append(factor)
        evidence.append({"initial_calibrated_sixes": [{"names": p.names, "mode_one_share": p.marginal} for p in parts],
                         "certificates": steps})
    return (d, d.all(factors)), {"components": evidence}


def write_pairs(state, births, pairs):
    receipts, outputs = [], []
    for p in pairs:
        state, birth, receipt = FIRST.write(state, tuple(p), len(births))
        births.append(tuple(p))
        receipts.append(receipt)
        outputs.append(birth.output)
    return state, outputs, receipts


def predicted_permission(d, h, i, j, k):
    return bool(d.all([h, *(FIRST.POLICY.flip(d, h, {a, b}) for a, b in combinations((i, j, k), 2))]))


def test_survivors(state, births, prediction, measured, groups):
    d, h = prediction
    inside = groups[0][:2]
    across = FIRST.pair(groups[0][0], groups[1][0])
    records = []
    for pair in (inside, across):
        assert measured.value(*pair)[0] < HALF
        child, proposal, written = FIRST.write(state, pair, len(births))
        trial_count = allowed = 0
        for old in sorted(state.live - set(pair)):
            expected = predicted_permission(d, h, *pair, old)
            offer = FIRST.POLICY.trial(FIRST.pair(old, proposal.output[0]), len(births) + 1)
            actual, result = child.attempt(offer)
            assert bool(actual) == expected, (pair, old, expected, result)
            assert result["whole_K1_K2_K3"] == [expected, True, True]
            trial_count += 1
            allowed += expected
        records.append({"paid_pair": pair, "birth": written, "survivors_compared": trial_count, "allowed": allowed})
    return records


def verify(state, births):
    measured, _ = FIRST.measurements(state)
    prediction, evidence = recover(measured)
    assert prediction is not None, evidence
    d, predicted = prediction
    actual = d.negate(state.dd.copy_to(state.allowed, d))
    assert predicted == actual
    missing_count = d.count(actual, state.live)
    for i, j in combinations(measured.names, 2):
        assert FIRST.count_pair(d, actual, state.live, missing_count, i, j) == measured.value(i, j)
    groups = ORIENTATION.components(measured.names, lambda i, j: measured.value(i, j)[0] == 0)
    return {"births_before_prediction": len(births), "whole_missing_list_equal": True,
            "available_names": len(state.live), "missing_words": missing_count,
            "literal_measurements_compared": len(measured.values), "reduction": evidence,
            "literal_survivor_trials": test_survivors(state, births, prediction, measured, groups)}


def run(pilot):
    state = FIRST.POLICY.seed()
    measured, _ = FIRST.measurements(state)
    assert set(measured.values.values()) == {(F(0), F(32, 63))}
    abstain, reason = recover(measured)
    assert abstain is None
    d = state.dd
    assert d.count(d.negate(state.allowed), state.live) == 126
    births = []
    state, leaves, receipts = write_pairs(state, births, [(1, 2), (3, 4), (5, 6), (7, 8)])
    records = [verify(state, births)]
    if not pilot:
        for _ in range(2):
            leaf = leaves.pop(0)
            state, fresh, writes = write_pairs(state, births, [leaf[i:i + 2] for i in range(0, 6, 2)])
            leaves = fresh + leaves
            receipts.extend(writes)
            records.append(verify(state, births))
    return {"seed_measurements": {"d": 0, "u": F(32, 63), "missing_words": 126, "abstention": reason},
            "written_births": receipts, "readings": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(run(parser.parse_args().pilot), default=str, indent=2))
