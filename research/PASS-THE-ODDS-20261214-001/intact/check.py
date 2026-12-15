"""Physical six-payment replay, including the unchanged older intact six."""

import argparse
from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement
import json
from math import comb, prod
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "SELF-ORGANIZE-20261214-001/referee-R1"))
from literal_histories import Diagram, SEED


def six(first):
    return tuple(range(first, first + 6))


def member(x):
    return 0 if x <= 8 else 1 + (x - 9) // 6


def offers(d, root, pair):
    return d.meet(root, tuple(pair))


def menu(d, root, live):
    groups = defaultdict(list)
    for x in sorted(live):
        groups[member(x)].append(x)
    out = {}
    for a, b in combinations_with_replacement(groups, 2):
        g, h = groups[a], groups[b]
        if a == b and len(g) < 2:
            continue
        pair = (g[0], g[1] if a == b else h[0])
        if offers(d, root, pair):
            out[a, b] = comb(len(g), 2) if a == b else len(g) * len(h)
    return groups, out


def degree(d, root, live, x):
    grouped = defaultdict(list)
    for y in sorted(set(live) - {x}):
        grouped[member(y)].append(y)
    return sum(len(g) for g in grouped.values() if offers(d, root, (x, g[0])))


def step(d, root, live, pair, fresh, family):
    assert set(pair) <= live and not live.intersection(fresh) and offers(d, root, pair)
    n = len(live)
    da, db = (degree(d, root, live, x) for x in pair)
    assert da == db
    p = (Fraction(1, da) + Fraction(1, db)) / n
    out = d.exists(d.and_(root, d.primitive(tuple(pair) + fresh)), set(pair))
    assert out not in (0, 1)
    item = {"pair": pair, "new": fresh, "eligible": n, "serving_part": da + 1,
            "price": str(p), "family_on_service": str(p * n / len(family)) if family else None}
    return out, live.difference(pair).union(fresh), item


def weight_table(d, group, q):
    @cache
    def build(i, count):
        if i == len(group):
            return int(0 < count < len(group) and count % 2 == q)
        return d.node(group[i], build(i + 1, count), build(i + 1, count + 1))
    return build(0, 0)


def pin(d, root, setting):
    @cache
    def visit(k):
        if k < 2:
            return k
        x, lo, hi = d.nodes[k]
        if x in setting:
            return visit(hi if setting[x] else lo)
        return d.node(x, visit(lo), visit(hi))
    return visit(root)


def start(d, kind):
    root, live = d.primitive(SEED), set(SEED)
    prelude = []
    seed_moves = [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)]
    for n, pair in enumerate(seed_moves if kind == "grown_even" else seed_moves[:1]):
        group = six(9 + 6 * n)
        root, live, receipt = step(d, root, live, pair, group, None)
        prelude.append(receipt)
    if kind in ("fixed_even", "fixed_odd"):
        q = int(kind == "fixed_odd")
        # Exterior of the reachable two-six cut. An odd exterior sets q=0.
        setting = {x: x in ((3, 4) if q else (3,)) for x in range(3, 9)}
        root = pin(d, root, setting)
        live = set(group)
        assert d.negate(root) == weight_table(d, group, q)
    return root, live, group, prelude


def issue_reading(d, root, live, group):
    missing = d.negate(root)
    outside = live - set(group)
    local = d.exists(missing, outside) if outside else missing
    parities = []
    mixed = d.negate(d.and_(d.negate(weight_table(d, group, 0)), d.negate(weight_table(d, group, 1))))
    assert not d.and_(local, d.negate(mixed))
    for q in (0, 1):
        sector = weight_table(d, group, q)
        supported = d.and_(local, sector)
        if supported:
            assert supported == sector
            parities.append(q)
    independent = d.and_(local, d.exists(missing, set(group))) == missing
    return {"parities": parities, "independent": independent}


def other_payers(d, root, live, fresh, common, watch, issue):
    choices = defaultdict(list)
    for x in sorted(live - set(fresh) - {common} - set(watch)):
        choices[member(x)].append(x)
    records = []
    for roster in choices.values():
        pair = (common, roster[0])
        if not offers(d, root, pair):
            records.append({"names": roster, "result": "refused"})
            continue
        old = live - set(pair)
        _, before = menu(d, root, old)
        after, _, _ = step(d, root, live, pair, issue, None)
        _, after_menu = menu(d, after, old)
        records.append({"names": roster, "result": "offered",
                        "watch_after": offers(d, after, watch),
                        "old_meetings_lost": sum(n for k, n in before.items() if k not in after_menu)})
    return records


def round_(d, root, live, source, family, route, audit=False):
    u, b, f, v, g, x = (six(source[0] + 6 * k) for k in range(1, 7))
    watch = (source[4], u[3])
    rows, alternatives = [], []
    entry = issue_reading(d, root, live, source)
    plan = [(source[:2], u), (u[:2], b), ((u[2], b[0]), f), (source[2:4], v),
            (((v[0] if route == "actual" else f[0]), b[1]), g), (source[4:6], x)]
    for j, (pair, fresh) in enumerate(plan):
        if j == 4:
            old = live.difference(pair) if route != "omit" else set(live)
            _, before = menu(d, root, old)
            assert offers(d, root, watch)
            if audit:
                alternatives = other_payers(d, root, live, v, b[1], watch, g)
        if j != 4 or route != "omit":
            root, live, receipt = step(d, root, live, pair, fresh, family)
            rows.append(receipt)
            family = family.difference(pair).union(fresh)
        if j == 4:
            _, after = menu(d, root, old)
            assert set(after) <= set(before)
            losses = sum(count for k, count in before.items() if k not in after)
            kept = offers(d, root, watch)
            if route != "actual":
                assert kept and losses == 0
            else:
                assert kept == (1 in entry["parities"])
    out = issue_reading(d, root, live, x)
    assert out["parities"] == ([0] if route == "actual" and entry["parities"] == [0] else [0, 1])
    assert set(source).isdisjoint(live)
    return root, live, x, family, {
        "choice": route, "input": source, "entry": entry, "output": x, "output_reading": out,
        "older_substitutes_preserving_the_watch_inputs": alternatives,
        "watch": watch, "watch_before": True, "watch_after": kept, "old_meetings_lost": losses,
        "payments": rows, "product_of_full_weights": str(prod(Fraction(r["price"]) for r in rows)),
        "product_of_family_weights": str(prod(Fraction(r["family_on_service"]) for r in rows))}


def simulate(kind, routes):
    d = Diagram()
    root, live, s, prelude = start(d, kind)
    family, records = set(s), []
    for i, route in enumerate(routes):
        audit = i == 0 and route == "actual" and kind in ("grown_even", "fixed_even", "fixed_odd")
        root, live, s, family, record = round_(d, root, live, s, family, route, audit)
        records.append(record)
    return {"source": kind, "routes": routes, "prelude": prelude, "rounds": records}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pilot", action="store_true")
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    cases = [("fixed_even", ("actual",))]
    if not args.pilot:
        cases += [(kind, (route,)) for kind in ("fixed_even", "fixed_odd", "open_grown")
                  for route in ("actual", "rival") if not (kind == "fixed_even" and route == "actual")]
        cases += [("grown_even", (route, "actual")) for route in ("actual", "rival", "omit")]
    result = [simulate(kind, routes) for kind, routes in cases]
    if not args.pilot:
        table = {(r["source"], r["routes"][0]): r["rounds"] for r in result}
        first, second = table["grown_even", "actual"]
        assert first["entry"] == second["entry"] == {"parities": [0], "independent": True}
        assert first["old_meetings_lost"] == second["old_meetings_lost"] == 36
        assert first["product_of_full_weights"] == "1/16514059161600"
        assert all(table["grown_even", option][1]["watch_after"] for option in ("rival", "omit"))
        older = first["older_substitutes_preserving_the_watch_inputs"]
        offered = [r for r in older if r["result"] == "offered"]
        assert sum(len(r["names"]) for r in offered) == 13 and all(r["watch_after"] for r in offered)
        assert sum(len(r["names"]) for r in offered if r["old_meetings_lost"] == 84) == 1
        assert sum(len(r["names"]) for r in offered if r["old_meetings_lost"] == 0) == 12
    data = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
