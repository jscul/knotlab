#!/usr/bin/env python3
"""Run the first frozen comparison with exact parity-separated families."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
EXACT_CORE = RESEARCH / "TWO-CHOICES-20261215-001" / "replay" / "check.py"
SPEC = spec_from_file_location("prior_two_choices", EXACT_CORE)
CORE = module_from_spec(SPEC)
sys.modules[SPEC.name] = CORE
SPEC.loader.exec_module(CORE)

RECEIVERS = ((7, 8), (13, 14))
ISSUES = CORE.SOURCE_ISSUES
TRIAL = (39, 45)
REFERENCES = {"X": 7, "Y": 13}
COUNT_CONTROLS = {
    "paired": {"X": (5, 6), "Y": (11, 12)},
    "crossed": {"X": (5, 11), "Y": (6, 12)},
}


def birth(name):
    return 0 if name <= 8 else 1 + (name - 9) // 6


def draw(menu, pair):
    origins = {n: birth(n) for group in menu.groups for n in group}
    labels = tuple(sorted(map(birth, pair)))
    named, receipt = menu.record(pair)
    grouped, anonymous = menu.record(pair, origin=(origins, labels))
    slots = anonymous["matching_slots"]
    assert grouped == named * slots
    assert Fraction(receipt["stop"]) == 0
    return dict(pair=pair, origins=labels, eligible=receipt["eligible"], partners=receipt["partners"],
                total_offers=receipt["offered_named"], degrees=receipt["degree_histogram"],
                slots=slots, named=str(named), origin=str(grouped), stop=receipt["stop"])


def spend_named(state, pair, first):
    receipt = draw(CORE.direct_menu(state), pair)
    assert Fraction(receipt["named"]) > 0
    after = state.payment(pair, first)
    assert after.table.missing
    return after, receipt


def start():
    state, _ = CORE.start()
    # The immutable start also verifies the 20-name predicate. Price both
    # observation types on the named cuts independently for this receipt.
    literal = CORE.Named((tuple(range(1, 9)),),
                         CORE.Table((8,), frozenset((i,) for i in (2, 4, 6))))
    rows = []
    for k, pair in enumerate(CORE.TAPE):
        literal, receipt = spend_named(literal, pair, 9 + 6 * k)
        rows.append(receipt)
    assert literal == state
    return state, rows


def earlier_pairs(arm):
    if arm in COUNT_CONTROLS:
        return COUNT_CONTROLS[arm]
    return dict(X=(15, 5 if arm[0] == "C" else 22), Y=(21, 11 if arm[1] == "C" else 16))


def prepare(state, arm, order):
    choices = earlier_pairs(arm)
    cuts = []
    for k, label in enumerate(order):
        pair = choices[label]
        exchange = pair[1], REFERENCES[label]
        differing_word = CORE.swapped_word(state, exchange)
        if arm not in COUNT_CONTROLS:
            assert (differing_word is None) == (arm["XY".index(label)] == "C")
        payer_exchange = CORE.swapped_word(state, pair)
        questions = dict(marked_swap=exchange, preserves=differing_word is None,
                         missing_witness_ones=differing_word,
                         payer_swap_preserves=payer_exchange is None)
        if arm in COUNT_CONTROLS:
            questions["both_references"] = {
                str(ref): [CORE.swapped_word(state, (payer, ref)) is None for payer in pair]
                for ref in REFERENCES.values()
            }
        state, receipt = spend_named(state, pair, 27 + 6 * k)
        cuts.append(dict(role=label, issued_start=27 + 6 * k, questions=questions, **receipt))
    old = state
    counts = [sum(n in old.axis for n in group) for group in ((5, 6), (11, 12))]
    for label, receiver, issue in zip(("q", "p"), RECEIVERS, ISSUES):
        state, receipt = spend_named(state, receiver, issue[0])
        cuts.append(dict(role=label, issued_start=issue[0], **receipt))
    result = CORE.factor(state)
    assert result.as_literal() == state
    return old, result, counts, cuts


def exterior_responses(state):
    partition = defaultdict(set)
    for row in state.sectors:
        partition[row[:-2]].add(row[-2:])
    hist = Counter()
    parity_rows = Counter()
    for weights, parities in partition.items():
        multiplicity = prod(comb(len(group), w) for group, w in zip(state.outside, weights, strict=True))
        pattern = tuple(sorted(2 * u + v for u, v in parities))
        hist[pattern] += multiplicity
        for key in pattern:
            parity_rows[key] += multiplicity
    return partition, dict(sorted(parity_rows.items())), [
        dict(sectors=pattern, old_exteriors=count) for pattern, count in sorted(hist.items())]


def verify_sector_formula(state, arm):
    """Direct predictions from old group mixing, evaluated on every exterior."""
    sizes = tuple(map(len, state.outside))
    expected = set()
    for weights in product(*(range(n + 1) for n in sizes)):
        if not all(0 < w < n for w, n in zip(weights[2:], sizes[2:])):
            continue
        for u, v in product((0, 1), repeat=2):
            if (sum(weights) + u + v) % 2 != 1:
                continue
            if arm == "paired":
                supports = weights[4] % 2 == 0, weights[5] % 2 == 0
            elif arm == "crossed":
                supports = False, False
            else:
                supports = 0 < weights[0] < sizes[0], 0 < weights[1] < sizes[1]
            if (not u or supports[0]) and (not v or supports[1]):
                expected.add(weights + (u, v))
    assert expected == state.sectors


def arm_word(names, first, bit, parity):
    remaining = [n for n in names if n != first]
    others = remaining[:(2 if bit == parity else 1)]
    return ([first] if bit else []) + others


def in_missing(state, ones):
    return tuple(sum(name in ones for name in group) for group in state.groups) in state.table.missing


def trial_witness(old, state, partition):
    for weights, parities in sorted(partition.items()):
        for u, v in sorted(parities):
            changed = 1 - u, 1 - v
            if changed not in parities:
                continue
            exterior = {name for group, w in zip(state.outside, weights, strict=True) for name in group[:w]}
            original = exterior | set(arm_word(ISSUES[0], TRIAL[0], 0, u)) | set(arm_word(ISSUES[1], TRIAL[1], 0, v))
            other_ones = original.difference(TRIAL)
            witness_rows = []
            literal = state.as_literal()
            for a, b in product((0, 1), repeat=2):
                ones = other_ones | {n for n, bit in zip(TRIAL, (a, b)) if bit}
                allowed = in_missing(literal, ones)
                assert allowed == (a == b)
                witness_rows.append(dict(trial_letters=[a, b], missing=allowed, ones=sorted(ones)))
            pullback = []
            for t, s in ((u, v), changed):
                witnesses = []
                for q_bits, p_bits in product(
                    [(a, a ^ (1 - t)) for a in (0, 1)],
                    [(b, b ^ (1 - s)) for b in (0, 1)],
                ):
                    required = exterior | {n for n, bit in zip(sum(RECEIVERS, ()), q_bits + p_bits) if bit}
                    assert in_missing(old, required)
                    witnesses.append(dict(q=q_bits, p=p_bits))
                pullback.append(dict(issue_parities=[t, s], old_receiver_fillings=witnesses))
            return dict(shared_old_ones=sorted(exterior), common_trial_exterior_ones=sorted(other_ones),
                        trial_words=witness_rows, pullback=pullback)
    return None


def solo(state, family, *, literal_prefix=0):
    origin_probability = named_probability = Fraction(1)
    named_departure = origin_departure = Fraction()
    receipts = []
    tape = CORE.test_tape(family, 51)
    for k, (_, pair, first) in enumerate(tape):
        if k < literal_prefix:
            assert CORE.direct_menu(state.as_literal()) == state.menu
        record = draw(state.menu, pair)
        next_state = state.spend(family, pair, first)
        named = Fraction(record["named"])
        origin = Fraction(record["origin"])
        assert bool(named) == bool(next_state.sectors)
        assert record["slots"] == ([15, 6, 12, 6][k] if named else 0)
        receipts.append(dict(named_prefix=str(named_probability), origin_prefix=str(origin_probability),
                             issued_start=first, **record))
        named_departure += named_probability * (1 - named)
        origin_departure += origin_probability * (1 - origin)
        named_probability *= named
        origin_probability *= origin
        if not named:
            assert k == 3 and all(record["partners"])
            break
        state = next_state
    assert len(receipts) == 4 and (tape[-1][1][0], tape[-1][1][1]) == tuple(receipts[-1]["pair"])
    assert named_probability + named_departure == origin_probability + origin_departure == 1
    return dict(named_price=str(named_probability), origin_price=str(origin_probability),
                named_departure=str(named_departure), origin_departure=str(origin_departure),
                trial=receipts[-1]["pair"], steps=receipts)


def trial_counts(state):
    receipt = draw(state.menu, TRIAL)
    prices = {state.menu.record((u, v))[0] for u, v in product(*ISSUES)}
    assert prices == {Fraction(receipt["named"])}
    assert receipt["slots"] == (36 if Fraction(receipt["named"]) else 0)
    return receipt


def compare(state, arm, order, seed_price, *, pilot=False):
    old, ready, counts, prefix = prepare(state, arm, order)
    verify_sector_formula(ready, arm)
    partition, parity_hist, patterns = exterior_responses(ready)
    support = [sorted({s[k] for choices in partition.values() for s in choices}) for k in (0, 1)]
    response = tuple(1 in parities for parities in support)
    witness = trial_witness(old, ready, partition)
    tested = trial_counts(ready)
    allowed = Fraction(tested["named"]) > 0
    assert allowed == bool(witness)
    if arm not in COUNT_CONTROLS:
        assert response == (arm[0] == "O", arm[1] == "O")
        assert allowed == (arm == "OO")
        assert counts == [2 if c == "O" else 1 for c in arm]
    else:
        assert counts == [0, 0]
    tests = [solo(ready, family, literal_prefix=2 if pilot else 1) for family in (0, 1)]
    assert tuple(bool(Fraction(r["origin_price"])) for r in tests) == response
    price, departure = Fraction(1), Fraction()
    for receipt in prefix:
        receipt["named_prefix_from_20"] = str(price)
        current = Fraction(receipt["named"])
        departure += price * (1 - current)
        price *= current
    assert departure + price == 1
    data = dict(arm=arm, order=order, prefix_from_20=prefix, named_prefix_from_20=str(price),
                named_first_departures_from_20=str(departure),
                named_prefix_from_seed=str(seed_price * price), residual_companions=counts,
                support_by_issue=support, parity_old_exteriors=parity_hist, exterior_patterns=patterns,
                trial=tested, common_witness=witness, solo=tests,
                conditional_products_from_20={t: str(price * Fraction(tested[t])) for t in ("named", "origin")},
                products_from_seed={t: str(seed_price * price * Fraction(tested[t])) for t in ("named", "origin")})
    return ready, data


def run(pilot):
    state, initial = start()
    seed_price = prod(Fraction(r["named"]) for r in initial)
    out = dict(opening=initial, opening_price=str(seed_price), arms={})
    if pilot:
        _, record = compare(state, "OO", "XY", seed_price, pilot=True)
        out["arms"]["OO-XY"] = record
        return out
    outcome_by_response = defaultdict(set)
    for arm in ("CC", "CO", "OC", "OO", "paired", "crossed"):
        ready_by_order = []
        for order in (("XY", "YX") if arm not in COUNT_CONTROLS else ("XY",)):
            ready, record = compare(state, arm, order, seed_price)
            ready_by_order.append(ready)
            out["arms"][arm + "-" + order] = record
            response = tuple(1 in support for support in record["support_by_issue"])
            outcome_by_response[response].add(bool(Fraction(record["trial"]["named"])))
        if len(ready_by_order) == 2:
            CORE.verify_producer_match(*ready_by_order)
    paired, crossed = (out["arms"][control + "-XY"] for control in COUNT_CONTROLS)
    assert bool(Fraction(paired["trial"]["named"])) != bool(Fraction(crossed["trial"]["named"]))
    out["cross_at_fixed_response"] = [
        dict(odd_responses=responses, possible_outcomes=sorted(offers))
        for responses, offers in sorted(outcome_by_response.items())]
    local_outcome = defaultdict(set)
    for record in out["arms"].values():
        for entry in record["exterior_patterns"]:
            parities = set(entry["sectors"])
            response = bool(parities & {2, 3}), bool(parities & {1, 3})
            local_outcome[response].add(any(3 - s in parities for s in parities))
    out["cross_at_fixed_local_response"] = [
        dict(odd_responses=responses, possible_outcomes=sorted(offers))
        for responses, offers in sorted(local_outcome.items())]
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--pilot", action="store_true")
    args = cli.parse_args()
    print(json.dumps(run(args.pilot), indent=2 if args.pilot else None))
