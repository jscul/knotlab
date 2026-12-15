"""Complete finite rival census and named successor replays for a first-U single."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEEP-TRIPLES-20261215-001/replay"))
from two import assert_coupled, freeze, thaw
from replay import Diagram, Replay, Row, SEED, factor, literal_play, names_mask, pair_weight, reverse_payment, word_filter
from retired_guard import check_actual_parts, issue, native_lost, parity_tests
from fresh import odds_at_fixed_exterior, verify_factor


def row(rank, pair):
    first = 9 + 6 * (rank - 1)
    fresh = tuple(range(first, first + 6))
    return Row(*pair, fresh, names_mask(fresh))


PREFIX = ((1, 2), (3, 9), (4, 10), (5, 11), (15, 21), (16, 22), (17, 18))
PREF_ROWS = tuple(row(rank, pair) for rank, pair in enumerate(PREFIX, 1))
SOURCE = row(8, (12, 27))
U = PREF_ROWS[-1].fresh
R = (19, 20)
E = SOURCE.fresh
SOURCE_WATCH = (13, 29)
WATCHES = {"old_exterior": (19, 29), "U_survivor": (19, 48), "E_survivor": (19, 56)}
RIVALS = {"U_double": (46, 47), "R_and_U": (20, 46), "outside": (34, 40),
          "U_and_outside": (46, 34), "R_and_outside": (20, 34)}
WAIT = {"immediate": (), "earlier_cross": (row(9, (52, 30)),),
        "earlier_double": (row(9, (52, 53)),)}


def meeting(diagram, snapshot, pair):
    truth, world = snapshot
    part = world.state.part_of(pair[0])
    native = part is not None and part is world.state.part_of(pair[1])
    if set(pair) <= truth[1]:
        assert diagram.meet(truth[0], pair) == native
    else:
        assert not native
    return native


def pay(diagram, snapshot, payment, *, reverse=False):
    truth, world = snapshot
    pair = (payment.x, payment.y)
    if not set(pair) <= truth[1]:
        return None, "missing payer"
    if not meeting(diagram, snapshot, pair):
        return None, "refused payment"
    updated = literal_play(diagram, *truth, (payment,))
    if reverse:
        reverse_payment(diagram, truth, updated, payment)
    return (updated, world.pay(payment)), None


def checked(diagram, snapshot, payment, reverse=False):
    updated, failure = pay(diagram, snapshot, payment, reverse=reverse)
    assert failure is None, (payment, failure)
    return updated


def key_for(name, fixed):
    return issue(name), (name if name in fixed else None)


def role_classes(names, fixed):
    groups = defaultdict(list)
    for name in sorted(names):
        groups[key_for(name, fixed)].append(name)
    return groups.values()


def prefix():
    d = Diagram()
    snap = ((d.primitive(SEED), frozenset(SEED)), Replay.start())
    prices = []
    for payment in PREF_ROWS:
        prices.append(pair_weight(snap[1].state, (payment.x, payment.y)))
        new = checked(d, snap, payment, reverse=True)
        assert len(native_lost(snap[1], new[1], payment)) == 0
        snap = new
    check_actual_parts(d, *snap)
    mixed = word_filter(d, U, {1, 2, 3, 4, 5})
    forbidden = d.and_(parity_tests(d, R)[0], parity_tests(d, U)[1])
    assert_coupled(d, *snap, U[0], (*R, *U), d.and_(mixed, d.negate(forbidden)))
    assert meeting(d, snap, SOURCE_WATCH)
    return d, snap, prices


def actual_cut(d, start, waits):
    after_e = checked(d, start, SOURCE, reverse=True)
    x_pair = (13, 14)
    assert not meeting(d, after_e, SOURCE_WATCH)
    factor(d, after_e[0], x_pair, {1})
    for payment in waits:
        updated = checked(d, after_e, payment, reverse=True)
        assert not native_lost(after_e[1], updated[1], payment)
        after_e = updated
    check_actual_parts(d, *after_e)
    return after_e


def comparison(d, start, waits, f, rival):
    edited = Row(*rival, SOURCE.fresh, SOURCE.fresh_mask)
    old = checked(d, start, edited)
    source_watch_alive = set(SOURCE_WATCH) <= old[0][1]
    owns_watch = meeting(d, old, SOURCE_WATCH)
    source_status = "saved" if owns_watch else "source watch missing" if not source_watch_alive else "source watch lost"
    source_price = pair_weight(start[1].state, rival)
    prices = [source_price]
    for payment in (*waits, f):
        new, failure = pay(d, old, payment)
        if failure is not None:
            return {"source_watch": source_status, "target_status": dict.fromkeys(WATCHES, failure),
                    "first_failed_payment": (payment.x, payment.y), "legal_prefix_prices": prices}
        prices.append(pair_weight(old[1].state, (payment.x, payment.y)))
        if payment != f:
            old = new
            continue
        outcomes = {}
        for kind, watch in WATCHES.items():
            if not set(watch) <= new[0][1]:
                outcomes[kind] = "watch missing"
            elif not meeting(d, old, watch):
                outcomes[kind] = "already refused"
            elif meeting(d, new, watch):
                outcomes[kind] = "saved"
            else:
                outcomes[kind] = "lost again"
        return {"source_watch": source_status, "target_status": outcomes,
                "legal_prefix_prices": prices, "final_parts": sorted(len(p) for p in new[1].state.parts)}
    raise AssertionError("The proposed first use was omitted")


def all_rivals(d, start, waits, f):
    fixed = set(SOURCE_WATCH + (SOURCE.x, SOURCE.y))
    fixed.update(name for payment in (*waits, f) for name in (payment.x, payment.y))
    fixed.update(name for watch in WATCHES.values() for name in watch)
    state = start[1].state
    by_pair = []
    counts = {kind: Counter() for kind in WATCHES}
    strict = {kind: 0 for kind in WATCHES}
    other = 0
    for part in state.parts:
        buckets = tuple(role_classes(part.names, fixed))
        joined = [((a[0], b[0]), len(a) * len(b)) for a, b in combinations(buckets, 2)]
        same = [((a[0], a[1]), comb(len(a), 2)) for a in buckets if len(a) > 1]
        assert sum(m for _, m in (*joined, *same)) == comb(len(part), 2)
        for rival, count in (*joined, *same):
            if set(rival) == {SOURCE.x, SOURCE.y}:
                assert count == 1
                other += count
                continue
            result = comparison(d, start, waits, f, rival)
            for kind, status in result["target_status"].items():
                counts[kind][f'{result["source_watch"]} / {status}'] += count
                if result["source_watch"] == status == "saved":
                    strict[kind] += count
            by_pair.append({"rival": rival, "multiplicity": count, **result})
    total = sum(comb(len(part), 2) for part in state.parts)
    assert other == 1
    assert all(sum(count.values()) == total - 1 for count in counts.values())
    return {"rivals": by_pair, "same_actual_payment": other, "all_options_including_actual": total,
            "joint_watch_counts": counts, "number_strict_saving_rivals": strict}


def next_draw(d, start, wait_type):
    waits = WAIT[wait_type]
    cut = actual_cut(d, start, waits)
    state = cut[1].state
    main = state.part_of(U[0]).names
    assert set(U + R) <= main
    f_mass = Fraction()
    strict_mass = {key: Fraction() for key in WATCHES}
    f_cases = []
    fixed = set(name for watch in WATCHES.values() for name in watch)
    outsiders = main.difference(U + R)
    paid = (*PREF_ROWS, SOURCE, *waits)
    for u_bucket, bucket in product(role_classes(U, fixed), role_classes(outsiders, fixed)):
        name = bucket[0]
        f = row(9 + len(waits), (u_bucket[0], name))
        n_pairs = len(u_bucket) * len(bucket)
        after = checked(d, cut, f, reverse=True)
        factor(d, after[0], R, {1})
        for watch in WATCHES.values():
            if set(watch) <= after[0][1]:
                assert meeting(d, cut, watch) and not meeting(d, after, watch)
        weight = n_pairs * pair_weight(state, (f.x, f.y))
        f_mass += weight
        audit = all_rivals(d, start, waits, f)
        for kind, count in audit["number_strict_saving_rivals"].items():
            if count:
                strict_mass[kind] += weight
        possible_clean = clean_with_ancestry(paid, name)
        f_cases.append({"representative": (f.x, f.y), "U_class": u_bucket, "partner_class": bucket,
                        "actual_multiplicity": n_pairs,
                        "actual_mass": weight, "additional_clean_candidate": possible_clean,
                        "strict_rival_counts": audit["number_strict_saving_rivals"],
                        "status_counts": audit["joint_watch_counts"]})
        if len(d.nodes) > 30000:
            saved_d, saved_start = d, start
            d, truth = thaw(freeze(saved_d, saved_start[0]))
            start = truth, saved_start[1]
            cut = actual_cut(d, start, waits)
    expected = 6 * len(outsiders) * pair_weight(state, (U[0], min(outsiders)))
    assert f_mass == expected
    return {"part_sizes": sorted(map(len, state.parts)), "all_legal_pairs": sum(comb(len(p), 2) for p in state.parts),
            "first_U_outside_draws": sum(entry["actual_multiplicity"] for entry in f_cases),
            "first_U_draw_mass": f_mass, "outside_that_event_mass": 1 - f_mass,
            "strict_saving_draw_mass": strict_mass, "first_U_classes": f_cases}


def clean_with_ancestry(history, name):
    """Does this first single leave a group eligible for a later clean fourth?"""
    original = next((set(payment.fresh) for payment in history if name in payment.fresh), None)
    if original is None:
        return False
    uses = [original.intersection((payment.x, payment.y)) for payment in history]
    return sum(map(len, uses)) <= 2 and all(len(use) < 2 for use in uses)


def test_twelve(d, start):
    """Check the restored-letter rival's complete detached relation."""
    alternate = Row(*RIVALS["R_and_U"], SOURCE.fresh, SOURCE.fresh_mask)
    truth, world = checked(d, start, alternate, reverse=True)
    residual = tuple(n for n in U if n != alternate.y)
    names = (R[0], *residual, *E)
    assert world.state.part_of(R[0]).names == set(names)
    constraint = parity_tests(d, names)[1]
    for group in (residual, E):
        constraint = d.and_(constraint, word_filter(d, group, set(range(1, len(group)))))
    verify_factor(d, truth, names, constraint)
    return {"names": names, "full_relation_is_two_mixed_groups_at_fixed_odd_total": True}


def check_suffix(d, snap, suffix, watch):
    prices = []
    before = after = None
    for i, payment in enumerate(suffix):
        updated, failure = pay(d, snap, payment)
        if failure is not None:
            return {"status": failure, "first_failed_payment": (payment.x, payment.y), "prices": prices}
        prices.append(pair_weight(snap[1].state, (payment.x, payment.y)))
        if i == len(suffix) - 1:
            before = meeting(d, snap, watch)
            after = meeting(d, updated, watch)
        snap = updated
    if not set(watch) <= snap[0][1]:
        status = "watch missing"
    elif before:
        status = "saved" if after else "lost at target"
    else:
        status = "already refused"
    return {"status": status, "prices": prices, "part_sizes": sorted(len(p) for p in snap[1].state.parts)}


def earlier_bypass(d, start, suffix, watch):
    fixed = set(SOURCE_WATCH + watch + (SOURCE.x, SOURCE.y))
    fixed.update(n for payment in suffix for n in (payment.x, payment.y))
    counts = Counter()
    success = []
    for part in start[1].state.parts:
        buckets = tuple(role_classes(part.names, fixed))
        different = [((a[0], b[0]), len(a) * len(b)) for a, b in combinations(buckets, 2)]
        same = [((a[0], a[1]), comb(len(a), 2)) for a in buckets if len(a) > 1]
        for rival, count in (*different, *same):
            if set(rival) == {SOURCE.x, SOURCE.y}:
                continue
            e_alt = Row(*rival, SOURCE.fresh, SOURCE.fresh_mask)
            after = checked(d, start, e_alt)
            if not meeting(d, after, SOURCE_WATCH):
                counts["source watch unavailable after the rival"] += count
                continue
            result = check_suffix(d, after, suffix, watch)
            status = result["status"]
            counts[status] += count
            if status == "saved":
                success.append({"same_name_rival": rival, "multiplicity": count, "later_prices": result["prices"]})
    assert sum(counts.values()) == sum(comb(len(p), 2) for p in start[1].state.parts) - 1
    return {"counts": counts, "successful_representatives": success}


def descendants(d, start, wait_type="immediate", target_partner=None, *, bypass=False):
    waits = WAIT[wait_type]
    paid = (*PREF_ROWS, SOURCE, *waits)
    partner = E[0] if target_partner is None else target_partner
    rank = len(paid) + 1
    f = row(rank, (U[0], partner))
    cut = actual_cut(d, start, waits)
    actual = checked(d, cut, f)
    rival_pair = RIVALS["outside"]
    rival = checked(d, cut, Row(*rival_pair, f.fresh, f.fresh_mask))
    assert meeting(d, cut, WATCHES["old_exterior"])
    assert not meeting(d, actual, WATCHES["old_exterior"])
    assert meeting(d, rival, WATCHES["old_exterior"])
    partners = next(payment.fresh for payment in paid if partner in payment.fresh)
    assert clean_with_ancestry(paid, partner)
    clean = []
    helper = 33
    for original in (U, partners):
        surviving = sorted(set(original).intersection(actual[0][1]))
        assert len(surviving) >= 3
        tail = []
        for payer in surviving[:-2]:
            birth = row(rank + len(clean) + len(tail) + 1, (payer, helper))
            tail.append(birth)
            helper = birth.fresh[0]
        clean.extend(tail)
        target_watch = (surviving[-2], 29)
        entries = check_suffix(d, actual, clean, target_watch), check_suffix(d, rival, clean, target_watch)
        assert tuple(outcome["status"] for outcome in entries) == ("lost at target", "saved")
        omission = check_suffix(d, cut, clean, target_watch)
        assert omission["status"] == "saved"
        yield {"kind": "clean fourth", "original_group": original, "watch": target_watch,
               "fixed_suffix": [(step.x, step.y, step.fresh) for step in clean], "actual": entries[0],
               "f_rival": entries[1], "literal_omission_of_f": omission,
               "e_bypass": earlier_bypass(d, start, (*waits, f, *clean), target_watch) if bypass else None}

    redemption = row(rank + 1, R)
    first, second = row(rank + 2, redemption.fresh[:2]), row(rank + 3, redemption.fresh[2:4])
    j = row(rank + 4, (first.fresh[0], second.fresh[0]))
    target_watch = (redemption.fresh[4], first.fresh[2])
    actual_redemption = checked(d, actual, redemption, reverse=True)
    factor(d, actual_redemption[0], redemption.fresh, {2, 4})
    rival_redemption = checked(d, rival, redemption, reverse=True)
    assert odds_at_fixed_exterior(d, rival_redemption[0], redemption.fresh)
    opening = (redemption, first, second, j)
    entries = check_suffix(d, actual, opening, target_watch), check_suffix(d, rival, opening, target_watch)
    assert tuple(outcome["status"] for outcome in entries) == ("lost at target", "saved")
    omission = check_suffix(d, cut, opening, target_watch)
    assert omission["status"] == "saved"
    yield {"kind": "redeemed old pair and fresh third loss", "watch": target_watch,
           "fixed_suffix": [(step.x, step.y, step.fresh) for step in opening], "actual": entries[0],
           "f_rival": entries[1], "literal_omission_of_f": omission,
           "e_bypass": earlier_bypass(d, start, (*waits, f, *opening), target_watch) if bypass else None}


def guarded_residual(d, start, audit_prior=False):
    """After the private E double, follow an old E payer through its four."""
    waits = WAIT["earlier_double"]
    w = waits[0].fresh
    f = row(10, (U[0], E[0]))
    cut = actual_cut(d, start, waits)
    actual = checked(d, cut, f)
    rival = checked(d, cut, Row(*RIVALS["outside"], f.fresh, f.fresh_mask))
    first = row(11, (46, 33))
    second = row(12, (47, first.fresh[0]))
    third = row(13, (48, second.fresh[0]))
    a = row(14, (54, third.fresh[0]))
    b = row(15, (55, a.fresh[0]))
    sequence = (first, second, third, a, b)
    targets = ((sequence[:3], (49, 29), "U fourth"), (sequence, (w[0], 29), "E residual releases W"))
    comparisons = {}
    for steps, watch, kind in targets:
        control = check_suffix(d, actual, steps, watch), check_suffix(d, rival, steps, watch)
        assert tuple(result["status"] for result in control) == ("lost at target", "saved")
        omission = check_suffix(d, cut, steps, watch)
        assert omission["status"] == "saved"
        comparisons[kind] = {"watch": watch, "actual": control[0], "f_rival": control[1], "omit_f": omission}
        if audit_prior:
            bypass = earlier_bypass(d, start, (*waits, f, *steps), watch)
            assert not bypass["successful_representatives"]
            comparisons[kind]["e_bypass"] = bypass
    after = actual
    for step in sequence:
        after = checked(d, after, step)
    factor(d, after[0], w, {2, 4})
    first, second = row(16, w[:2]), row(17, w[2:4])
    j = row(18, (first.fresh[0], second.fresh[0]))
    watch = (w[4], first.fresh[2])
    opening = (*sequence, first, second, j)
    result = check_suffix(d, actual, opening, watch), check_suffix(d, rival, opening, watch)
    assert result[0]["status"] == "lost at target"
    pre_g = actual
    for step in sequence[:-1]:
        pre_g = checked(d, pre_g, step)
    g_watch = (w[0], 29)
    g_rival = (35, 41)
    changed_g = checked(d, pre_g, Row(*g_rival, b.fresh, b.fresh_mask))
    assert meeting(d, pre_g, g_watch) and meeting(d, changed_g, g_watch)
    g_successor = check_suffix(d, changed_g, (first, second, j), watch)
    assert g_successor["status"] == "saved"
    comparisons["next J in W"] = {"watch": watch, "actual": result[0], "f_rival": result[1],
                                  "g_rival": g_rival, "g_rival_result": g_successor}
    return {"first_use": (f.x, f.y), "fixed_suffix": [(step.x, step.y, step.fresh) for step in opening],
            "explanation": "The next exit uses the existing E double and is not a clean fourth", "results": comparisons}


def cross_one_branch(d, start):
    """Cross descendants from one private branch before trying the other."""
    double, = WAIT["earlier_double"]
    controls = ((row(10, (57, 30)), 51), (row(10, (54, 30)), 57))
    output = []
    for crossed, target in controls:
        waits = double, crossed
        cut = actual_cut(d, start, waits)
        f = row(11, (U[0], target))
        after = checked(d, cut, f, reverse=True)
        factor(d, after[0], R, {1})
        audit = all_rivals(d, start, waits, f)
        assert not any(audit["number_strict_saving_rivals"].values())
        output.append({"earlier_cross": (crossed.x, crossed.y), "target": (f.x, f.y),
                       "actual_cost": pair_weight(cut[1].state, (f.x, f.y)),
                       "options_including_actual": audit["all_options_including_actual"],
                       "joint_watch_counts": audit["joint_watch_counts"]})
    return output


def run(pilot):
    d, start, prices = prefix()
    report = {"seed_prefix": [(step.x, step.y, step.fresh) for step in PREF_ROWS],
              "seed_prefix_prices": prices, "source": (SOURCE.x, SOURCE.y, E), "source_watch": SOURCE_WATCH,
              "source_price": pair_weight(start[1].state, (SOURCE.x, SOURCE.y)), "target_watches": WATCHES,
              "guard": {"R": R, "U": U}, "R_and_U_rival_factor": test_twelve(d, start), "cases": {}}
    for timing, waits in WAIT.items():
        parts = actual_cut(d, start, waits)
        f_partners = (E[0], 28) if not waits else (E[0], waits[0].fresh[0])
        report["cases"][timing] = {}
        for partner in f_partners:
            f = row(9 + len(waits), (U[0], partner))
            after = checked(d, parts, f, reverse=True)
            factor(d, after[0], R, {1})
            omission = check_suffix(d, start, (*waits, f), WATCHES["old_exterior"])
            assert omission["status"] == ("missing payer" if partner in E or waits else "lost at target")
            tape_prices = (*prices, pair_weight(start[1].state, (SOURCE.x, SOURCE.y)),
                           *(pair_weight(actual_cut(d, start, waits[:i])[1].state, (p.x, p.y))
                             for i, p in enumerate(waits)),
                           pair_weight(parts[1].state, (f.x, f.y)))
            report["cases"][timing][str(partner)] = {
                "target": (f.x, f.y, f.fresh), "actual_price": pair_weight(parts[1].state, (f.x, f.y)),
                "actual_prices_from_seed": tape_prices, "named_probability_from_seed": prod(tape_prices),
                "literal_omission_of_e": omission,
                "actual_target_parts": sorted(len(p) for p in after[1].state.parts),
                "fixed_rivals": {name: comparison(d, start, waits, f, pair) for name, pair in RIVALS.items()},
                "all_rivals": all_rivals(d, start, waits, f) if not pilot else None,
            }
    report["descendants"] = list(descendants(d, start, bypass=not pilot))
    report["descendants_after_private_double_use_new_issue"] = list(
        descendants(d, start, "earlier_double", WAIT["earlier_double"][0].fresh[0], bypass=not pilot))
    report["descendants_after_private_double_use_old_remainder"] = guarded_residual(d, start, audit_prior=not pilot)
    if not pilot:
        d, truth = thaw(freeze(d, start[0]))
        start = truth, start[1]
        report["cross_in_other_branch"] = cross_one_branch(d, start)
        report["competing_next_draws"] = {kind: next_draw(d, start, kind) for kind in WAIT}
    return report


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    encoded = json.dumps(run(args.pilot), indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(encoded)
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
