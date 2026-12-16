#!/usr/bin/env python3
"""Independent backward prices for the 70-birth controls and two readers."""

import argparse
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import permutations, product
import json
from math import prod
from pathlib import Path
import sys


SOURCE = Path(__file__).resolve().parents[2] / "FREE-EXPOSURE-20261215-001" / "replay" / "check.py"
SPEC = spec_from_file_location("whole_choices_backward", SOURCE)
BACK = module_from_spec(SPEC)
sys.modules[SPEC.name] = BACK
SPEC.loader.exec_module(BACK)

FIRST_RELEASE = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))


def products(rows):
    return {key: str(prod(Fraction(r[key]) for r in rows)) for key in ("named", "origin")}


def named_issue(first):
    return tuple(range(first, first + 6))


class Builder:
    """Build the earlier schedule without consulting its price receipt."""
    def __init__(self):
        self.world = BACK.History()
        self.rows = []

    def pay(self, a, b):
        first = self.world.first_new
        r = BACK.menu_price(self.world.parts, (a, b))
        assert Fraction(r["named"]) and self.world.query((a, b))
        r.update(rank=len(self.world.tape) + 1, issue=named_issue(first))
        self.rows.append(r)
        self.world = self.world.extend((a, b))
        return named_issue(first)

    def filter(self, cohort):
        first = self.pay(*cohort[:2])
        second = self.pay(*cohort[2:4])
        third = self.pay(*first[:2])
        self.pay(cohort[4], first[2])
        self.pay(second[0], third[0])

    def paired(self, cohort):
        first, second, third = (self.pay(*cohort[i:i + 2]) for i in range(0, 6, 2))
        self.filter(first)
        return second, third

    def triples(self, cohort, extra):
        a = self.pay(*cohort[:2])
        b = self.pay(cohort[2], a[0])
        c = self.pay(a[1], b[0])
        e = self.pay(a[2], b[1])
        outstanding = [c, e]
        triples = [cohort[3:], a[3:]]
        x = self.pay(*b[2:4])
        y = self.pay(*b[4:])
        self.pay(x[0], y[0])
        for _ in range(extra):
            l, r, *outstanding = outstanding
            triples.extend((l[3:], r[3:]))
            outstanding.extend(self.pay(u, v) for u, v in zip(l[:3], r[:3], strict=True))
        for birth in outstanding:
            self.filter(birth)
        return triples


def prepare(pilot):
    builder = Builder()
    cohort = ()
    for p in FIRST_RELEASE:
        cohort = builder.pay(*p)
    first, second = builder.paired(cohort)
    left = builder.triples(first, 0)
    if pilot:
        return builder, {"T": sum(left, ())}
    right = builder.triples(second, 2)
    even_created = [builder.pay(*triple[:2]) for triple in right]
    odd_left = tuple(triple[2] for triple in right)
    assert len(builder.world.tape) == 70 and len(builder.world.live) == 288
    assert len(even_created) == len(odd_left) == 6
    parts = builder.world.parts
    for six in (even_created[0], odd_left):
        assert frozenset(six) in parts
    # A full class on O exists, but it cannot be the even class. E
    # is a whole mixed issue with no full odd class.
    assert builder.world.query(odd_left) and not builder.world.query(odd_left, even=True)
    assert not builder.world.query(even_created[0])
    return builder, {"E": even_created[0], "O": odd_left, "T": sum(left, ())}


def direct_signatures(entrance):
    """Exact block parity support by the simultaneous disjoint old completions."""
    actual = []
    for signs in product((0, 1), repeat=3):
        found = True
        for choices in product((0, 1), repeat=3):
            old = tuple(x for sign, a in zip(signs, choices, strict=True) for x in (a, a ^ (1 ^ sign)))
            if entrance == "E":
                found &= sum(old) in (2, 4)
            else:
                found &= bool(sum(old) % 2)
        if found:
            actual.append(signs)
    return actual


def positive_blocks(history, issues, signatures):
    verified = []
    for select in product((0, 1), repeat=3):
        req = tuple(sorted((BACK.mask(g), False) for g, on in zip(issues, select, strict=True) if on))
        for paid, fresh in reversed(history.tape):
            req = BACK.pull(req, paid, fresh)
            if req is None:
                break
        allowed = BACK.at_seed(req)
        assert allowed == any(all(not on or b for on, b in zip(select, pattern, strict=True)) for pattern in signatures)
        verified.append((select, allowed))
    return verified


def act(history, descendants, pair, role):
    assert set(pair) <= descendants
    assert all(not part.intersection(descendants) or part <= descendants for part in history.parts)
    row = BACK.menu_price(history.parts, pair)
    global_named, global_origin = (Fraction(row[t]) for t in ("named", "origin"))
    assert bool(global_named) == history.query(pair)
    scale = Fraction(len(history.live), len(descendants))
    row.update(local_named=str(global_named * scale), local_origin=str(global_origin * scale),
               local_eligible=len(descendants), global_named=str(global_named), global_origin=str(global_origin),
               reader_role=role, inputs_alive=set(pair) <= history.live, issue=None,
               local_parts=sorted(len(part) for part in history.parts if part <= descendants))
    if global_named:
        fresh = frozenset(named_issue(history.first_new))
        row["issue"] = tuple(sorted(fresh))
        return history.extend(pair), descendants.difference(pair).union(fresh), row
    return history, descendants, row


def three_doubles(history, cohort, mode):
    descendants = frozenset(cohort)
    rows, fine = [], []
    for j in range(3):
        history, descendants, row = act(history, descendants, cohort[2*j:2*j+2], f"collect_{j+1}")
        assert row["issue"] is not None
        fine.append(row["issue"])
        rows.append(row)
    assert descendants.isdisjoint(cohort) and descendants in history.parts
    signatures = direct_signatures(mode)
    script = positive_blocks(history, fine, signatures)
    assert signatures == ([(0, 0, 1), (0, 1, 0), (1, 0, 0)] if mode == "E"
                          else [(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)])
    return history, descendants, fine, rows, signatures, script


def reader(history, descendants, issue, rank):
    first = history.first_new
    chosen = (issue[:2], issue[2:4], (issue[4], first), (issue[5], first + 6))
    rows = []
    for j, pair in enumerate(chosen, 1):
        assert set(pair) <= history.live
        history, descendants, row = act(history, descendants, pair, f"reader_{rank}_{j}")
        rows.append(row)
        if row["issue"] is None:
            break
    return history, descendants, rows


def all_rates(rows, entrance):
    scopes = ("local_named", "local_origin", "global_named", "global_origin")
    weights = {key: str(prod(Fraction(r[key]) for r in rows)) for key in scopes}
    weights["seed_named_consecutive"] = str(Fraction(entrance["named"]) * Fraction(weights["global_named"]))
    weights["seed_origin_consecutive"] = str(Fraction(entrance["origin"]) * Fraction(weights["global_origin"]))
    return weights


def complete(initial, groups, order, mode, prefix):
    history, descendants, cohorts, prep, signs, checks = three_doubles(initial, groups, mode)
    middle, rest, first = reader(history, descendants, cohorts[order[0]], 1)
    assert len(first) == 4 and all(row["issue"] for row in first)
    second_source_odd = middle.query(cohorts[order[1]])
    assert second_source_odd == (mode == "O")
    _, _, second = reader(middle, rest, cohorts[order[1]], 2)
    assert len(second) == 4 and all(row["issue"] for row in second[:3])
    assert bool(second[-1]["issue"]) == (mode == "O")
    rows = prep + first + second
    return dict(order=order, triple=[list(g) for g in cohorts], triple_signatures=signs,
                simultaneous_odd_queries=checks, three_doubles=prep, readers=first + second,
                last_pair_live=second[-1]["inputs_alive"], second_source_odd_after_first_reader=second_source_odd,
                through_triple=all_rates(prep, prefix),
                through_first_reader=all_rates(prep + first, prefix),
                through_both_prefixes=all_rates(rows[:-1], prefix),
                through_trial=all_rates(rows, prefix))


def compare(e, o, match):
    ledgers = [p["three_doubles"] + p["readers"] for p in (e, o)]
    rows = []
    for left, right in zip(*ledgers, strict=True):
        assert {match.get(n, n) for n in left["pair"]} == set(right["pair"])
        parts = sorted(sorted(match.get(n, n) for n in p) for p in left["parts"])
        same = parts == sorted(right["parts"])
        rows.append(dict(stage=left["reader_role"], same_menu_under_one_match=same,
                         same_named_price=left["global_named"] == right["global_named"],
                         same_physical_origin_price=left["global_origin"] == right["global_origin"]))
    return rows


def run(pilot, one):
    builder, targets = prepare(pilot)
    entrance_prices = products(builder.rows)
    opening = dict(step_count=len(builder.world.tape), **entrance_prices, charges=builder.rows,
                   parts=[sorted(p) for p in builder.world.parts], targets=targets)
    if pilot:
        return dict(opening=opening, local_signatures={label: direct_signatures(label) for label in ("E", "O")})
    match = dict(zip(targets["E"], targets["O"])) | dict(zip(targets["O"], targets["E"]))
    comparison = {}
    orders = ((0, 1),) if one else permutations(range(3), 2)
    for order in orders:
        e, o = (complete(builder.world, targets[k], order, k, entrance_prices) for k in ("E", "O"))
        assert e["readers"][-1]["pair"] == o["readers"][-1]["pair"]
        comparison[f"{order[0] + 1},{order[1] + 1}"] = dict(E=e, O=o, matched_prices=compare(e, o, match))
    return dict(opening=opening, outside_match=match, comparisons=comparison)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--one", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot, args.one), indent=2 if args.pilot else None))
