"""Fixed-rival controls with actual sibling competition at prepared releases."""

import argparse
import json
import sys
from fractions import Fraction
from itertools import combinations
from math import comb, prod
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001" / "code"))
sys.path.insert(0, str(RESEARCH / "PAY-THE-FAMILY-20261215-001" / "retire"))
from branch import advance, home, law, plan


def full_roster(parts):
    return frozenset(n for p in parts for n in p.names)


def offered(parts, watch):
    a, b = watch
    p = next((p for p in parts if a in p.varof), None)
    if not p or b not in full_roster(parts):
        return "missing"
    return "offered" if b in p.varof and law.meets(p, a, b) else "refused"


def replay(tape):
    parts = (law.seed_part(),)
    prices = []
    for rank, pair in enumerate(tape, 1):
        p = home(parts, pair[0])
        prices.append(Fraction(2, (8 + 4 * (rank - 1)) * (len(p.names) - 1)))
        parts = advance(parts, pair, rank)
    return parts, prod(prices)


def fork(m):
    tape = [(1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8)]

    def pay(pair):
        tape.append(tuple(pair))
        return law.six(len(tape))

    def doubles(issue):
        return [pay(issue[i:i + 2]) for i in (0, 2, 4)]

    host = doubles(law.six(len(tape)))
    for _ in range(m):
        b, c, f = doubles(host.pop(0))
        host.extend((c, f))
        l, r = pay(b[:2]), pay(b[2:4])
        pay((l[0], r[0]))
        pay((b[4], l[1]))
    u, v, g, *unspent = host
    arms = [(s[4:], pay(s[:2]), pay(s[2:4])) for s in unspent]
    return tape, (u[0], v[0]), g[:2], (arms[0][0][0], u[1]), arms, {"u": u[1:], "v": v[1:], "g": g}


def repeated_fork(m):
    tape, rivals, joins, watches, _ = plan(m)
    source = len(tape) - m
    arms = [(v[:2], v[2:8], v[8:]) for r, v in sorted(joins.items()) if r > source]
    _, r1 = tape[source - 1]
    family = {"restored_pair_watch": watches[source][0], "r2": r1 + 1, "q": rivals[source]}
    y1 = family["restored_pair_watch"]
    family["y"] = (y1, y1 + 1)
    return tape[:source - 1], tape[source - 1], rivals[source], watches[source], arms, family


def describe_draw(parts, pair, initial_family):
    part = home(parts, pair[0])
    assert set(part.names) <= initial_family and offered(parts, pair) == "offered"
    return Fraction(2, len(initial_family) * (len(part.names) - 1))


def fork_rows(groups, arms, w, fresh):
    u, v, g = (groups[key] for key in ("u", "v", "g"))
    _, sister_a, sister_b = arms[1]
    return (
        ("empty", (), "saved"),
        ("sister J", ((sister_a[0], sister_b[0]),), "saved"),
        ("sister J then subsequent draw", ((sister_a[0], sister_b[0]), sister_a[1:3]), "saved"),
        ("G surviving double", (g[2:4],), "saved"),
        ("G two disjoint doubles", (g[2:4], g[4:]), "saved"),
        ("G double then cross", (g[2:4], (g[4], fresh[0])), "saved"),
        ("G and W doubles", (g[2:4], w[:2]), "saved"),
        ("W and G doubles", (w[:2], g[2:4]), "saved"),
        ("G rival-spent name", ((g[0], g[2]),), "missing input"),
        ("late G rival-spent name", (g[2:4], (g[0], fresh[0])), "missing input"),
        ("U double then cross with own issue", (u[:2], (u[2], fresh[0])), "saved"),
        ("W double then cross with own issue", (w[:2], (w[2], fresh[0])), "saved"),
        ("one U and one V double", (u[:2], v[:2]), "saved"),
        ("U–V cross", ((u[0], v[0]),), "rival does not restore"),
        ("U–W cross", ((u[0], w[0]),), "rival does not restore"),
        ("U issue crosses V", (u[:2], (fresh[0], v[0])), "rival does not restore"),
    )


def repeat_rows(groups, arms, w, fresh):
    r2, q1, q2, y = groups["r2"], *groups["q"], groups["y"]
    _, sister_a, sister_b = arms[1]
    return (
        ("empty", (), "saved"),
        ("sister J", ((sister_a[0], sister_b[0]),), "saved"),
        ("sister J then subsequent draw", ((sister_a[0], sister_b[0]), sister_a[1:3]), "saved"),
        ("Y redemption", (y,), "saved"),
        ("Y redemption then its first double", (y, fresh[:2]), "saved"),
        ("Y redemption and outside double", (y, w[:2]), "saved"),
        ("W double then cross with Q4", (w[:2], (q2 + 1, w[2])), "saved"),
        ("Q4 double then cross with W", ((q2 + 1, q2 + 2), (q2 + 3, w[0])), "saved"),
        ("two Q4–W crosses", ((q2 + 1, w[0]), (q2 + 2, w[1])), "saved"),
        ("R2 cross", ((r2, w[0]),), "rival does not restore"),
        ("late R2 cross", (w[:2], (r2, w[2])), "rival does not restore"),
        ("Q rival-spent name", ((q1, w[0]),), "missing input"),
        ("late Q rival-spent name", (w[:2], (q2, w[2])), "missing input"),
    )


def target_rows(arm):
    t, a, b = arm
    return (((a[0], b[0]), (t[0], a[5])), ((t[0], a[0]), (t[1], b[0])))


def control(kind, m, pilot):
    setup = fork if kind == "armed" else repeated_fork
    rowset = fork_rows if kind == "armed" else repeat_rows
    tape, pair, rival_pair, source_watch, arms, groups = setup(m)
    before, seed_price = replay(tape)
    rank = len(tape) + 1
    source_group = home(before, pair[0])
    actual = advance(before, pair, rank)
    alternate = advance(before, rival_pair, rank)
    assert offered(before, source_watch) == offered(alternate, source_watch) == "offered"
    assert offered(actual, source_watch) == "refused"
    w = law.six(rank)
    names = set(source_group.names).difference(pair).union(w)
    sizes = sorted(len(p.names) for p in actual if set(p.names) <= names)
    expect = [6, *([14] * m), 16] if kind == "armed" else [2, *([14] * m), 54*m - 12]
    assert sizes == expect and sum(sizes) == len(names), (sizes, expect)
    for parts in arms:
        assert set(home(actual, parts[0][0]).names) == set(sum(parts, ()))
    prefix_controls = rowset(groups, arms, w, law.six(rank + 1))
    results = []
    for label, suffix, expected in prefix_controls[:2] if pilot else prefix_controls:
        act, alt = actual, alternate
        fam = names.copy()
        failure = None
        weights = []
        for j, payment in enumerate(suffix, rank + 1):
            weights.append(describe_draw(act, payment, fam))
            act = advance(act, payment, j)
            if alt is not None:
                status = offered(alt, payment)
                if status != "offered":
                    failure = (status, payment)
                    alt = None
                else:
                    alt = advance(alt, payment, j)
            fam.difference_update(payment)
            fam.update(law.six(j))
        target_data = []
        for target, watch in target_rows(arms[0]):
            after = advance(act, target, rank + len(suffix) + 1)
            assert offered(act, watch) == "offered" and offered(after, watch) == "refused"
            weight = prod(weights) * describe_draw(act, target, fam)
            statuses, limit = None, None
            try:
                if alt is not None and offered(alt, target) == "offered":
                    after_alt = advance(alt, target, rank + len(suffix) + 1)
                    statuses = tuple(offered(p, watch) for p in (alt, after_alt))
            except law.TooBig as error:
                limit = str(error)
            if limit:
                found = "unresolved by the word-block limit"
            else:
                found = ("saved" if statuses == ("offered", "offered") else
                         "missing input" if failure and failure[0] == "missing" else "rival does not restore")
                assert found == expected, (kind, label, target, statuses, failure, expected)
            target_data.append({"pay": target, "watch": watch, "rival_watch_before_after": statuses,
                                "verdict": found, "expected": expected, "block_limit_if_unresolved": limit,
                                "exact_price_of_this_order": weight})
        results.append({"prefix": label, "pairs": suffix, "rival_failure": failure, "targets": target_data})
    return {"kind": kind, "arms": m, "seed_payments": tape, "source": pair, "rival": rival_pair,
            "source_watch": source_watch, "source_rank": rank, "preparation_and_source_price":
            seed_price * Fraction(2, (8 + 4 * len(tape)) * (len(source_group.names) - 1)),
            "source_daughters": sizes, "controls": results}


def armed_six():
    """A different earlier rival preserves all six names and admits their odd slice."""
    tape, pair, old_rival, source_watch, _, groups = fork(2)
    before, _ = replay(tape)
    rank = len(tape) + 1
    u, g = groups["u"], groups["g"]
    new_rival = u[1:3]
    starts = [advance(before, p, rank) for p in (pair, old_rival, new_rival)]
    assert tuple(offered(p, source_watch) for p in starts) == ("refused", "offered", "offered")
    a, b = law.six(rank + 1), law.six(rank + 2)
    cases = (((g[:2], g[2:4], (a[0], b[0])), (g[4], a[5])),
             ((g[:2], g[2:4], (g[4], a[0])), (g[5], b[0])),
             ((g[:2], (g[2], a[0]), (g[3], b[0])), (g[4], a[1])))
    results = []
    for payments, watch in cases:
        verdicts = []
        for state in starts:
            status = ""
            for j, p in enumerate(payments, rank + 1):
                status = offered(state, p)
                if status != "offered":
                    break
                pre = state
                state = advance(state, p, j)
            verdicts.append(status if status != "offered" else [offered(pre, watch), offered(state, watch)])
        assert verdicts == [["offered", "refused"], "missing", ["offered", "offered"]], (payments, watch, verdicts)
        results.append({"payments": payments, "watch": watch, "actual_old_rival_new_rival": verdicts})
    v = 50
    return {"actual_source": pair, "failing_rival_for_these_six_tapes": old_rival, "rescuing_rival": new_rival,
            "source_watch": source_watch, "each_kind": results,
            "whole_family_mass_of_all_six_losses": Fraction(3072, 13*v*(v+4)*(v+8))}


def prices(kind, m):
    if kind == "armed":
        whole = 14 * m + 22
        other = 14 * (m - 1)
        start = (Fraction(other), Fraction(12, 5), Fraction(8, 3), Fraction(2))
        after = (other + 4, Fraction(56, 9), Fraction(122, 19), Fraction(130, 19))
        assert sum(start[2:]) == Fraction(14, 3)
    else:
        whole = 68 * m - 10
        c = 54 * m - 12

        def good_outside(n):
            return Fraction(2 * comb(n - 3, 2), n - 1)

        other = 14 * (m - 1)
        start = (Fraction(other), Fraction(2), good_outside(c))
        after = (other + 4, Fraction(6), good_outside(c + 4))
    pre = sum(start)
    two = sum(a * (pre - a + b) for a, b in zip(start, after, strict=True))
    target_mass = (Fraction(14, whole), Fraction(14 * pre, whole * (whole + 4)),
                   Fraction(14 * two, whole * (whole + 4) * (whole + 8)))
    first_arm_any = 1 - prod(1 - Fraction(14, whole + 4*j) for j in range(3))
    return {"kind": kind, "arms": m, "family_size": whole, "one_target_first_payment_rank_mass": target_mass,
            "all_targets_expected_count_by_rank": [m * Fraction(60, 91) * a for a in target_mass],
            "all_targets_expected_count": m * Fraction(60, 91) * sum(target_mass),
            "physical_all_first_arm_losses_expected_count": m * Fraction(60, 91) * first_arm_any}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    checks = [control(k, m, args.pilot) for k in ("armed", "repeat")
              for m in ((2,) if args.pilot else (2, 3))]
    weights = [prices(k, m) for k in ("armed", "repeat") for m in (2, 3, 16)]
    six = None if args.pilot else armed_six()
    report = {"physical_controls": checks, "weights": weights, "armed_six_with_different_rival": six}
    args.output.write_text(json.dumps(report, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
