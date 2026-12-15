"""Check legal packed menus and a ready triple at a clean source."""

import argparse
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "MANY-VISITS-20261215-001/replay"))
from collective import preparation
from last import Diagram, PREFIX, checked, row, snapshot, watch_status
from replay import pair_weight
from retired_guard import check_actual_parts, issue
from threshold import packed_double


def add(rows, pair):
    payment = row(len(rows) + 1, pair)
    rows.append(payment)
    return payment.fresh


def ordinary(fulls):
    rows = [row(i, pair) for i, pair in enumerate(PREFIX[:6], 1)]
    opening = rows[-1].fresh
    live_four = opening[2:]
    bank = [add(rows, opening[:2])]
    while len(bank) < fulls:
        helper = bank.pop()
        bank.extend((add(rows, (live_four[0], helper[0])), add(rows, (live_four[1], helper[1]))))
        live_four = helper[2:]
    return rows, live_four, bank


def trace(d, rows):
    state = snapshot(d)
    for payment in rows:
        state = checked(d, state, payment, reverse=True)
    return state


def packed_case(size):
    fulls, tail = divmod(size, 6)
    if tail == 0:
        rows, bank = preparation(fulls - 3)
        names = tuple(name for group in bank for name in group)
    else:
        rows, four, bank = ordinary(fulls if tail == 4 else fulls - 1)
        if tail == 2:
            bank.append(add(rows, four[:2]))
            four = four[2:]
        names = four + tuple(name for group in bank for name in group)
    d = Diagram()
    state = trace(d, rows)
    check_actual_parts(d, *state)
    assert state[1].state.part_of(names[0]).names == frozenset(names)
    assert len(names) == size

    original_groups = defaultdict(list)
    for name in names:
        original_groups[issue(name)].append(name)
    eligible = []
    for supplier, alive in original_groups.items():
        if len(alive) < 3:
            continue
        old_uses = [int(issue(p.x) == supplier) + int(issue(p.y) == supplier) for p in rows]
        if 2 not in old_uses:
            eligible.extend(combinations(sorted(alive), 2))
    for pair in eligible:
        assert d.meet(state[0][0], pair)
    price = Fraction(len(eligible), comb(size, 2))
    assert price == packed_double(size)
    return {"active_size": size, "issue_populations": sorted(map(len, original_groups.values())),
            "eligible_first_doubles": [list(p) for p in eligible], "one_local_service_price": price,
            "tape": [(p.x, p.y) for p in rows], "whole_global_size": len(state[0][1])}


def ready_triple():
    rows, _, (a, b) = ordinary(2)
    u = add(rows, (a[0], b[0]))
    v = add(rows, (a[1], b[1]))
    w = add(rows, (a[2], u[0]))
    d = Diagram()
    pre = trace(d, rows)
    paying = frozenset(pre[1].state.part_of(a[3]).names)
    assert len(paying) == 28
    source_watch, target_watch = (a[4], u[1]), (b[4], u[1])
    source = row(len(rows) + 1, (a[3], b[2]))
    source_rival = row(len(rows) + 1, v[:2])
    actual = checked(d, pre, source, reverse=True)
    altered = checked(d, pre, source_rival, reverse=True)
    root_family = paying.difference((source.x, source.y)).union(source.fresh)
    local = actual[1].state.part_of(b[3]).names
    assert len(local) == 30 and len(root_family) == 32
    assert {len(part.names) for part in actual[1].state.parts if part.names <= root_family} == {2, 30}
    assert tuple(watch_status(d, x, source_watch) for x in (pre, actual, altered)) == (
        "offered", "refused", "offered"
    )
    pairs = [(x, y) for x in b[3:] for y in sorted(local.difference(b[3:]))]
    assert len(pairs) == 81 and all(d.meet(actual[0][0], pair) for pair in pairs)
    next_payment = row(len(rows) + 2, (b[3], w[0]))
    after = checked(d, actual, next_payment, reverse=True)
    after_alt = checked(d, altered, next_payment, reverse=True)
    assert [watch_status(d, s, target_watch) for s in (actual, after)] == ["offered", "refused"]
    assert [watch_status(d, s, target_watch) for s in (altered, after_alt)] == ["offered", "offered"]
    return {"prefix": [(p.x, p.y) for p in rows], "source": (source.x, source.y),
            "source_rival": (source_rival.x, source_rival.y), "source_watch": source_watch,
            "target": (next_payment.x, next_payment.y), "target_watch": target_watch,
            "whole_source_family": len(root_family), "main_size": len(local), "marked_triple": b[3:],
            "ready_cross_choices": len(pairs), "ready_cross_family_price": Fraction(2 * len(pairs), 32 * 29),
            "named_target_family_price": Fraction(2, 32 * 29),
            "named_target_global_price": pair_weight(actual[1].state, (next_payment.x, next_payment.y))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {"packed_menus": [packed_case(size) for size in ((28,) if args.pilot else (26, 28, 30))]}
    if not args.pilot:
        result["clean_source_and_next_triple"] = ready_triple()
    rendered = json.dumps(result, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
