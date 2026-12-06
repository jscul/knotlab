"""Find the smallest loss of original measurements that restores all original words."""

import argparse
import gzip
import json
from itertools import combinations
from pathlib import Path

from pysat.solvers import Minisat22


def read_document(path):
    with gzip.open(path, "rt") as reader:
        return json.load(reader)


def projected_words(base, axes):
    clauses = []
    for row in base:
        clauses.extend(([name + 1 for name in row], [-name - 1 for name in row]))
    words = set()
    with Minisat22(bootstrap_with=clauses) as board:
        # The original knots are all invariant under simultaneous complementation.
        for value in range(1 << (len(axes) - 1)):
            pins = [name + 1 if value >> i & 1 else -name - 1 for i, name in enumerate(axes)]
            if board.solve(assumptions=pins):
                words.add(value)
                words.add(value ^ ((1 << len(axes)) - 1))
    return words


def smallest_omissions(words, axes, required):
    size = len(axes)
    eligible = [i for i, name in enumerate(axes) if name != required]
    for count in range(len(eligible) + 1):
        full = []
        for forgotten in combinations(eligible, count):
            mask = ((1 << size) - 1) ^ sum(1 << i for i in forgotten)
            if len({word & mask for word in words}) == 1 << (size - count):
                full.append(tuple(axes[i] for i in forgotten))
        if full:
            return {"minimum_omissions": count, "choices": full}
    raise ValueError("The required original itself is not an open distinction")


def evaluate(path):
    doc = read_document(path)
    classes = {}
    for row in doc["passing_candidates"]:
        shared = row["shared_public"][0]
        axes = tuple(sorted(dict(row["signed_original_pins"])))
        key = (axes, shared)
        if key not in classes:
            words = projected_words(doc["base"], axes)
            classes[key] = {
                "originals": axes, "common_original": shared, "allowed_words": len(words),
                "possible_words": 1 << len(axes), "first_case": row["case_id"],
                "choices_with_shared_original_retained": smallest_omissions(words, axes, shared),
                "choices_with_any_original_eligible": smallest_omissions(words, axes, None),
            }
    return {"physical_receipt": str(path), "measurements": list(classes.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipts", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    results = [evaluate(name) for name in args.receipts]
    args.output.write_text(json.dumps(results, indent=2) + "\n")
    for run in results:
        print(Path(run["physical_receipt"]).name, [(row["allowed_words"], row["possible_words"],
              row["choices_with_shared_original_retained"]["minimum_omissions"]) for row in run["measurements"]])
