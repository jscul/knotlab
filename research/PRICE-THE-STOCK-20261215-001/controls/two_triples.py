"""Literal same-part control with unequal group rosters and equal arm sizes."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement, product
import json
from math import comb

from endogenous import retire
from paired import either, issue_groups, mixed
from partners import Payment, compact, conjunction, literal_parts, parity, pay, trace
from prepare import Tape


def make(spent):
    tape = Tape()
    a = tape.pay("left_double", 1, 2)
    b = tape.pay("left_branch", 3, a[0])
    c = tape.pay("right_double", 4, 5)
    d = tape.pay("right_branch", 6, c[0])
    groups, sources, primary_issue = {}, {}, {}
    for label, first, second in (("L", a, b), ("R", c, d)):
        f, g, h = [tape.pay(f"{label}_arm_cross_{i}", first[i], second[i - 1]) for i in (1, 2, 3)]
        sources[label] = len(tape.rows)
        primary_issue[label] = h
        k = tape.pay(f"{label}_first_ordinary_cross", f[0], g[0])
        if label == "L":
            q = tape.pay("L_second_ordinary_cross", f[1], g[1])
            groups[label] = [second[3:], f[2:], g[2:], h, k, q]
        else:
            q = tape.pay("R_second_ordinary_cross", f[1], k[0])
            groups[label] = [second[3:], f[2:], g[1:], h, k[1:], q]
        if spent:
            retire(tape, h, q, f"{label}_primary")
            rolling = q
            remainders = []
            for row in tape.rows[-5:-1]:
                remainders.append(rolling[1:])
                rolling = row.issue
            groups[label] = [group for group in groups[label] if group not in (h, q)] + [*remainders, rolling]
    return tape, groups, sources, primary_issue, ((a[4], a[5]), (c[4], c[5]))


def arm_check(d, state, groups, pairs, spent):
    allowed, live = state
    arm_signs = {label: {bit: parity(d, frozenset(n for g in arm for n in g), bit) for bit in (0, 1)}
                 for label, arm in groups.items()}
    core = 0
    for q, r, s, t in product((0, 1), repeat=4):
        if ((q + r == s + t) if spent else (q + r + s + t == 2)):
            test = conjunction(d, (arm_signs["L"][q], arm_signs["R"][r],
                                   parity(d, (7,), s), parity(d, (8,), t)))
            core = either(d, core, test)
    old_groups = [*groups["L"], *groups["R"]]
    occupied = frozenset((7, 8, *(n for g in (*old_groups, *pairs) for n in g)))
    released = [g for g in issue_groups(live) if not set(g) & occupied]
    assert len(released) == (2 if spent else 0) and all(len(g) == 6 for g in released)
    missing = conjunction(d, (core, *(mixed(d, g) for g in old_groups), *(parity(d, g, 1) for g in pairs),
                              *(conjunction(d, (mixed(d, g), parity(d, g, 0))) for g in released)))
    assert missing == d.negate(allowed)
    return [*released]


def next_issue(rows, offset=0):
    first = rows[-1].issue[-1] + 1 + 6 * offset
    return tuple(range(first, first + 6))


def receipt_law(diagram, state, fresh, previous):
    root, live = state
    n = len(live)
    owners = {name: part for part in literal_parts(diagram, state) for name in part}
    groups = issue_groups(live)
    counts = Counter()
    p_first = Fraction()
    odds = Fraction()
    chained = Fraction()
    for one, two in combinations_with_replacement(groups, 2):
        if owners[one[0]] != owners[two[0]] or one == two and len(one) < 2:
            continue
        pair = one[:2] if one == two else (one[0], two[0])
        weight = comb(len(one), 2) if one == two else len(one) * len(two)
        d, copy = compact(diagram, {"opening": (root, live)})
        child, status = pay(d, copy["opening"], pair, fresh)
        assert status == "paid"
        paid_size = len(owners[one[0]])
        root_after, remaining = child
        receiver = len(fresh) + sum(len(g) for g in issue_groups(remaining - set(fresh)) if d.meet(root_after, (fresh[0], g[0])))
        counts[paid_size, receiver] += weight
        price = Fraction(2 * weight, n * (paid_size - 1))
        p_first += price
        contribution = price * Fraction(30, (n + 4) * (receiver - 1))
        odds += contribution
        if sum(p in previous for p in pair) == 1:
            chained += contribution
    assert p_first == 1
    return odds, chained, sorted((*k, v) for k, v in counts.items())


def roles(groups):
    for label, arm in groups.items():
        other_label = "R" if label == "L" else "L"
        for area, entries in (("same", arm[1:]), ("opposite", groups[other_label][1:])):
            by_size = defaultdict(list)
            for g in entries:
                by_size[len(g)].append(g)
            for size, cluster in sorted(by_size.items()):
                yield label, area, size, (arm[0][0], cluster[0][0]), 3 * size * len(cluster)
        yield label, "raw", 1, (arm[0][0], 7), 6
    yield "both", "two_triples", 3, (groups["L"][0][0], groups["R"][0][0]), 9


def causal_check(tape, groups, sources, pairs, pair, label, spent):
    if label == "both":
        return {side: causal_check(tape, groups, sources, pairs, pair, side, spent) for side in "LR"}
    old_t = pairs[0 if label == "L" else 1]
    b = groups[label][0]
    source = sources[label]
    next_live = b[1]
    outsiders = [n for group in groups[label][1:] if not set(group) & set(pair) for n in group]
    # The first two issues of the three arm crosses are full at the source. Their
    # final slots can be kept out of the scheduled later payments and watch.
    f, g = (tape.rows[i - 1].issue for i in (source - 2, source - 1))
    safe = tuple(next(n for n in reversed(group) if n not in pair) for group in (f, g))
    z = next(n for n in outsiders if n not in safe)
    source_watch = old_t[0], next_live
    target_watch = next_live, z
    other_label = "R" if label == "L" else "L"
    cross_arm_watch = next_live, groups[other_label][-1][-1]
    full = [*tape.rows, Payment("pooled_fourth", pair, next_issue(tape.rows))]
    target = len(full)
    watched_ranks = {source - 1, source, target - 1, target}
    answers = {}
    for setting, alternative in (("actual", None), ("source_rival", safe)):
        rows = [Payment(row.tag, alternative, row.issue) if index == source and alternative else row
                for index, row in enumerate(full, 1)]
        d, saved, prices, failure = trace(rows, watched_ranks)
        assert failure is None, failure
        values = [[d.meet(saved[j][0], watch) for j in (r - 1, r)]
                  for r, watch in ((source, source_watch), (target, target_watch))]
        assert values == [[True, setting == "source_rival"]] * 2, (pair, label, safe, target_watch, values)
        answers[setting] = dict(watches=values, source=prices[source - 1], target=prices[-1])
        if set(pair) & {7, 8}:
            raw_watches = [d.meet(saved[j][0], cross_arm_watch) for j in (target - 1, target)]
            assert raw_watches == [True, False]
            answers[setting]["cross_arm_watch"] = [cross_arm_watch, raw_watches]
    return {"source_watch": source_watch, "target_watch": target_watch, "rival_pair": safe, **answers}


def run(spent=False, pilot=False):
    tape, groups, sources, primary_issue, pairs = make(spent)
    rank = len(tape.rows)
    d, states, prices, fail = trace(tape.rows, {rank})
    assert fail is None
    state = states[rank]
    e6_outside = arm_check(d, state, groups, pairs, spent)
    roster = len(state[1])
    sizes = sorted(map(len, literal_parts(d, state)))
    c = max(sizes)
    assert sorted(sizes) == ([2, 2, 6, 6, 88] if spent else [2, 2, 60])
    first_price = Fraction(2, roster * (c - 1))
    issue = next_issue(tape.rows)
    term_counts = Counter()
    one_double_totals, D_totals, chained_totals = (defaultdict(Fraction) for _ in range(3))
    by_arm_receiver = defaultdict(Counter)
    record = []
    read_roles = list(roles(groups))
    for label, kind, size, pair, multiplicity in (read_roles[:1] if pilot else read_roles):
        possible, status = pay(d, state, pair, issue)
        assert status == "paid"
        parts = literal_parts(d, possible)
        receiving = next(p for p in parts if issue[0] in p)
        expected = {"same": c + 2, "opposite": c, "raw": (c - 2) // 2 + 3, "two_triples": c - 2}[kind]
        assert len(receiving) == expected
        by_arm_receiver[label][len(receiving)] += multiplicity
        exact_D, chained, subsequent = receipt_law(d, possible, next_issue(tape.rows, 1), issue)
        immediate = Fraction(30, (roster + 4) * (len(receiving) - 1))
        one_double_totals[label] += multiplicity * immediate
        D_totals[label] += multiplicity * exact_D
        chained_totals[label] += multiplicity * chained
        term_counts[label] += multiplicity
        saved = {"arm": label, "partner_position": kind, "partner_group_size": size, "pair": pair,
                 "multiplicity": multiplicity, "part_sizes_after_f": sorted(map(len, parts)),
                 "f_receipt_part": len(receiving), "P_next_double_in_f_issue": immediate, "P_D_after_f": exact_D,
                 "P_D_star_after_f": chained,
                 "D_first_draw_counts_by_size_and_receiver": subsequent}
        if kind in ("same", "raw", "two_triples") or size == 4:
            saved["causal_check"] = causal_check(tape, groups, sources, pairs, pair, label, spent)
        record.append(saved)
        if len(d.nodes) > 70000:
            d, fresh = compact(d, {"before": state})
            state = fresh["before"]

    output = {"spent": spent, "opening_rank": rank, "opening_part_sizes": sizes,
              "arm_groups": groups, "primary_ranks": sources, "two_primary_issues": primary_issue,
              "detached_sixes": e6_outside, "opening_rows": prices, "f_roles": record,
              "f_price": first_price, "f_counts_by_arm_and_receiver": by_arm_receiver}
    if pilot:
        return output
    assert term_counts == {"L": 3 * (c - 6), "R": 3 * (c - 6), "both": 9}
    assert by_arm_receiver["L"] == by_arm_receiver["R"]
    assert one_double_totals["L"] == one_double_totals["R"]
    D_difference = (D_totals["L"] - D_totals["R"]) / term_counts["L"]
    assert D_difference == (Fraction(-1720012289, 63879188547915468) if spent else Fraction(-2866657, 15303293986266))
    chained_difference = (chained_totals["L"] - chained_totals["R"]) / term_counts["L"]
    expected_chained = Fraction(-60 * 216 * 4, (roster + 4) * (roster + 8) * (c - 6) * (c - 1) * (c + 1) * (c + 3) * (c + 5))
    assert chained_difference == expected_chained
    return {**output, "all_legal_f": sum(comb(s, 2) for s in sizes),
            "P_exactly_one_triple_side": {label: first_price * term_counts[label] for label in "LR"},
            "P_both_triples": first_price * term_counts["both"], "P_within_triple_doubles": 6 * first_price,
            "P_D_given_f_role": {label: value / term_counts[label] for label, value in D_totals.items()},
            "P_D_L_minus_R_given_single_triple": D_difference,
            "P_D_star_L_minus_R_given_single_triple": chained_difference,
            "P_next_double_equal_both_sides": one_double_totals["L"] / term_counts["L"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    results = {"primary_issues_intact": run(pilot=args.pilot)}
    if not args.pilot:
        results["both_primary_issues_spent"] = run(spent=True)
    print(json.dumps(results, default=str, separators=(",", ":")))
