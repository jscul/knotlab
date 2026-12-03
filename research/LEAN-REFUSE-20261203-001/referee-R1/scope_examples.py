"""Check examples that distinguish the types and hypotheses in the refusal statements."""

import argparse
from itertools import combinations, product
from pathlib import Path
from time import perf_counter


def complete(groups):
    return {tuple(sorted(t)) for t in product(*groups)}


def audit(laws):
    places = sorted(set().union(*laws))
    triples = list(combinations(places, 3))
    words = {t: set() for t in triples}
    pairs = {p: set() for p in combinations(places, 2)}
    individually_broken = set()
    allowed = 0
    for state in product(range(2), repeat=len(places)):
        x = dict(zip(places, state))
        broken = [t for t in laws if len({x[d] for d in t}) == 1]
        if len(broken) == 1:
            individually_broken.add(broken[0])
        if broken:
            continue
        allowed += 1
        for roster in (pairs, words):
            for t, seen in roster.items():
                seen.add(tuple(x[d] for d in t))
    return {
        "laws": len(laws),
        "states": allowed,
        "pairs missing a word": sum(len(w) < 4 for w in pairs.values()),
        "extra bonds": [t for t in triples if t not in laws and len(words[t]) < 8
                        and all(len(pairs[p]) == 4 for p in combinations(t, 2))],
        "laws individually breakable": len(individually_broken),
    }


def compare_gate_text():
    folder = Path(__file__).resolve().parents[3] / "publication/knotlab/lean"
    sources = [(folder / name).read_text() for name in ("RefusalKernel.lean", "TowerKernel.lean")]
    for i, name in enumerate(("GAllowed", "GHeld", "GPairFree", "GTripleFull", "GIsKnot", "GFaithful")):
        kind = "structure" if i == 5 else "def"
        start = f"{kind} {name} "
        definitions = [start + s.split(start, 1)[1].split("\n\n", 1)[0] for s in sources]
        assert definitions[0] == definitions[1], name
    print("Gate definitions with identical text: 6")


def check_augmented_pattern():
    pattern = [(0, 3, 6), (0, 3, 8), (0, 4, 8), (1, 4, 7), (2, 4, 7), (2, 4, 8), (2, 5, 8)]
    added = (1, 5, 6)
    differences = {i for a, b in combinations(pattern, 2) for i in range(3)
                   if a[i] != b[i] and all(a[j] == b[j] for j in range(3) if j != i)}
    assert differences == {0, 1, 2}
    assert all(len(set(added) & set(t)) < 2 for t in pattern)
    print("Augmented seven-law pattern: the added law shares no pair; each group still varies alone.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    start = perf_counter()
    first = complete(((0, 1), (2, 3), (4, 5)))
    data = audit(first)
    print("Eight-law control", data)
    assert data["pairs missing a word"] == 0 and not data["extra bonds"]
    assert data["laws individually breakable"] == 0
    if not args.pilot:
        # The first two sets require 0 and 1, then 1 and 2, to be
        # in the same group. A law in the third requires 0 and 2
        # to occupy different groups. The gate still keeps the whole.
        left = complete(((0, 1), (3, 4), (5, 6)))
        middle = complete(((1, 2), (7, 8), (9, 10)))
        right = complete(((0, 11), (2, 12), (13, 14)))
        data = audit(left | middle | right)
        print("Three eight-law sets with incompatible groups", data)
        assert data == {"laws": 24, "states": 654, "pairs missing a word": 0,
                        "extra bonds": [], "laws individually breakable": 0}
        assert (0, 3, 5) in left and (1, 3, 5) in left
        assert (1, 7, 9) in middle and (2, 7, 9) in middle and (0, 2, 13) in right
        opposite = {(0, 2, 4), (1, 3, 5)}
        six = audit(first - opposite)
        print("Six-law start from the consultation", six)
        assert six["laws individually breakable"] == 6 and not six["extra bonds"]
        example = {(0, 1, 2), (0, 1, 3), (2, 3, 4), (0, 2, 4)}
        data = audit(example)
        print("Four-law target in the laying-rule check", data)
        assert data["states"] == 12 and not data["pairs missing a word"]
        assert (0, 1, 4) in data["extra bonds"]
        seen = {tuple(x[i] for i in (0, 1, 4)) for x in product(range(2), repeat=5)
                if all(len({x[i] for i in t}) > 1 for t in example)}
        assert set(product(range(2), repeat=3)) - seen == {(0, 0, 1), (1, 1, 0)}
        compare_gate_text()
        check_augmented_pattern()
    print(f"Elapsed {perf_counter() - start:.6f} seconds")


if __name__ == "__main__":
    main()
