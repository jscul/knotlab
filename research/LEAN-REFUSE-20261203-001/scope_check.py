#!/usr/bin/env python3
"""The scope of the refusal: one knot a birth, the gate read after each.

Reads the registered gate's five conditions by brute force on the eight laws across two distinctions of each group
(six distinctions, 64 states): the whole set, the set less one law, and the set less two laws with no common
distinction. A rule that adds two knots between readings of the gate reaches the whole set from the six-law stage.

    python3 scope_check.py   # writes out/scope_check.json
"""

import itertools
import json
from pathlib import Path


def nae(a, b, c):
    return not (a == b == c)


def faithful(laws, n=6):
    held = sorted({d for t in laws for d in t})
    states = [s for s in itertools.product((0, 1), repeat=n) if all(nae(s[a], s[b], s[c]) for a, b, c in laws)]
    if not states:
        return False
    if any(len({s[d] for s in states}) < 2 for d in held):
        return False
    if any(len({(s[p], s[q]) for s in states}) < 4 for p, q in itertools.combinations(held, 2)):
        return False
    knots = {tuple(sorted(t)) for t in laws}
    return all(t in knots or len({tuple(s[d] for d in t) for s in states}) == 8
               for t in itertools.combinations(held, 3))


def law(i, j, k):
    return (i, 2 + j, 4 + k)


def main():
    full = [law(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    out = {
        "eight laws": faithful(full),
        "less one law (each)": [faithful([l for l in full if l != t]) for t in full],
        "less two laws with no common distinction": faithful([l for l in full if l not in (law(0, 0, 0), law(1, 1, 1))]),
    }
    Path(__file__).with_name("out").mkdir(exist_ok=True)
    Path(__file__).with_name("out").joinpath("scope_check.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
