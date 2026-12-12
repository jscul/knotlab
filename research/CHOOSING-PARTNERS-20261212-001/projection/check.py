"""Test the two closed formulas against the independently projected words."""
from itertools import permutations, product, combinations
from math import comb, prod
from pathlib import Path
import json
import argparse

LENGTHS = (3, 5, 6, 6, 6, 6)


def missing(yes, word):
    y, z, a, b, f, g = word
    if sum(word) % 2 or not all(0 < k < n for k, n in zip(word[1:], LENGTHS[1:])):
        return False
    if yes:
        return (0 < y < 3 or not b % 2) and not (a % 2 and g % 2)
    return 0 < y < 3 and not g % 2


def check(yes, physical):
    words = {w for w in product(*(range(n + 1) for n in LENGTHS)) if missing(yes, w)}
    total = sum(prod(comb(n, k) for n, k in zip(LENGTHS, w)) for w in words)
    side = "YES" if yes else "NO"
    assert total == physical[side]["physical_prefixes"][6]["missing"]
    group = [perm for perm in permutations(range(2, 6))
             if all(w[:2] + tuple(w[i] for i in perm) in words for w in words)]
    failed = []
    for i, j in combinations(range(6), 2):
        for w in words:
            if 0 < w[i] and w[j] < LENGTHS[j]:
                v = list(w)
                v[i] -= 1
                v[j] += 1
                if tuple(v) not in words:
                    failed.append((i, j))
                    break
    assert (len(words), len(group), len(failed)) == ((2240, 2, 15) if yes else (1000, 6, 15))
    print(side, len(words), total, len(group), len(failed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    records = json.loads((Path(__file__).resolve().parents[1] / "replay/results.json").read_text())
    for yes in ([False] if parser.parse_args().pilot else [False, True]):
        check(yes, records["reference_histories"])
