"""Check the repeated six-law substitution and its explicit one-law deletion witnesses."""
from argparse import ArgumentParser
from collections import Counter
from itertools import product
import json
from pathlib import Path
from time import perf_counter


def read_majority(bits):
    bits = list(bits)
    while len(bits) > 1:
        bits = [int(sum(bits[i:i + 3]) >= 2) for i in range(0, len(bits), 3)]
    return bits[0]


def check_height(h, pilot=False):
    words = list(product(range(3), repeat=h))
    index = {word: i for i, word in enumerate(words)}
    neighbours = [
        [index[tuple((a + d) % 3 for a, d in zip(p, delta))]
         for delta in product(range(2), repeat=h)]
        for p in words
    ]
    n = len(words)
    laws = [(i, j) for i, group in enumerate(neighbours) for j in group]
    checked = 0
    for i, missing in laws[:1] if pilot else laws:
        a, b = [], []
        for q in words:
            differences = [(y - x) % 3 for x, y in zip(words[i], q) if x != y]
            a.append(int(bool(differences) and differences[0] == 1))
            b.append(int(bool(differences) and differences[0] == 2))
        c = [0] * n
        for j in neighbours[i]:
            c[j] = int(j != missing)
        assert [read_majority(s) for s in (a, b, c)] == [0, 0, 0]
        assert [(s, t) for s, t in laws if a[s] == b[s] == c[t]] == [(i, missing)]
        assert [read_majority(1 - x for x in s) for s in (a, b, c)] == [1, 1, 1]
        checked += 1
    return {"height": h, "distinctions": 3*n, "knots": len(laws),
            "holders_per_distinction": 2**h, "deletions_checked": checked}


def one_step():
    """Count every three-block assignment and the images of both local replacements."""
    stock = [(i, 3+i, 6+(i+d) % 3) for i in range(3) for d in range(2)]
    four = [(a, 3+b, 6+(a ^ b)) for a, b in product(range(2), repeat=2)]
    rows = []
    for support in (stock, four):
        counts, internal = Counter(), [Counter() for _ in range(3)]
        for v in product(range(2), repeat=9):
            if any(v[i] == v[j] == v[k] for i, j, k in support):
                continue
            blocks = [v[i:i+3] for i in (0, 3, 6)]
            counts[''.join(str(read_majority(b)) for b in blocks)] += 1
            for group, bits in zip(internal, blocks):
                group[''.join(map(str, bits))] += 1
        assert set(counts) == {'001','010','011','100','101','110'}
        assert all(len(group) == 8 for group in internal)
        rows.append({"laws": len(support), "states_by_joint_majority": dict(sorted(counts.items())),
                     "internal_block_images": [sorted(group) for group in internal]})
    return rows


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    if args.pilot:
        print(json.dumps({"single_deletions": [check_height(h, True) for h in range(1, 5)],
                          "seconds": perf_counter() - start}))
    else:
        result = {"one_step": one_step(), "witnesses": [check_height(h) for h in range(1, 5)]}
        out = Path(__file__).with_suffix(".json")
        out.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result["witnesses"]))
