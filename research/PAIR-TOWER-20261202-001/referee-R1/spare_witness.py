"""Certify the fixed-block witness, with a separate enumeration of its allowed states."""

import argparse
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22

from spare_audit import (
    CROSSING, HERE, LAWS, TOP, WORDS, Reading, force, nae_clauses, ordered_without, pair_components,
)


def majority(seq):
    return int(sum(seq) >= 2)


def readings(word):
    mid = tuple(majority(word[i:i + 3]) for i in range(0, 27, 3))
    return mid, tuple(majority(mid[i:i + 3]) for i in range(0, 9, 3))


def allowed(word, laws):
    return all(not (word[x] == word[y] == word[z]) for x, y, z in laws)


def bit_word(value, width):
    return tuple((value >> i) & 1 for i in range(width))


def exact_image(laws, first_group_limit):
    """Count allowed states by their middle word; no SAT or majority clauses."""
    words = [bit_word(i, 9) for i in range(512)]
    majorities = [sum(majority(word[3 * i:3 * i + 3]) << i for i in range(3)) for word in words]
    masks = [[sum(1 << i for i, law in enumerate(laws) if word[law[g] - 9 * g]) for word in words] for g in (0, 1)]
    third_holders = [sum(1 << i for i, law in enumerate(laws) if law[2] == 18 + k) for k in range(9)]
    all_laws = (1 << len(laws)) - 1

    @lru_cache(maxsize=None)
    def tabulate_last(required_one, required_zero):
        free = 511 ^ (required_one | required_zero)
        choices = free
        counts = Counter()
        while True:
            counts[majorities[required_one | choices]] += 1
            if not choices:
                return counts
            choices = (choices - 1) & free

    mids = Counter()
    for a, first in enumerate(masks[0][:first_group_limit]):
        for b, second in enumerate(masks[1]):
            both_zero = all_laws ^ (first | second)
            both_one = first & second
            must_be_one = 0
            must_be_zero = 0
            for k, holders in enumerate(third_holders):
                if holders & both_zero:
                    must_be_one |= 1 << k
                if holders & both_one:
                    must_be_zero |= 1 << k
            if not (must_be_one & must_be_zero):
                known = majorities[a] | (majorities[b] << 3)
                for last, count in tabulate_last(must_be_one, must_be_zero).items():
                    mids[known | (last << 6)] += count
    return {bit_word(v, 9): n for v, n in mids.items()}


def largest_projections(mids):
    top_words = set()
    for mid in mids:
        top_words.add(tuple(majority(mid[i:i + 3]) for i in range(0, 9, 3)))
    projections = {}
    for t in combinations(range(9), 3):
        image = {tuple(mid[i] for i in t) for mid in mids}
        if len(image) < 8:
            assert image == set(WORDS[1:7])
            projections[t] = sorted(image)
    return sorted(top_words), projections


def raw_prefixes(order, limit):
    rename = {}
    pair_pool = set()
    renamed = []
    table = []
    for knot_count, index in enumerate(order, start=1):
        original = LAWS[index]
        earlier_distinctions = len(rename)
        trip = tuple(sorted(rename.setdefault(x, len(rename)) for x in original))
        if knot_count == 1:
            assert trip == (0, 1, 2)
        else:
            assert pair_pool.intersection(combinations(trip, 2))
            assert len(rename) - earlier_distinctions in (0, 1)
        pair_pool.update(combinations(trip, 2))
        renamed.append(trip)
        if knot_count > limit:
            continue
        imposed = set(renamed)
        all_clauses = [clause for knot in renamed for clause in nae_clauses(knot)]
        with Minisat22(bootstrap_with=all_clauses) as solver:
            for target in combinations(range(len(rename)), 3):
                for word in WORDS[:4]:
                    observed = solver.solve(assumptions=force(target, word))
                    assert observed == (target not in imposed or word != (0, 0, 0))
        table.append({"knots": knot_count, "distinctions": len(rename), "faithful": True})
    return renamed, table, rename


def top_necessity(keep):
    reading = Reading()
    witnesses = {}
    for i in keep:
        others = ordered_without(keep, i)
        witness, violated = reading.equal_witness(others, TOP)
        assert set(violated).intersection(keep) == {i}
        assert not allowed(witness, [LAWS[i]])
        assert allowed(witness, [LAWS[j] for j in others])
        assert readings(witness)[1] == (0, 0, 0)
        witnesses[i] = ''.join(map(str, witness))
    return witnesses


def verify_layer_deletions(keep, saved):
    counted = Counter()
    for i in keep:
        witnesses = saved[str(i)]
        assert any(target != "9,10,11" for target in witnesses)
        for target, bits in witnesses.items():
            word = tuple(map(int, bits))
            observed, top = readings(word)
            projected = observed + top
            assert all(projected[int(x)] == 0 for x in target.split(','))
            assert not allowed(word, [LAWS[i]])
            assert allowed(word, [LAWS[j] for j in keep if j != i])
        counted["top" if "9,10,11" in witnesses else "some middle triple only"] += 1
    return counted


def verify_dropped_distinctions(saved):
    assert len(saved) == 27
    for x, bits in enumerate(saved):
        word = tuple(map(int, bits))
        assert readings(word)[1] == (0, 0, 0)
        assert allowed(word, [law for law in LAWS if x not in law])
    return len(saved)


def locality_nonfunctions(laws):
    # Fix the two other raw groups to opposite constants. Either reading in the remaining group is possible.
    count = 0
    for law in laws:
        for g, watched in enumerate(law):
            opposite = [h for h in range(3) if h != g]
            word = [int(x // 9 == opposite[1]) for x in range(27)]
            switched = [int(bit or (x // 9 == g and x != watched)) for x, bit in enumerate(word)]
            before = sum(readings(word), ())
            after = sum(readings(switched), ())
            assert allowed(word, laws) and allowed(switched, laws)
            assert all(word[x] == switched[x] for x in law)
            targets = (3 * g, 3 * g + 1, 3 * g + 2, 9 + g)
            for target in targets:
                assert before[target] != after[target]
                count += 1
    return count


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prefix-limit", type=int, required=True)
    p.add_argument("--first-group-count", type=int, required=True)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    start = perf_counter()
    searches = json.loads((HERE / "spare_fixed.json").read_text())
    fixed = searches["fixed-block search"]
    assert fixed["status"] == "qualifying pair-reachable subset"
    keep = tuple(fixed["candidates"][-1]["laws"])
    assert not any(row["laws"] == list(keep) for row in json.loads((HERE / "spare_replay.json").read_text())[
        "distinct subset rows"])
    results = {}
    joint = searches["necessity at some named layer, all seven middle triples retained"]
    cases = {"top-necessary witness": keep, "every law needed at some specified layer": tuple(joint["laws"])}
    complete_image = args.first_group_count == 512
    for name, keep in cases.items():
        laws = [LAWS[i] for i in keep]
        assert {x for law in laws for x in law} == set(range(27))
        parts = pair_components(keep)
        assert len(parts) == 1
        order = parts[0]
        renamed, prefix_checks, rename = raw_prefixes(order, args.prefix_limit)
        mids = exact_image(laws, args.first_group_count)
        top, middle_proj = largest_projections(mids) if complete_image else ([], {})
        assert not complete_image or top == list(WORDS[1:7])
        bound = list(middle_proj)
        expected = ((0, 3, 6), (1, 4, 7), (2, 5, 8)) if name == "top-necessary witness" else tuple(
            tuple(x - 27 for x in t) for t in CROSSING)
        assert not complete_image or tuple(bound) == expected
        if complete_image:
            upper_image = {bit_word(i, 9) for i in range(512) if allowed(bit_word(i, 9), expected)}
            equal_allowances = sorted(word for word in upper_image if not any(
                majority(word[i:i + 3]) for i in range(0, 9, 3)))
        results[name] = {
            "law count": len(laws), "distinction count": 27, "first group words enumerated": args.first_group_count,
            "states counted": sum(mids.values()), "middle word count": len(mids),
            "middle word multiplicities": {''.join(map(str, w)): n for w, n in sorted(mids.items())},
            "exact middle projections only for constrained triples": {','.join(map(str, t)): v for t, v in middle_proj.items()},
            "top words": top, "law indices in birth order": order, "birth order by first-arrival naming": renamed,
            "reading blocks under first-arrival naming": [[rename[x] for x in range(3 * b, 3 * b + 3)] for b in range(9)],
            "faithful prefixes checked": prefix_checks, "single-knot comparisons with both readings": locality_nonfunctions(laws),
        }
        if complete_image:
            assert set(mids) <= upper_image
            results[name] |= {"middle words allowed by the listed triples alone": len(upper_image),
                              "middle words allowed by the listed triples with top 000": equal_allowances}
        if name == "top-necessary witness":
            results[name]["deletion witnesses for top 000"] = top_necessity(keep)
        else:
            assert not complete_image or set(mids) == upper_image
            results[name]["independently checked necessity at some listed layer"] = verify_layer_deletions(
                keep, joint["deletion witnesses by law and target"])
            if complete_image:
                upper_words = [bit_word(j, 9) for j in range(512)]
                upper_bad = [word for word in upper_words if not any(
                    majority(word[i:i + 3]) for i in range(0, 9, 3))]
                results[name]["upper deletion witnesses for top 000"] = {
                    ','.join(map(str, trip)): next(word for word in upper_bad if allowed(word, ordered_without(expected, trip)))
                    for trip in expected
                }
    results["distinction coverage certificates independently checked"] = verify_dropped_distinctions(
        searches["witnesses that dropping every law on a distinction unbinds the top"])
    results["seconds"] = perf_counter() - start
    if args.output:
        args.output.write_text(json.dumps(results, separators=(",", ":")) + "\n")
    quantities = {"law count", "states counted", "middle word count", "top words", "single-knot comparisons with both readings"}
    for name, row in results.items():
        if isinstance(row, dict):
            print(name, {key: row[key] for key in sorted(quantities)}, "prefixes", len(row["faithful prefixes checked"]))
    print(results["seconds"], "seconds")


if __name__ == "__main__":
    main()
