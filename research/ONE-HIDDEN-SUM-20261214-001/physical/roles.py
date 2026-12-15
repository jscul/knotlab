"""Check which Q4 and Q5 crosses save meetings of released spectator groups."""

import argparse
from fractions import Fraction
import json
from itertools import combinations, product
from math import comb

from orders import Decisions, State, Tape, each, exact_factor, expand_odd_stock, mixed, offers, opening, parity, run, seed


def control(size, rival, actual_cases=None):
    tape, root = opening()
    a = tape.pay("initial_A", *root[:2])
    b = tape.pay("initial_B", *root[2:4])
    tape.pay("source_J", a[0], a[4] if rival else b[0])
    source_watch = {"source_J": (root[4], a[5])}
    s = tape.pay("source_redeem", *root[4:])
    a, b, c = tuple(tape.pay(f"original_{i + 1}", *s[2 * i:2 * i + 2]) for i in range(3))
    if size == 4:
        (c1, c2), _ = expand_odd_stock(tape, c, "expand_C")
        groups, arms = (a, b, c1, c2), (0, 1, 2, 2)
    else:
        expanded_a, _ = expand_odd_stock(tape, a, "expand_A")
        expanded_b, _ = expand_odd_stock(tape, b, "expand_B")
        groups, arms = (*expanded_a, *expanded_b, c), (0, 0, 1, 1, 2)
    names = tuple(n for group in groups for n in group)
    d, native = Decisions(), State.seed()
    stage, before = run(d, seed(d), native, tape.rows, source_watch, True)
    assert before["watches"]["source_J"]["before_after"] == (True, rival)
    missing = d.negate(stage.allowed)
    patterns = []
    for bits in product((0, 1), repeat=size):
        projected = each(d, (parity(d, g, bit) for g, bit in zip(groups, bits, strict=True)))
        if d.conjoin(missing, projected):
            patterns.append(bits)
    wanted = {bits for bits in product((0, 1), repeat=size) if sum(bits) == 1}
    if rival:
        wanted.add((0,) * size)
        wanted |= {tuple(int(k in (i, j)) for k in range(size)) for i, j in combinations(range(size), 2) if arms[i] != arms[j]}
    assert set(patterns) == wanted
    if not rival:
        complete = d.negate(each(d, (d.negate(each(d, [parity(d, g, bit) for g, bit in zip(groups, bits, strict=True)]))
                                     for bits in wanted)))
        requirement = each(d, (complete, *(mixed(d, g) for g in groups)))
        exact_factor(d, stage, names, requirement)
    cases = {}
    for i, j in (*combinations(range(size), 2), *((k, k) for k in range(size))):
        role = f"{i + 1},{j + 1}"
        current = Tape(tape.rows)
        if i == j:
            pair = groups[i][:2]
            spectators = {}
        else:
            pair = groups[i][0], groups[j][0]
            spectators = {(p, q): (groups[p][1], groups[q][1]) for p, q in combinations(range(size), 2)
                          if set((p, q)).isdisjoint((i, j))}
        current.pay("trial", *pair)
        after = native.copy()
        after_stage, measured = run(d, stage, after, current.rows[-1:], {}, True)
        watcher_flags = {role: (offers(d, stage, watch), offers(d, after_stage, watch)) for role, watch in spectators.items()}
        assert all(before for before, _ in watcher_flags.values())
        measured["spectator_watches"] = [{"group_pair": (p + 1, q + 1), "watch": watch,
                                          "before_after": watcher_flags[(p, q)]} for (p, q), watch in spectators.items()]
        prior = native.part_of(pair[0]).names.difference(pair)
        lost = comb(len(prior), 2) - sum(comb(len(part.names & prior), 2) for part in after.parts)
        if not rival:
            expected_loss = comb(6 * size - 2, 2) - comb(10, 2) - (size - 2) * comb(6, 2)
            assert lost == (0 if i == j else expected_loss)
            lost_pairs = tuple(p for p in combinations(sorted(prior), 2) if after.part_of(p[0]) is not after.part_of(p[1]))
            assert len(lost_pairs) == lost
            assert all(not survives for _, survives in watcher_flags.values())
            measured["actual_lost_pairs"] = lost_pairs
        else:
            saved = {p for p in actual_cases[role]["actual_lost_pairs"] if offers(d, stage, p) and offers(d, after_stage, p)}
            assert bool(saved) == (i != j), role
            measured["saved_actual_meetings"] = len(saved)
            measured["first_saved_actual_meeting"] = min(saved) if saved else None
            for (p, q), (_, survives) in watcher_flags.items():
                expected = arms[i] not in (arms[p], arms[q]) if arms[i] == arms[j] else arms[p] == arms[q] and arms[p] not in (arms[i], arms[j])
                assert survives == expected
                named_pairs = {tuple(sorted(pair)) for pair in product(groups[p], groups[q])}
                assert saved.intersection(named_pairs) == (named_pairs if expected else set())
        cases[role] = {"old_meetings_lost": lost, **measured}
    rank = len(tape.rows)
    return {"rival": rival, "rank_before_role_payment": rank, "groups": groups, "arm_by_group": arms, "parity_patterns": patterns,
            "named_initial_tape": before, "global_prices_include_all_competition": True, "cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--groups", type=int, choices=(4, 5), default=4)
    size = parser.parse_args().groups
    actual = control(size, False)
    result = {"actual": actual, "rival": control(size, True, actual["cases"])}
    cases = result["rival"]["cases"].values()
    result["cross_roles_saving_a_spectator_pair"] = sum(any(w["before_after"][1] for w in row["spectator_watches"]) for row in cases)
    result["saved_spectator_pair_roles"] = sum(w["before_after"][1] for row in cases for w in row["spectator_watches"])
    assert result["cross_roles_saving_a_spectator_pair"] == {4: 2, 5: 6}[size]
    assert result["saved_spectator_pair_roles"] == {4: 2, 5: 10}[size]
    for state in (result["actual"], result["rival"]):
        state["full_prices"] = {key: str(Fraction(state["named_initial_tape"]["price"]) * Fraction(row["price"]))
                                for key, row in state["cases"].items()}
    print(json.dumps(result, separators=(",", ":")))
