"""Primitive old-only replays of the guarded 39/43 openings."""

import argparse
from fractions import Fraction
from itertools import chain
import json
from math import factorial, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "SAVE-BOTH-20261215-001/controls"))
from compose import issue_groups
from guard import clear, data_at, make
from guard_order import Names, physical_trace
from paired import compact, conjunction, either, mixed, parity, pay, rename


def open_site(choice, reverse_age=False):
    panel = make(choice, (0,), reverse_age=reverse_age)
    extra, marked, ranks = clear(panel)
    rank = ranks[0]
    rows = [*panel["rows"], *extra[:1]]
    d, saved, prices, failure, names = physical_trace(panel, rows, {6, rank})
    assert failure is None
    structure = data_at(d, saved, rank, marked[rank], names)
    return d, saved[rank], structure, prices


def pairing(groups, raw=None, extra_internal=False):
    """One or two internal pairs per stock, then match all other slots across."""
    groups = sorted(map(tuple, groups), key=lambda g: (len(g), g))
    extra_group = next((g for g in groups if len(g) == 4), None) if extra_internal else None
    assert not extra_internal or extra_group is not None
    inside, references, tail = [], {}, []
    for group in groups:
        second = int(group == extra_group)
        doubles = [tuple(group[i:i + 2]) for i in range(0, 2 + 2 * second, 2)]
        inside.extend(doubles)
        references[group] = tuple(doubles)
        tail.append(list(group[2 + 2 * second:]))
    cross = []
    if raw is not None:
        group = max(tail, key=len)
        cross.append((raw, group.pop()))
    while any(tail):
        tail.sort(key=len, reverse=True)
        assert len(tail) >= 2 and tail[1], tail
        cross.append((tail[0].pop(), tail[1].pop()))
    return [*inside, *cross], references


def plan(cut, mode):
    guard, = cut["guarded"]
    x, z = guard["raw"]
    bank_groups, private_groups = cut["ordinary_bank"], guard["private"]
    families = []
    domains = []
    if mode == "erase":
        both, clauses = pairing([*bank_groups, *private_groups])
        twins = (x, z)
        main = [twins, *both]
        domains.append(("bank", main, [*clauses.values(), (twins,)], cut["parity"] ^ (len(main) % 2)))
        families.append(main)
    else:
        private, clauses = pairing(private_groups, raw=x, extra_internal=mode == "impure")
        bank, larger = pairing(bank_groups, raw=z, extra_internal=mode == "equal_sizes")
        private_p = 1 ^ guard["phase"] ^ (len(private) % 2)
        main_p = cut["parity"] ^ ((len(private) + len(bank)) % 2)
        domains.extend((("private", private, list(clauses.values()), private_p),
                        ("bank", bank, list(larger.values()), main_p ^ private_p)))
        # Activate the two matched raw slots early on this named legal order.
        raw_draws = [item for item in (*private, *bank) if x in item or z in item]
        rest = [item for item in (*private, *bank) if item not in raw_draws]
        families.append([*raw_draws, *rest])
    for names in cut["outside"]:
        groups = issue_groups(names)
        size = len(names)
        if size == 24:
            draws, clauses = pairing(groups)
            domains.append(("seed_exterior", draws, list(clauses.values()), 1 ^ (len(draws) % 2)))
        elif size == 6:
            draws = [tuple(names[i:i + 2]) for i in range(0, 6, 2)]
            domains.append(("even_six", draws, [tuple(draws)], 1))
        else:
            assert size == 2
            draws = [tuple(names)]
            domains.append(("opposite_pair", draws, [tuple(draws)], 0))
        families.append(draws)
    return families, domains


def coordinate_change(d, opening, domains, ordered, first_fresh):
    root, live = opening
    issue_at = {pair: tuple(range(first_fresh + 6 * j, first_fresh + 6 * (j + 1)))
                for j, pair in enumerate(ordered)}
    assert len({n for pair in ordered for n in pair}) == 2 * len(ordered) == len(live)
    assert {n for pair in ordered for n in pair} == live
    addresses = []
    for _, pairs, clauses, _ in domains:
        physical = {n for pair in pairs for n in pair}
        associated = {n for clause in clauses for pair in clause for n in pair}
        # Keep each paid issue imposing an old constraint beside the old slots
        # of that physical issue. New free variables follow inside their region.
        for group in issue_groups(physical):
            addresses.extend(group)
            touched = [p for clause in clauses for p in clause if set(p) <= set(group)]
            addresses.extend(n for pair in touched for n in issue_at[pair])
        for pair in pairs:
            if not set(pair) <= associated:
                addresses.extend(issue_at[pair])
    # A retained raw pair's two slots can belong to different eventual domains,
    # but every paid pair and every variable has one owning region.
    assert len(set(addresses)) == len(addresses) == len(live) + 6 * len(ordered)
    names = Names({"sites": (None,)}, ())
    names.order = {n: i for i, n in enumerate(addresses, 1)}
    names.back = {i: n for n, i in names.order.items()}
    transported = rename(d, root, names.order), frozenset(names.encode(live))
    new, held = compact(d, {"current": transported})
    return new, held["current"], names, issue_at


def missing_count(size, phase):
    return (62 ** size + (-1) ** phase * (-2) ** size) // 2


def exact_end(d, state, names, issue_at, domains):
    factors = [mixed(d, names.encode(issue)) for issue in issue_at.values()]
    expected_parts = []
    pure_sizes = {}
    cages = {}
    for label, pairs, clauses, phase in domains:
        born = {n for pair in pairs for n in issue_at[pair]}
        factors.append(parity(d, names.encode(born), phase))
        pinned = set()
        for clause in clauses:
            residues = [parity(d, names.encode(issue_at[pair]), 0) for pair in clause]
            if len(clause) == 1:
                body = frozenset(issue_at[clause[0]])
                pinned.update(body)
                expected_parts.append(body)
            alternative = 0
            for residue in residues:
                alternative = either(d, alternative, residue)
            factors.append(alternative)
        free = frozenset(born - pinned)
        if free:
            expected_parts.append(free)
            pure = all(len(clause) == 1 for clause in clauses)
            if pure:
                pure_sizes[label] = (len(free) // 6, phase)
            if label in {"private", "bank", "seed_exterior"}:
                cages[label] = {"names": sorted(free), "size": len(free), "phase": phase,
                                "pure": pure, "issue_sets": issue_groups(free),
                                "nonsingleton_clauses": [[issue_at[p] for p in clause] for clause in clauses if len(clause) > 1]}
    assert conjunction(d, factors) == d.negate(state[0])
    actual_parts = names.parts(d, state)
    assert set(actual_parts) == set(expected_parts)
    census = []
    for part in actual_parts:
        if len(part) != 78:
            continue
        groups = issue_groups(part)
        projected = d.exists(d.negate(state[0]), state[1] - set(names.encode(part)))
        direct = [conjunction(d, [parity(d, names.encode(part), p), *(mixed(d, names.encode(g)) for g in groups)])
                  for p in (0, 1)]
        checked = [p for p, candidate in enumerate(direct) if candidate == projected]
        census.append({"names": sorted(part), "pure": bool(checked), "phase_if_pure": checked})
    if "private" in cages:
        private = cages["private"]
        size = private["size"] // 6
        weight = missing_count(size, private["phase"])
        if private["nonsingleton_clauses"]:
            only, = private["nonsingleton_clauses"]
            assert len(only) == 2
            weight -= 32 ** 2 * missing_count(size - 2, private["phase"])
        private["missing_word_count"] = weight
        assert private["pure"] or weight < min(missing_count(size, p) for p in (0, 1))
    return {"part_sizes": sorted(map(len, actual_parts)), "pure_regions": pure_sizes,
            "completed_regions": cages, "size_78": census, "observed_pure_78": any(x["pure"] for x in census)}


def literal_turnover(d, opening, domains, ordered, first_fresh, total_at_opening):
    d, snapshot, names, issue_at = coordinate_change(d, opening, domains, ordered, first_fresh)
    ledger = []
    for index, pair in enumerate(ordered):
        before = snapshot
        out = issue_at[pair]
        snapshot, status = pay(d, before, names.encode(pair), names.encode(out))
        assert status == "paid", (index, pair, status)
        distinct = issue_groups(names.decode(before[1]))
        size = sum(len(group) for group in distinct
                   if pair[0] in group or d.meet(before[0], names.encode((pair[0], group[0]))))
        population = total_at_opening + 4 * index
        ledger.append({"index": index + 1, "paid": pair, "received": out, "full_population": population,
                       "paying_size": size, "price": Fraction(2, population * (size - 1))})
        if len(d.nodes) > 50000:
            d, held = compact(d, {"current": snapshot})
            snapshot = held["current"]
    final = exact_end(d, snapshot, names, issue_at, domains)
    return final, ledger


def evaluate(choice, mode, reverse_main=False):
    d, initial, cut, seed_prices = open_site(choice)
    families, domains = plan(cut, mode)
    if reverse_main:
        families[0].reverse()
    all_draws = list(chain.from_iterable(families))
    baseline = seed_prices[-1]["fresh"][-1] + 1
    start_n = len(initial[1])
    assert (start_n, baseline, len(all_draws)) == (228, 339, 114)
    end, ledger = literal_turnover(d, initial, domains, all_draws, baseline, start_n)
    price = prod(row["price"] for row in ledger)
    shuffles = factorial(len(all_draws)) // prod(factorial(len(family)) for family in families)
    return {"cut": cut, "end": end, "full_ledger": ledger, "named_price_conditional_on_opening": price,
            "external_interleavings_at_fixed_within_family_orders": shuffles,
            "all_those_interleavings_price_given_opening": price * shuffles,
            "named_opening_price": prod(x["price"] for x in seed_prices),
            "named_opening_ledger": seed_prices}


def run(pilot):
    choices = [("0", "pure", False)] if pilot else [("0", "pure", False), ("0", "pure", True),
                                                      ("1", "pure", False), ("1", "impure", False),
                                                      ("0", "erase", False), ("1", "erase", False)]
    results = {}
    for choice, mode, reverse in choices:
        actual = evaluate(choice, mode, reverse)
        assert actual["end"]["observed_pure_78"] == (choice == "0" and mode == "pure")
        if mode == "impure":
            row, = actual["end"]["size_78"]
            assert not row["pure"]
        name = choice + "_" + mode + ("_reversed" if reverse else "")
        results[name] = actual
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--equal-sizes", action="store_true")
    args = parser.parse_args()
    if args.equal_sizes:
        panel = evaluate("0", "equal_sizes")
        short = json.loads(Path(__file__).with_name("results.json").read_text())["1_impure"]
        assert panel["end"]["part_sizes"] == short["end"]["part_sizes"]
        assert panel["end"]["observed_pure_78"] and not short["end"]["observed_pure_78"]
        result = {"long_with_bank_double": panel, "matched_short_reference": "results.json#1_impure"}
    else:
        result = run(args.pilot)
    print(json.dumps(result, default=str, separators=(",", ":")))
