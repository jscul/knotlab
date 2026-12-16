#!/usr/bin/env python3
"""Full draw prices under the exact relation and an initial-parts rival."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from math import comb, prod
from pathlib import Path
import sys

import affine


PRIOR = Path(__file__).resolve().parents[2] / "ANCESTRAL-USE-20261215-001" / "replay" / "check.py"
SPEC = spec_from_file_location("prior_exact_parity_kernels", PRIOR)
CORE = module_from_spec(SPEC)
sys.modules[SPEC.name] = CORE
SPEC.loader.exec_module(CORE)


def compare_short_tapes():
    """Check the new affine method against all literal local tables through four."""
    exercise = [[CORE.LOCAL.Path(CORE.LOCAL.SEED, (), 1)]]
    for _ in range(4):
        exercise.append(CORE.LOCAL.next_layer(exercise[-1]))
    count = 0
    for layer in exercise[1:]:
        for p in layer:
            assert affine.weights(affine.calculate(p.tape)) == p.state.readings
            count += 1
    return count


def static_parts(components, pair, new_names):
    population = sum(len(p) for p in components if len(p) > 1)
    a, b = pair
    m = next(p for p in components if a in p)
    d = next(p for p in components if b in p)
    origins = tuple(sorted(map(CORE.named_birth, pair)))
    selected, named, slots = Fraction(), Fraction(), 0
    others = Fraction()
    for p in components:
        if len(p) < 2:
            continue
        rate = Fraction(2, population * (len(p) - 1))
        first = sum(CORE.named_birth(n) == origins[0] for n in p)
        second = sum(CORE.named_birth(n) == origins[1] for n in p)
        copies = comb(first, 2) if origins[0] == origins[1] else first * second
        selected += copies * rate
        slots += copies
        others += comb(len(p), 2) * rate
        if p is m and p is d:
            named = rate
    assert others == bool(population)
    same = m is d
    updated = tuple(p if not (p is m and same) else frozenset(p.difference(pair).union(new_names))
                    for p in components)
    return updated, dict(named=str(named), origin=str(selected), slots=slots, eligible=population,
                         degrees=(len(m) - 1, len(d) - 1), offers=sum(comb(len(p), 2) for p in components),
                         stop=str(int(not population)))


def actual_tape(intact, first, local):
    def name(n):
        return intact[n - 1] if n <= 6 else first + n - 7
    return tuple(tuple(name(n) for n in pair) for pair in local)


def compare_parts(logical, static):
    return sorted(sorted(p) for p in static) == sorted(p["names"] for p in logical.permanent_parts)


def trace(label, local, mode):
    initial, source, first, preparation = CORE.opening(label)
    state = initial
    components = tuple(frozenset(p["names"]) for p in initial.permanent_parts)
    tape = actual_tape(source, first, local)
    last = first + 6 * (len(tape) - 1)
    final_source = tuple(range(last, last + 6))
    full = tape + actual_tape(final_source, last + 6, ((1, 2), (3, 4), (5, 7), (6, 13)))
    named_opening = prod(Fraction(r["named"]) for r in preparation)
    origin_opening = prod(Fraction(r["origin"]) for r in preparation)
    total = {k: {t: Fraction(1) for t in ("named", "origin")} for k in ("logical", "permanent_parts")}
    departing = {k: {t: Fraction() for t in ("named", "origin")} for k in total}
    prices = []
    logical_expected = True
    response = None
    separate_weights = None
    for i, pair in enumerate(full):
        assert all(n in state.names for n in pair)
        issue = tuple(range(first + 6 * i, first + 6 * i + 6))
        same = compare_parts(state, components)
        after, actual = CORE.pay(state, pair, issue[0])
        components, baseline = static_parts(components, pair, issue)
        assert not Fraction(actual["stop"]) and not Fraction(baseline["stop"])
        for method, per_step in (("logical", actual), ("permanent_parts", baseline)):
            for field in total[method]:
                w = Fraction(per_step[field])
                departing[method][field] += total[method][field] * (1 - w)
                total[method][field] *= w
        prices.append(dict(step=i + 1, issued_start=issue[0], pair=pair,
                           menu_match=same, logical=actual, permanent_parts=baseline))
        if i + 1 == len(local):
            old_b = {0} if label == "released_even" else {0, 1}
            affine_readings = affine.calculate(local)
            separate_weights = tuple(sorted({r[-1] for r in after.factors[-1].rows[(b,)]}) for b in (0, 1))
            assert tuple(tuple(ws) for ws in separate_weights) == affine.weights(affine_readings)
            expected = sorted({v for b in old_b for v in affine_readings[b]})
            state = after.freeze_issue()
            response = sorted({p[-1] for p in state.sectors})
            assert response == expected
            logical_expected = 1 in response
        elif i + 1 < len(full):
            assert after.sectors
            state = after
        else:
            assert bool(after.sectors) == logical_expected
            assert all(actual["degrees"]) and Fraction(baseline["named"])
    assert all(total[k][t] + departing[k][t] == 1 for k in total for t in total[k])
    return dict(kind=mode, output_names=final_source, response=response, actual_trial=full[-1],
                output_weights_by_entrance=separate_weights,
                from_seed_preparation=dict(named=str(named_opening), origin=str(origin_opening), steps=preparation),
                from_opening={k: {t: str(w) for t, w in r.items()} for k, r in total.items()},
                from_seed={k: {t: str((named_opening if t == "named" else origin_opening) * w) for t, w in r.items()}
                           for k, r in total.items()},
                from_seed_with_named_preparation={
                    k: {t: str(named_opening * w) for t, w in r.items()} for k, r in total.items()},
                departures={k: {t: str(w) for t, w in r.items()} for k, r in departing.items()},
                records=prices)


def run(pilot):
    cross_checks = compare_short_tapes()
    path = Path(__file__).with_name("search.json")
    seen = json.loads(path.read_text())
    witness = next((level["witness"] for level in seen["search"] if level["witness"]), None)
    controls = {"seven": affine.CONTROL, **affine.FOUR}
    if witness:
        for k in ("clear", "copy"):
            controls["matched_" + k] = tuple(tuple(pair) for pair in witness[k]["tape"])
    if pilot:
        return dict(short_direct_checks=cross_checks, controls={"coupled_positive/seven":
                    trace("coupled_positive", affine.CONTROL, "seven")})
    return dict(short_direct_checks=cross_checks, controls={
        f"{entrance}/{label}": trace(entrance, tape, label)
        for entrance, (label, tape) in product(("released_even", "coupled_positive"), controls.items())})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2 if args.pilot else None))
