"""Exact counts for the last rival that still saves the separated-pair watch."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "FIRST-USE-20261215-001/replay"))
from first import Diagram, Replay, SEED, checked, meeting, pay, row
from fresh import odds_at_fixed_exterior
from replay import pair_weight, word_filter
from retired_guard import check_actual_parts, parity_tests


PREFIX = (
    (1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8), (39, 40),
    (41, 42), (45, 51), (57, 58), (59, 60), (61, 62), (43, 44),
    (81, 82), (83, 87), (84, 88), (85, 86), (93, 94), (95, 96),
    (111, 117), (99, 100), (101, 102), (103, 104), (92, 123),
    (89, 90), (153, 154), (155, 156), (159, 165),
)
E_RANK, X_RANK, D_RANK, J_RANK = 16, 24, 25, 28
SOURCE_WATCH = (157, 161)
SOURCE_WATCHES = {9: ((43, 47),), E_RANK: ((85, 91), (85, 97)),
                  X_RANK: ((89, 97),), J_RANK: (SOURCE_WATCH,)}
T = (157, 158)
A = row(26, PREFIX[25]).fresh
B = row(27, PREFIX[26]).fresh
C = row(J_RANK, PREFIX[-1]).fresh
F = row(J_RANK + 1, T).fresh
SIXTEEN = frozenset((*A[1:], *B[1:], *C))
J_RIVALS = tuple((*combinations(A, 2), *combinations(B, 2)))
STRONG = frozenset(pair for pair in J_RIVALS if SOURCE_WATCH[1] not in pair)


def entrance_parts(rival):
    first_group, untouched = (A, B) if rival[0] in A else (B, A)
    coupled = frozenset(first_group[1:] + C).difference(rival)
    return coupled, frozenset(untouched[1:])


def exit_reason(waits, parts):
    """Follow the equal-T section through at most two exterior payments."""
    left, right = parts
    for a, b in waits:
        if a in left and b in left:
            left = left.union(F)
        elif a in right and b in right:
            right = right.union(F)
        elif (a not in left and a not in right) or (b not in left and b not in right):
            return "missing"
        else:
            return "cross"
    return "survives"


def survivor_counts(waits):
    weak = tuple(pair for pair in J_RIVALS if exit_reason(waits, entrance_parts(pair)) == "survives")
    strong = tuple(pair for pair in weak if pair in STRONG)
    omission = exit_reason(waits, (frozenset(A[1:]), frozenset(B[1:]))) == "survives"
    return strong, weak, omission


def local_price(depth, start, *, whole_suffix=False):
    draws = tuple((16 + 4 * i, start + 4 * i) for i in range(depth))
    if whole_suffix:
        draws += tuple((s, start + 4 * (depth + i)) for i, s in enumerate((2, 6, 10, 14)))
    return prod(Fraction(2, n * (s - 1)) for s, n in draws)


def counts(prefix_limit=0):
    histogram = [Counter() for _ in range(3)]
    last_exclusions = [Counter() for _ in range(3)]
    replay_outcomes = [Counter() for _ in range(3)]
    examples = {}

    def record(waits, earlier=(STRONG, J_RIVALS, True)):
        strong, weak, omission = survivor_counts(waits)
        depth = len(waits)
        histogram[depth][len(strong), len(weak), omission] += 1
        assert bool(strong) == bool(weak)
        payers = set(name for pair in waits for name in pair)
        for rival in J_RIVALS:
            if not payers.isdisjoint(rival):
                result = "missing payer"
            else:
                result = "saved" if rival in weak else "lost again"
            replay_outcomes[depth]["weak " + result] += 1
            if rival in STRONG:
                replay_outcomes[depth]["strong " + result] += 1
        result = "saved" if omission else "missing payer" if not payers.isdisjoint(C) else "lost again"
        replay_outcomes[depth]["omission " + result] += 1
        for label, incoming, outgoing in zip(("strong", "weak"), earlier, (strong, weak)):
            if not incoming or outgoing:
                continue
            reasons = sorted({exit_reason(waits, entrance_parts(pair)) for pair in incoming})
            last_exclusions[depth][f"{label}: " + " and ".join(reasons)] += 1
        if depth == 2:
            key = ("dies at second" if earlier[0] and not strong else
                   "already dead" if not earlier[0] else "survives both")
            examples.setdefault(f"{key}, strong {len(strong)}, weak {len(weak)}, omission {omission}", waits)
        return strong, weak, omission

    record(())
    for index, first in enumerate(combinations(sorted(SIXTEEN), 2)):
        if prefix_limit and index == prefix_limit:
            break
        one = record((first,))
        live = SIXTEEN.difference(first).union(F)
        for second in combinations(sorted(live), 2):
            record((first, second), one)

    rows = {}
    for depth, hist in enumerate(histogram):
        total = sum(hist.values())
        kept = {label: sum(n for key, n in hist.items() if key[i])
                for i, label in enumerate(("strong", "weak", "omission"))}
        rows[depth] = {
            "total": total, "any_saved": kept,
            "counts_by_number_of_rivals": [
                {"strong": s, "weak": w, "omission_saves": o, "tapes": n}
                for (s, w, o), n in sorted(hist.items())
            ],
            "last_exclusions_on_this_service": dict(last_exclusions[depth]),
            "literal_outcomes_across_tapes_and_rivals": dict(replay_outcomes[depth]),
            "each_exact_global_prefix": local_price(depth, 120),
            "each_exact_global_prefix_then_test": local_price(depth, 120, whole_suffix=True),
            "each_exact_family_prefix": local_price(depth, 18),
            "each_exact_family_prefix_then_test": local_price(depth, 18, whole_suffix=True),
            "local_conditional_fractions": {label: Fraction(n, total) if total else None
                                            for label, n in kept.items()},
        }
    if prefix_limit:
        return {"pilot_first_services": prefix_limit, "depths": rows}
    assert [r["total"] for r in rows.values()] == [1, 120, 22800]
    return {"depths": rows, "examples_at_two_services": examples, "global_waits": global_waits(rows)}


def global_waits(rows):
    """Draw at most two global services outside T, allowing unrelated draws."""
    n, sibling, other = 120, 16, 102
    s1, o1 = Fraction(sibling, n), Fraction(other, n)
    first = {"sixteen": s1, "unrelated": o1}
    two = {
        "sixteen then sixteen": s1 * Fraction(sibling + 4, n + 4),
        "sixteen then unrelated": s1 * Fraction(other, n + 4),
        "unrelated then sixteen": o1 * Fraction(sibling, n + 4),
        "unrelated then unrelated": o1 * Fraction(other + 4, n + 4),
    }
    first_kept = {}
    two_kept = {}
    for label in ("strong", "weak", "omission"):
        p1 = rows[1]["local_conditional_fractions"][label]
        p2 = rows[2]["local_conditional_fractions"][label]
        first_kept[label] = s1 * p1 + o1
        two_kept[label] = (two["sixteen then sixteen"] * p2 +
                           (two["sixteen then unrelated"] + two["unrelated then sixteen"]) * p1 +
                           two["unrelated then unrelated"])
    return {"one": first, "two": two, "one_with_save_still_available": first_kept,
            "two_with_save_still_available": two_kept}


def snapshot(diagram):
    return (diagram.primitive(SEED), frozenset(SEED)), Replay.start()


def watch_status(diagram, stage, names):
    if not set(names) <= stage[0][1]:
        return "missing"
    return "offered" if meeting(diagram, stage, names) else "refused"


def apply_prefix(diagram, beginning, *, change=None, start_rank=1, omit=None):
    states = {}
    stage = beginning
    for rank in range(start_rank, J_RANK + 1):
        if rank == omit:
            continue
        pair = change[1] if change and rank == change[0] else PREFIX[rank - 1]
        after, reason = pay(diagram, stage, row(rank, pair), reverse=True)
        if reason:
            return stage, states, (rank, pair, reason)
        if rank in SOURCE_WATCHES or rank == D_RANK:
            states[rank] = (stage, after)
        stage = after
    return stage, states, None


def apply_target(diagram, beginning, waits, *, prices=False):
    rank = J_RANK
    stage = beginning
    draw_prices = []

    def advance(pair):
        nonlocal rank, stage
        rank += 1
        payment = row(rank, pair)
        after, reason = pay(diagram, stage, payment)
        if reason:
            return payment, reason
        if prices:
            draw_prices.append(pair_weight(stage[1].state, pair))
        stage = after
        return payment, None

    for pair in waits:
        _, failure = advance(pair)
        if failure:
            return {"stop": (rank, pair, failure)}
    redemption, failure = advance(T)
    if failure:
        return {"stop": (rank, T, failure)}
    available = []
    for parity, predicate in enumerate(parity_tests(diagram, redemption.fresh)):
        if diagram.and_(diagram.negate(stage[0][0]), predicate):
            available.append(parity)
    if 1 in available:
        assert odds_at_fixed_exterior(diagram, stage[0], redemption.fresh)
    first, failure = advance(redemption.fresh[:2])
    if failure:
        return {"stop": (rank, redemption.fresh[:2], failure), "R_parities": available}
    second, failure = advance(redemption.fresh[2:4])
    if failure:
        return {"stop": (rank, redemption.fresh[2:4], failure), "R_parities": available}
    watch = redemption.fresh[4], first.fresh[2]
    before = watch_status(diagram, stage, watch)
    pair = first.fresh[0], second.fresh[0]
    _, failure = advance(pair)
    if failure:
        return {"stop": (rank, pair, failure), "R_parities": available}
    after = watch_status(diagram, stage, watch)
    return {"stop": None, "watch": watch, "target": [before, after], "R_parities": available,
            "keeps_watch": before == after == "offered", "global_draw_prices": draw_prices}


def prefix_watches(diagram, states):
    return {rank: [(pair, watch_status(diagram, before, pair), watch_status(diagram, after, pair))
                   for pair in SOURCE_WATCHES[rank]]
            for rank, (before, after) in states.items() if rank in SOURCE_WATCHES}


def section_has_actual_sixteen(diagram, stage):
    missing = diagram.negate(stage[0][0])
    equal_t, _ = parity_tests(diagram, T)
    section = diagram.and_(missing, equal_t)
    if not section:
        return False
    expected, _ = parity_tests(diagram, sorted(SIXTEEN))
    for group in (A[1:], B[1:], C):
        expected = diagram.and_(expected, word_filter(diagram, group, set(range(1, len(group)))))
    return diagram.and_(expected, diagram.exists(section, SIXTEEN)) == section


def physical(pilot):
    d = Diagram()
    actual, states, failure = apply_prefix(d, snapshot(d))
    assert failure is None
    pre_j, after_j = states[J_RANK]
    assert after_j == actual
    assert actual[1].state.part_of(T[0]).names == frozenset(T)
    assert actual[1].state.part_of(C[0]).names == SIXTEEN
    check_actual_parts(d, *actual)
    own = prefix_watches(d, states)
    assert own[J_RANK] == [(SOURCE_WATCH, "offered", "refused")]
    pre_j_names = sorted(pre_j[1].state.part_of(A[0]).names)
    assert set(pre_j_names) == set((*A, *B, *T))
    candidates = [pair for pair in combinations(pre_j_names, 2) if pair != PREFIX[-1]]
    assert len(candidates) == 90
    new = {}
    for rival in candidates[:pilot] if pilot else candidates:
        alternate = checked(d, pre_j, row(J_RANK, rival), reverse=True)
        source = watch_status(d, alternate, SOURCE_WATCH)
        verdict = apply_target(d, alternate, ())
        saves = verdict.get("keeps_watch", False)
        assert saves == (rival in J_RIVALS), (rival, verdict)
        assert (saves and source == "offered") == (rival in STRONG)
        new[rival] = alternate

    wait_examples = {
        "identity": (),
        "cross_both_fives": ((160, 166),),
        "crosses_to_issue_in_either_order": ((160, 171), (166, 173)),
        "crosses_to_issue_reverse": ((166, 173), (160, 171)),
        "fresh_name_keeps_one_side": ((160, 171), (161, 177)),
        "two_internal_doubles": ((160, 162), (166, 168)),
        "one_strong_three_weak": ((160, 162), (163, 171)),
        "independent_outside_blocker": ((91, 112),),
        "blocker_then_local_cross": ((91, 112), (160, 166)),
        "local_cross_then_blocker": ((160, 166), (91, 112)),
    }
    if pilot:
        wait_examples = dict(list(wait_examples.items())[:2])
    actual_results = {tag: apply_target(d, actual, waits, prices=True) for tag, waits in wait_examples.items()}
    assert all(item.get("target") == ["offered", "refused"] for item in actual_results.values())
    commutation = {}
    if not pilot:
        # Keep the issue names assigned to their payers in both orders.
        # The R test then uses exactly the same fresh slots.
        for key, tags in {
            "one_sixteen_part": ("crosses_to_issue_in_either_order", "crosses_to_issue_reverse"),
            "two_independent_actual_parts": ("blocker_then_local_cross", "local_cross_then_blocker"),
        }.items():
            waits = wait_examples[tags[0]]
            a, b = (row(J_RANK + i, pair) for i, pair in enumerate(waits, 1))
            first = checked(d, checked(d, actual, a), b)
            second = checked(d, checked(d, actual, b), a)
            assert first[0] == second[0]
            commutation[key] = {
                "fixed_receipts_by_paid_pair": [((r.x, r.y), r.fresh) for r in (a, b)],
                "same_full_actual_relation_by_this_match": True,
                "both_orders_test_watch": [actual_results[tag]["watch"] for tag in tags],
                "both_orders_next_two_global_prices": [
                    prod(actual_results[tag]["global_draw_prices"][:2]) for tag in tags
                ],
            }
    traced = {}
    for tag, waits in wait_examples.items():
        observed_local = SIXTEEN.union(F)
        local = tuple(pair for pair in waits if set(pair) <= observed_local)
        strong, weak, omission_saves = survivor_counts(local)
        examples = [(159, 161), (159, 164), (165, 166), (165, 170), (162, 163)]
        if tag in ("crosses_to_issue_in_either_order", "fresh_name_keeps_one_side", "one_strong_three_weak"):
            examples = J_RIVALS
        traced[tag] = {}
        for rival in examples[:2] if pilot else examples:
            if rival not in new:
                new[rival] = checked(d, pre_j, row(J_RANK, rival), reverse=True)
            result = apply_target(d, new[rival], waits)
            assert result.get("keeps_watch", False) == (rival in weak), (tag, rival, result)
            if rival in J_RIVALS:
                absent = any(not set(pair).isdisjoint(rival) for pair in waits)
                assert bool(result["stop"]) == absent, (tag, rival, result)
            source = watch_status(d, new[rival], SOURCE_WATCH)
            assert (result.get("keeps_watch", False) and source == "offered") == (rival in strong)
            traced[tag][str(rival)] = {"source_watch": source, **result}
        result = apply_target(d, pre_j, waits)
        assert result.get("keeps_watch", False) == omission_saves
        traced[tag]["omit_J"] = result

    earlier = {}
    old_controls = (
        ("e_A", (E_RANK, (97, 98)), None),
        ("e_B", (E_RANK, (88, 91)), None),
        ("X_bypass", (X_RANK, (135, 136)), None),
        ("prior_incoming", (9, (45, 46)), None),
        ("omit_e", None, E_RANK), ("omit_X", None, X_RANK),
    )
    for title, change, omit in old_controls[:1] if pilot else old_controls:
        end, stages, fail = apply_prefix(d, snapshot(d), change=change, omit=omit)
        if fail:
            earlier[title] = {"stop_before_J": fail, "source_watches": prefix_watches(d, stages)}
            continue
        d_stage = stages[D_RANK][1]
        d_odd = odds_at_fixed_exterior(d, d_stage[0], row(D_RANK, PREFIX[D_RANK - 1]).fresh)
        full_match = section_has_actual_sixteen(d, end)
        assert d_odd == full_match
        measurements = {tag: apply_target(d, end, waits) for tag, waits in wait_examples.items()}
        for tag, item in measurements.items():
            if (91, 112) not in wait_examples[tag]:
                assert item.get("keeps_watch", False) == full_match, (title, tag, item)
        earlier[title] = {"odd_D_at_fixed_exterior": d_odd, "equal_T_full_actual_sixteen": full_match,
                          "source_watches": prefix_watches(d, stages), "waits": measurements}
    return {
        "actual": actual_results, "wait_examples": wait_examples, "new_rivals": traced,
        "actual_whole_relation_under_both_orders": commutation,
        "new_rivals_at_zero_checked": min(pilot, 90) if pilot else 90, "older": earlier,
        "initial_actual_part_sizes": sorted(len(part.names) for part in actual[1].state.parts),
        "initial_odd_sections_on_zero_wait_new_rivals": 30 if not pilot else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=int, default=0)
    parser.add_argument("--mode", choices=("count", "replay", "both"), default="both")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {"ledger_prefix_from_seed": PREFIX}
    if args.mode != "replay":
        result["counts"] = counts(args.pilot)
    if args.mode != "count":
        result["physical"] = physical(args.pilot)
    rendered = json.dumps(result, default=str, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
