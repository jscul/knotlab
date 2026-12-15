"""Literal checks of two recurring full loss types and their family prices."""

import argparse
from fractions import Fraction
import json
from math import prod
from pathlib import Path

from turns import add, ranks
from last import (A, B, PREFIX, T, Diagram, checked, pay, row, snapshot, watch_status, word_filter)
from fresh import odds_at_fixed_exterior, verify_factor
from replay import factor, pair_weight
from retired_guard import parity_tests


def plan(kind, number, exterior_wait):
    tape, watches, shapes, links, cycles, releases = [], {}, {}, [], [], {}
    if kind == "J":
        for index, pair in enumerate(PREFIX[:-1], 1):
            add(tape, f"seed_{index}", pair)
        t, a, b = T, A, B
    else:
        for index, pair in enumerate(PREFIX[:6], 1):
            s = add(tape, f"seed_{index}", pair)
        a, b = add(tape, "seed_A", s[:2]), add(tape, "seed_B", s[2:4])
        t = s[4:]

    def loss(label, t, a, b):
        shapes[label] = (t, a, b)
        if kind == "J":
            watches[label] = (t[0], a[2])
            return add(tape, label, (a[0], b[0]))
        watches[label] = (t[1], b[0])
        releases[label] = (b, {2, 4})
        return add(tape, label, (t[0], a[0]))

    w = loss(kind + "0", t, a, b)
    outside_pair = T if kind == "J" else a[1:3]
    for i in range(number):
        source, target = f"{kind}{i}", f"{kind}{i + 1}"
        if kind == "J":
            h, f = f"h{i}", f"f{i}"
            steps = (f"P{i}", f"Q{i}", h, f"U{i}", f, f"A{i}", f"B{i}", target)
            p = add(tape, steps[0], (a[1], w[0]))
            if exterior_wait and i == 1:
                add(tape, "outside", outside_pair)
            q = add(tape, steps[1], (a[2], w[1]))
            add(tape, h, (a[3], b[1]))
            watches[h] = (a[4], b[2])
            u = add(tape, steps[3], b[2:4])
            add(tape, f, (b[4], p[0]))
            watches[f] = (u[0], p[1])
            releases[h], releases[f] = (a[4:], {1}), (u, {2, 4})
            links.extend(((source, h, (b[4], b[5]), 3), (h, f, w[2:4], 2), (f, target, q[:2], 3)))
        else:
            steps = (f"A{i}", f"B{i}", target)
            u = b
            links.append((source, target, a[:2], 3))
        a = add(tape, steps[-3], u[:2])
        if kind == "g" and exterior_wait and i == 1:
            add(tape, "outside", outside_pair)
        b = add(tape, steps[-2], u[2:4])
        t = u[4:]
        w = loss(target, t, a, b)
        cycles.append((source, steps))
    return tape, watches, shapes, links, cycles, releases


def checked_type(diagram, stage, layout, paid, kind):
    t, a, b = layout
    names = (*t, *a, *b)
    assert stage[1].state.part_of(paid[0]).names == set(names)
    assert paid == ((a[0], b[0]) if kind == "J" else (t[0], a[0]))
    even, _ = parity_tests(diagram, sorted(names))
    _, a_odd = parity_tests(diagram, a)
    _, b_odd = parity_tests(diagram, b)
    missing = diagram.and_(even, diagram.negate(diagram.and_(a_odd, b_odd)))
    for group in (a, b):
        missing = diagram.and_(missing, word_filter(diagram, group, {1, 2, 3, 4, 5}))
    verify_factor(diagram, stage[0], names, missing)
    return dict(zip(range(1, 15), names, strict=True))


def run(kind, number, exterior_wait):
    tape, watches, shapes, tests, cycles, releases = plan(kind, number, exterior_wait)
    index = ranks(tape)
    d = Diagram()
    stage = snapshot(d)
    entries, mappings, acting_parts = {}, {}, {}
    states = [stage]
    for rank, (label, payment) in enumerate(tape, 1):
        pre = stage
        pair = payment.x, payment.y
        part = frozenset(pre[1].state.part_of(payment.x).names)
        acting_parts[label] = part
        if label in shapes:
            mappings[label] = checked_type(d, pre, shapes[label], pair, kind)
        stage = checked(d, pre, payment)
        observed = tuple(watch_status(d, s, watches[label]) for s in (pre, stage)) if label in watches else None
        if observed:
            assert observed == ("offered", "refused"), (label, observed)
        if label in releases:
            marks, weights = releases[label]
            factor(d, stage[0], marks, weights)
            assert stage[1].state.part_of(marks[0]).names == set(marks)
        states.append(stage)
        entries[label] = {
            "rank": rank, "pair": pair, "issue": payment.fresh, "size": len(part), "whole": len(pre[0][1]),
            "watch": watches.get(label), "actual_watch_before_after": observed,
            "global_price": pair_weight(pre[1].state, pair),
        }

    rows = []
    for source, target, rival, expected_gap in tests:
        start, stop = index[source], index[target]
        pre_source = states[start - 1]
        alternate = checked(d, pre_source, row(start, rival), reverse=True)
        own = tuple(watch_status(d, s, watches[source]) for s in (pre_source, alternate))
        assert own == ("offered", "offered"), (source, target, own)
        if kind == "g":
            assert odds_at_fixed_exterior(d, alternate[0], releases[source][0])
        family = acting_parts[source].difference(entries[source]["pair"]).union(entries[source]["issue"])
        paid, other = [], []
        for label, payment in tape[start:stop]:
            old = alternate
            alternate, failure = pay(d, old, payment, reverse=True)
            assert failure is None, (source, target, label, failure)
            if payment.x in family:
                assert payment.y in family
                paid.append((label, len(family), entries[label]["size"]))
                family = family.difference((payment.x, payment.y)).union(payment.fresh)
            else:
                assert payment.y not in family
                other.append(label)
        restored = tuple(watch_status(d, s, watches[target]) for s in (old, alternate))
        assert restored == ("offered", "offered"), (source, target, restored)
        largest = max(entries[source]["size"], *(size for _, _, size in paid))
        assert len(paid) == expected_gap and largest <= (30 if kind == "J" else 14)
        rows.append({"source": source, "target": target, "rival": rival,
                     "source_watch_on_rival_before_after": own, "target_watch_on_rival_before_after": restored,
                     "family_gap": len(paid), "family_services_and_sizes": paid, "other_actual_rows": other,
                     "largest_acting_size_including_source": largest})

    prices = []
    for source, steps in cycles:
        sizes = [entries[name]["size"] for name in steps]
        assert sizes == ([16, 20, 24, 26, 30, 6, 10, 14] if kind == "J" else [6, 10, 14])
        weights = [Fraction(2, (18 + 4 * j) * (size - 1)) for j, size in enumerate(sizes)]
        actual_rows = [step for step in entries.values()
                       if index[source] < step["rank"] <= index[steps[-1]]]
        prices.append({"start": source, "end": steps[-1], "family_row_prices": weights,
                       "whole_family_price": prod(weights),
                       "global_price": prod(step["global_price"] for step in actual_rows)})

    pooled = 15 * 6 * 24 * prices[0]["whole_family_price"] if kind == "g" else None
    if kind == "g":
        assert pooled == Fraction(16, 5577)
    return {"kind": kind, "exterior_wait": exterior_wait, "ledger": entries,
            "full_prebirth_type_slot_maps": mappings, "links": rows, "cycle_prices": prices,
            "pooled_three_payment_price": pooled, "global_price_from_seed": prod(e["global_price"] for e in entries.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    evidence = [run(kind, 1 if args.pilot else 2, wait)
                for kind in ("J", "g") for wait in ((False,) if args.pilot else (False, True))]
    rendered = json.dumps(evidence, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
