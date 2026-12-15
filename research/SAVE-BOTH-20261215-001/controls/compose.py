"""Literal seed replay and exact odds for two successive fourth-single losses."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "PRICE-THE-STOCK-20261215-001/controls"))
from endogenous import ending_D
from four import ordinary_check, retire
from partners import compact, literal_parts, pay, trace
from paired import issue_groups
from prepare import Tape, opening, ordinary_stock
from use import modify


SETTINGS = {"CD": (20, 1, 0), "CL": (16, 1, 1), "DD": (20, 0, 0)}


def prepare():
    tape, even = opening()
    stock, _ = ordinary_stock(tape, even, 8)
    c1, c2, l1, l2, a1, b1, a2, b2 = stock
    helpers = []
    for a, b in ((a1, b1), (a2, b2)):
        for i in range(3):
            helpers.append(tape.pay("prepare_primary_triples", a[i], b[i]))
    third, rolling, *helpers = helpers
    outside = []
    for name in third[:3]:
        outside.append(rolling[1:])
        rolling = tape.pay("prepare_first_use_triple", name, rolling[0])
    helpers.extend((rolling, tape.pay("prepare_two_fives", l1[0], l2[0])))
    assert len(helpers) == 6
    outsider = outside[-1][-1]
    opening_ranks = []
    blocks = []
    for i, (a, b, c, l, he, hg) in enumerate(((a1, b1, c1, l1, helpers[0], helpers[1]),
                                              (a2, b2, c2, l2, helpers[2], helpers[3])), 1):
        e_issue = tape.pay(f"e{i}", a[3], c[0])
        e = len(tape.rows)
        d = tape.pay(f"u{i}", c[1], l[1])
        g_issue = tape.pay(f"g{i}", b[3], d[0])
        g = len(tape.rows)
        retire(tape, e_issue, he, f"e{i}_issue")
        retire(tape, g_issue, hg, f"g{i}_issue")
        opening_ranks.append({"e": e, "g": g, "e_watch": (a[4], outsider), "g_watch": (b[4], outsider)})
        blocks.append({"C": c[2:], "D": d[1:], "L": l[2:]})
    return tape, blocks, opening_ranks, third[3:], outside, helpers


def make(setting1, setting2):
    tape, blocks, opening_ranks, third, outside, helpers = prepare()
    entrance = len(tape.rows)
    before = tuple(dict(block) for block in blocks)
    tests = {}
    for ranks in opening_ranks:
        for r in ("e", "g"):
            tests[ranks[r]] = ranks[f"{r}_watch"]
    slot_counts = {}
    cand1, y_role1 = setting1
    cand2, y_role2 = setting2

    def take(block, role, tag):
        group = block[role]
        slot_counts[tag] = len(group)
        payer, *tail = group
        block[role] = tuple(tail)
        return payer

    issue_f1 = tape.pay("f1", third[0], take(blocks[0], cand1, "f1"))
    f1 = len(tape.rows)
    tests[f1] = (third[1], outside[-1][-1])
    tape.pay("y1", take(blocks[0], y_role1, "y1"), outside[0][0])
    retire(tape, issue_f1, helpers[4], "f1_issue")
    issue_f2 = tape.pay("t1=f2", take(blocks[0], cand1, "t1"), take(blocks[1], cand2, "f2"))
    f2 = len(tape.rows)
    tests[f2] = (blocks[0][cand1][0], outside[-1][-1])
    tape.pay("y2", take(blocks[1], y_role2, "y2"), outside[1][0])
    retire(tape, issue_f2, helpers[5], "f2_issue")
    tape.pay("t2", take(blocks[1], cand2, "t2"), outside[2][0])
    t2 = len(tape.rows)
    tests[t2] = (blocks[1][cand2][0], outside[-1][-1])
    assert slot_counts["t1"] == slot_counts["t2"] == 3
    assert len(blocks[0][cand1]) == len(blocks[1][cand2]) == 2
    assert slot_counts["f1"] * slot_counts["y1"] == SETTINGS[setting1][0]
    assert slot_counts["f2"] * slot_counts["y2"] == SETTINGS[setting2][0]

    opposite = []
    for block_index, f, candidate in ((0, f1, cand1), (1, f2, cand2)):
        other = "C" if candidate == "D" else "D"
        reserved = before[block_index][other][-1]
        assert all(reserved not in row.pair for row in tape.rows[f:])
        opposite.append((tape.rows[f - 1].pair[0], reserved))
    safe_pair = (helpers[0][-1], helpers[1][-1])
    assert not set(safe_pair) & {n for row in tape.rows[entrance:] for n in row.pair}
    selected_primary = tuple(ranks["e" if candidate == "C" else "g"]
                             for ranks, candidate in zip(opening_ranks, (cand1, cand2), strict=True))
    source_before_use = [(ranks[primary], use) for ranks, use in zip(opening_ranks, (f1, f2), strict=True)
                         for primary in ("e", "g")]
    for source, use in (*source_before_use, (f1, f2), (f2, t2)):
        spent = {n for row in tape.rows[source:use - 1] for n in row.pair}
        assert set(tape.rows[source - 1].issue) <= spent
    return dict(rows=tape.rows, tests=tests, entrance=entrance, ranks=(f1, f2, t2),
                before=before, after=tuple(blocks), opening_ranks=opening_ranks,
                selected_primary=selected_primary, opposite=tuple(opposite), safe_pair=safe_pair,
                slot_counts=slot_counts, clear_helper=outside[0][1])


def endpoint(d, saved, rank):
    checked = ordinary_check(d, saved, rank)
    parts = literal_parts(d, saved[rank])
    main = max(parts, key=len)
    by_issue = issue_groups(main)
    detached = sorted((sorted(part) for part in parts if part != main), key=lambda part: (len(part), part))
    return dict(checked, groups=by_issue, outside=detached, D=ending_D(checked))


def replay(panel, changes=None, *, many=True, extra=()):
    tests = panel["tests"]
    rows = [*modify(panel["rows"], changes or {}), *extra]
    rank = len(rows)
    checkpoints = {6, panel["entrance"], rank, *tests, *(r - 1 for r in tests)}
    d, saved, prices, failed = trace(rows, checkpoints)
    assert failed is None, (changes, failed)

    def watch(pair, step):
        root, live = saved[step]
        assert set(pair) <= live, (changes, pair, step)
        return d.meet(root, pair)

    watches = {r: [watch(pair, r - 1), watch(pair, r)] for r, pair in tests.items()}
    assert all(before for before, _ in watches.values()), (changes, watches)
    cut = endpoint(d, saved, rank) if many else None
    return {"changed": changes or {}, "watches": watches, "prices": prices,
            "endpoint": cut, "named_price": prod(row["price"] for row in prices)}


def rival_checks(panel):
    f1, f2, t2 = panel["ranks"]
    first, second = panel["opposite"]
    safe = panel["safe_pair"]
    rows = panel["rows"]
    keep_candidate1 = (safe[0], rows[f1 - 1].pair[1])
    keep_candidate2 = (safe[0], rows[f2 - 1].pair[1])
    earlier = {ranks[key]: ({f2 if i == 0 else t2} if panel["selected_primary"][i] == ranks[key] else set())
               for i, ranks in enumerate(panel["opening_ranks"]) for key in ("e", "g")}
    queries = {
        "opposite_f1": ({f1: first}, {f2}),
        "opposite_f2": ({f2: second}, {t2}),
        "opposite_both": ({f1: first, f2: second}, {f2, t2}),
        "keep_f1_candidate": ({f1: keep_candidate1}, {f1}),
        "keep_f2_candidate": ({f2: keep_candidate2}, {f2}),
        "safe_f1": ({f1: safe}, {f1, f2}),
        "safe_f2": ({f2: safe}, {f2, t2}),
    }
    queries.update({f"safe_primary_{r}": ({r: safe}, {r, *affected}) for r, affected in earlier.items()})
    results = {}
    for name, (changes, restored) in queries.items():
        result = replay(panel, changes, many=False)
        assert {r for r, outcome in result["watches"].items() if outcome[1]} == restored, (name, result["watches"])
        results[name] = result
    omitted = (*earlier, f1, f2)
    literal = {r: trace(rows, set(), omit=r)[-1] for r in omitted}
    assert all(detail["status"] == "missing" for detail in literal.values())
    return {"legal_rivals": results, "literal_omissions": literal}


def transport(start, finish, fixed_after):
    assert start["parity"] == finish["parity"]
    matching = {}
    for part_type in ("groups", "outside"):
        left = set(map(tuple, start[part_type]))
        right = set(map(tuple, finish[part_type]))
        identical = left & right
        for same in identical:
            matching.update(zip(same, same))
        unmatched_left = sorted(left - identical, key=lambda g: (len(g), g))
        unmatched_right = sorted(right - identical, key=lambda g: (len(g), g))
        for a, b in zip(unmatched_left, unmatched_right, strict=True):
            matching.update(zip(a, b, strict=True))
    assert len(set(matching)) == len(set(matching.values())) == sum(start["part_sizes"])
    assert all(k == v for k, v in matching.items() if k >= fixed_after)
    return {k: v for k, v in matching.items() if k != v}


def clear(panel, setting):
    tape = Tape(panel["rows"])
    helper = panel["clear_helper"]
    first_cut = len(tape.rows)
    for i, roles in enumerate(setting):
        assert roles[0] == "C"
        first = panel["after"][i]["D"]
        second = panel["after"][i]["L"]
        if roles == "CD":
            x, *second = second
        else:
            x, *first = first
        assert len(first) == 4 and len(second) == 3
        for turn, n in enumerate((x, first[0], first[1], second[0]), 1):
            helper = tape.pay(f"clear_{i + 1}_single_{turn}", n, helper)
            helper = helper[0]
        tape.pay(f"clear_{i + 1}_redeem_first_pair", *first[2:])
        tape.pay(f"clear_{i + 1}_redeem_second_pair", *second[1:])
    return tape.rows[first_cut:]


def literal_receivers(panel):
    """Check the ordinary contribution for all first-pair roles used by D."""
    rank = len(panel["rows"])
    d, states, _, failed = trace(panel["rows"], {rank})
    assert failed is None
    state = states[rank]
    main = max(literal_parts(d, state), key=len)
    groups_by_size = {}
    for group in issue_groups(main):
        groups_by_size.setdefault(len(group), []).append(group)
    representatives = []
    for size, groups in groups_by_size.items():
        representatives.append((groups[0][:2], 6 if size == 3 else len(main) + 4, (size,)))
        for other, others in groups_by_size.items():
            if other < size or (other == size and len(others) < 2):
                continue
            a, b = groups[0], others[1 if other == size else 0]
            expected = len(main) + 4 - 2 * ((size == 3) + (other == 3))
            representatives.append(((a[0], b[0]), expected, (size, other)))
    results = []
    fresh = tuple(range(9 + 6 * rank, 15 + 6 * rank))
    for pair, expected, role in representatives:
        worker, snap = compact(d, {"cut": state})
        after, status = pay(worker, snap["cut"], pair, fresh)
        assert status == "paid"
        holder = next(group for group in literal_parts(worker, after) if fresh[0] in group)
        assert set(fresh) <= holder and len(holder) == expected, (pair, role, len(holder), expected)
        results.append({"sizes": role, "paid": pair, "issue_part_size": len(holder)})
    return results


def run(pilot):
    if pilot:
        panel = make("CD", "CL")
        actual = replay(panel)
        first, _, _ = panel["ranks"]
        alternate = replay(panel, {first: panel["opposite"][0]}, many=False)
        return {"panel": {k: v for k, v in panel.items() if k != "rows"}, "actual": actual, "alternate": alternate}

    settings = {}
    reference = {}
    factor = None
    distribution = Counter()
    weighted_odds = Counter()
    for s1, s2 in product(SETTINGS, repeat=2):
        key = s1 + "_" + s2
        panel = make(s1, s2)
        actual = replay(panel)
        assert all(answer == [True, False] for answer in actual["watches"].values())
        prices = tuple(row["price"] for row in actual["prices"])
        assert factor is None or prices == factor
        factor = prices
        weight = 3 * prod(panel["slot_counts"].values())
        q = SETTINGS[s1][2] + SETTINGS[s2][2]
        i = SETTINGS[s1][1] + SETTINGS[s2][1]
        distribution[i, q] += weight
        weighted_odds[i] += weight * actual["endpoint"]["D"]
        reference.setdefault(q, actual["endpoint"])
        fixed_fresh_after = panel["rows"][panel["entrance"]].issue[0]
        mapping = transport(reference[q], actual["endpoint"], fixed_fresh_after)
        info = {k: v for k, v in panel.items() if k != "rows"}
        settings[key] = {"panel": info, "actual": actual, "old_name_transport": mapping,
                         "retained_slot_choices": weight, "early_count": i, "unequal_count": q}
    odds = {q: facts["D"] for q, facts in sorted(reference.items())}
    assert odds[0] < odds[1] < odds[2]
    assert sum(distribution.values()) == 3 ** 3 * 56 ** 2
    expectation = {i: weighted_odds[i] / sum(v for (e, _), v in distribution.items() if e == i) for i in (0, 1, 2)}
    rivals = {a + "_" + b: rival_checks(make(a, b)) for a, b in (("CD", "CL"), ("DD", "DD"))}

    clearance = {}
    common = None
    for a, b in product(("CD", "CL"), repeat=2):
        panel = make(a, b)
        extra = clear(panel, (a, b))
        actual = replay(panel, extra=extra)
        final = actual["endpoint"]
        final_prices = tuple(row["price"] for row in actual["prices"][-len(extra):])
        signature = (final, final_prices)
        assert common is None or signature == common, (a, b, final, common)
        common = signature
        closure = {n for block in panel["after"] for role in ("D", "L") for n in block[role]}
        assert closure <= set(n for row in extra for n in row.pair)
        fresh = panel["rows"][-1].issue
        assert any(set(fresh) <= set(group) for group in final["groups"])
        clearance[a + "_" + b] = {"prices": actual["prices"][-len(extra):], "endpoint": final}

    return {"actual_settings": settings, "assignments_by_early_and_unequal_count": {f"{i},{q}": v for (i, q), v in distribution.items()},
            "qualifying_seed_price": prod(factor) * sum(distribution.values()),
            "anonymous_D_by_unequal_count": odds, "anonymous_D_by_early_count": expectation,
            "rivals": rivals, "clearing": clearance,
            "literal_first_payment_roles_for_D": {s: literal_receivers(make(s, s)) for s in ("CD", "CL")}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.pilot), default=str, separators=(",", ":")))
