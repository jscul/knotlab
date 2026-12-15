"""Check which outside names block a return from one separated opposite pair."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import comb, prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FIRST-USE-20261215-001/replay"))
from first import Diagram, Replay, Row, SEED, checked, meeting, pay, row
from fresh import odds_at_fixed_exterior, verify_factor
from past import rows_for
from replay import factor, pair_weight, word_filter
from retired_guard import check_actual_parts, native_lost, parity_tests


BASE = rows_for(((1, 2), (3, 4), (7, 13)))
J_RANK = len(BASE)
J = BASE[-1]
A, B = (p.fresh for p in BASE[-3:-1])
T = (43, 44)
OWN = (43, 47)
GOOD = (45, 46)
OTHER = (45, 49)


def add(tape, pair):
    payment = row(len(tape) + 1, pair)
    tape.append(payment)
    return payment.fresh


def opening(rows, group):
    a = add(rows, group[:2])
    b = add(rows, group[2:4])
    add(rows, (a[0], b[0]))
    return group[4:], (group[4], a[2])


def start():
    diagram = Diagram()
    return diagram, ((diagram.primitive(SEED), frozenset(SEED)), Replay.start())


def trace(diagram, beginning, rows):
    states, prices = [beginning], []
    for payment in rows:
        before = states[-1]
        parts = before[1].state
        cost = pair_weight(parts, (payment.x, payment.y))
        prices.append({"rank": (payment.fresh[0] - 3) // 6, "pair": (payment.x, payment.y), "fresh": payment.fresh,
                       "eligible": len(before[0][1]), "part": len(parts.part_of(payment.x)), "probability": cost})
        states.append(checked(diagram, before, payment, reverse=True))
    return states, prices


def sections(diagram, snap, issue):
    missing = diagram.negate(snap[0][0])
    possible = [par for par, test in enumerate(parity_tests(diagram, issue)) if diagram.and_(missing, test)]
    if 1 in possible:
        assert odds_at_fixed_exterior(diagram, snap[0], issue)
    else:
        factor(diagram, snap[0], issue, {2, 4})
    return possible


def watch_state(diagram, snap, watch):
    if not set(watch) <= snap[0][1]:
        return "missing endpoint"
    return "offered" if meeting(diagram, snap, watch) else "refused"


def replay(diagram, before, suffix, marked, watches):
    reading, observed, prices = {}, {}, []
    snap = before
    for payment in suffix:
        rank = (payment.fresh[0] - 3) // 6
        after, failure = pay(diagram, snap, payment, reverse=True)
        if failure is not None:
            return {"stop": (rank, (payment.x, payment.y), failure), "parities": reading,
                    "watch_offers_before_and_after": observed, "prices": prices}
        prices.append(pair_weight(snap[1].state, (payment.x, payment.y)))
        if rank in marked:
            reading[rank] = sections(diagram, after, marked[rank])
        if rank in watches:
            observed[rank] = [watch_state(diagram, ss, watches[rank]) for ss in (snap, after)]
        snap = after
    return {"stop": None, "parities": reading, "watch_offers_before_and_after": observed,
            "prices": prices, "terminal_part_sizes": sorted(len(p) for p in snap[1].state.parts)}


def redemptions(waits=(), times=1):
    rows = list(BASE)
    for pair in waits:
        add(rows, pair)
    t = T
    marked, watches = {}, {}
    for _ in range(times):
        v = add(rows, t)
        marked[len(rows)] = v
        t, watch = opening(rows, v)
        watches[len(rows)] = watch
    return tuple(rows), marked, watches


def panel(rows, marked, watches, rivals):
    d, first = start()
    worlds, prices = trace(d, first, rows)
    before = worlds[J_RANK - 1]
    actual = replay(d, before, rows[J_RANK - 1:], marked, {J_RANK: OWN, **watches})
    assert actual["watch_offers_before_and_after"][J_RANK] == ["offered", "refused"]
    assert all(actual["watch_offers_before_and_after"][rank] == ["offered", "refused"] for rank in watches)
    assert all(actual["parities"][rank] == [0] for rank in marked)
    check_actual_parts(d, *worlds[J_RANK])
    record = {}
    for rival in rivals:
        r = Row(*rival, J.fresh, J.fresh_mask)
        result = replay(d, before, (r, *rows[J_RANK:]), marked, {J_RANK: OWN, **watches})
        result["extra"] = sorted(set(rival).difference((J.x, J.y)))
        result["rival"] = rival
        record[str(rival)] = result
    omission = replay(d, before, rows[J_RANK:], marked, watches)
    return {"actual": actual, "named_seed_prices": prices, "rivals": record, "literal_omission": omission,
            "named_probability_given_J": prod(p["probability"] for p in prices[J_RANK:]),
            "marked_watches": watches}


def shared_candidates():
    rows, marked, watched = redemptions()
    pre = J_RANK - 1
    d, initial = start()
    states, _ = trace(d, initial, BASE)
    current = states[pre][1].state
    part = current.part_of(J.x).names
    switches = tuple(pair for pair in combinations(sorted(part), 2) if len(set(pair).intersection((J.x, J.y))) == 1)
    assert len(part) == 14 and len(switches) == 24
    main = panel(rows, marked, watched, switches)
    final = len(rows)
    issue = next(iter(marked))
    outcomes, strict, weak = Counter(), set(), set()
    for verdict in main["rivals"].values():
        own = verdict["watch_offers_before_and_after"][J_RANK][-1]
        if verdict["stop"]:
            result = verdict["stop"][-1]
        elif verdict["watch_offers_before_and_after"][final] == ["offered", "offered"]:
            result = "saved"
            assert verdict["parities"][issue] == [0, 1]
            weak.update(verdict["extra"])
            if own == "offered":
                strict.update(verdict["extra"])
        else:
            result = "lost again"
            assert verdict["parities"][issue] == [0]
        outcomes[f"{own} / {result}"] += 1
    assert weak == set(A[1:] + B[1:])
    assert strict == weak - {OWN[1]}
    main.update({"all_actual_part_pairs": comb(len(part), 2), "all_actual_part_alternatives": comb(len(part), 2) - 1,
                 "shared_payer_alternatives": len(switches), "shared_outcomes": outcomes,
                 "actual_fixed_pair_probability": pair_weight(current, (J.x, J.y)),
                 "strict_single_extra_hitting_set": sorted(strict), "weak_single_extra_hitting_set": sorted(weak)})
    return main


def between_services():
    controls = {}
    quiet = ((13, 14), (15, 16), (17, 18))
    for label, waits in (("quiet_external_parts", quiet), ("pay_one_stolen_name", ((46, 48),)),
                         ("cross_siblings", ((46, 52),))):
        rows, marked, watches = redemptions(waits)
        checked_outcomes = panel(rows, marked, watches, (GOOD, OTHER))
        for result in checked_outcomes["rivals"].values():
            if label == "quiet_external_parts":
                assert result["stop"] is None
                assert result["watch_offers_before_and_after"][len(rows)] == ["offered", "offered"]
            elif 46 in result["extra"]:
                assert result["stop"] == (10, waits[0], "missing payer")
            elif label == "pay_one_stolen_name":
                assert result["watch_offers_before_and_after"][len(rows)] == ["offered", "offered"]
            else:
                assert result["stop"] is None
                assert result["watch_offers_before_and_after"][len(rows)] == ["offered", "refused"]
        controls[label] = checked_outcomes
    return controls


def complete_retirement():
    rows = list(BASE)
    v = add(rows, T)
    a, b, c = tuple(add(rows, v[i:i + 2]) for i in (0, 2, 4))
    before_release = len(rows)
    add(rows, (a[0], b[0]))
    release = len(rows)
    retire_watch = (c[0], a[2])
    _, j_watch = opening(rows, c)
    d, init = start()
    states, prices = trace(d, init, rows)
    for rank in range(J_RANK + 1, before_release + 1):
        assert not native_lost(states[rank - 1][1], states[rank][1], rows[rank - 1])
    assert set(v).isdisjoint(states[before_release][0][1])
    all_names = tuple(sorted((*a, *b, *c)))
    mixed = 1
    all_odd = 1
    for group in (a, b, c):
        mixed = d.and_(mixed, word_filter(d, group, {1, 2, 3, 4, 5}))
        all_odd = d.and_(all_odd, parity_tests(d, group)[1])
    expected = d.and_(d.and_(parity_tests(d, all_names)[1], mixed), d.negate(all_odd))
    verify_factor(d, states[before_release][0], all_names, expected)
    factor(d, states[release][0], c, {2, 4})
    before = states[J_RANK - 1]
    changed = checked(d, before, Row(*GOOD, J.fresh, J.fresh_mask))
    changed_states, _ = trace(d, changed, rows[J_RANK:])
    after_doubles = changed_states[before_release - J_RANK][0]
    even_mixed = d.and_(parity_tests(d, all_names)[0], mixed)
    old_odd_slice = d.and_(d.negate(after_doubles[0]), parity_tests(d, all_names)[0])
    exterior = d.exists(old_odd_slice, set(all_names))
    assert bool(exterior) and d.and_(exterior, even_mixed) == old_odd_slice
    from_j = replay(d, before, (Row(*GOOD, J.fresh, J.fresh_mask), *rows[J_RANK:]),
                    {J_RANK + 1: v, release: c}, {J_RANK: OWN, release: retire_watch, len(rows): j_watch})
    assert all(verdict == ["offered", "offered"] for verdict in from_j["watch_offers_before_and_after"].values())
    replaced = rows[release - 1]
    alt = Row(*a[:2], replaced.fresh, replaced.fresh_mask)
    from_release = replay(d, states[release - 1], (alt, *rows[release:]), {release: c},
                          {release: retire_watch, len(rows): j_watch})
    assert all(verdict == ["offered", "offered"] for verdict in from_release["watch_offers_before_and_after"].values())
    assert from_j["parities"][release] == from_release["parities"][release] == [0, 1]
    result = panel(tuple(rows), {J_RANK + 1: v, release: c}, {release: retire_watch, len(rows): j_watch}, (GOOD,))
    result.update({"prior_R_fully_spent_at": before_release, "release_rank": release,
                   "entire_even_total_slice_after_rival": True, "change_only_release": from_release,
                   "release_rival": a[:2], "released_six": c})
    return result


def shortest():
    """Cover all three second-service roles of the actual isolated even six."""
    rows = list(BASE)
    fresh = add(rows, T)
    issue = add(rows, fresh[:2])
    d, init = start()
    stages, _ = trace(d, init, rows)
    for rank in (10, 11):
        assert not native_lost(stages[rank - 1][1], stages[rank][1], rows[rank - 1])
    cls = (((fresh[2], fresh[3]), comb(4, 2)), ((issue[0], issue[1]), comb(6, 2)), ((fresh[2], issue[0]), 4 * 6))
    results = []
    for pair, count in cls:
        birth = row(12, pair)
        after = checked(d, stages[-1], birth, reverse=True)
        assert not native_lost(stages[-1][1], after[1], birth)
        assert len(after[1].state.part_of(birth.fresh[0])) == 14
        results.append({"representative": pair, "pairs_represented": count, "lost_old_meetings": 0,
                        "whole_draw_probability": pair_weight(stages[-1][1].state, pair)})
    assert sum(c for _, c in cls) == 45
    return {"eligible_first_pairs_on_even_six": 15, "second_payment_roles": results}


def repeats():
    rows, marked, watches = redemptions(times=2)
    result = panel(rows, marked, watches, (GOOD,))
    old = result["rivals"][str(GOOD)]
    assert all(verdict == ["offered", "offered"] for verdict in old["watch_offers_before_and_after"].values())
    inherited = sorted(watches)
    later, last = inherited
    source = rows[later - 1]
    other = source.y
    same_holder = other + 1
    rival = (other, same_holder)
    d, init = start()
    states, _ = trace(d, init, rows)
    replacement = Row(*rival, source.fresh, source.fresh_mask)
    only_new = replay(d, states[later - 1], (replacement, *rows[later:]),
                      {rank: issue for rank, issue in marked.items() if rank > later}, {later: watches[later], last: watches[last]})
    assert only_new["stop"] is None
    assert all(verdict == ["offered", "offered"] for verdict in only_new["watch_offers_before_and_after"].values())
    result.update({"later_source_rival": rival, "change_only_later_source": only_new,
                   "original_source_is_direct_bypass_to_second_return": True})
    return result


def prices():
    actual = 8 + 4 * J_RANK
    family = 18
    parts = (2, 6, 10, 14)
    global_path = [Fraction(2, (actual + 4 * i) * (s - 1)) for i, s in enumerate(parts)]
    local_only = [Fraction(1, comb(s, 2)) for s in parts]
    whole_family = [Fraction(2, (family + 4 * i) * (s - 1)) for i, s in enumerate(parts)]
    report = {"global_next_draw_categories": {"T": Fraction(2, actual), "sibling_sixteen": Fraction(16, actual),
                                              "preexisting_other_parts": Fraction(actual - family, actual)},
              "consecutive_global_exact_path": prod(global_path), "named_path_consecutive_in_whole_family": prod(whole_family),
              "named_path_conditioned_on_pair_descendants_serving": prod(local_only),
              "hitting_set_clearance_before_T": {k: Fraction(1, comb(k + 2, 2)) for k in (1, 9, 10)}}
    assert report["consecutive_global_exact_path"] == Fraction(1, 224864640)
    assert report["named_path_consecutive_in_whole_family"] == Fraction(1, 11293425)
    assert report["named_path_conditioned_on_pair_descendants_serving"] == Fraction(1, 61425)
    return report


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {"prices": prices(), "separate_pair_and_shared_payers": shared_candidates()}
    if not args.pilot:
        result.update({"exterior_timing_controls": between_services(),
                       "all_originals_spent": complete_retirement(),
                       "shortest": shortest(), "two_further_returns": repeats()})
    encoded = json.dumps(result, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(encoded)
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
