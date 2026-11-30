"""Replay the earlier uniform missing-triple rule on nine predeclared distinctions."""

import argparse
from collections import Counter
from fractions import Fraction
import importlib.util
from itertools import combinations, islice, permutations
import json
from math import comb, factorial, prod
from random import Random
from time import perf_counter

from laws_free import ARCHIVE, HERE, ROOT, TARGETS, faithfulness, majority_test, membership


UNIFORM_SOURCE = next(ROOT.glob("experiments/RANDOM-FATES-20261112-001A/*/fates.py"))
LIMIT = 300_000
PAIRS = list(combinations(range(6), 2))
NAMES = tuple(range(9))


def uniform_six(seed):
    """Sample uniform triples without replacement, preserving the publication's draw order."""
    rng = Random(seed)
    made = []
    while len(made) < 6:
        proposed = tuple(sorted(rng.sample(NAMES, 3)))
        if proposed not in made:
            made.append(proposed)
    return tuple(made)


def pattern(knots):
    supports = list(map(set, knots))
    return {(i, j): len(supports[i] & supports[j]) for i, j in PAIRS}


def renamings(knots, target):
    # Compare knots by how many distinctions each pair shares. Every distinction in
    # these closed stages has exactly two holders, so this determines isomorphism.
    source, goal = pattern(knots), pattern(target)
    for image in permutations(range(6)):
        if all(n == goal[tuple(sorted((image[i], image[j])))] for (i, j), n in source.items()):
            yield image


def connected_prefixes(knots):
    used = set(knots[0])
    for knot in knots[1:]:
        if not used.intersection(knot):
            return False
        used.update(knot)
    return True


def historic_module():
    """Use the archived generator only as an independent check of the new replay."""
    spec = importlib.util.spec_from_file_location("recorded_uniform_growth", UNIFORM_SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def running_sizes():
    file = next(ROOT.glob("artifacts/RANDOM-FATES-20261112-001A/*/runs.jsonl"))
    result = Counter()
    with file.open() as stream:
        for line in stream:
            row = json.loads(line)
            if row["kind"] == "U":
                result[row["param"]] += 1
    return dict(sorted(result.items()))


def census_lookup():
    return {(n, tuple(map(tuple, shared)), tuple(loose)): i
            for i, (n, shared, loose) in enumerate(json.loads(ARCHIVE.read_text()))}


def event_counts():
    by_class = {}
    for name, target in TARGETS.items():
        ways_on_knots = sum(1 for _ in renamings(target, target))
        ways_in_pairs = prod(factorial(n) for n in pattern(target).values())
        symmetries = ways_on_knots * ways_in_pairs
        labelled = factorial(9) // symmetries
        by_class[name] = {
            "knot permutations preserving all meeting counts": ways_on_knots,
            "permutations inside repeated meetings": ways_in_pairs,
            "labelled six-knot sets": labelled,
            "chance at six draws": str(Fraction(labelled, comb(comb(9, 3), 6))),
        }
    return by_class


def original_start_test(published, lookup):
    one_pair = tuple(TARGETS.values())[1]
    desired = (2, 4, 5)
    before = tuple(k for k in one_pair if k != desired)
    missing = sorted(set(combinations(NAMES, 3)) - set(before))
    assert len(missing) == 79 and desired in missing
    # First move under U(9) conditional on this marked stage. Both the
    # uniform expansion law's closing arm and the uniform law have this kernel.
    for seed in range(20_000):
        stream = published.proc_uniform(len(NAMES), Random(seed))
        first_unused = next(k for k in stream if k not in before)
        if first_unused == desired:
            break
    else:
        raise AssertionError("No closing draw within search limit")
    # Reproduce the first raw proposal of the expansion rule, initialized
    # at this supplied stage as a change to its registered single founder.
    for expansion_seed in range(20_000):
        rng = Random(expansion_seed)
        if rng.random() < 0.3 and tuple(sorted(rng.sample(NAMES, 3))) == desired:
            break
    else:
        raise AssertionError("No first-try expansion closing within search limit")
    return {
        "stage as given in the closed-stage study": before, "desired knot": desired,
        **membership(before, lookup),
        "old triples missing": len(missing), "wanted old triples": 1,
        "chance on the next uniform draw": "1/79",
        "chance on the first proposal of expansion at closing probability 0.3": "1/280",
        "seed for first raw expansion proposal, supplied stage": expansion_seed,
        "seed for conditioned uniform next accepted addition": seed,
        "faithfulness before": faithfulness(before), "faithfulness after": faithfulness(one_pair),
        "strict majority results": majority_test(one_pair, one_pair.index(desired)),
    }


def main(pilot):
    published = historic_module()
    lookup = census_lookup()
    histories = {}
    first_unrestricted = {}
    coincidences = Counter()
    max_seed = 128 if pilot else LIMIT
    for seed in range(max_seed):
        knots = uniform_six(seed)
        if seed < 10:
            assert knots == tuple(islice(published.proc_uniform(9, Random(seed)), 6))
        counts = Counter(v for k in knots for v in k)
        if set(counts) != set(NAMES) or any(n != 2 for n in counts.values()):
            continue
        doubles = sum(n == 2 for n in pattern(knots).values())
        for name, target in TARGETS.items():
            if doubles != sum(n == 2 for n in pattern(target).values()):
                continue
            if (mapping := next(renamings(knots, target), None)) is None:
                continue
            first_unrestricted.setdefault(name, seed)
            coincidences[name] += 1
            if name in histories or not connected_prefixes(knots):
                continue
            # Re-run both the actual stored sampler and its stopping rule.
            archived, dead = published.grow(published.proc_uniform(9, Random(seed)), 6)
            assert tuple(archived) == knots and not dead
            strict = majority_test(knots, 5)
            assert len(strict) in (2, 4)
            histories[name] = {
                "seed": seed, "draw order": knots, "connected after each added knot": True,
                "original generator and stop rule match": True,
                "knot mapping to target": mapping,
                "penultimate stage": membership(knots[:-1], lookup),
                "allowed before and after": [faithfulness(knots[:-1])["allowed"], faithfulness(knots)["allowed"]],
                "strict bound triples": strict,
            }
        if len(histories) == len(TARGETS):
            break
    if not pilot:
        assert len(histories) == len(TARGETS)
    counts = event_counts()
    total_sets = comb(comb(9, 3), 6)
    return {
        "fixed-name starting condition": "nine available distinctions, zero knots",
        "uniform-run sizes in the original archive": running_sizes(),
        "total unordered sets of six knots": total_sets,
        "chance of either class at six draws": str(Fraction(sum(r["labelled six-knot sets"] for r in counts.values()), total_sets)),
        "per class": counts, "original five-knot start": original_start_test(published, lookup),
        "seed search": {"first seed": 0, "last seed inclusive": seed, "stop": "first connected-prefix history for each positive class or seed limit",
                        "class hits through stop": dict(coincidences), "first seed, unrestricted prefix": first_unrestricted},
        "histories from zero knots": histories,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    tic = perf_counter()
    data = main(args.pilot)
    data["seconds"] = round(perf_counter() - tic, 6)
    name = "laws_uniform_pilot.json" if args.pilot else "laws_uniform.json"
    (HERE / name).write_text(json.dumps(data, indent=2) + "\n")
    print(name, data["seconds"], data["seed search"], data["chance of either class at six draws"])
