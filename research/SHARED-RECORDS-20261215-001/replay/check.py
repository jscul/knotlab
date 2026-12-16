#!/usr/bin/env python3
"""Backward menu replay and symbolic full-relation discharge comparison."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations, product
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]


def load(label, path):
    spec = spec_from_file_location(label, RESEARCH / path)
    module = module_from_spec(spec)
    sys.modules[label] = module
    spec.loader.exec_module(module)
    return module


BACK = load("shared_backward_menu", "FREE-EXPOSURE-20261215-001/replay/check.py")
AFFINE = load("shared_affine_constraints", "JOINT-FUTURES-20261215-001/replay/affine.py")
PREPARE = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (15, 21), (16, 22))
OLDER = (27, 33, 39, 45)
FRESH = (51, 57, 63, 69)
SHORTEN = tuple(g + o for g, o in product(OLDER, (2, 3)))
PAIRED = {
    "00": OLDER,
    "10": (33, 27, 39, 45),
    "01": (27, 33, 45, 39),
    "11": (33, 27, 45, 39),
}


def issue(i):
    return tuple(range(1, 9)) if not i else tuple(range(9 + 6 * (i - 1), 15 + 6 * (i - 1)))


def odds(trace):
    return {k: str(prod(Fraction(r[k]) for r in trace)) for k in ("named", "origin")}


def price_product(*stages):
    return {k: str(prod(Fraction(s[k]) for s in stages)) for k in ("named", "origin")}


def step(history, pair):
    rec = BACK.menu_price(history.parts, pair)
    live = bool(Fraction(rec["named"]))
    assert live == history.query(pair)
    rec["issued"] = history.first_new if live else None
    return history.extend(pair) if live else history, rec


def follow(history, tape):
    ledger = []
    for p in tape:
        history, row = step(history, p)
        ledger.append(row)
        if not Fraction(row["named"]):
            break
    return history, ledger


def outside_singles(history, names, previous):
    current = history
    records, tape = [], []
    for n in names:
        paid = n, previous
        current, rec = step(current, paid)
        tape.append(paid)
        records.append(rec)
        if rec["issued"] is None:
            break
        previous = rec["issued"]
    return current, records, tuple(tape)


def bits_last(rows, constant):
    """Canonical affine equations, with the constant excluded from pivots."""
    pivots = {}
    variables = constant - 1
    for row in rows:
        while row & variables:
            pivot = (row & variables).bit_length()
            if pivot in pivots:
                row ^= pivots[pivot]
            else:
                for p, earlier in pivots.items():
                    if earlier & (1 << (pivot - 1)):
                        pivots[p] = earlier ^ row
                pivots[pivot] = row
                break
        else:
            if row:
                return None
    # Eliminate high pivots from rows that were inserted earlier, then
    # low pivots from later rows, to make the signature independent of input order.
    for pivot in sorted(pivots):
        for k in pivots:
            if k != pivot and pivots[k] & (1 << (pivot - 1)):
                pivots[k] ^= pivots[pivot]
    return tuple(pivots[p] for p in sorted(pivots))


def symbolic(tape, groups):
    length = len(tape)
    hidden = ((1 << length) - 1) << (length + 1)
    constant = 1 << (2 * length + 1)
    expressions = {}

    def birth_parity(i):
        return (1 << i) ^ AFFINE.xor_many(expressions[n] for n in issue(i) if n in expressions)

    for k in range(length, 0, -1):
        a, b = tape[k - 1]
        first = 1 << (length + k)
        expressions[a] = first
        expressions[b] = first ^ constant ^ birth_parity(k)
    root = (1 << (length + 1)) - 1 | (constant if length % 2 else 0)
    assert birth_parity(0) == root
    exclusions = [
        [AFFINE.eliminate_hidden(tuple(expressions[n] for n in issue(i) if n in expressions), v, hidden, constant)
         for v in (0, 1)]
        for i in range(len(groups))
    ]
    base = bits_last([root] + [1 << i for i, g in enumerate(groups) if not g], constant)
    assert base is not None
    forced_odd = []
    while True:
        tighten = []
        for i, g in enumerate(groups):
            if len(g) != 2 or i in forced_odd:
                continue
            even = bits_last(base + (1 << i,), constant)
            if even is None or all(bits_last(even + c, constant) == even for c in exclusions[i]):
                tighten.append(i)
        if not tighten:
            break
        forced_odd.extend(tighten)
        base = bits_last(base + tuple((1 << i) ^ constant for i in tighten), constant)
        assert base is not None
    forbidden = []
    for i, g in enumerate(groups):
        cases = []
        for v in (0, 1):
            # A constant survivor word imposes its own parity. Reduce the
            # condition for an offending full birth under that parity.
            current = bits_last(base + ((1 << i) ^ (constant if v * len(g) % 2 else 0),), constant)
            if current is None:
                cases.append("unavailable")
                continue
            bad = bits_last(current + exclusions[i][v], constant)
            cases.append("always_forbidden" if bad == current else "never_forbidden" if bad is None else bad)
        forbidden.append(tuple(cases))
    return dict(forced_odd=forced_odd, parity_equations=base, forbidden_constants=forbidden,
                constant=constant)


def static_rule(initial, association, path):
    """Retain ordinary complete parts and detach the linked untouched side."""
    parts = list(initial.parts)
    births = [(frozenset((r + 4, r + 5)), frozenset(range(u, u + 6))) for u, r in association.items()]
    first = initial.first_new
    result = []
    for pair in path:
        payers = set(pair)
        row = BACK.menu_price(tuple(parts), pair)
        result.append(row)
        if not Fraction(row["named"]):
            break
        part, = [p for p in parts if payers <= p]
        cut = frozenset(part - payers | set(range(first, first + 6)))
        others = [p for p in parts if p != part]
        for r, u in births:
            for acted, detached in ((r, u), (u, r)):
                if len(payers & acted) == 1 and not payers & detached and detached <= cut:
                    cut -= detached
                    others.append(detached)
        parts = others + [cut]
        first += 6
    return result, frozenset(parts)


def paid_record(cut, association, names, outside):
    final, rows, tape = outside_singles(cut, names, outside)
    simpler, simpler_parts = static_rule(cut, association, tape)
    assert odds(rows) == odds(simpler)
    assert frozenset(final.parts) == simpler_parts
    return final, rows, tape


def finite_order(opening, order, extended):
    doubles = tuple((s, s + 1) for s in order)
    after_doubles, first = follow(opening, doubles)
    assert len(first) == 4 and all(Fraction(r["named"]) for r in first)
    cut, short, short_tape = outside_singles(after_doubles, SHORTEN, 17)
    assert len(short) == 8 and all(Fraction(r["named"]) for r in short)
    old_outside = short[-1]["issued"]
    association = dict(zip(FRESH, order, strict=True))
    matrix = []
    for u in FRESH:
        reached, recorded, tape = paid_record(cut, association, (u,), old_outside)
        assert Fraction(recorded[0]["named"])
        outsider = recorded[-1]["issued"]
        choices = []
        for r in OLDER:
            pair = r + 4, outsider
            logical = BACK.menu_price(reached.parts, pair)
            direct, _ = static_rule(cut, association, tape + (pair,))
            assert logical["named"] == direct[-1]["named"]
            choices.append(logical)
        matrix.append(dict(payment=recorded[0], trials=choices))
    discharge, discharge_rows, discharge_tape = paid_record(cut, association, FRESH, old_outside)
    assert len(discharge_rows) == 4 and all(Fraction(r["named"]) for r in discharge_rows)
    result = dict(order=order, preparation=first + short, preparation_price=odds(first + short),
                  common_parts=[sorted(p) for p in cut.parts], conditional_tests=matrix,
                  discharge=discharge_rows, discharge_price=odds(discharge_rows),
                  discharge_parts=[sorted(p) for p in discharge.parts],
                  discharge_relation=symbolic(PREPARE + doubles + short_tape + discharge_tape, discharge.groups))
    if extended:
        used, use, tape = paid_record(cut, association, (51, 63), old_outside)
        assert len(use) == 2 and all(Fraction(r["named"]) for r in use)
        joint = BACK.menu_price(used.parts, (37, 49))
        later, singles, moves = outside_singles(used, (37, 49), use[-1]["issued"])
        static_single, after = static_rule(cut, association, tape + moves)
        static_joint, _ = static_rule(cut, association, tape + ((37, 49),))
        assert odds(static_single) == odds(use + singles) and frozenset(later.parts) == after
        assert static_joint[-1]["named"] == joint["named"]
        independently = [BACK.menu_price(used.parts, (r, use[-1]["issued"])) for r in (37, 49)]
        result["combined"] = dict(uses=use, use_price=odds(use), joint=joint,
                                  joint_price=odds(use + [joint]), singles=singles,
                                  singles_price=odds(use + singles),
                                  independent_single_probes=independently,
                                  live_joint_trial=all(n in used.live for n in (37, 49)),
                                  part_sizes=sorted(map(len, used.parts)))
    return result


def verify_transport(a, b):
    old_map = {x + j: y + j for x, y in zip(a["order"], b["order"], strict=True) for j in range(6)}
    for i, (left, right) in enumerate(zip(a["preparation"], b["preparation"], strict=True)):
        assert (left["named"], left["origin"]) == (right["named"], right["origin"])
        moved = lambda n: old_map.get(n, n) if i < 4 else n
        mapped = sorted(sorted(moved(n) for n in p) for p in left["parts"])
        assert mapped == sorted(right["parts"])
    assert a["common_parts"] == b["common_parts"]


def run(pilot):
    state, seed = follow(BACK.History(), PREPARE)
    assert all(Fraction(row["named"]) for row in seed)
    out = dict(seed=seed, seed_price=odds(seed), comparisons={})
    signature = {}
    for order in ((OLDER,) if pilot else permutations(OLDER)):
        result = finite_order(state, order, order in PAIRED.values())
        before = price_product(out["seed_price"], result["preparation_price"])
        result["preparation_from_seed"] = before
        result["discharge_from_seed"] = price_product(before, result["discharge_price"])
        if "combined" in result:
            c = result["combined"]
            c["joint_from_seed"] = price_product(before, c["joint_price"])
            c["singles_from_seed"] = price_product(before, c["singles_price"])
        if out["comparisons"]:
            first = next(iter(out["comparisons"].values()))
            verify_transport(first, result)
            assert first["discharge_parts"] == result["discharge_parts"]
            assert first["discharge_relation"] == result["discharge_relation"]
            assert first["discharge_price"] == result["discharge_price"]
        symbol = tuple(tuple(bool(Fraction(t["named"])) for t in m["trials"]) for m in result["conditional_tests"])
        assert symbol not in signature
        signature[symbol] = order
        out["comparisons"][",".join(map(str, order))] = result
    out["distinct_predictions"] = len(signature)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), indent=2 if args.pilot else None))
