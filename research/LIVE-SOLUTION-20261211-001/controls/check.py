"""Exact local distance after the first write in a released six."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json


def words(size):
    return tuple(product((0, 1), repeat=size))


def allowed(word):
    weight = sum(word)
    return weight in (0, len(word)) or weight % 2 == 1


def distance(word, missing):
    return min(sum(a != b for a, b in zip(word, target)) for target in missing)


def check(pilot):
    old = words(6)
    missing = {word for word in old if not allowed(word)}
    visible = words(10)
    post = {word for word in visible if not any(
        allowed(inputs + word[4:]) and allowed(inputs + word[:4]) for inputs in words(2)
    )}
    assert post == {word for word in visible if 0 < sum(word[:4]) < 4
                    and 0 < sum(word[4:]) < 6 and sum(word) % 2 == 1}
    # Relabel any spent pair to the first two slots. The other four slots
    # retain exactly the names omitted from that pair in their original order.
    distances = {word: distance(word, post) for word in visible}
    trials = Counter()
    minima = Counter()
    guaranteed_fractions = set()
    controls = {}
    for word in old if not pilot else ((1, 1, 0, 0, 0, 0), (0,) * 6):
        pool = "possible" if allowed(word) else "missing"
        safe_pairs = []
        for pair in combinations(range(6), 2):
            inputs = tuple(word[i] for i in pair)
            rest = tuple(word[i] for i in range(6) if i not in pair)
            legal = tuple(fresh for fresh in old if allowed(inputs + fresh))
            assert len(legal) == (33 if inputs[0] == inputs[1] else 32)
            seen = tuple(distances[rest + fresh] for fresh in legal)
            trials[pool] += len(seen)
            minima[pool, min(seen)] += 1
            if min(seen) > 0:
                safe_pairs.append(pair)
            if word == (1, 1, 0, 0, 0, 0) and pair in ((0, 1), (0, 2)):
                controls[str(pair)] = dict(sorted(Counter(seen).items()))
        if pool == "missing":
            minority = int(sum(word) == 2)
            assert safe_pairs == [tuple(i for i, bit in enumerate(word) if bit == minority)]
            guaranteed_fractions.add(Fraction(len(safe_pairs), 15))
        else:
            assert len(safe_pairs) == 15
    assert guaranteed_fractions == {Fraction(1, 15)}
    return {
        "possible_old_words": len(old) - len(missing),
        "missing_old_words": len(missing),
        "missing_new_words": len(post),
        "fresh_completions_checked": trials,
        "pair_minimum_distance_counts": {f"{k[0]}:{k[1]}": value for k, value in minima.items()},
        "minority_pair_distance_histogram_and_nonminority_control": controls,
        "worst_case_probability_given_first_touch": "1/15",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(check(parser.parse_args().pilot), sort_keys=True, indent=2))
