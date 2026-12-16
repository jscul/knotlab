#!/usr/bin/env python3
"""Backward full-menu prices and exact affine comparison of the missing relations."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]


def load(name, file):
    spec = spec_from_file_location(name, RESEARCH / file)
    out = module_from_spec(spec)
    sys.modules[name] = out
    spec.loader.exec_module(out)
    return out


BACK = load("hidden_parity_backward", "FREE-EXPOSURE-20261215-001/replay/check.py")
AFFINE = load("hidden_parity_affine", "JOINT-FUTURES-20261215-001/replay/affine.py")
MATCH = ((1, 2), (9, 10), (11, 3), (12, 4))
MATCH_CHOICES = {"R": (13, 5), "U": (15, 5), "outside_substitute": (21, 5)}
PAIR_BASE = ((1, 2), (3, 9), (4, 10))
PAIR_TAIL = ((5, 17), (11, 18), (6, 27))
ORDER = {"S_then_other": ((15, 16), (21, 22)), "other_then_S": ((21, 22), (15, 16))}
TRIAL = (12, 19)


def issued(j):
    return tuple(range(1, 9)) if j == 0 else tuple(range(9 + 6 * (j - 1), 9 + 6 * j))


def local_words(tape):
    history = BACK.History()
    for pair in tape:
        history = history.extend(pair)
    length = len(tape)
    hidden = ((1 << length) - 1) << (length + 1)
    one = 1 << (2 * length + 1)
    expressions = {}

    def total(i):
        return (1 << i) ^ AFFINE.xor_many(expressions[n] for n in issued(i) if n in expressions)

    for j in range(length, 0, -1):
        a, b = tape[j - 1]
        orientation = 1 << (length + j)
        expressions[a] = orientation
        expressions[b] = orientation ^ one ^ total(j)
    assert total(0) == (((1 << (length + 1)) - 1) | (one if length % 2 else 0))
    gates = []
    for i, group in enumerate(history.groups):
        forms = tuple(expressions[n] for n in issued(i) if n in expressions)
        gates.append(tuple(AFFINE.eliminate_hidden(forms, v, hidden, one) for v in (0, 1)))
    live_parities = sum(1 << i for i, g in enumerate(history.groups) if g)

    def forbids(constant, assignment):
        return any((equation & assignment).bit_count() % 2 for equation in constant)

    rows = {}
    current = live_parities
    while True:
        if current.bit_count() % 2 == length % 2:
            spectrum = []
            for i, g in enumerate(history.groups):
                given = current | one
                allowed = [w for w in range((current >> i) & 1, len(g) + 1, 2)
                           if (w != 0 or forbids(gates[i][0], given))
                           and (w != len(g) or forbids(gates[i][1], given))]
                if not allowed:
                    break
                spectrum.append(tuple(allowed))
            else:
                rows[current] = tuple(spectrum)
        if not current:
            return history.groups, rows
        current = (current - 1) & live_parities


def comparison(tapes):
    a, b = map(local_words, tapes)
    assert a[0] == b[0]
    groups = a[0]
    left, right = a[1], b[1]
    only_one = {}
    for role, x, y in (("S_then_other", left, right), ("other_then_S", right, left)):
        for bits, spectrum in sorted(x.items()):
            if bits not in y:
                chosen = [w[0] for w in spectrum]
            else:
                diff = [(i, sorted(set(w) - set(z))) for i, (w, z) in
                        enumerate(zip(spectrum, y[bits], strict=True)) if set(w) - set(z)]
                if not diff:
                    continue
                i, weights = diff[0]
                chosen = [w[0] for w in spectrum]
                chosen[i] = weights[0]
            only_one[role] = sorted(n for g, w in zip(groups, chosen, strict=True) for n in g[:w])
            break
    return dict(equal=left == right, sector_counts=(len(left), len(right)),
                witness_ones_only_on=only_one, groups=groups)


def menu_agreement(tape, history):
    groups, sector = local_words(tape)
    assert groups == history.groups and sector
    menu = {p for part in history.parts for p in combinations(sorted(part), 2)}
    for i, row in enumerate(groups):
        if len(row) > 1:
            inside = any(any(0 < w < len(row) or w + 2 in v[i] for w in v[i])
                         for v in sector.values())
            assert (row[:2] in menu) == inside
        for j, other in enumerate(groups[i + 1:], i + 1):
            if not row or not other:
                continue
            switched = (1 << i) | (1 << j)
            def possible(a, b):
                return (any(abs(u - v) == 1 for u in a[i] for v in b[i])
                        and any(abs(u - v) == 1 for u in a[j] for v in b[j])
                        and all(k in (i, j) or not set(m).isdisjoint(n)
                                for k, (m, n) in enumerate(zip(a, b, strict=True))))
            cross = any(key ^ switched in sector and possible(v, sector[key ^ switched])
                        for key, v in sector.items())
            assert ((row[0], other[0]) in menu) == cross


def step(history, pair, tape):
    rate = BACK.menu_price(history.parts, pair)
    permit = bool(Fraction(rate["named"]))
    assert permit == history.query(pair)
    rate["issued"] = history.first_new
    rate["odd_on_output_if_paid"] = history.query(pair, even=True) if permit else None
    if permit:
        return history.extend(pair), tape + (pair,), rate
    return history, tape, rate


def prepare(tape):
    history = BACK.History()
    actual = ()
    ledger = []
    for pair in tape:
        history, actual, row = step(history, pair, actual)
        assert Fraction(row["named"])
        ledger.append(row)
    menu_agreement(tape, history)
    return history, ledger


def route(ledger):
    return {which: str(prod(Fraction(r[which]) for r in ledger)) for which in ("named", "origin")}


def probes(history, names):
    return {f"{p[0]}:{p[1]}": BACK.menu_price(history.parts, p) for p in names}


def touches(history, R, U):
    pool = R | U
    all_pairs = {p for part in history.parts for p in combinations(sorted(part), 2)}
    rates = defaultdict(Fraction)
    counts = defaultdict(int)
    r_partners, u_partners = defaultdict(set), defaultdict(set)
    for p in all_pairs:
        current = set(p)
        r, u = current & R, current & U
        if not (r or u):
            how = "untouched"
        elif current <= R:
            how = "RR"
        elif current <= U:
            how = "UU"
        elif current <= pool:
            how = "RU"
        elif r:
            how = "R_out"
            r_partners[next(iter(r))].update(current - R)
        else:
            how = "U_out"
            u_partners[next(iter(u))].update(current - U)
        part = next(f for f in history.parts if current <= f)
        counts[how] += 1
        rates[how] += Fraction(2, len(history.live) * (len(part) - 1))
    assert sum(rates.values()) == 1
    ext = rates["R_out"] + rates["U_out"]
    split = None if not ext else (rates["R_out"] / ext, rates["U_out"] / ext)
    return dict(counts=counts, masses={k: str(v) for k, v in sorted(rates.items())},
                conditional_external_split=None if split is None else list(map(str, split)),
                R_outside={n: sorted(v) for n, v in r_partners.items()},
                U_outside={n: sorted(v) for n, v in u_partners.items()})


def matched():
    first, start = prepare(MATCH)
    receipt = dict(preparation=start, prefix=route(start), choices={},
                   before_touch=touches(first, {13, 14}, set(range(15, 21))))
    for name, p in MATCH_CHOICES.items():
        result, tape, row = step(first, p, MATCH)
        assert Fraction(row["named"])
        menu_agreement(tape, result)
        tests = probes(result, ((16, 6), (14, 6)))
        survivors = [n for n in (13, 14) if n in result.live]
        u = [n for n in range(15, 21) if n in result.live]
        receipt["choices"][name] = dict(payment=row, through_choice=route(start + [row]),
                                         alive=sorted(result.live), tests=tests,
                                         both_record_prices={key: route(start + [row, test]) for key, test in tests.items()},
                                         touches=touches(result, set(survivors), set(u)),
                                         sizes=list(map(len, filter(None, result.groups))))
    return receipt


def stronger(pilot=False):
    arms = {}
    prefix = {label: PAIR_BASE + order + PAIR_TAIL for label, order in ORDER.items()}
    tapes_after = {}
    res_after = {}
    for label, sequence in prefix.items():
        before, enters = prepare(sequence[:-1])
        R = {19, 20}
        U = set(range(27 if label == "S_then_other" else 33, 33 if label == "S_then_other" else 39))
        touch = touches(before, R, U)
        assert touch["conditional_external_split"] == ["1/4", "3/4"]
        state, tape, payment = step(before, sequence[-1], sequence[:-1])
        assert Fraction(payment["named"])
        menu_agreement(tape, state)
        earlier = enters + [payment]
        arms[label] = dict(prefix=earlier, prefix_prices=route(earlier), before_decisive=touch,
                           living=sorted(state.live), group_counts=list(map(len, state.groups)),
                           first_trial=probes(state, (TRIAL,)), interventions={})
        controls = (((7, 33), (45, 33)) if pilot else ((7, 33), (7, 39), (45, 33), (45, 39)))
        for branch in controls:
            reached, new, controlled = step(state, branch, tape)
            if not Fraction(controlled["named"]):
                arms[label]["interventions"][str(branch)] = dict(payment=controlled, trial=None,
                                                                 prefix_prices=route(earlier + [controlled]),
                                                                 through_trial=None)
                continue
            menu_agreement(new, reached)
            _, after, test = step(reached, TRIAL, new)
            arms[label]["interventions"][str(branch)] = dict(payment=controlled, trial=test,
                                                             prefix_prices=route(earlier + [controlled]),
                                                             through_trial=route(earlier + [controlled, test]))
            tapes_after.setdefault(str(branch), []).append(new)
            if Fraction(test["named"]):
                res_after.setdefault(str(branch), []).append(after)
    return dict(arms=arms, before_control=comparison(tuple(prefix.values())),
                after_control={branch: comparison(tapes) for branch, tapes in tapes_after.items() if len(tapes) == 2},
                after_control_and_trial={branch: comparison(tapes) for branch, tapes in res_after.items()
                                         if len(tapes) == 2})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(dict(matched=matched(), stronger=stronger(pilot=args.pilot)), indent=2))
