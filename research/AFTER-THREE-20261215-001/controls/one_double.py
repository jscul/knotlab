"""A seed replay of the recovered ordinary table after one preparatory double."""

import json
from fractions import Fraction
from itertools import permutations
from math import comb

from partners import Payment, conjunction, literal_parts, parity, raw, trace
from paired import mixed
from prepare import opening, ordinary_stock


def names_with_double(m):
    total = 0
    for double, out in permutations(range(1, 5), 2):
        for a, b, c, y in permutations(range(m + 4), 4):
            if m + double - 1 not in (a, b, y):
                continue
            groups = {i: 6 for i in range(m)}
            weight = 1
            for rank in range(1, 6):
                if rank == double:
                    if groups.get(c) != 6:
                        break
                    weight *= comb(groups[c], 2)
                    groups[c] -= 2
                else:
                    partner = y if rank == out else b
                    if a not in groups or partner not in groups:
                        break
                    weight *= groups[a] * groups[partner]
                    groups[a] -= 1
                    groups[partner] -= 1
                groups[m + rank - 1] = 6
            else:
                assert sorted(groups.values()) == [2, 3, 4, 5, *(6,) * (m + 1)]
                total += weight
    return total


def age_probability(intact, extra):
    from common import run as crosses
    counts = crosses(5, 4, intact)["endpoint_tapes"]
    u4, u5, v4, v5 = (counts[k] for k in ("U:4", "U:5", "V:4", "V:5"))
    # A fourth-rank split leaves two fewer competitors for the fifth row.
    r = Fraction(39, 37)
    early_u = r * u4 / (r * u4 + u5 + extra)
    early_v = r * v4 / (r * v4 + v5)
    length = 10 if intact else 5
    h = Fraction(sum(comb(length, i) * comb(length, 8 - i) for i in range(4, 9) if i <= length and 8-i <= length),
                 comb(2 * length, 8))
    return Fraction(1, 2) + (h - Fraction(1, 2)) * (early_u - early_v)


def run():
    tape, even = opening()
    (a, b, c, other), pairs = ordinary_stock(tape, even, 4)
    opening_rank = len(tape.rows)
    w = tape.pay("C_double", *c[:2])
    after_double = len(tape.rows)
    first = tape.pay("use_W", a[0], w[0])
    after_w = len(tape.rows)
    crossed = [tape.pay("A_cross_B", a[i + 1], b[i]) for i in range(3)]
    e = len(tape.rows)
    tape.pay("B_fourth", b[3], c[2])
    f = len(tape.rows)
    checks = {6, opening_rank, after_double, after_w, e - 1, e, f}
    d, saved, prices, failure = trace(tape.rows, checks)
    assert failure is None
    e_watch = a[4], b[4]
    f_watch = b[4], other[2]
    for rank, watch in ((e, e_watch), (f, f_watch)):
        assert d.meet(saved[rank - 1][0], watch) and not d.meet(saved[rank][0], watch)

    # Since the other factors are unchanged by these rows, project to the tested main.
    def main_table(r):
        state = saved[r]
        main = max(literal_parts(d, state), key=len)
        return main, d.exists(d.negate(state[0]), state[1] - main)

    core, projected = main_table(after_double)
    guard = d.negate(conjunction(d, (d.negate(mixed(d, c[2:])), d.negate(parity(d, w, 0)))))
    totals = [p for p in (0, 1) if conjunction(d, (guard, raw(d, core, (a, b, other, w), p))) == projected]
    assert len(totals) == 1
    assert all(raw(d, core, (a, b, c[2:], other, w), p) != projected for p in (0, 1))
    for rank, groups in ((after_w, (a[1:], b, c[2:], other, w[1:], first)),
                         (e, (b[3:], c[2:], other, w[1:], first, *crossed))):
        core, projected = main_table(rank)
        assert any(raw(d, core, groups, p) == projected for p in (0, 1))

    rival = [Payment(row.tag, (w[2], other[0]), row.issue) if i == e else row
             for i, row in enumerate(tape.rows, 1)]
    r, saved, rival_prices, failure = trace(rival, checks)
    assert failure is None
    assert all(r.meet(saved[j][0], watch) for i, watch in ((e, e_watch), (f, f_watch)) for j in (i - 1, i))
    return {"e": e, "f": f, "C_double": after_double, "first_single_W": after_w,
            "early_watch": e_watch, "last_watch": f_watch, "ordinary_U_groups": sorted(map(len, groups)),
            "actual": prices, "rival": rival_prices, "starting_opposite_pairs": pairs}


if __name__ == "__main__":
    result = run()
    counts = {m: names_with_double(m) for m in range(2, 6)}
    assert counts == {m: 101088000 * comb(m, 2) + 303264000 * comb(m, 3) for m in counts}
    result["extra_tape_counts"] = counts
    result["full_ages_before_and_after_spending"] = [age_probability(flag, counts[4]) for flag in (False, True)]
    print(json.dumps(result, default=str, separators=(",", ":")))
