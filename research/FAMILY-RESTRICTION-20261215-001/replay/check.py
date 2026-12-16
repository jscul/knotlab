#!/usr/bin/env python3
"""Fixed inside-family trial, with exact menus and named comparisons."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from math import prod
from pathlib import Path
import sys


REUSE = Path(__file__).resolve().parents[2] / "COMBINE-AGAIN-20261215-001" / "census" / "reuse.py"
SPEC = spec_from_file_location("combine_again_exact_product", REUSE)
CORE = module_from_spec(SPEC)
sys.modules[SPEC.name] = CORE
SPEC.loader.exec_module(CORE)

W, S, T = CORE.W, CORE.S, tuple(range(111, 117))
REPORT = CORE.REPORT
TRIAL = {"ST": (S[0], T[0]), "WT": (W[0], T[0])}
MODES = ("regular", "transfer_substitute", "release")


def missing_word(state, bit, row, pins):
    family = state.families[REPORT][bit]
    n = len(state.outside)
    sector = min(s for s in state.sectors if s[n + REPORT] == bit)
    word = state.word(sector) - {x for group in family.groups for x in group}
    for group, weight in zip(family.groups, row, strict=True):
        free = [name for name in group if name not in pins]
        given = [name for name in group if pins.get(name)]
        needed = weight - len(given)
        assert 0 <= needed <= len(free)
        word.update(given + free[:needed])
    assert state.admits_missing(word)
    return word


def local_rows(state, bit, pair):
    family = state.families[REPORT][bit]
    dims = tuple(family.axis[n] for n in pair)
    assert dims[0] != dims[1]
    for row in sorted(family.table.missing):
        for letters in product((0, 1), repeat=2):
            if any(not 0 <= row[axis] - letter < family.table.sizes[axis]
                   for axis, letter in zip(dims, letters, strict=True)):
                continue
            flipped = CORE.CORE.shift(row, ((i, 1 - 2 * a) for i, a in zip(dims, letters, strict=True)))
            yield row, letters, flipped


def response_slices(state, mode, third):
    details = {}
    for bit, local in enumerate(state.families[REPORT]):
        # The two issues retain their original names; the L remainder is
        # the sole group whose constant words can occur.
        keep = [i for i, group in enumerate(local.groups) if group]
        lengths = tuple(len(local.groups[i]) for i in keep)
        assert lengths == ((1, 4, 6, 6, 5, 6, 6) if third == "C" else (2, 3, 6, 6, 5, 6, 6))
        actual = {tuple(row[i] for i in keep) for row in local.table.missing}
        locked = 2 if mode == "transfer_substitute" else 3
        bounds = (range(lengths[0] + 1),) + tuple(range(1, n) for n in lengths[1:])
        expected = {row for row in product(*bounds) if
                    sum(row) % 2 == 1 - bit and (bit or row[locked] % 2 == 0) and
                    (row[-1] % 2 == 0 or 0 < row[0] < lengths[0])}
        assert actual == expected
        details[bit] = dict(
            supported_exterior=bit in state.live_parities[REPORT], row_count=len(actual),
            weights={label: sorted({r[k] for r in actual}) for label, k in (("W", 2), ("S", 3), ("T", 6))},
            terminal_parity=1 - bit,
        )
    return details


def partners(state, name):
    a = state.menu.axes[name]
    return sorted(other for other, b in state.menu.axes.items()
                  if other != name and tuple(sorted((a, b))) in state.menu.chances)


def partner_card(state, names):
    return {name: dict(
        full=(listed := partners(state, name)),
        outside_S_W_T=sorted(set(listed).difference(S + W + T)),
        outside_own_issue=sorted(n for n in listed if CORE.A.birth(n) != CORE.A.birth(name)),
        outside_entire_transfer_family=[n for n in listed if state.addresses[n][0] != REPORT],
    ) for name in names}


def trial(state, pair):
    receipt = CORE.A.draw(state.menu, pair)
    group_a = next(g for g in (W, S) if pair[0] in g)
    assert {state.menu.record((a, b))[0] for a, b in product(group_a, T)} == {Fraction(receipt["named"])}
    witness = None
    for bit in sorted(state.live_parities[REPORT]):
        rows = state.families[REPORT][bit].table.missing
        found = next(((r, letters) for r, letters, s in local_rows(state, bit, pair) if s in rows), None)
        if found is None:
            continue
        row, letters = found
        word = missing_word(state, bit, row, dict(zip(pair, letters)))
        changed = word.symmetric_difference(pair)
        assert state.admits_missing(changed)
        assert not any(state.admits_missing(word.symmetric_difference((n,))) for n in pair)
        witness = dict(entrance_parity=bit, family_parity=1 - bit,
                       common_ones=sorted(word.difference(pair)), before_ones=sorted(word),
                       after_ones=sorted(changed))
        break
    assert bool(witness) == bool(Fraction(receipt["named"]))
    assert receipt["slots"] == 36 * bool(witness)
    return dict(witness=witness, **receipt)


def correspond(regular, altered, third):
    assert regular.groups == altered.groups and regular.sectors == altered.sectors
    assert regular.families[:REPORT] == altered.families[:REPORT]
    assert regular.families[REPORT][0].groups == altered.families[REPORT][0].groups
    for bit in (0, 1):
        a, b = regular.families[REPORT][bit], altered.families[REPORT][bit]
        iw, ins = a.axis[W[0]], a.axis[S[0]]
        order = tuple(ins if k == iw else iw if k == ins else k for k in range(len(a.groups)))
        assert {tuple(row[i] for i in order) for row in a.table.missing} == b.table.missing
        if bit:
            assert a.table.missing == b.table.missing

    left_card, right_card = partner_card(regular, T), partner_card(altered, T)
    for name in T:
        assert left_card[name]["outside_S_W_T"] == right_card[name]["outside_S_W_T"]
        assert len(left_card[name]["full"]) == len(right_card[name]["full"])
        assert left_card[name]["outside_entire_transfer_family"] == right_card[name]["outside_entire_transfer_family"]
    cases = {}
    for bit in sorted(regular.live_parities[REPORT]):
        left, right = (r.families[REPORT][bit].table.missing for r in (regular, altered))
        for label, pair in TRIAL.items():
            expected = (False, False) if third == "C" else (True, True) if bit else (label == "WT", label == "ST")
            want = third == "O"
            witness = None
            for row, letters, other in local_rows(regular, bit, pair):
                if row not in right or not want or ((other in left), (other in right)) != expected:
                    continue
                old = missing_word(regular, bit, row, dict(zip(pair, letters)))
                new = old.symmetric_difference(pair)
                assert altered.admits_missing(old)
                assert (regular.admits_missing(new), altered.admits_missing(new)) == expected
                witness = dict(shared_missing_ones=sorted(old), reversal_ones=sorted(new))
                break
            assert bool(witness) == want
            if not want:
                assert not any(other in left or other in right for _, _, other in local_rows(regular, bit, pair))
            cases[f"{label}/{bit}"] = dict(reversal=expected, witness=witness)
    return dict(live_name_match=True, S_W_swap_matches_relation=True, unchanged_even_odd_alternative=cases,
                T_outside_count=len(left_card[T[0]]["outside_S_W_T"]),
                T_full_degree=len(left_card[T[0]]["full"]))


def run_case(initial, arm, third, mode, base):
    first_test = CORE.UPSTREAM_SUBSTITUTE if mode == "release" else CORE.STANDARD_TEST
    after_q, q_prices = CORE.price_steps(initial, first_test, 51)
    transfer = CORE.TRANSFER_SUBSTITUTE if mode == "transfer_substitute" else CORE.STANDARD_TRANSFER
    at_68, transfer_prices = CORE.price_steps(after_q, transfer, 75)
    entrance = arm == "OO" or mode == "release"
    assert after_q.response(CORE.P) == ([0, 1] if entrance else [0])
    assert at_68.response(S) == ([0, 1] if entrance or mode == "transfer_substitute" else [0])
    assert at_68.response(W) == ([0, 1] if entrance or mode != "transfer_substitute" else [0])
    at_72, cross = CORE.price_steps(at_68, ((76, 82),), 99)
    selected = (99, 77 if third == "C" else 83)
    exchange = at_72.exchange((selected[1], 79))
    assert exchange["preserves"] == (third == "C")
    at_80, choice_prices = CORE.price_steps(at_72, (selected, (79, 80)), 105)
    assert len(at_80.addresses) == 80 and at_80.sectors == at_68.sectors
    assert at_80.response(S) == at_68.response(S) and at_80.response(W) == at_68.response(W)
    assert at_80.response(T) == ([0, 1] if third == "O" else [0])
    details = response_slices(at_80, mode, third)
    solos = {label: CORE.solo(at_80, issue, 117) for label, issue in (("S", S), ("W", W), ("T", T))}
    trials = {label: trial(at_80, pair) for label, pair in TRIAL.items()}
    assert bool(Fraction(trials["ST"]["named"])) == (third == "O" and (entrance or mode == "transfer_substitute"))
    assert bool(Fraction(trials["WT"]["named"])) == (third == "O" and (entrance or mode != "transfer_substitute"))
    no_solos = CORE.sequence((q_prices, transfer_prices, cross, choice_prices))
    for r in trials.values():
        r["from_36"] = {k: str(Fraction(no_solos[k]) * Fraction(r[k])) for k in ("named", "origin")}
        r["from_seed_with_named_preparation"] = {k: str(base * Fraction(r["from_36"][k]))
                                                 for k in ("named", "origin")}
        r["first_departures_from_36"] = {k: str(1 - Fraction(r["from_36"][k])) for k in ("named", "origin")}
    return at_80, dict(P_at_52=after_q.response(CORE.P), S_at_68=at_68.response(S), W_at_68=at_68.response(W),
                       in_family_counts=details, Q_prices=q_prices, transfer_prices=transfer_prices,
                       inside_prices=(cross, choice_prices), comparison=exchange, solos=solos,
                       trials=trials, partners=partner_card(at_80, (S[0], W[0]) + T), prefix_36=no_solos,
                       named_prefix_seed=str(base * Fraction(no_solos["named"])))


def run(pilot):
    start, opening = CORE.A.start()
    base_price = prod(Fraction(p["named"]) for p in opening)
    receipt = dict(opening=opening, opening_price=str(base_price), preparation={}, arms={}, comparisons={})
    for arm in (("CC",) if pilot else ("CC", "CO", "OC", "OO")):
        at_36, steps, companions = CORE.original(start, arm)
        base = base_price * prod(Fraction(p["named"]) for p in steps)
        receipt["preparation"][arm] = dict(from_seed=str(base), steps=steps, companions=companions)
        for third in (("O",) if pilot else ("C", "O")):
            states = {}
            for mode in (MODES[:2] if pilot else MODES):
                states[mode], result = run_case(at_36, arm, third, mode, base)
                receipt["arms"][arm + third + "/" + mode] = result
                # Solo tables can be large, and no later case needs to
                # retain their cached projections.
                CORE.CORE.one_flip.cache_clear()
                sys.modules[CORE.CORE.Named.__module__].pay.cache_clear()
            receipt["comparisons"][arm + third] = correspond(states["regular"], states["transfer_substitute"], third)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2 if args.pilot else None))
