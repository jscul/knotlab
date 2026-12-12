"""Direct bounded-degree Nullstellensatz checks on pinned six-name growth."""

import argparse
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import run
import sys
from time import monotonic

from pysat.solvers import Solver

from algebra import LeafReduction, add, exact, expand, mask_of, names, plus, products, row_from, serialize, verify_identity

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001/replay"))
from diagram import Diagram


SEED = tuple(range(1, 7))


def extending(roster, pair):
    first = max(roster[-1]) + 1
    fresh = tuple(range(first, first + 4))
    roster.append((*pair, *fresh))
    return fresh


def full_tree(height):
    roster = [SEED]
    visible = {5: 0, 6: 0}
    next_pairs = ((1, 2), (3, 4))
    final_knots = []
    for layer in range(1, height + 1):
        future = []
        for pair in next_pairs:
            fresh = extending(roster, pair)
            if layer == height:
                visible.update(zip(fresh, (0, 0, 1, 1)))
                final_knots.append(len(roster) - 1)
            else:
                future.extend((fresh[:2], fresh[2:]))
        next_pairs = future
    return roster, visible, final_knots


def long_chain(length):
    roster = [SEED]
    visible = dict(zip(SEED[2:], (0, 0, 0, 1)))
    after = SEED[:2]
    for birth in range(1, length):
        fresh = extending(roster, after)
        if birth < length - 1:
            visible.update(zip(fresh[2:], (0, 1)))
            after = fresh[:2]
        else:
            visible.update(zip(fresh, (0, 0, 1, 1)))
    return roster, visible, [len(roster) - 1]


def pinned_rules(roster, visible, hidden, odd_only=False):
    numbered = {n: index + 1 for index, n in enumerate(hidden)}
    rules = []
    for row in roster:
        pinned_ones = sum(visible[n] for n in row if n in visible)
        local = tuple(numbered[n] for n in row if n in numbered)
        permitted = (1, 3, 5) if odd_only else (0, 1, 3, 5, 6)
        excluded = tuple(word for word in product((0, 1), repeat=len(local)) if pinned_ones + sum(word) not in permitted)
        rules.append((local, excluded))
    return rules


def raw_clauses(roster):
    return [tuple(-n if n in ones else n for n in row)
            for row in roster for count in (2, 4) for ones in combinations(row, count)]


def legal_and_missing(roster, visible):
    dag = Diagram()
    reading = dag.physical_knot(roster[0])
    counts = Counter(roster[0])
    for i, row in enumerate(roster):
        if i:
            a, b, *fresh = row
            assert counts[a] == counts[b] == 1 and all(counts[n] == 0 for n in fresh)
            combined = dag.both(reading, dag.physical_knot(row))
            reading = dag.hide(dag.hide(combined, a), b)
            counts.update(row)
        loose = tuple(n for n, count in counts.items() if count == 1)
        assert reading not in (0, 1)
        assert all(dag.hide(reading, n) == 1 for n in loose)
    assert set(visible) == set(loose)
    assert not dag.evaluate(reading, visible)
    pins = [n if bit else -n for n, bit in sorted(visible.items())]
    with Solver(name="cadical153", bootstrap_with=raw_clauses(roster)) as solver:
        assert not solver.solve(assumptions=pins)
        for i in range(len(pins)):
            assert solver.solve(assumptions=pins[:i] + [-pins[i]] + pins[i + 1:])
    return {"legal_prefixes": len(roster), "possible_one_letter_neighbors": len(pins),
            "BDD_nodes": len(dag.nodes)}


def knotlab_snapshot(roster, visible):
    shown = sorted(visible)
    labels = [f"v{n}" for n in shown]
    with Solver(name="cadical153", bootstrap_with=raw_clauses(roster)) as solver:
        missing = [row for row in product((0, 1), repeat=len(shown)) if not solver.solve(
            assumptions=[n if bit else -n for n, bit in zip(shown, row)])]
    clauses = [" ".join(("~" if bit else "") + n for n, bit in zip(labels, row)) for row in missing]
    args = [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(clauses),
            "--loops", *labels[:-1], "--contact", labels[-1], "--json"]
    answer = json.loads(run(args, capture_output=True, text=True, check=True).stdout)
    assert set(answer["allowed"]) == {"".join(map(str, word)) for word in product((0, 1), repeat=len(shown))} - {
        "".join(map(str, word)) for word in missing}
    assert all(answer[k] for k in ("binding", "loss_on_erasure", "coexistence"))
    return {"allowed": len(answer["allowed"]), "missing": len(missing), "K1_K2_K3": [True, True, True]}


def strengthened_certificate(rules):
    identity = {(i, word, 0): 1 for i, (_, missing) in enumerate(rules) for word in missing}
    degree = max(len(local) for local, _ in rules)
    verify_identity(identity, rules, degree, 2)
    return {"degree": degree, "prime": 2, "positive": True, "identity": serialize(identity)}


def boolean_overlap_control():
    checked = 0
    for p in (2, 3):
        for word in product((0, 1), repeat=6):
            bare = expand(SEED, word, 0, p)
            for i, bit in enumerate(word):
                assert expand(SEED, word, 1 << i, p) == (bare if bit else {})
                checked += 1
    return checked


def fixture(shape, height, degrees, odd_degrees, canonical):
    roster, visible, _ = full_tree(height) if shape == "tree" else long_chain((1 << (height + 1)) - 1)
    hidden = sorted({n for row in roster for n in row} - set(visible))
    rules = pinned_rules(roster, visible, hidden)
    odd = pinned_rules(roster, visible, hidden, odd_only=True)
    assert all(local == other and set(words) <= set(stronger) for (local, words), (other, stronger) in zip(rules, odd))
    result = {"shape": shape, "height_parameter": height, "physical_knots": roster, "visible_pins": visible,
              "hidden_physical_names_in_internal_number_order": hidden,
              "legal_history_and_controls": legal_and_missing(roster, visible),
              "original": [], "odd_only": []}
    if canonical:
        result["knotlab"] = knotlab_snapshot(roster, visible)
    for field in (2, 3):
        for degree in degrees:
            report = exact(rules, len(hidden), degree, field)
            result["original"].append(report)
            if report["positive"]:
                break
    direct_odd = strengthened_certificate(odd)
    result["odd_only"].extend((exact(odd, len(hidden), direct_odd["degree"] - 1, 2), direct_odd))
    for degree in odd_degrees:
        report = exact(odd, len(hidden), degree, 3)
        result["odd_only"].append(report)
        if report["positive"]:
            break
    if shape == "chain":
        assert rules == odd
    return result


def signed_dual(roster, visible, hidden, upper_hidden, weighted, costs):
    assignments = []
    for t in product((0, 1), repeat=4):
        if all(t):
            continue
        pair_bits = [t[0] * t[1], t[2] * t[3], *t, *([1] * 8)]
        assignment = visible.copy()
        for row, hi in zip(roster[1:], pair_bits):
            assignment.update(zip(row[:2], (0, hi)))
        sign = -(-1) ** sum(t)
        assert all(sum(assignment[n] for n in row) in (0, 1, 3, 5, 6) for row in (*roster[:3], *roster[7:]))
        short = [assignment[n] for n in upper_hidden]
        assignments.append((sign, short, "".join(str(assignment[n]) for n in hidden)))

    assert sum(sign for sign, _, _ in assignments) == 1
    checked = 0
    for i, word, mult in products(weighted, len(upper_hidden), 7, costs):
        local = weighted[i][0]
        assert sum(sign for sign, short, _ in assignments
                   if all(short[n - 1] for n in names(mult)) and tuple(short[n - 1] for n in local) == word) == 0
        checked += 1
    return {"degree": 7, "weighted_rows_checked_over_integers": checked,
            "raw_hidden_words_and_signs": [[full, sign] for sign, _, full in assignments]}


def lift(weighted_certificate, rules, terminal):
    degree, prime = weighted_certificate["degree"], weighted_certificate["prime"]
    raw_identity = {}
    for i, word, mult, c in weighted_certificate["identity"]:
        local = tuple(map(int, word))
        if i < 3:
            variants = (local,)
        else:
            mixed = ((0, 1), (1, 0))
            variants = tuple((*local, *left, *right) for left, right in product(mixed, repeat=2))
        for variant in variants:
            assert variant in rules[i][1]
            plus(raw_identity, (i, variant, mask_of(mult)), c, prime)
    polynomial = {}
    for label, c in raw_identity.items():
        add(polynomial, row_from(rules, label, prime), c, prime)
    difference = {}
    assert LeafReduction(rules, terminal, degree, prime).reduce(polynomial, difference) == {0: 1}
    add(raw_identity, difference, -1, prime)
    verify_identity(raw_identity, rules, degree, prime)
    return serialize(raw_identity)


def larger_fixture(degrees):
    roster, visible, final = full_tree(3)
    hidden = sorted({n for row in roster for n in row} - set(visible))
    upper_roster, upper_pins, upper_final = full_tree(2)
    upper_hidden = sorted({n for row in upper_roster for n in row} - set(upper_pins))
    assert roster[:len(upper_roster)] == upper_roster and hidden[:len(upper_hidden)] == upper_hidden
    original = pinned_rules(roster, visible, hidden)
    odd_only = pinned_rules(roster, visible, hidden, odd_only=True)
    weighted = pinned_rules(upper_roster, upper_pins, upper_hidden)
    weighted_odd = pinned_rules(upper_roster, upper_pins, upper_hidden, odd_only=True)
    costs = [len(original[i][0]) for i in range(len(weighted))]
    assert all(set(weighted[i][1]) == {(0, 0), (1, 1)} and costs[i] == 6 for i in upper_final)
    record = {"shape": "tree", "height_parameter": 3, "physical_knots": roster, "visible_pins": visible,
              "hidden_physical_names_in_internal_number_order": hidden,
              "legal_history_and_controls": legal_and_missing(roster, visible),
              "lifted_leaf_costs": costs, "terminal_leaf_indices": final,
              "signed_degree_seven_dual_over_every_field": signed_dual(roster, visible, hidden, upper_hidden, weighted, costs),
              "original": [], "odd_only": [exact(weighted_odd, len(upper_hidden), 5, 2, costs),
                                            strengthened_certificate(odd_only)]}
    for field, full, compact, kind in ((2, original, weighted, "original"), (3, original, weighted, "original"),
                                        (3, odd_only, weighted_odd, "odd_only")):
        for d in degrees:
            item = exact(compact, len(upper_hidden), d, field, costs)
            if item["positive"]:
                item["lifted_original_degree_identity"] = lift(item, full, final)
            record[kind].append(item)
            if item["positive"]:
                break
    return record


def check(pilot, larger, degrees):
    start = monotonic()
    if larger:
        cases = [larger_fixture(degrees), fixture("chain", 3, (3, 4), (), False)]
    else:
        cases = [fixture("tree", 1, (3, 4), (4,), not pilot),
                 fixture("chain", 1, (3, 4), (), False)]
        if not pilot:
            cases.extend((fixture("tree", 2, (6, 7, 8), (6, 7), False),
                          fixture("chain", 2, (3, 4), (), False)))
    for case in cases:
        h, shape = case["height_parameter"], case["shape"]
        for p in (2, 3):
            status = {r["degree"]: r["positive"] for r in case["original"] if r["prime"] == p}
            if shape == "chain" or h == 1:
                assert status == {3: False, 4: True}
            if shape == "tree" and h == 2:
                assert status == {6: False, 7: True}
    lines = Path("/proc/self/status").read_text().splitlines()
    return {"fixtures": cases, "Boolean_overlap_substitutions_checked": boolean_overlap_control(),
            "seconds": round(monotonic() - start, 5),
            "peak_kib": int(next(line.split()[1] for line in lines if line.startswith("VmHWM:")))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    kind = parser.add_mutually_exclusive_group()
    kind.add_argument("--pilot", action="store_true")
    kind.add_argument("--larger", action="store_true")
    parser.add_argument("--degrees", nargs="+", type=int, default=(6, 7, 8, 9))
    args = parser.parse_args()
    print(json.dumps(check(args.pilot, args.larger, args.degrees), separators=(",", ":")))


if __name__ == "__main__":
    main()
