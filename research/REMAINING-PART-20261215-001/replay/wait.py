"""Literal checks of the seeded ten-payment wait and its named fourth."""

from argparse import ArgumentParser
from fractions import Fraction
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FRESH-RETURNS-20261215-001/replay"))
from fresh import exact_fresh_daughters, exact_j_type, verify_factor
from past import E_PREFIX, rows_for
from replay import Diagram, Replay, Row, SEED, data, factor, literal_play, pair_weight
from replay import reverse_payment, word_filter
from retired_guard import check_actual_parts, native_lost, parity_tests
from study import Numbering


def tape(m, clear=False):
    seeded = rows_for(((1, 2), (3, 4), (7, 13)))
    given = seeded[-1]
    a, b = (row.fresh for row in seeded[-3:-1])
    w = given.fresh
    first_w = w
    h = (b[2], b[3], b[1], *b[4:])
    ordinary = (a[1:],)
    free = ()
    number = Numbering()
    number.next_name = w[-1] + 1
    steps = []
    rounds = []
    clears = {}
    sizes = []
    main_size = 16
    first_e = None

    def pay(tag, x, y):
        z = number.pay(x, y)
        steps.append((tag, number.tape[-1]))
        return z

    for j in range(m):
        sizes.extend(main_size + 4 * i for i in range(10))
        d = pay("W_with_H_first", w[0], h[0])
        e = pay("W_with_H_second", w[1], h[1])
        if j == 0:
            first_e = e
        u = pay("W_double", *w[2:4])
        x, y, z = (pay("U_double", *u[i:i + 2]) for i in (0, 2, 4))
        receivers = tuple(pay("XY_single", x[i], y[i]) for i in range(3))
        old_w6 = w[5]
        w = pay("departure", w[4], d[0])
        h_tail = h[2:]
        h = d[1:]
        ordinary = (*ordinary, h_tail, e)
        free = (*free, old_w6)
        rounds.append({
            "local_service": len(steps), "spent_U": u, "Z_even": z, "departing_24_groups": (x[3:], y[3:], *receivers),
            "surviving_ordinary": (*ordinary, h, w), "surviving_free": free,
            "six_groups_that_shortened_to_triples": (x, y),
        })
        main_size += 10
        if clear and j > 0:
            sizes.append(main_size)
            fresh = pay("clear_other_triple", old_w6, h_tail[0])
            ordinary, free = (*ordinary[:-2], e, fresh), free[:-1]
            clears[len(steps)] = {
                "old_H_tail": h_tail, "ordinary_after": (*ordinary, h, w), "free_after": free,
            }
            main_size += 2
    sizes.extend(main_size + 4 * i for i in range(4))
    pay("last_member_of_source_issue", first_w[5], first_e[0])
    for i in range(3):
        pay("candidate_fourth" if i == 2 else "candidate_single", a[i + 1], w[i])
    return {
        "prefix": seeded[:-1], "source": given, "rival": b[:2], "control": (a[0], b[1]),
        "rounds": rounds, "steps": steps, "A": a, "B": b, "U": (39, 40, 41, 42, 43, 44), "J": given,
        "source_watch": (43, a[4]), "final_watch": (a[4], first_e[1]), "candidate": a[1:],
        "clears": clears, "actor_sizes": sizes,
    }


def ordinary_factor(diagram, truth, groups, free=()):
    names = (*sum(groups, ()), *free)
    even, _ = parity_tests(diagram, names)
    predicate = even
    for group in groups:
        predicate = diagram.and_(predicate, word_filter(diagram, group, set(range(1, len(group)))))
    verify_factor(diagram, truth, names, predicate)


def check_watch(diagram, truth, worlds, named):
    values = {mode: diagram.meet(t[0], named) for mode, t in truth.items()}
    for mode, world in worlds.items():
        state = world.state
        part = state.part_of(named[0])
        assert values[mode] == (part is not None and part is state.part_of(named[1]))
    return values


def clean_triples(rows, live_part, candidate):
    result = set()
    for i, origin in enumerate(rows):
        group = frozenset(origin.fresh)
        survivors = group & live_part
        if len(survivors) != 3 or survivors == candidate:
            continue
        hits = [group.intersection((row.x, row.y)) for row in rows[i + 1:]]
        hits = [t for t in hits if t]
        if len(hits) == 3 and all(len(t) == 1 for t in hits):
            assert survivors == group.difference(*hits)
            result.add(tuple(sorted(survivors)))
    return result


def run(m, clear=False):
    case = tape(m, clear)
    d = Diagram()
    base = (d.primitive(SEED), frozenset(SEED))
    even = literal_play(d, *base, case["prefix"][:len(E_PREFIX)])
    factor(d, even, case["U"], {2, 4})
    before_j = literal_play(d, *even, case["prefix"][len(E_PREFIX):])
    original, seed_preparation = Replay.start().play(case["prefix"])
    initial = exact_j_type(d, before_j, case)
    j = case["J"]
    choices = {
        "actual": j,
        "rival": Row(*case["rival"], j.fresh, j.fresh_mask),
        "control": Row(*case["control"], j.fresh, j.fresh_mask),
    }
    assert d.meet(before_j[0], case["source_watch"])
    truth = {k: literal_play(d, *before_j, (r,)) for k, r in choices.items()}
    worlds = {k: original.pay(r) for k, r in choices.items()}
    for k, r in choices.items():
        reverse_payment(d, before_j, truth[k], r)
    source_watch = check_watch(d, truth, worlds, case["source_watch"])
    assert source_watch == {"actual": False, "rival": True, "control": False}
    initial["actual_J_daughters"] = exact_fresh_daughters(d, truth["actual"], case)
    source_price = pair_weight(original.state, (j.x, j.y))
    family = frozenset(sum(initial["actual_J_daughters"], ()))
    assert len(family) == 18

    record = []
    departures = []
    clearances = []
    true_tape = [*case["prefix"], j]
    marked = frozenset(case["candidate"])
    expected_end = {item["local_service"]: item for item in case["rounds"]}
    for i, (tag, paid) in enumerate(case["steps"]):
        old = truth.copy()
        old_worlds = worlds.copy()
        payers = (paid.x, paid.y)
        if tag not in {"candidate_single", "candidate_fourth"}:
            assert marked.issubset(old["actual"][1])
            assert marked.isdisjoint(payers)
        if tag == "candidate_fourth":
            before_watch = check_watch(d, old, old_worlds, case["final_watch"])
            assert all(before_watch.values())
            assert set(j.fresh).isdisjoint(old["actual"][1] | old["rival"][1])

        for mode, t in old.items():
            assert set(payers).issubset(t[1]) and d.meet(t[0], payers)
            truth[mode] = literal_play(d, *t, (paid,))
            worlds[mode] = old_worlds[mode].pay(paid)
            reverse_payment(d, t, truth[mode], paid)
        actual = old_worlds["actual"].state
        s = len(actual.part_of(paid.x))
        n = len(family)
        p = Fraction(2, n * (s - 1))
        expected = Fraction(2, (18 + 4 * i) * (case["actor_sizes"][i] - 1))
        assert p == expected and n == 18 + 4 * i
        if not clear:
            round_index, local = divmod(i, 10)
            assert s == 16 + 10 * round_index + 4 * local
        old_family_parts = [part.names for part in actual.parts if part.names.intersection(family)]
        assert frozenset().union(*old_family_parts) == family
        family = family.difference(payers).union(paid.fresh)
        losses = native_lost(old_worlds["actual"], worlds["actual"], paid)
        assert bool(losses) == (tag in {"departure", "candidate_fourth", "clear_other_triple"})
        record.append({
            "family_service": i + 1, "physical_birth": len(case["prefix"]) + i + 2,
            "role": tag, "row": data(paid), "family_size": n, "paying_size": s,
            "family_price": p, "full_system_price": pair_weight(actual, payers), "old_meetings_lost": len(losses),
        })
        if tag == "departure":
            check_actual_parts(d, old["actual"], old_worlds["actual"])
            check_actual_parts(d, truth["actual"], worlds["actual"])
            step = expected_end[i + 1]
            triple_1, triple_2, *_ = step["departing_24_groups"]
            departed = frozenset((*sum(step["departing_24_groups"], ()), *step["Z_even"]))
            assert len(departed) == 30
            assert departed.issubset(actual.part_of(paid.x).names)
            assert set(step["spent_U"]).isdisjoint(old["actual"][1])
            before_parts = old_worlds["actual"].state
            post_parts = worlds["actual"].state
            continuing = post_parts.part_of(case["candidate"][0]).names
            assert departed.isdisjoint(continuing) and marked.issubset(continuing)
            assert continuing == frozenset((*sum(step["surviving_ordinary"], ()), *step["surviving_free"]))
            assert len(continuing) == s - 26
            factor(d, truth["actual"], step["Z_even"], {2, 4})
            ordinary_factor(d, truth["actual"], step["departing_24_groups"])
            ordinary_factor(d, truth["actual"], step["surviving_ordinary"], step["surviving_free"])
            assert all(before_parts.part_of(n).names == actual.part_of(paid.x).names for n in departed)
            provisional_triples = clean_triples(true_tape, actual.part_of(paid.x).names, marked)
            retained_triples = clean_triples((*true_tape, paid), continuing, marked)
            assert set(payers).isdisjoint(frozenset().union(*provisional_triples))
            assert provisional_triples.difference(retained_triples) == {triple_1, triple_2}
            idx = len(departures)
            assert len(provisional_triples) == ((3 if idx == 0 else 4) if clear else idx + 3)
            density = max(Fraction(), Fraction(3 * len(provisional_triples), s + 3)
                          - Fraction(3 * len(retained_triples), len(continuing) - 1))
            opening = s - 36
            if clear and idx > 0:
                assert density == Fraction(6 * (opening - 21), (opening + 39) * (opening + 9))
            else:
                assert density == Fraction(max(0, 3 * (20 - 10 * idx)), (opening + 39) * (opening + 9))
            departures.append({
                **step, "two_departing_physical_triples": (triple_1, triple_2), "total_departing_names": len(departed),
                "main_after": len(continuing), "share_of_departing_triples": Fraction(6, s + 3),
                "provisional_triples": sorted(provisional_triples), "retained_triples": sorted(retained_triples),
                "corrected_share_of_departing_triples": density, "delta_star_with_untouched_five": density * Fraction(11, 50),
            })
        if tag == "clear_other_triple":
            step = case["clears"][i + 1]
            tail = step["old_H_tail"]
            assert tuple(sorted(tail)) in clean_triples(true_tape, actual.part_of(paid.x).names, marked)
            assert paid.y == tail[0]
            factor(d, truth["actual"], tail[1:], {1})
            ordinary_factor(d, truth["actual"], step["ordinary_after"], step["free_after"])
            continuing = worlds["actual"].state.part_of(case["candidate"][0]).names
            assert len(continuing) == s + 2
            provisional = clean_triples(true_tape, actual.part_of(paid.x).names, marked) - {tuple(sorted(tail))}
            retained = clean_triples((*true_tape, paid), continuing, marked)
            assert provisional == retained
            clearances.append({"family_service": i + 1, "two_old_H_names_released": tail[1:],
                               "main_after": len(continuing), "payment": data(paid), "corrected_share": 0})
        if tag == "candidate_fourth":
            after_watch = check_watch(d, truth, worlds, case["final_watch"])
            assert after_watch == {"actual": False, "rival": True, "control": False}
            factor(d, truth["actual"], case["A"][4:], {1})
            factor(d, truth["control"], case["A"][4:], {1})
        true_tape.append(paid)
    assert len(record) == 10 * m + 4 + (m - 1 if clear else 0)
    return {
        "repetitions": m, "seed_prefix": tuple(map(data, case["prefix"])), "J": data(j), "J_type": initial,
        "changing_J_to": case["rival"], "nonrestoring_rival": case["control"],
        "source_watch": case["source_watch"], "source_watch_after": source_watch,
        "departures": departures, "candidate_unchanged_during_wait": case["candidate"],
        "final_watch": case["final_watch"], "final_watch_before": before_watch, "final_watch_after": after_watch,
        "clearances": clearances,
        "later_services": record, "total_leaving_share": sum(v["share_of_departing_triples"] for v in departures),
        "total_corrected_share": sum(v["corrected_share_of_departing_triples"] for v in departures),
        "family_price_given_J": prod(v["family_price"] for v in record),
        "full_system_price_from_seed": seed_preparation * source_price * prod(v["full_system_price"] for v in record),
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    cases = ((1, False), (2, True)) if args.pilot else ((1, False), (2, False), (2, True), (3, True))
    report = {(f"cleared_{m}" if clear else f"ten_payments_{m}"): run(m, clear) for m, clear in cases}
    text = json.dumps(report, indent=2, default=str) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
