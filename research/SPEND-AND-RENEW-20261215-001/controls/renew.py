"""Literal spent-source chain on the two previously checked ordinary arms."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "PRICE-THE-STOCK-20261215-001/controls"))
from two_triples import Payment, Tape, conjunction, either, literal_parts, make, mixed, next_issue, parity, receipt_law, trace
from partners import raw


def entrance(reverse):
    tape, groups, sources, _, pairs = make(True)
    if not reverse:
        return tape, groups, sources, pairs
    rows = tape.rows
    assert len(rows) == 24
    changed = Tape(rows[:4])
    names = {}
    new_sources = {}
    for row in (*rows[14:], *rows[4:14]):
        issue = changed.pay(row.tag, *(names.get(n, n) for n in row.pair))
        names.update(zip(row.issue, issue, strict=True))
        for side in ("L", "R"):
            if row.tag == f"{side}_arm_cross_3":
                new_sources[side] = len(changed.rows)
    renamed = {side: [tuple(names.get(n, n) for n in group) for group in cohorts] for side, cohorts in groups.items()}
    return changed, renamed, new_sources, pairs


def replenish(tape, groups, side):
    # The first retirement issue had its single on a loss-free retirement row.
    five = next(row.issue[1:] for row in tape.rows if row.tag == f"{side}_primary_single_1")
    six = next(row.issue for row in tape.rows if row.tag == f"{side}_primary_single_4")
    fours = []
    for j in (1, 2):
        new = tape.pay(f"{side}_prepare_four_{j}", five[0], six[0])
        groups.remove(five)
        groups.remove(six)
        fours.append(five[1:])
        groups.extend((five[1:], six[1:], new))
        five, six = six[1:], new
    return tuple(fours)


def retire(tape, issue, groups, tag):
    helper = next(g for g in groups if len(g) == 6)
    groups.remove(helper)
    indices = []
    for i, name in enumerate(issue[:4], 1):
        new = tape.pay(f"retire_{tag}_{i}", name, helper[0])
        groups.append(helper[1:])
        helper = new
        indices.append(len(tape.rows))
    groups.append(helper)
    release = tape.pay(f"redeem_{tag}", *issue[4:])
    return release, (*indices, len(tape.rows))


def spare_pair(groups, future_rows, watched):
    blocked = {n for row in future_rows for n in row.pair} | set(watched)
    spare = [next((n for n in reversed(g) if n not in blocked), None) for g in groups if len(g) >= 4]
    spare = [n for n in spare if n is not None]
    assert len(spare) >= 2
    return tuple(spare[:2])


def witness(side, last_size, cross=False, reverse=False):
    tape, groups, old_sources, old_pairs = entrance(reverse)
    alternate_side = "R" if side == "L" else "L"
    toward = alternate_side if cross else side
    fours = {arm: replenish(tape, groups[arm], arm) for arm in "LR"}
    c, d = fours[toward]
    b = groups[side][0]
    before_f = len(tape.rows)
    opening_groups = {arm: tuple(g) for arm, g in groups.items()}
    old_odd_pairs = [*old_pairs]
    if cross:
        old_odd_pairs.append((7, 8))
    base_sixes = [r.issue for r in tape.rows if r.tag.endswith("primary_redeem")]
    assert len(base_sixes) == 2

    f_issue = tape.pay("f", b[0], c[0])
    f = len(tape.rows)
    groups[side].remove(b)
    groups[toward].remove(c)
    groups[toward].append(c[1:])
    old_odd_pairs.append(b[1:])
    f_even, f_retired = retire(tape, f_issue, groups[toward], "f")
    before_g = tuple(groups[toward])

    g_issue = tape.pay("g", c[1], d[0])
    g = len(tape.rows)
    groups[toward].remove(c[1:])
    groups[toward].remove(d)
    groups[toward].append(d[1:])
    old_odd_pairs.append(c[2:])
    g_even, g_retired = retire(tape, g_issue, groups[toward], "g")

    partner = next(q for q in groups[toward] if len(q) == last_size)
    t_issue = tape.pay("t", d[1], partner[0])
    t = len(tape.rows)
    groups[toward].remove(d[1:])
    groups[toward].remove(partner)
    groups[toward].extend((partner[1:], t_issue))
    old_odd_pairs.append(d[2:])

    affected = {n for row in tape.rows[before_f:] for n in row.pair}

    def outsider(arm, targets):
        return next(n for group in opening_groups[arm][1:] if group not in targets for n in group if n not in affected)

    watches = {f: (b[1], outsider(side, (c, d, partner))), g: (c[2], outsider(toward, (c, d, partner))),
               t: (d[2], outsider(toward, (c, d, partner)))}
    for arm, pair in zip("LR", old_pairs):
        watches[old_sources[arm]] = (pair[0], opening_groups[arm][0][1])
    all_watch_names = tuple(n for pair in watches.values() for n in pair)
    alternatives = {f: spare_pair([q for q in opening_groups[toward] if q not in (b, c, d, partner)],
                                  tape.rows[f:], all_watch_names),
                    g: spare_pair([q for q in before_g if q not in (c[1:], d, partner)], tape.rows[g:], all_watch_names)}
    for arm in "LR":
        r = old_sources[arm]
        early_helpers = (tape.rows[r - 3].issue, tape.rows[r - 2].issue)
        alternatives[r] = spare_pair(early_helpers, tape.rows[r:], all_watch_names)
    return {"rows": tape.rows, "groups": groups, "opening_groups": opening_groups, "opening_rank": before_f,
            "crossed": cross, "f": f, "g": g, "t": t, "retired": (f_retired, g_retired),
            "source_ages": old_sources, "selected_source": old_sources[side], "watches": watches,
            "alternatives": alternatives, "last_issue": t_issue, "even_sixes": [*base_sixes, f_even, g_even],
            "opposed_pairs": old_odd_pairs, "last_partner": partner}


def certify(d, state, panel):
    arms = panel["groups"]
    counts = {side: (sum(map(len, groups)), 3 * sum(len(g) == 3 for g in groups)) for side, groups in arms.items()}
    pairs = panel["opposed_pairs"]
    sixes = panel["even_sixes"]
    outer = conjunction(d, [*(parity(d, g, 1) for g in pairs), *(raw(d, g, [g], 0) for g in sixes)])
    root, live = state
    missing = d.negate(root)
    all_groups = [*arms["L"], *arms["R"]]
    ordinary = set().union(*[set(g) for g in all_groups])
    if panel["crossed"]:
        assert any(d.and_(outer, raw(d, ordinary, all_groups, val)) == missing for val in (0, 1))
        selected = counts["L"][0] + counts["R"][0]
    else:
        sides = {side: {value: parity(d, set().union(*[set(g) for g in gs]), value) for value in (0, 1)}
                 for side, gs in arms.items()}
        table = 0
        for a, b, x, y in product((0, 1), repeat=4):
            if a + b == x + y:
                table = either(d, table, conjunction(d, [sides["L"][a], sides["R"][b], parity(d, (7,), x), parity(d, (8,), y)]))
        assert conjunction(d, [table, outer, *(mixed(d, g) for g in all_groups)]) == missing
        selected = counts["L"][0] + counts["R"][0] + 2
    assert ordinary | set().union(*[set(g) for g in (*pairs, *sixes)]) | (set() if panel["crossed"] else {7, 8}) == live

    sizes = sorted(map(len, literal_parts(d, state)))
    assert sizes == sorted([selected, *([2] * len(pairs)), *([6] * len(sixes))])
    if panel["crossed"]:
        k = counts["L"][1] + counts["R"][1]
        received = same_side_pairs(selected, k, selected)
    else:
        a, j = counts["L"]
        b, k = counts["R"]
        received = same_side_pairs(a, j, selected) + same_side_pairs(b, k, selected)
        received += [(selected + 2, (a - j) * (b - k)), (selected, j * (b - k) + k * (a - j)),
                     (selected - 2, j * k), (a + 5, 2 * (a - j)), (a + 3, 2 * j),
                     (b + 5, 2 * (b - k)), (b + 3, 2 * k), (6, 1)]
    assert sum(n for _, n in received) == comb(selected, 2)
    reciprocal = sum(Fraction(n, (selected - 1) * (c - 1)) for c, n in received)
    reciprocal += Fraction(len(pairs), 5) + Fraction(len(sixes), 3)
    n = len(live)
    q = Fraction(60, n * (n + 4)) * reciprocal
    return {"part_sizes": sizes, "main_size": selected, "groups": {s: sorted(map(len, gs)) for s, gs in arms.items()},
            "ordinary_draw_then_issue_double": q, "last_issue_next_double": Fraction(30, n * (selected - 1))}


def same_side_pairs(a, k, part):
    return [(6, k), (part, k * (k - 3) // 2), (part + 2, k * (a - k)), (part + 4, comb(a - k, 2))]


def replay(panel, altered=None, omit=None):
    f, g, t = (panel[k] for k in "fgt")
    ranks = {panel["opening_rank"], *panel["watches"], *(j - 1 for j in panel["watches"])}
    rows = [Payment(row.tag, panel["alternatives"][j], row.issue) if j == altered else row
            for j, row in enumerate(panel["rows"], 1)]
    d, saved, prices, failure = trace(rows, ranks, omit)
    if omit is not None:
        return failure
    assert failure is None, (altered, failure)
    selected = panel["selected_source"]
    for source, target in ((selected, f), (f, g), (g, t)):
        issue = set(rows[source - 1].issue)
        paid = [name for row in rows[source:target - 1] for name in row.pair if name in issue]
        assert sorted(paid) == sorted(issue)
        assert not issue & saved[target - 1][1]

    observed = {}
    for birth, watch in panel["watches"].items():
        assert all(set(watch) <= saved[r][1] for r in (birth - 1, birth))
        value = [d.meet(saved[r][0], watch) for r in (birth - 1, birth)]
        expected = birth == altered or (altered, birth) in {(selected, f), (f, g), (g, t)}
        assert value == [True, expected], (altered, birth, watch, value)
        observed[birth] = value
    if altered is None:
        final = certify(d, saved[t], panel)
    else:
        final = {"part_sizes": sorted(map(len, literal_parts(d, saved[t])))}
    return {"altered": altered, "watches": observed, "end": final, "prices": prices}


def qualification(panels):
    answers = {}
    for side, reps in panels.items():
        h, whole = ((4, 2) if side == "L" else (3, 1))
        final_slots = {4: 4 * (h - 2), 5: 5 * (4 + 8 if side == "L" else 6 + 8), 6: 6 * whole}
        common = (3 * 4 * h) * (3 * 4 * (h - 1)) * (6**4 * 360 * whole)**2
        n = next(iter(reps.values()))["opening_rank"]
        named = {size: prod(r["price"] for r in result["actual"]["prices"][n:]) for size, result in reps.items()}
        assert len(set(named.values())) == 1 and sum(final_slots.values()) == 80
        probabilities = {size: common * 3 * slots * named[size] for size, slots in final_slots.items()}
        values = {size: result["actual"]["end"]["ordinary_draw_then_issue_double"] for size, result in reps.items()}
        answers[side] = {"qualifying_by_partner_size": probabilities, "qualifying_total": sum(probabilities.values()),
                         "P_D_by_partner_size": values, "P_D_all_qualifying": sum(values[k] * probabilities[k] for k in values) / sum(probabilities.values())}
    left, right = answers.values()
    assert left["qualifying_total"] / right["qualifying_total"] == 8
    assert left["P_D_by_partner_size"] == right["P_D_by_partner_size"]
    outcomes = {}
    for p in (Fraction(1, 2), Fraction(2465995878897655013915, 4710770001351029846302)):
        w_u, w_v = left["qualifying_total"], right["qualifying_total"]
        y_u, y_v = left["P_D_all_qualifying"], right["P_D_all_qualifying"]
        early = (p * w_u * y_u + (1 - p) * w_v * y_v) / (p * w_u + (1 - p) * w_v)
        late = ((1 - p) * w_u * y_u + p * w_v * y_v) / ((1 - p) * w_u + p * w_v)
        outcomes[str(p)] = {"P_D_given_early": early, "P_D_given_late": late, "difference": early - late}
    return {"side_prices": answers, "ages": outcomes}


def pack(panel, with_rivals):
    result = {"opening_rank": panel["opening_rank"], "older_sources": panel["source_ages"],
              "f_g_t": [panel[k] for k in "fgt"], "watches": panel["watches"], "retired": panel["retired"],
              "last_partner": panel["last_partner"], "actual": replay(panel)}
    if with_rivals:
        result["rivals"] = [replay(panel, altered=r) for r in panel["alternatives"]]
        result["omissions"] = {r: replay(panel, omit=r) for r in panel["alternatives"]}
        assert all(failure["status"] == "missing" for failure in result["omissions"].values())
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        results = {"pilot": pack(witness("L", 4), with_rivals=True)}
    else:
        private = {side: {size: pack(witness(side, size), with_rivals=(size == 4)) for size in (4, 5, 6)} for side in "LR"}
        reversed_preparation = pack(witness("L", 4, reverse=True), with_rivals=True)
        assert reversed_preparation["actual"]["end"] == private["L"][4]["actual"]["end"]
        assert [p["price"] for p in reversed_preparation["actual"]["prices"]] == [p["price"] for p in private["L"][4]["actual"]["prices"]]
        crossed = {side: {size: pack(witness(side, size, cross=True), with_rivals=(size == 4)) for size in (4, 5, 6)} for side in "LR"}
        assert all(crossed["L"][size]["actual"]["end"]["ordinary_draw_then_issue_double"] ==
                   crossed["R"][size]["actual"]["end"]["ordinary_draw_then_issue_double"] for size in (4, 5, 6))
        results = {"private": private, "private_qualification": qualification(private),
                   "reversed_preparation": reversed_preparation, "crossed": crossed}
    print(json.dumps(results, default=str, separators=(",", ":")))
