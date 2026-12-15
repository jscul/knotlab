"""Exact role check for the three-row observation after a matched last use."""

import argparse
from fractions import Fraction
import json

from renew import literal_parts, next_issue, trace, witness
from paired import compact, issue_groups, pay


def after_one_use(diagram, fired, j_issue, later_issue):
    root, live = fired
    n = len(live)
    part = next(part for part in literal_parts(diagram, fired) if j_issue[0] in part)
    previous = set(j_issue)
    groups = issue_groups(live)
    receiving = {}
    for group in groups:
        if group[0] not in part or group[0] in previous:
            continue
        d, saved = compact(diagram, {"before": fired})
        after, status = pay(d, saved["before"], (j_issue[0], group[0]), later_issue)
        assert status == "paid"
        post_root, remaining = after
        target = len(later_issue) + sum(len(g) for g in issue_groups(remaining - set(later_issue))
                                       if d.meet(post_root, (later_issue[0], g[0])))
        receiving[target] = receiving.get(target, 0) + 6 * len(group)
    assert sum(receiving.values()) == 6 * (len(part) - 6)
    probability = sum(Fraction(60 * multiplicity, n * (n + 4) * (len(part) - 1) * (size - 1))
                      for size, multiplicity in receiving.items())
    return {"part_size": len(part), "named_l_counts_by_receiving_size": receiving, "P_l_single_then_d_double": probability}


def delta(size):
    return Fraction(36, (size - 1) * (size + 1) * (size + 3))


def check(last_partner, pilot=False):
    panel = witness("L", last_partner)
    rows = panel["rows"]
    t = panel["t"]
    d, saved, _, failure = trace(rows, {t})
    assert failure is None
    post = saved[t]
    n = len(post[1])
    main = len(max(literal_parts(d, post), key=len))
    j_issue, l_issue = next_issue(rows), next_issue(rows, 1)
    recorded = {}
    for side in ("L",) if pilot else ("L", "R"):
        checked = {}
        for size in (4, 5):
            group = next(g for g in panel["groups"][side] if len(g) == size)
            pair = panel["last_issue"][0], group[0]
            child, status = pay(d, post, pair, j_issue)
            assert status == "paid"
            info = after_one_use(d, child, j_issue, l_issue)
            assert info["part_size"] == main + (4 if side == "L" else 2)
            checked[size] = {"physical_j_pair": pair, **info}
        left, right = checked.values()
        gap = left["P_l_single_then_d_double"] - right["P_l_single_then_d_double"]
        expected = Fraction(60, (n + 4) * (n + 8)) * delta(left["part_size"])
        assert gap == expected
        recorded[side] = {"states": checked, "observed_gap": gap}
    return {"terminal_partner_size": last_partner, "roles": recorded,
            "three_row_U_minus_V": Fraction(720 * 4, n * (main - 1) * (n + 4) * (n + 8)) *
                                    (delta(main + 4) - delta(main + 2))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    print(json.dumps({size: check(size, args.pilot) for size in ((4,) if args.pilot else (4, 5, 6))},
                     default=str, separators=(",", ":")))
