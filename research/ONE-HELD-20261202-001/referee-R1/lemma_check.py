"""Compare faithful birth orders with self-forcing sets by finite truth tables."""

import argparse
import itertools
import json
import math
import time
from array import array
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
KINDS = (
    "every law independently breakable",
    "some law implied with empty self-forcing core",
    "nonempty self-forcing core",
)
WITNESS = (
    (0, 3, 7), (0, 4, 6), (0, 4, 8), (0, 5, 7), (0, 5, 8),
    (1, 3, 6), (1, 5, 7), (1, 5, 8), (2, 4, 8), (2, 5, 7), (2, 5, 8),
)


def subsets(mask):
    """Yield the individual laws of a set as one-bit masks."""
    while mask:
        law = mask & -mask
        yield law
        mask ^= law


def projections(variables, n):
    """For each projected word, return its set of full assignments."""
    words = [0] * (1 << len(variables))
    for state in range(1 << n):
        word = sum(((state >> variable) & 1) << i
                   for i, variable in enumerate(variables))
        words[word] |= 1 << state
    return tuple(words)


def new_counts():
    return {
        "stages": 0, "faithful": 0, "some faithful order": 0,
        "every order faithful": 0, "orders disagree with core test": 0,
        "every-order verdict disagrees with individual deletion test": 0,
        "faithful stages by class": {kind: 0 for kind in KINDS},
        "faithful stages by class and number of laws": {kind: {} for kind in KINDS},
    }


def census(n, limit, roster=None):
    started = time.monotonic()
    all_triples = list(itertools.combinations(range(n), 3))
    triples = list(roster) if roster is not None else all_triples
    total_states = 1 << n
    law_words = [projections(t, n) for t in triples]
    outside_words = [projections(t, n) for t in all_triples if t not in triples]
    smaller_words = [projections(variables, n)
                     for size in (1, 2)
                     for variables in itertools.combinations(range(n), size)]
    law_models = [sum(words[1:-1]) for words in law_words]
    law_names = [sum(1 << i for i in triple) for triple in triples]
    all_names = (1 << n) - 1

    @lru_cache(maxsize=None)
    def constrained_triples(models):
        if not models or any(not (models & word)
                             for words in smaller_words for word in words):
            return -1
        if any(not (models & word) for words in outside_words for word in words):
            return -1
        return sum(1 << i for i, words in enumerate(law_words)
                   if any(not (models & word) for word in words))

    # For the second test, enumerate assignments afresh and record which
    # laws each one breaks. No projection or ordering information is used.
    violations = set()
    for state in itertools.product((0, 1), repeat=n):
        failures = sum(1 << i for i, (a, b, c) in enumerate(triples)
                       if state[a] == state[b] == state[c])
        violations.add(failures)
    violations = tuple(sorted(violations))

    models = array("Q", [0]) * limit if n <= 6 else [0] * limit
    models[0] = (1 << total_states) - 1
    held = array("H", [0]) * limit
    reachable = bytearray(limit)
    every_order = bytearray(limit)
    reachable[0] = every_order[0] = 1
    core = array("I", [0]) * limit
    order_counts = [0] * limit if roster is not None else None
    if order_counts is not None:
        order_counts[0] = 1
    counts = {"all nonempty subsets": new_counts(), "all names held": new_counts()}
    examples = {}

    def named(law):
        return list(triples[law.bit_length() - 1])

    for stage in range(1, limit):
        first = stage & -stage
        index = first.bit_length() - 1
        previous = stage ^ first
        models[stage] = models[previous] & law_models[index]
        held[stage] = held[previous] | law_names[index]
        faithful = constrained_triples(models[stage]) == stage
        if faithful:
            # Every ordering has a unique penultimate subset: try all of them.
            reachable[stage] = any(reachable[stage ^ law] for law in subsets(stage))
            every_order[stage] = all(every_order[stage ^ law] for law in subsets(stage))
            if order_counts is not None:
                order_counts[stage] = sum(order_counts[stage ^ law] for law in subsets(stage))

        breakable = 0
        for failures in violations:
            broken = failures & stage
            if broken and (broken & (broken - 1)) == 0:
                breakable |= broken
        core[stage] = core[stage ^ breakable] if breakable else stage

        kind = KINDS[2] if core[stage] else (KINDS[0] if breakable == stage else KINDS[1])
        buckets = [counts["all nonempty subsets"]]
        if held[stage] == all_names:
            buckets.append(counts["all names held"])
        for bucket in buckets:
            bucket["stages"] += 1
            if not faithful:
                continue
            bucket["faithful"] += 1
            bucket["some faithful order"] += reachable[stage]
            bucket["every order faithful"] += every_order[stage]
            bucket["orders disagree with core test"] += bool(reachable[stage]) != (core[stage] == 0)
            bucket["every-order verdict disagrees with individual deletion test"] += (
                bool(every_order[stage]) != (breakable == stage)
            )
            bucket["faithful stages by class"][kind] += 1
            histogram = bucket["faithful stages by class and number of laws"][kind]
            size = stage.bit_count()
            histogram[size] = histogram.get(size, 0) + 1

        if faithful and held[stage] == all_names and kind != KINDS[0]:
            old = examples.get(kind)
            if old is None or stage.bit_count() < len(old["laws"]):
                order = []
                rest = stage
                if reachable[stage]:
                    while rest:
                        law = next(law for law in subsets(rest) if reachable[rest ^ law])
                        order.append(named(law))
                        rest ^= law
                    order.reverse()
                examples[kind] = {
                    "laws": [named(law) for law in subsets(stage)],
                    "laws individually implied by the rest": [
                        named(law) for law in subsets(stage ^ breakable)
                    ],
                    "largest self-forcing set": [named(law) for law in subsets(core[stage])],
                    "one faithful order": order or None,
                }
                if order_counts is not None:
                    examples[kind]["faithful orders"] = order_counts[stage]
                    examples[kind]["all orders"] = math.factorial(stage.bit_count())

    result = {
        "distinctions": n, "all possible triples observed by the gate": len(all_triples),
        "candidate laws": len(triples),
        "raw assignments": total_states, "distinct assignment failure sets": len(violations),
        "nonempty stage masks examined": limit - 1, "counts": counts,
        "smallest full-roster examples found": examples,
        "seconds": round(time.monotonic() - started, 4),
    }
    if roster is not None:
        result["candidate roster"] = triples
        if limit == 1 << len(triples):
            result["full roster verdict"] = {
                "individually implied laws": [named(law) for law in subsets(stage ^ breakable)],
                "largest self-forcing set": [named(law) for law in subsets(core[stage])],
                "faithful": faithful, "faithful orders": order_counts[stage],
                "all orders": math.factorial(len(triples)),
            }
    constrained_triples.cache_clear()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="run only the timed prefixes")
    args = parser.parse_args()
    pilots = {}
    for n, prefix, roster in ((5, 256, None), (6, 16384, None), (9, 128, WITNESS)):
        small = census(n, prefix, roster)
        full_masks = (1 << small["candidate laws"]) - 1
        pilots[n] = {
            "nonempty masks": prefix - 1, "seconds": small["seconds"],
            "estimated full seconds": round(small["seconds"] * full_masks / (prefix - 1), 2),
        }
    print(json.dumps({"pilot": pilots}), flush=True)
    if args.pilot:
        return
    if max(row["estimated full seconds"] for row in pilots.values()) > 3600:
        raise SystemExit("Timed prefix projects above one hour. Full census has not run.")

    results = []
    for n, roster in ((5, None), (6, None), (9, WITNESS)):
        law_count = len(roster) if roster is not None else math.comb(n, 3)
        row = census(n, 1 << law_count, roster)
        results.append(row)
        print(json.dumps({"distinctions": n, "seconds": row["seconds"],
                          "counts": row["counts"]["all names held"]}), flush=True)
    record = {
        "scope": "Every nonempty law set on five or six named distinctions, plus every subset of one eleven-law witness on nine distinctions. Orders have no proposal restriction.",
        "reader": "Every single and pair has every word. Among triples, exactly the proposed laws miss a word. The allowed-state set is nonempty.",
        "order test": "Evaluate every nonempty subset directly, then check every possible last law by dynamic programming over smaller subsets.",
        "core test": "Evaluate every Boolean assignment independently. Remove every law which can be the unique failure, repeat on the remaining laws, and record the fixed point.",
        "coverage": "The all-names-held counts exclude subsets that leave a labelled distinction unused. The nonempty-subset counts include these subsets once per labelled placement.",
        "pilot": pilots, "censuses": results,
    }
    output = HERE / "lemma_check.json"
    output.write_text(json.dumps(record, indent=2) + "\n")
    for row in results:
        bucket = row["counts"]["all nonempty subsets"]
        if bucket["orders disagree with core test"] or bucket["every-order verdict disagrees with individual deletion test"]:
            raise SystemExit("A comparison failed. See the saved counts.")


if __name__ == "__main__":
    main()
