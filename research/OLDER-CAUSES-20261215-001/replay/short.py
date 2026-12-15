"""Search at most five local births for a shorter protected whole six."""

import argparse
from collections import Counter
from dataclasses import replace
from itertools import combinations, combinations_with_replacement
import json
from pathlib import Path
import sys


from reset import Decisions, State, apply, build, exact_factor, offers, ordinary, parity, run, seed

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "ONE-COMMON-LOSS-20261214-001/physical"))
from prepare import Payment, Tape, opening, six
from replay import Stage


def pair_classes(state, issuers):
    for part in state.parts:
        groups = [tuple(n for n in issued if n in part.names) for issued in issuers]
        groups = tuple(g for g in groups if g)
        for a, b in combinations_with_replacement(groups, 2):
            if a is not b:
                yield a[0], b[0]
            elif len(a) >= 2:
                yield a[:2]


def response(names, tape, group, bit, change=None):
    diagram = Decisions()
    stage = Stage((), names, diagram.negate(ordinary(diagram, (names,), bit)))
    for index, row in enumerate(tape):
        pair = change[1] if change and change[0] == index else row.pair
        if not set(pair) <= set(stage.live):
            return {"stop": (index + 1, "missing")}
        if not offers(diagram, stage, pair):
            return {"stop": (index + 1, "refused")}
        stage = apply(diagram, stage, pair, row.issue)
    if not set(group) <= set(stage.live):
        return {"stop": (len(tape), "observed_issue_missing")}
    missing = diagram.negate(stage.allowed)
    parities = tuple(q for q in (0, 1) if diagram.conjoin(missing, parity(diagram, group, q)))
    if parities == (0,):
        assert exact_factor(diagram, stage, group, ordinary(diagram, (group,), 0)) == 30
    return {"parities": parities}


def any_internal_odd(names, tape, group, initial):
    cases = Counter()
    native = initial.copy()
    first = None
    for index, row in enumerate(tape):
        part = native.part_of(row.pair[0]).names
        for pair in combinations(sorted(part), 2):
            if set(pair) == set(row.pair):
                continue
            v = response(names, tape, group, 0, (index, pair))
            cases["tried"] += 1
            if 1 in v.get("parities", ()):
                first = (index + 1, pair)
                return first, cases
            cases[v["stop"][1] if v.get("stop") else "independent_even"] += 1
        native.step(*row.pair, row.issue)
    return first, cases


def sample(depth):
    tape, ready = opening()
    diagram = Decisions()
    native = State.seed()
    stage, _ = run(diagram, seed(diagram), native, tape.rows, {}, True)
    assert exact_factor(diagram, stage, ready, ordinary(diagram, (ready,), 0)) == 30
    initial = State.from_parts((native.part_of(ready[0]),))
    tallies = [Counter() for _ in range(depth + 1)]
    first = {}
    candidates = []

    def explore(before, rows, issuers):
        index = len(rows) + 1
        if index > depth:
            return
        fresh = six(45 + 6 * (index - 1))
        for pair in pair_classes(before, issuers):
            after = before.copy()
            after.step(*pair, fresh)
            word = (*rows, Payment(f"local_{index}", pair, fresh))
            tallies[index]["representative_words"] += 1
            for group in (*issuers, fresh):
                if group == ready:
                    continue
                inside = after.part_of(group[0])
                if inside is None or inside.names != frozenset(group):
                    continue
                previous = before.part_of(group[0])
                if previous is not None and previous.names == frozenset(group):
                    continue
                kind = "fresh_issue" if group == fresh else "older_intact_issue"
                tallies[index][kind] += 1
                if kind == "fresh_issue" and len(before.part_of(pair[0])) == 2:
                    tallies[index]["from_opposite_pair"] += 1
                assert response(ready, word, group, 0) == {"parities": (0,)}
                exposed = response(ready, word, group, 1)
                detail = {"kind": kind, "local_births": index, "payers": [r.pair for r in word], "group": group,
                          "old_odd_entrance": exposed}
                if 1 in exposed.get("parities", ()):
                    tallies[index][kind + "_admitting_odd_from_entry"] += 1
                    if kind not in first or index < first[kind]["local_births"]:
                        first[kind] = detail
                    continue
                internal, counted = any_internal_odd(ready, word, group, initial)
                detail.update({"within_family_odd_rival": internal, "internal_counts": counted})
                if internal is None:
                    tallies[index][kind + "_protected"] += 1
                else:
                    tallies[index][kind + "_admitting_odd_from_internal_change"] += 1
                candidates.append(detail)
            explore(after, word, (*issuers, fresh))

    explore(initial, (), (ready,))
    if depth >= 3:
        assert first["fresh_issue"]["local_births"] == 3
    return {"depth": depth, "starting_six": ready, "counts_by_local_birth": tallies[1:],
            "first_unprotected_examples": first, "cases_needing_local_rival_census": candidates}


def physical_three():
    rows, start, cut, ready, watches = build(False)
    result = {}
    for changed in (False, True):
        tape = Tape(rows[:cut])
        if changed:
            tape.rows = [replace(row, pair=(45, 49)) if row.tag == "J_loss" else row for row in tape.rows]
        a = tape.pay("short_double", *ready[:2])
        tape.pay("short_single", ready[2], a[0])
        next_even = tape.pay("short_new_six", *ready[3:5])
        b = tape.pay("probe_A", *next_even[:2])
        c = tape.pay("probe_B", *next_even[2:4])
        tape.pay("short_probe_J", b[0], c[0])
        checks = {"J_loss": watches["J_loss"], "short_probe_J": (next_even[4], b[1])}
        d = Decisions()
        _, ledger = run(d, seed(d), State.seed(), tape.rows, checks, True)
        assert all(v["before_after"] == (True, changed) for v in ledger["watches"].values())
        assert start == 6
        result["rival" if changed else "actual"] = ledger
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, choices=range(1, 6), default=5)
    args = parser.parse_args()
    result = sample(args.depth)
    if args.depth >= 3:
        result["three_birth_seed_control"] = physical_three()
    print(json.dumps(result, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    main()
