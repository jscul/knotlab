"""Exact fast first-U menus, source rivals and successive paid continuations."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb, prod
from pathlib import Path
import json
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FIRST-USE-20261215-001/replay"))
from first import Diagram, Replay, Row, SEED, checked, check_suffix, meeting, role_classes, row
from past import rows_for
from replay import factor, pair_weight
from retired_guard import check_actual_parts, native_lost
from two import freeze, thaw


def bank(repeats, count, earlier=False):
    rows = list(rows_for(((1, 2), (3, 4), (7, 13))))
    a, b, q = (p.fresh for p in rows[-3:])
    names = {}

    def service(pair):
        payment = row(len(rows) + 1, pair)
        rows.append(payment)
        return payment.fresh

    left = service((q[0], b[2]))
    right = service((q[1], b[3]))
    f = service((a[1], q[2]))
    z = service((a[2], q[3]))
    fours = []
    for turn in range(repeats):
        kept = left[2:], right[2:]
        if turn == 0 and earlier:
            names["early"] = len(rows) + 1
            service((b[1], left[0]))
            new_left = service((left[1], right[0]))
            new_right = service((right[1], f[2]))
        else:
            new_left = service((left[0], right[0]))
            new_right = service((left[1], right[1]))
        fours.extend(kept)
        left, right = new_left, new_right
    chosen = [fours[-2]] if count == 1 else fours[:count]
    guards = []
    for group in chosen:
        rank = len(rows) + 1
        u = service(group[:2])
        guards.append((rank, group[2:], u))
    names["fourth"] = len(rows) + 1
    e = service((a[3], f[0]))
    return {"rows": tuple(rows), "guards": guards, "ranks": names, "E": e, "F": f, "Z": z,
            "root_rival": b[:2], "root_watch": (43, a[4]), "fourth_watch": (a[4], z[0]),
            "spare_rival": (f[1], z[1]), "early_watch": (b[4], z[0]),
            "latest_ordinary_groups": (left, right)}


def start():
    d = Diagram()
    return d, ((d.primitive(SEED), frozenset(SEED)), Replay.start())


def trace(d, beginning, rows):
    states, prices = [beginning], []
    for birth in rows:
        prices.append(pair_weight(states[-1][1].state, (birth.x, birth.y)))
        states.append(checked(d, states[-1], birth, reverse=True))
    return states, prices


def link(d, states, rows, source, target, rival, old_watch, later_watch, omit=False):
    assert meeting(d, states[source - 1], old_watch)
    assert not meeting(d, states[source], old_watch)
    assert meeting(d, states[target - 1], later_watch)
    assert not meeting(d, states[target], later_watch)
    actual = rows[source - 1]
    change = Row(*rival, actual.fresh, actual.fresh_mask)
    alt = checked(d, states[source - 1], change, reverse=True)
    checked_watch = meeting(d, alt, old_watch)
    old_price = pair_weight(states[source - 1][1].state, rival)
    result = check_suffix(d, alt, rows[source:target], later_watch)
    result.update(source_watch_saved=checked_watch, source_rival=rival, rival_price=old_price,
                  rival_family_price=prod((old_price, *result["prices"])))
    if omit:
        result["literal_omission"] = check_suffix(d, states[source - 1], rows[source:target], later_watch)
    return result


def census(d, before, e, suffix, source_watch, target_watch):
    source_truth = freeze(d, before[0])
    d, truth = thaw(source_truth)
    before = (truth, before[1])
    fixed = set(source_watch + target_watch + (e.x, e.y))
    fixed.update(n for birth in suffix for n in (birth.x, birth.y))
    counted, saving, other = Counter(), [], 0
    in_part = before[1].state.part_of(e.x)
    for part in before[1].state.parts:
        if part is not in_part:
            other += comb(len(part), 2)
            continue
        classes = tuple(role_classes(part.names, fixed))
        among = [((a[0], a[1]), comb(len(a), 2)) for a in classes if len(a) > 1]
        across = [((a[0], b[0]), len(a) * len(b)) for a, b in combinations(classes, 2)]
        for pair, multiplicity in (*among, *across):
            if set(pair) == {e.x, e.y}:
                assert multiplicity == 1
                continue
            alternate = checked(d, before, Row(*pair, e.fresh, e.fresh_mask))
            source = meeting(d, alternate, source_watch)
            result = check_suffix(d, alternate, suffix, target_watch)
            counted["source saved" if source else "source fails", result["status"]] += multiplicity
            if source and result["status"] == "saved":
                saving.append({"physical_rival": pair, "multiplicity": multiplicity})
            if len(d.nodes) > 40000:
                d, truth = thaw(source_truth)
                before = (truth, before[1])
    assert sum(counted.values()) + 1 == comb(len(in_part), 2)
    return {"same_part_legal_alternatives": comb(len(in_part), 2) - 1, "other_part_draws": other,
            "outcome_counts": {f"{source} / {target}": n for (source, target), n in counted.items()},
            "strict_saving_rivals": saving, "strict_saving_rival_count": sum(x["multiplicity"] for x in saving)}


def private_wait(spec, paid):
    e = spec["E"]
    if not paid:
        return (), {"untouched E": e}
    one = row(len(spec["rows"]) + 1, e[1:3])
    return (one,), {"old E after double": e[:1] + e[3:], "issue of double": one.fresh}


def menu_case(spec, paid=False, *, scan=True, full_rival_census=True):
    wait, sources = private_wait(spec, paid)
    rows = spec["rows"] + wait
    cohort = frozenset(sum(sources.values(), ()))
    guards = spec["guards"]
    eligible = frozenset(u for _, _, issued in guards for u in issued)
    assert cohort.isdisjoint(eligible)
    d, init = start()
    states, prices = trace(d, init, rows)
    pre, state = states[-1], states[-1][1].state
    check_actual_parts(d, *pre)
    if wait:
        assert not native_lost(states[-2][1], pre[1], wait[0])
    part = state.part_of(min(eligible))
    assert eligible.union(cohort) <= part.names
    assert len(part) == 32 + 8 * ((len(spec["rows"]) - 14 - len(guards)) // 2) + 4 * len(guards) + 4 * paid
    roster = len(pre[0][1])
    mass, all_pairs, fast = Fraction(), 0, 0
    for acting in state.parts:
        for a, b in combinations(sorted(acting.names), 2):
            all_pairs += 1
            price = pair_weight(state, (a, b))
            mass += price
            if (a in eligible and b in cohort) or (b in eligible and a in cohort):
                fast += 1
    assert mass == 1 and fast == 6 * len(guards) * len(cohort)
    rate = Fraction(12 * len(guards) * len(cohort), len(part) - 1)
    unit = Fraction(2, roster * (len(part) - 1))
    assert unit * fast == rate / roster
    e_rank = spec["ranks"]["fourth"]
    fourth = spec["rows"][-1]
    diagnostics = []
    for guard_index, (d_rank, r, u) in enumerate(guards):
        target_watch = (r[0], spec["Z"][0])
        rival = u[1:3]
        for name, source_candidates in sources.items():
            made = row(len(rows) + 1, (u[0], source_candidates[0]))
            final = checked(d, pre, made, reverse=True)
            factor(d, final[0], r, {1})
            assert not native_lost(states[d_rank - 1][1], states[d_rank][1], rows[d_rank - 1])
            outcome = link(d, (*states, final), (*rows, made), e_rank, len(rows) + 1, rival,
                           spec["fourth_watch"], target_watch, omit=True)
            assert outcome["source_watch_saved"] and outcome["status"] == "saved"
            assert outcome["literal_omission"]["status"] == "missing payer"
            audit_this_guard = scan and (full_rival_census or guard_index in (0, len(guards) - 1))
            all_rivals = census(d, states[e_rank - 1], fourth, (*wait, made), spec["fourth_watch"], target_watch) if audit_this_guard else None
            if all_rivals:
                assert all_rivals["strict_saving_rival_count"] == 10
            if scan:
                other_watch = (r[0], u[3])
                other = link(d, (*states, final), (*rows, made), e_rank, len(rows) + 1, (r[1], u[1]),
                             spec["fourth_watch"], other_watch)
                assert other["source_watch_saved"] and other["status"] == "saved"
            else:
                other = None
            diagnostics.append({"guard_birth": d_rank, "role": name, "actual_target": (made.x, made.y),
                                "represented_pairs": 6 * len(source_candidates), "watch": target_watch,
                                "U_double_rival": outcome, "all_same_part_rivals": all_rivals,
                                "mixed_R_U_rival_with_surviving_U_watch": other})
    assert sum(x["represented_pairs"] for x in diagnostics) == fast
    return {"guards": len(guards), "eligible_source_names": len(cohort), "eligible_names": roster,
            "main_part": len(part), "all_part_sizes": sorted(map(len, state.parts)), "all_legal_pairs": all_pairs,
            "fast_pairs": fast, "fast_pair_rate": rate, "fast_draw_mass": rate / roster,
            "other_draw_mass": 1 - rate / roster, "every_represented_fast_pair_passes": True,
            "full_paid_prefix": [(z.x, z.y, z.fresh, price) for z, price in zip(rows, prices, strict=True)],
            "named_prefix_probability": prod(prices), "fast_role_checks": diagnostics}


def continuations(spec, role):
    paid = role != "untouched E"
    wait, possible = private_wait(spec, paid)
    rows = list(spec["rows"] + wait)
    _, r, u = spec["guards"][0]
    f_rank = len(rows) + 1
    f = row(f_rank, (u[0], possible[role][0]))
    rows.append(f)
    d, init = start()
    states, path_prices = trace(d, init, rows)
    anchor_watch = (r[0], spec["Z"][0])
    spare = spec["spare_rival"]
    helper = spec["latest_ordinary_groups"][0][0]
    checked_targets = {}

    def single(payer):
        nonlocal helper
        step = row(len(rows) + 1, (payer, helper))
        rows.append(step)
        helper = step.fresh[0]

    def observe(title, watch, from_rank=f_rank, source_watch=anchor_watch, rival=spare):
        st, prices = trace(d, states[f_rank - 1], rows[f_rank - 1:])
        whole = states[:f_rank - 1] + st
        comparison = link(d, whole, rows, from_rank, len(rows), rival, source_watch, watch, omit=True)
        assert comparison["source_watch_saved"] and comparison["status"] == "saved"
        assert comparison["literal_omission"]["status"] == "saved"
        checked_targets[title] = {"watch": watch, "source": from_rank, "rank": len(rows), "rival": comparison,
                                  "payments_since_first_use": [(b.x, b.y, b.fresh) for b in rows[f_rank - 1:]],
                                  "price_of_payments_since_first_use": prod(prices)}
        return whole[-1]

    redeem = row(f_rank + 1, r)
    a = row(f_rank + 2, redeem.fresh[:2])
    b = row(f_rank + 3, redeem.fresh[2:4])
    j = row(f_rank + 4, (a.fresh[0], b.fresh[0]))
    factor(d, checked(d, states[-1], redeem)[0], redeem.fresh, {2, 4})
    rows.extend((redeem, a, b, j))
    observe("redeemed old pair reaches a separate standard opening", (redeem.fresh[4], a.fresh[2]))

    for n in u[1:4]:
        single(n)
    observe("U fifth remainder reaches fourth", (u[4], spec["Z"][0]))
    if role == "old E after double":
        originals = possible[role]
        child = wait[0].fresh
        single(originals[1])
        single(originals[2])
        release_rank = len(rows)
        release_watch = (child[0], spec["Z"][0])
        after = observe("E remainder releases its private six", release_watch)
        factor(d, after[0], child, {2, 4})
        a = row(len(rows) + 1, child[:2])
        b = row(len(rows) + 2, child[2:4])
        rows.extend((a, b, row(len(rows) + 3, (a.fresh[0], b.fresh[0]))))
        later = (child[4], a.fresh[2])
        g_rival = (spec["F"][3], spec["Z"][2])
        observe("E release causes the standard opening", later, release_rank, release_watch, g_rival)
    else:
        names = possible[role]
        for n in names[1:4]:
            single(n)
        observe("partner fifth remainder reaches fourth", (names[4], spec["Z"][0]))

    return {"first_U_payment": (f.x, f.y), "first_U_probability": path_prices[-1],
            "fixed_source_watch": anchor_watch, "verified_targets": checked_targets}


def chain(spec, private=False, *, all_bypasses=True):
    rows = list(spec["rows"])
    sources = [len(rows)]
    source_watches = [spec["fourth_watch"]]
    next_checks = []
    for index, (_, r, u) in enumerate(spec["guards"]):
        e = rows[-1].fresh
        if private:
            rows.append(row(len(rows) + 1, e[1:3]))
            payer = rows[-1].fresh[0]
        else:
            payer = e[0]
        rows.append(row(len(rows) + 1, (u[0], payer)))
        sources.append(len(rows))
        source_watches.append((r[0], spec["Z"][0]))
        next_checks.append((index, u[1:3]))
    d, init = start()
    states, prices = trace(d, init, rows)
    checks = []
    for index, rival in next_checks:
        birth = sources[index]
        target = sources[index + 1]
        at = states[target - 1]
        state = at[1].state
        part = state.part_of(rows[target - 1].x)
        remaining = spec["guards"][index:]
        assert all(set(r + u) <= part.names for _, r, u in remaining)
        future = link(d, states, rows, birth, target, rival, source_watches[index], source_watches[index + 1], omit=True)
        assert future["source_watch_saved"] and future["status"] == "saved"
        assert future["literal_omission"]["status"] == "missing payer"
        a = 10 if private else 6
        skipped = []
        if all_bypasses:
            for earlier in range(index):
                source = sources[earlier]
                candidates = census(d, states[source - 1], rows[source - 1], rows[source:target],
                                    source_watches[earlier], source_watches[index + 1])
                assert candidates["strict_saving_rival_count"] == 0
                skipped.append({"source": source, "all_legal_rival_outcomes": candidates})
        checks.append({"source": birth, "target": target, "source_watch": source_watches[index],
                       "target_watch": source_watches[index + 1], "comparison": future,
                       "old_guards_still_in_part": len(remaining), "eligible_names": len(at[0][1]),
                       "part_size": len(part), "prospective_fast_endpoint_count": a,
                       "prospective_same_source_rate": Fraction(12 * len(remaining) * a, len(part) - 1),
                       "actual_target_probability": prices[target - 1], "earlier_fast_bypasses": skipped})
    return {"all_payments_and_prices": [(b.x, b.y, b.fresh, p) for b, p in zip(rows, prices, strict=True)],
            "whole_tape_probability": prod(prices), "number_of_reached_distinct_first_uses": len(checks),
            "separate_links": checks}


def two_source_control():
    spec = bank(1, 1, earlier=True)
    rows = list(spec["rows"])
    _, r, u = spec["guards"][0]
    rows.append(row(len(rows) + 1, (u[0], spec["E"][0])))
    goal = len(rows)
    d, init = start()
    states, prices = trace(d, init, rows)
    watch = (r[0], spec["Z"][0])
    early, late = (spec["ranks"][tag] for tag in ("early", "fourth"))
    early_side = link(d, states, rows, early, goal, spec["spare_rival"], spec["early_watch"], watch, omit=True)
    late_side = link(d, states, rows, late, goal, u[1:3], spec["fourth_watch"], watch, omit=True)
    assert all(v["source_watch_saved"] and v["status"] == "saved" for v in (early_side, late_side))
    assert early_side["literal_omission"]["status"] == "saved"
    assert late_side["literal_omission"]["status"] == "missing payer"
    return {"whole_tape": [(b.x, b.y, b.fresh, p) for b, p in zip(rows, prices, strict=True)],
            "guard_double_rank": spec["guards"][0][0], "target_rank": goal, "target_watch": watch,
            "early_source": (early, spec["early_watch"], early_side), "late_source": (late, spec["fourth_watch"], late_side),
            "whole_tape_probability": prod(prices)}


def baseline(spec):
    d, init = start()
    rows = spec["rows"]
    states, prices = trace(d, init, rows)
    outcome = link(d, states, rows, 9, len(rows), spec["root_rival"], spec["root_watch"], spec["fourth_watch"])
    assert outcome["source_watch_saved"] and outcome["status"] == "saved"
    u = spec["guards"][0][2]
    r = spec["guards"][0][1]
    f = row(len(rows) + 1, (u[0], spec["Z"][1]))
    actual = checked(d, states[-1], f)
    loss = (r[0], spec["Z"][0])
    assert meeting(d, states[-1], loss) and not meeting(d, actual, loss)
    before = states[-2]
    all_rivals = census(d, before, rows[-1], (f,), spec["fourth_watch"], loss)
    assert all_rivals["strict_saving_rival_count"] == 0
    return {"root_to_fourth": outcome, "older_partner_negative_control": all_rivals,
            "negative_paid_pair": (f.x, f.y), "named_prefix_probability": prod(prices)}


def run_case(repeats, count, pilot=False):
    spec = bank(repeats, count)
    tests = {"seed_to_fourth": baseline(spec),
             "direct_cut": menu_case(spec, scan=not pilot, full_rival_census=count <= 2),
             "one_private_double": menu_case(spec, paid=True, scan=not pilot, full_rival_census=count <= 2)}
    if count > 1:
        tests["successive_crossings"] = chain(spec, all_bypasses=count <= 2)
        tests["successive_crossings_with_private_doubles"] = chain(spec, private=True, all_bypasses=count <= 2)
    return tests


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--case", choices=("k1K1", "k1K2", "k2K4", "controls"))
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    cases = {"k1K1": (1, 1), "k1K2": (1, 2), "k2K4": (2, 4)}
    final = {}
    for label, (repeats, count) in cases.items():
        if a.case and label != a.case or a.pilot and label != "k1K1":
            continue
        final[label] = run_case(repeats, count, a.pilot)
    if a.case in (None, "controls"):
        spec = bank(1, 2)
        roles = ("untouched E", "old E after double", "issue of double")
        final["continuations_by_payer_role"] = {role: continuations(spec, role) for role in roles}
        final["before_and_after_double_control"] = two_source_control()
    encoded = json.dumps(final, indent=2, default=str) + "\n"
    if a.output:
        a.output.write_text(encoded)
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
