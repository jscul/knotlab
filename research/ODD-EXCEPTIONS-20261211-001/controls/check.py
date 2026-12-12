#!/usr/bin/env python3
"""Direct controls for block messages, exception tests and physical pair offers."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from math import prod
import os
from pathlib import Path
import random
from subprocess import run
import sys

from messages import Model, Rule, bit, components, e8, exception_test, from_test, literal_counts, ownership, restricted_missing
from algebra_check import balanced_identity, sharp_identity


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001" / "replay"))
from diagram import Diagram, physical_read


class E8Diagram(Diagram):
    def physical_knot(self, names):
        assert len(names) == 8
        return self.weight(names, (0, 1, 3, 5, 7, 8))


def pins_at(word, names):
    return {name: bit(word, i) for i, name in enumerate(names)}


def word_at(word, names):
    return "".join(str(bit(word, i)) for i in range(len(names)))


def verify_sparse_signatures(model):
    for v, rule in enumerate(model.rules):
        exterior = model.local_outside[v]
        groups = tuple(model.group_names[v].values())
        tally = Counter()
        for word in set(range(1 << len(rule.names))) - rule.allowed:
            bits = pins_at(word, rule.names)
            a = sum(bits[name] << i for i, name in enumerate(exterior))
            y = sum((sum(bits[name] for name in group) % 2) << i for i, group in enumerate(groups))
            tally[a, y] += 1
        all_hidden_in_class = 1 << (len(rule.names) - len(exterior) - len(groups))
        for a, y in product(range(1 << len(exterior)), range(1 << len(groups))):
            assert ((a, y) not in model.present[v]) == (tally[a, y] == all_hidden_in_class)


def verify_literal_interfaces(model, labels, pins):
    for v in range(model.n):
        other = tuple(row for w, row in enumerate(model.rules) if w != v)
        branches = [tuple(other[w] for w in comp) for comp in components(other)]
        for b, interface in model.group_names[v].items():
            branch, = [branch for branch in branches if interface[0] in ownership(branch)]
            observed = literal_counts(branch, exterior=interface, pins=pins)
            assert all(bool(count) == (word.bit_count() % 2 == labels[v, b]) for word, count in enumerate(observed))


def compare_words(rules, see_words=False):
    assert all(rule.k2() for rule in rules)
    model = Model(rules)
    verify_sparse_signatures(model)
    literal = literal_counts(rules)
    missing = [word for word, count in enumerate(literal) if not count]
    for word, count in enumerate(literal):
        pins = pins_at(word, model.exterior)
        expected = int(count == 0)
        accepted = model.certificates(pins)
        assert len(accepted) == model.missing(pins) == expected
        if accepted:
            verify_literal_interfaces(model, accepted[0], pins)
    assert model.missing() == len(missing)
    partial = [{}]
    for name in model.exterior[:2]:
        partial.extend(({name: 0}, {name: 1}))
    if len(model.exterior) > 1:
        partial.append(dict(zip(model.exterior, (0, 1))))
    weights = {name: (1 + (i % 3), 4 - (i % 2)) for i, name in enumerate(model.exterior)}
    for pins in partial:
        selected = [pins_at(word, model.exterior) for word in missing]
        chosen = [word for word in selected if all(word[n] == value for n, value in pins.items())]
        expected = sum(prod(weights[name][value] for name, value in word.items()) for word in chosen)
        assert model.missing(pins) == len(chosen) and model.missing(pins, weights) == expected
    result = {"holders": len(rules), "physical_names": len(ownership(rules)), "exterior_names": model.exterior,
              "block_member_sizes": tuple(map(len, model.block_holders)), "tested_visible_words": len(literal),
              "missing_words": len(missing), "complete_physical_assignments": sum(literal),
              "literal_component_interface_checks": len(missing) * len(model.links),
              "partial_pins_checked_with_and_without_weights": len(partial)}
    if see_words:
        result.update(missing_table=[word_at(word, model.exterior) for word in missing],
                      completion_multiplicity=literal)
    return result


def knotlab_three(names, missing):
    cnf = "; ".join(" ".join(("~" if value == "1" else "") + name for name, value in zip(names, word))
                    for word in missing)
    tools_path = Path(__file__).resolve().parents[3] / "tools"
    command = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf,
               "--loops", *names[:-1], "--contact", names[-1], "--json"]
    result = json.loads(run(command, env={**os.environ, "PYTHONPATH": str(tools_path)}, capture_output=True,
                            text=True, check=True).stdout)
    verdict = [result[name] for name in ("binding", "loss_on_erasure", "coexistence")]
    assert verdict == [True, True, True]
    assert set(result["allowed"]) == {format(i, "03b") for i in range(8)} - set(missing)
    return verdict


def parallel_bridge():
    rules = (from_test((0, 3, 4), lambda w: w.bit_count() % 2 == 0),
             from_test((1, 3, 4, 5), lambda w: (w & 7).bit_count() % 2 != 0 or bit(w, 3) == 0),
             from_test((2, 5), lambda w: w.bit_count() % 2 == 0))
    new = from_test((0, 1, 6, 7), lambda w: w.bit_count() % 2 == 0)
    original = compare_words(rules, see_words=True)
    grown = compare_words((*rules, new), see_words=True)
    assert original["missing_table"] == ["001", "111"] and grown["missing_table"] == ["100", "111"]
    original["knotlab_K1_K2_K3"] = knotlab_three("abc", original["missing_table"])
    grown["knotlab_K1_K2_K3"] = knotlab_three("ctu", grown["missing_table"])
    internal_pins_tested = 0
    for selected in ((), (3,), (3, 4), (5,), (3, 4, 5)):
        for letters in product((0, 1), repeat=len(selected)):
            pins = dict(zip(selected, letters))
            expected = sum(count == 0 for count in literal_counts(rules, pins=pins))
            assert restricted_missing(rules, pins) == expected
            internal_pins_tested += 1
    return rules, {"before": original, "after_even_parity_write": grown, "internal_pin_cases": internal_pins_tested}


def supports(n, links, exterior_counts):
    holders = [[] for _ in range(n)]
    for name, (v, w) in enumerate(links):
        holders[v].append(name)
        holders[w].append(name)
    start = len(links)
    for v, amount in enumerate(exterior_counts):
        holders[v].extend(range(start, start + amount))
        start += amount
    return tuple(tuple(row) for row in holders)


def templates():
    return (
        ("singleton", ((0, 1, 2),)),
        ("bridge_chain", supports(4, ((0, 1), (1, 2), (2, 3)), (2, 1, 1, 2))),
        ("cycle_and_parallel_attachment", supports(4, ((0, 1), (1, 2), (2, 0), (2, 3), (2, 3)), (1, 2, 0, 1))),
        ("two_cycles_and_parallel", supports(5, ((0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 2), (2, 0)), (1, 1, 0, 1, 2))),
        ("parallel_only_closed", supports(2, ((0, 1), (0, 1), (0, 1)), (0, 0))),
    )


def arbitrary_tables(trials):
    rng = random.Random(204012)
    output = []
    mixed_parity_forbidden = 0
    tested_exception_pins = 0
    tested_exception_proposals = 0
    verified_impossible_branches = 0
    for label, rows in templates():
        for _ in range(trials):
            rules = []
            for names in rows:
                words = list(range(1 << len(names)))
                rng.shuffle(words)
                excluded = set()
                for word in words:
                    if rng.randrange(3) and all(((1 << i) ^ word) not in excluded for i in range(len(names))):
                        excluded.add(word)
                mixed_parity_forbidden += len({word.bit_count() % 2 for word in excluded}) == 2
                rules.append(Rule(names, frozenset(set(words) - excluded)))
            output.append({"shape": label, "type": "general explicit K2 tables", **compare_words(rules)})

            charges = tuple(rng.randrange(2) for _ in rows)
            parity_rules = tuple(from_test(names, lambda w: w.bit_count() % 2 == charge or rng.randrange(3) == 0)
                                 for names, charge in zip(rows, charges))
            output.append({"shape": label, "type": "whole parity and arbitrary exceptions", **compare_words(parity_rules)})
            exterior = Model(parity_rules).exterior
            actual = literal_counts(parity_rules)
            for word, count in enumerate(actual):
                pins = pins_at(word, exterior)
                feasible, detail = exception_test(parity_rules, charges, pins)
                assert feasible == bool(count)
                tested_exception_pins += 1
                tested_exception_proposals += sum(len(component["accepted"]) + len(component["failed"]) for component in detail)
                if not feasible:
                    for c in detail:
                        for v, proposed, branches in c["failed"]:
                            local_free = tuple(name for name in parity_rules[v].names if name not in pins)
                            selected = pins | pins_at(proposed, local_free)
                            for branch in branches:
                                branch_rules = tuple(parity_rules[w] for w in branch)
                                assert literal_counts(branch_rules, exterior=(), pins=selected) == [0]
                                verified_impossible_branches += 1
    return {"deterministic_seed": 204012, "cases": output, "mixed_parity_forbidden_tables": mixed_parity_forbidden,
            "exception_pins": tested_exception_pins, "exception_row_proposals": tested_exception_proposals,
            "literal_unsatisfiable_exception_branches": verified_impossible_branches}


def non_k2_census():
    good_pairs = 0
    necessary_misses = 0
    duplication = 0
    for state_a, state_b in product(range(16), repeat=2):
        rules = (from_test((0, 2), lambda w: bit(state_a, w)), from_test((1, 2), lambda w: bit(state_b, w)))
        k2 = all(rule.k2() for rule in rules)
        good_pairs += k2
        model = Model(rules)
        for word, count in enumerate(literal_counts(rules)):
            pins = pins_at(word, model.exterior)
            labels = len(model.certificates(pins))
            assert labels == model.missing(pins)
            if k2:
                assert labels == int(count == 0)
            assert not (labels and count)
            necessary_misses += count == 0 and not labels
            duplication += labels > 1
    require_one = from_test((0, 2), lambda w: bit(w, 0))
    all_rows = from_test((1, 2), lambda w: True)
    require_two = from_test((1, 2), lambda w: bit(w, 0))
    pins = {0: 0, 1: 0}
    assert literal_counts((require_one, all_rows))[0] == literal_counts((require_one, require_two))[0] == 0
    assert Model((require_one, all_rows)).missing(pins) == 0
    assert Model((require_one, require_two)).missing(pins) == 2
    return {"pairs_of_binary_tables": 256, "both_k2": good_pairs, "visible_cases": 1024,
            "missing_without_certificate": necessary_misses, "words_with_multiple_certificates": duplication,
            "witness_visible_word": "00", "require_a_1_other_full_certificates": 0,
            "require_a_and_b_1_certificates": 2}


def exception_counter_controls():
    chain = (from_test((0,), lambda w: w == 1), from_test((0, 1), lambda w: w != 1),
             from_test((1,), lambda w: w == 0))
    okay, found = exception_test(chain, (1, 0, 0), {})
    assert not okay and literal_counts(chain) == [0] and found[0]["failed"] == [(1, 2, ((0,), (2,)))]
    rows = [tuple(range(8)), (0, 1, *range(8, 14)), (8, 9, *range(14, 20))]
    rules = tuple(e8(row) for row in rows)
    all_zero = dict.fromkeys(range(20), 0)
    okay, disconnected = exception_test(rules, (1, 1, 1), all_zero)
    assert okay and literal_counts(rules, pins=all_zero) == [1]
    assert len(disconnected) == 3 and all(len(component["accepted"]) == 1 for component in disconnected)
    return {"one_exception_fails_in_two_components": found, "shared_pins_leave_three_required_exceptions": disconnected}


def append(rows, pair):
    at = max(rows[-1]) + 1
    fresh = tuple(range(at, at + 6))
    rows.append((*sorted(pair), *fresh))
    return fresh


def physical_history(pilot):
    rows = [tuple(range(8))]
    append(rows, (0, 1))
    for j in range(2 if pilot else 4):
        append(rows, (2 + j, 8 + j))
    if not pilot:
        append(rows, (6, 7))
    tests = []
    for n in range(1, len(rows) + 1):
        roster = rows[:n]
        rules = tuple(e8(row) for row in roster)
        current = Model(rules)
        observed = current.exterior
        diagram = E8Diagram()
        allowed = physical_read(diagram, roster, observed)
        missing = diagram.negate(allowed)
        missing_count = diagram.count(missing, observed)
        assert 0 < missing_count < (1 << len(observed)) and current.missing() == missing_count
        if n <= 2:
            assert sum(count == 0 for count in literal_counts(rules)) == missing_count
        memberships = ownership(rules)
        tried_same, tried_cross, offers = 0, 0, set()
        fresh = tuple(range(max(roster[-1]) + 1, max(roster[-1]) + 7))
        for pair in combinations(observed, 2):
            tried_same += memberships[pair[0]] == memberships[pair[1]]
            tried_cross += memberships[pair[0]] != memberships[pair[1]]
            row = (*pair, *fresh)
            next_seen = tuple(name for name in observed if name not in pair) + fresh
            trial = E8Diagram()
            joint = trial.both(diagram.copy_to(allowed, trial), trial.physical_knot(row))
            projected = trial.hide(trial.hide(joint, pair[0]), pair[1])
            new_missing = trial.negate(projected)
            direct = trial.count(new_missing, next_seen)
            message_count = Model((*rules, e8(row))).missing()
            assert message_count == direct, (n, pair, message_count, direct)
            assert projected != 0
            assert trial.both(new_missing, trial.parity(next_seen, (n + 1) % 2)) == 0
            if direct:
                offers.add(pair)
        assert n == len(rows) or tuple(sorted(rows[n][:2])) in offers
        if n == 6:
            assert {(6, 7), (12, 13)} <= offers and (6, 12) not in offers
        checked_pins = 0
        for pair in combinations(observed[:3], 2):
            for word in range(4):
                pins = pins_at(word, pair)
                cofactor = missing
                for name, value in pins.items():
                    cofactor = diagram.fix(cofactor, name, value)
                assert current.missing(pins) == diagram.count(cofactor, tuple(name for name in observed if name not in pins))
                checked_pins += 1
        tests.append({"physical_knots": n, "visible_names": len(observed), "missing_count": missing_count,
                      "all_pair_projections": tried_same + tried_cross, "same_maker": tried_same, "different_makers": tried_cross,
                      "offers": len(offers), "partial_visible_pin_checks": checked_pins,
                      "one_missing_word_in_sorted_name_order": diagram.example(missing, observed),
                      "sample_names": observed})
    two = tuple(e8(row) for row in rows[:2])
    example_pins = (set(), {2, 8}, {2})
    totals = [literal_counts(two, pins={name: int(name in ones) for name in Model(two).exterior})[0] for ones in example_pins]
    assert totals == [3, 2, 1]
    return rows, {"rows": rows, "prefixes": tests, "possible_words_with_multiple_counts": [
        {"ones_on_visible_names": sorted(ones), "complete_physical_assignments": count}
        for ones, count in zip(example_pins, totals)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    bridge_rules, bridge = parallel_bridge()
    growing_rows, growing = physical_history(args.pilot)
    results = {"parallel_bridge": bridge, "arbitrary_truth_tables": arbitrary_tables(1 if args.pilot else 6),
               "without_k2": non_k2_census(), "exception_controls": exception_counter_controls(), "physical_e8": growing}
    last = growing["prefixes"][-1]
    pin = dict(zip(last["sample_names"], map(int, last["one_missing_word_in_sorted_name_order"])))
    results["algebra"] = {
        "balanced_on_bridge_with_parallel_names": balanced_identity(bridge_rules, {0: 0, 1: 0, 2: 1}),
        "balanced_on_physical_e8": balanced_identity(tuple(map(e8, growing_rows)), pin),
        "sharp_e8": [sharp_identity(h) for h in ((2,) if args.pilot else (2, 3, 4))],
    }
    if args.output:
        args.output.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
