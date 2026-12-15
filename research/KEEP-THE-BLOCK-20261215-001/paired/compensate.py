"""Look for a common unmarked descendant of the two six-name parts."""

from argparse import ArgumentParser
from collections import defaultdict
from functools import cache
from itertools import combinations_with_replacement, permutations, product
import json
from pathlib import Path
import sys


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001/code"))
from law3 import Block, Part, birth, par, var_names


def start(kind):
    if kind == "T":
        return [Part([Block([tuple(range(1, 4))], (0, 1)), Block([tuple(range(4, 7))], (0, 1))], 1)]
    return [Part([Block(tuple(range(1, 7)), [word for word in range(64) if par(word)])], 1)]


@cache
def canonical_block(sizes, words):
    if len(words) == 2 ** len(sizes):
        return tuple(sorted(sizes)), "free", ()
    if len(words) == 2 ** (len(sizes) - 1) and len({par(word) for word in words}) == 1:
        return tuple(sorted(sizes)), "parity", (par(words[0]),)
    pool = set(words)
    classes = defaultdict(list)
    for index, size in enumerate(sizes):
        single = 1 << index
        features = []
        for other, other_size in enumerate(sizes):
            if index == other:
                continue
            flags = single | 1 << other
            features.append((other_size, sum(word & flags == flags for word in words),
                             all(word ^ flags in pool for word in words if (word & flags).bit_count() == 1)))
        classes[(size, sum(bool(word & single) for word in words), tuple(sorted(features)))].append(index)
    quotients = []
    for _, members in sorted(classes.items()):
        twins = defaultdict(list)
        while members:
            first, *rest = members
            related = [first]
            members = []
            for other in rest:
                flags = 1 << first | 1 << other
                if all(word ^ flags in pool for word in words if (word & flags).bit_count() == 1):
                    related.append(other)
                else:
                    members.append(other)
            twins[len(related)].append(tuple(related))
        quotients.extend(permutations(group) for _, group in sorted(twins.items()))
    best = None
    for sequence in product(*quotients):
        order = tuple(index for twin_count in sequence for group in twin_count for index in group)
        transforms = sorted(sum(((word >> index) & 1) << position for position, index in enumerate(order))
                            for word in words)
        form = tuple(transforms)
        if best is None or form < best:
            best = form
    return tuple(sorted(sizes)), "table", best


def canonical(parts):
    return tuple(sorted((part.parity, tuple(sorted(canonical_block(tuple(len(var_names(v)) for v in b.vars),
                                                                 tuple(sorted(b.words))) for b in part.blocks)))
                        for part in parts))


def next_states(parts, rank):
    fresh = tuple(range(9 + 6 * rank, 15 + 6 * rank))
    for index, part in enumerate(parts):
        variables = [v for block in part.blocks for v in block.vars]
        for i, j in combinations_with_replacement(range(len(variables)), 2):
            first, second = var_names(variables[i]), var_names(variables[j])
            if i == j:
                if len(first) < 2:
                    continue
                pair = first[:2]
            else:
                pair = (first[0], second[0])
            yield (*parts[:index], *parts[index + 1:], *birth(part, *pair, fresh)), tuple(sorted(pair))


def run(depth):
    by_kind = {kind: {canonical(parts): (parts, ())} for kind in ("T", "O") for parts in (start(kind),)}
    counts = []
    for rank in range(depth + 1):
        shared = sorted(set(by_kind["T"]) & set(by_kind["O"]))
        counts.append({"rank": rank, "T": len(by_kind["T"]), "O": len(by_kind["O"]), "shared": len(shared)})
        if shared:
            first = shared[0]
            return {"checked": counts, "witness": {kind: by_kind[kind][first][1] for kind in by_kind},
                    "parts": [sorted(map(len, (part.names for part in by_kind[kind][first][0]))) for kind in by_kind]}
        if rank == depth:
            break
        for kind, previous in by_kind.items():
            current = {}
            for parts, tape in previous.values():
                for child, paid in next_states(parts, rank):
                    current.setdefault(canonical(child), (child, (*tape, paid)))
            by_kind[kind] = current
    return {"checked": counts, "witness": None}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, choices=range(2, 7), default=5)
    options = parser.parse_args()
    print(json.dumps(run(options.depth), indent=2))
