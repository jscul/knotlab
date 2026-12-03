#!/usr/bin/env python3
"""The converse outside Lean: which patterns of the tower kernel's shape are strict at height one.

A pattern gives each A slot i a set S[i] of allowed C slots; its laws are NAE(A_i, B_i, C_j), j in S[i]. For each of
the 343 patterns with every S[i] nonempty, read on nine free values: does the pattern bind its top (three block
majorities never all equal), and, for a pattern that binds, how many of its laws are needed at the top (the others
allow an all-equal top)? "Needed" is left null where the intact top is already free (the referee's fix 2, as in
TAKE-UP's `controls.py`).

    python3 count_check.py   # writes out/count_check.json
"""

import itertools
import json
from collections import Counter
from pathlib import Path


def nae(a, b, c):
    return not (a == b == c)


def maj(a, b, c):
    return a + b + c >= 2


STATES = list(itertools.product((0, 1), repeat=9))


def frees_top(laws):
    return any(all(nae(v[i], v[3 + i], v[6 + j]) for i, j in laws) and not nae(maj(*v[0:3]), maj(*v[3:6]), maj(*v[6:9]))
               for v in STATES)


def main():
    subsets = [s for k in (1, 2, 3) for s in itertools.combinations(range(3), k)]
    table = Counter()
    for S in itertools.product(subsets, repeat=3):
        laws = [(i, j) for i in range(3) for j in S[i]]
        binds = not frees_top(laws)
        needed = sum(frees_top([u for u in laws if u != t]) for t in laws) if binds else None
        sizes = "".join(str(n) for n in sorted(len(x) for x in S))
        table[(sizes, binds, needed, len(laws))] += 1
    rows = [{"choices per slot": k[0], "binds its top": k[1], "laws needed at the top": k[2], "laws": k[3],
             "patterns": v} for k, v in sorted(table.items(), key=lambda kv: kv[0][0])]
    strict = sum(r["patterns"] for r in rows if r["binds its top"] and r["laws needed at the top"] == r["laws"])
    out = {"patterns": 343, "strict at height one": strict, "rows": rows}
    Path(__file__).with_name("out").mkdir(exist_ok=True)
    Path(__file__).with_name("out").joinpath("count_check.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
