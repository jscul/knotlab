"""Decide the fixed-block question and test necessity at either named layer."""

import argparse
import json
from pathlib import Path
from random import Random
from time import perf_counter

from pysat.solvers import Glucose3

from spare_audit import (
    CROSSING, FULL, LAWS, NEIGHBORS, TOP, WORDS, Reading, deletion, force, majority_clauses,
    nae_clauses, ordered_without, pair_components, reading_control,
)


def indices(target):
    return [v - 27 for v in target]


def coverage_requirements():
    singleton_triples = set()
    for distinction in range(27, 36):
        incident = [trip for trip in CROSSING if distinction in trip]
        if len(incident) == 1:
            singleton_triples.add(incident[0])
    assert set().union(*map(set, singleton_triples)) == set(range(27, 36))
    return (TOP, *sorted(singleton_triples))


def translated(clause, offset):
    return [lit + offset if lit > 0 else lit - offset for lit in clause]


def require_private_top_witnesses(master):
    """A chosen law needs one raw word respecting every other chosen law with top 000."""
    for i, law in enumerate(LAWS):
        chosen = i + 1
        offset = len(LAWS) + 39 * i
        for clause in majority_clauses():
            master.add_clause(translated(clause, offset))
        for lit in force(TOP, (0, 0, 0)):
            master.add_clause([-chosen, *translated([lit], offset)])
        x, *others = law
        for y in others:
            for word in ((0, 1), (1, 0)):
                prohibit = [-lit for lit in force((x, y), word)]
                master.add_clause([-chosen, *translated(prohibit, offset)])
        for j in ordered_without(FULL, i):
            for clause in nae_clauses(LAWS[j]):
                master.add_clause([-chosen, -j - 1, *translated(clause, offset)])


def prerequisites(reading, required):
    mandatory = set()
    examples = []
    for target in required:
        for i in FULL:
            remainder = ordered_without(FULL, i)
            if not reading.bound(remainder, target):
                mandatory.add(i)
                word, violated = reading.equal_witness(remainder, target)
                assert violated == (i,)
                examples.append({"law": i, "target": indices(target), "word": ''.join(map(str, word))})
    return sorted(mandatory), examples


def exact_search(reading, required, limit):
    mandatory, examples = prerequisites(reading, required)
    rows = []
    with Glucose3() as master:
        for i in mandatory:
            master.add_clause([i + 1])
        for x in range(27):
            master.add_clause([i + 1 for i, law in enumerate(LAWS) if x in law])
        require_private_top_witnesses(master)
        for _ in range(limit):
            if not master.solve():
                status = "all subsets excluded"
                break
            model = set(master.get_model())
            keep = tuple(i for i in FULL if i + 1 in model)
            assert all(not reading.bound(ordered_without(keep, i)) for i in keep)
            rejection = []
            for t in required:
                if not reading.bound(keep, t):
                    word, violated = reading.equal_witness(keep, t)
                    assert violated
                    master.add_clause([i + 1 for i in violated])
                    rejection.append({"target": indices(t), "violated": violated, "word": ''.join(map(str, word))})
            parts = pair_components(keep)
            for part in parts:
                if mandatory[0] in part:
                    continue
                boundary = tuple(sorted(frozenset().union(*(NEIGHBORS[i] for i in part)).difference(part)))
                for i in part:
                    master.add_clause([-i - 1, *[j + 1 for j in boundary]])
                rejection.append({"component": part, "neighbors outside": boundary})
            rows.append({"laws": keep, "rejections": rejection})
            if not rejection:
                status = "qualifying pair-reachable subset"
                break
        else:
            status = "candidate limit"
    return {"required": [indices(t) for t in required], "status": status, "candidates": rows,
            "mandatory laws": mandatory, "mandatory witnesses": examples}


def distinguish_held_from_needed(reading):
    witnesses = []
    for x in range(27):
        keep = tuple(i for i, law in enumerate(LAWS) if x not in law)
        word, violated = reading.equal_witness(keep, TOP)
        assert all(x in LAWS[i] for i in violated)
        witnesses.append(''.join(map(str, word)))
    return witnesses


def alternate_necessity(reading, required, seeds):
    for seed in range(seeds):
        keep = deletion(reading, Random(seed), required)
        parts = pair_components(keep)
        if len(parts) != 1:
            continue
        deletion_witnesses = {}
        for i in keep:
            remainder = ordered_without(keep, i)
            lost = {}
            for target in required:
                if not reading.bound(remainder, target):
                    word, violated = reading.equal_witness(remainder, target)
                    assert set(violated).intersection(keep) == {i}
                    lost[','.join(map(str, indices(target)))] = ''.join(map(str, word))
            assert lost
            deletion_witnesses[i] = lost
        middle_words = [word for j in range(512)
                        if reading.solve(keep, force(tuple(range(27, 36)), word := tuple((j >> k) & 1 for k in range(9))))]
        return {
            "required": [indices(t) for t in required], "seed": seed, "law count": len(keep), "laws": keep,
            "order sharing pairs": parts[0], "deletion witnesses by law and target": deletion_witnesses,
            "top dispensable law indices": [i for i in keep if reading.bound(ordered_without(keep, i))],
            "bound middle triples": [indices(trip) for trip in CROSSING if reading.bound(keep, trip)],
            "top words": [w for w in WORDS if reading.solve(keep, force(TOP, w))],
            "allowed 9-bit middle words": middle_words,
        }
    return {"required": [indices(t) for t in required], "seed limit": seeds, "status": "no witness in this prefix"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-candidates", type=int, required=True)
    parser.add_argument("--alternative-seeds", type=int, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    start = perf_counter()
    reader = Reading()
    reading_control(reader)
    required = coverage_requirements()
    result = {
        "fixed-block search": exact_search(reader, required, args.max_candidates),
        "fixed-block search with all seven middle triples": exact_search(reader, (TOP, *CROSSING), args.max_candidates),
        "witnesses that dropping every law on a distinction unbinds the top": distinguish_held_from_needed(reader),
        "necessity at some named layer, actual-state reading": alternate_necessity(
            reader, required, args.alternative_seeds),
        "necessity at some named layer, all seven middle triples retained": alternate_necessity(
            reader, (TOP, *CROSSING), args.alternative_seeds),
    }
    result["seconds"] = perf_counter() - start
    if args.output:
        args.output.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    for mode, row in result.items():
        if mode.startswith("fixed-block search"):
            print(mode, row["status"], len(row["candidates"]), "candidates", len(row["mandatory laws"]), "mandatory laws")
        elif mode.startswith("necessity"):
            print(mode, {k: v for k, v in row.items()
                         if k in {"seed", "law count", "top dispensable law indices", "bound middle triples", "status"}})
    print(result["seconds"], "seconds")


if __name__ == "__main__":
    main()
