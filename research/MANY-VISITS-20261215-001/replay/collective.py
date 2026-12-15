"""Literal and native control for collectively expiring independent rivals."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import prod
from pathlib import Path

from last import Diagram, checked, pay, row, snapshot, watch_status, word_filter, pair_weight
from fresh import verify_factor
from retired_guard import native_lost


SEED_PAIRS = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))


def add(tape, pair):
    payment = row(len(tape) + 1, pair)
    tape.append(payment)
    return payment.fresh


def doubles(tape, group):
    return tuple(add(tape, group[i:i + 2]) for i in (0, 2, 4))


def preparation(m):
    tape = []
    for pair in SEED_PAIRS:
        seed_issue = add(tape, pair)
    assert seed_issue == tuple(range(39, 45))
    host = list(doubles(tape, seed_issue))
    for _ in range(m):
        old = host.pop(0)
        b, c, f = doubles(tape, old)
        i, j = add(tape, b[:2]), add(tape, b[2:4])
        add(tape, (i[0], j[0]))
        add(tape, (b[4], i[1]))
        host.extend((c, f))
    return tape, host


def one_odd(diagram, snap, host):
    support_complement = 1
    for odd in range(len(host)):
        sector = 1
        for index, group in enumerate(host):
            exact = word_filter(diagram, group, {1, 3, 5} if index == odd else {2, 4})
            sector = diagram.and_(sector, exact)
        support_complement = diagram.and_(support_complement, diagram.negate(sector))
    names = tuple(name for group in host for name in group)
    assert snap[1].state.part_of(names[0]).names == frozenset(names)
    verify_factor(diagram, snap[0], names, diagram.negate(support_complement))


def make_tape(prefix, host, tested):
    tape = list(prefix)
    u, v, s, *g = host
    add(tape, (u[0], v[0]))
    for supplier in (u, v):
        first = add(tape, supplier[1:3])
        add(tape, supplier[3:5])
        add(tape, (supplier[5], first[0]))
    a, b, l = doubles(tape, s)
    for index in tested:
        doubles(tape, g[index])
    add(tape, (a[0], b[0]))
    return tape, (s[0], u[5]), (l[0], a[1])


def trace(diagram, stage, tape, watch):
    sizes, prices = [], []
    seen = None
    for payment in tape:
        before = stage
        pair = (payment.x, payment.y)
        stage, failure = pay(diagram, stage, payment)
        if failure:
            return {"stop": (payment.fresh[0], pair, failure), "target": None}
        sizes.append(len(before[1].state.part_of(payment.x).names))
        prices.append(pair_weight(before[1].state, pair))
        seen = tuple(watch_status(diagram, item, watch) for item in (before, stage))
    return {"stop": None, "target": seen, "part_sizes": sizes, "prices": prices}


def rival_test(diagram, before, source, rival, suffix, source_watch, target_watch):
    payment = row((source.fresh[0] - 3) // 6, rival)
    switched = checked(diagram, before, payment, reverse=True)
    early = tuple(watch_status(diagram, snap, source_watch) for snap in (before, switched))
    return {"rival": rival, "source_watch": early,
            **trace(diagram, switched, suffix, target_watch)}


def verify(m, tested):
    d = Diagram()
    prefix, host = preparation(m)
    snap = snapshot(d)
    prices = []
    for payment in prefix:
        prices.append(pair_weight(snap[1].state, (payment.x, payment.y)))
        snap = checked(d, snap, payment, reverse=True)
    one_odd(d, snap, host)

    tape, source_watch, target_watch = make_tape(prefix, host, tested)
    source, *suffix = tape[len(prefix):]
    actual = checked(d, snap, source, reverse=True)
    own = tuple(watch_status(d, item, source_watch) for item in (snap, actual))
    assert own == ("offered", "refused")
    for original in host[2:]:
        assert actual[1].state.part_of(original[0]).names == frozenset(original)
    report_actual = trace(d, actual, suffix, target_watch)
    assert report_actual["stop"] is None and report_actual["target"] == ("offered", "refused")
    expected = [16, 20, 24, 22, 26, 30, 6, 10, 14] + [6, 10, 14] * len(tested) + [18]
    assert report_actual["part_sizes"] == expected
    after_preparations = actual
    for payment in suffix[:9]:
        next_stage = checked(d, after_preparations, payment)
        if payment in suffix[6:9]:
            assert not native_lost(after_preparations[1], next_stage[1], payment)
        after_preparations = next_stage

    actual_paid = (source.x, source.y)
    host_names = sorted(name for group in host for name in group)
    required = {name for payment in suffix for name in (payment.x, payment.y)}.intersection(host_names)
    tagged = {name: index for index, group in enumerate(host) for name in group}
    missing_examples = {}
    possible_classes = defaultdict(list)
    for candidate in combinations(host_names, 2):
        if candidate == tuple(sorted(actual_paid)):
            continue
        role = tuple(sorted(tagged[name] for name in candidate))
        absent = sorted(required.intersection(candidate))
        if absent:
            missing_examples.setdefault(role, (candidate, absent))
        else:
            possible_classes[role].append(candidate)
    passed = Counter()
    controls = {}
    for role, candidates in sorted(possible_classes.items()):
        result = rival_test(d, snap, source, candidates[0], suffix, source_watch, target_watch)
        saved = result["target"] == ("offered", "offered")
        assert saved == (role[0] == role[1] and role[0] >= 3), (role, result)
        if saved:
            assert result["source_watch"] == ("offered", "offered")
        status = "strong saved" if saved else "refused payment" if result["stop"] else "watch lost again"
        passed[status] += len(candidates)
        controls[str(role)] = {"multiplicity": len(candidates), **result}
    missing_controls = {}
    for index in range(len(host)):
        if (index, index) not in missing_examples:
            continue
        candidate, absent = missing_examples[index, index]
        found = rival_test(d, snap, source, candidate, suffix, source_watch, target_watch)
        assert found["stop"] is not None, found
        missing_controls[index] = {"required_later": absent, **found}
    assert passed["strong saved"] == 15 * (m - len(tested))
    total = len(host_names) * (len(host_names) - 1) // 2 - 1
    result = {
        "m": m, "tested_outside_groups": tested, "host": host, "same_actual_source": actual_paid,
        "named_ledger": [((payment.x, payment.y), payment.fresh) for payment in tape],
        "source_rank": len(prefix) + 1, "source_watch": source_watch, "target_watch": target_watch,
        "all_source_rivals": total, "rivals_spending_required_inputs": total - sum(passed.values()),
        "all_remaining_outcomes": passed, "exact_rival_classes": controls,
        "physical_missing_input_controls": missing_controls,
        "whole_actual_named_price": prod(prices + [pair_weight(snap[1].state, actual_paid)] + report_actual["prices"]),
        "actual_after_source": report_actual,
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    work = [(1, ())] if args.pilot else [(m, subset) for m in (1, 2)
                                           for size in range(m + 1) for subset in combinations(range(m), size)]
    payload = [verify(m, subset) for m, subset in work]
    rendered = json.dumps(payload, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
