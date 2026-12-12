"""Exact E8 constraints on the physical names."""

from collections import Counter
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LIVE-READING-20261211-001/replay"))
from diagram import Diagram, physical_read


SEED = tuple(range(1, 9))
WEIGHTS = (0, 1, 3, 5, 7, 8)


class E8(Diagram):
    def physical_knot(self, names):
        assert len(set(names)) == 8
        return self.weight(names, WEIGHTS)


def loose(roster):
    return tuple(sorted(n for n, d in Counter(n for row in roster for n in row).items() if d == 1))


def read(dd, roster, names):
    return physical_read(dd, roster, frozenset(names))


def bound(dd, root, names):
    return root not in (0, 1) and all(dd.hide(root, n) == 1 for n in names)


def fresh(roster, pair):
    low = max(roster[-1]) + 1
    return (*pair, *range(low, low + 6))


def trial(dd, root, row):
    a, b = row[:2]
    return dd.hide(dd.hide(dd.both(root, dd.physical_knot(row)), a), b)


def proof_clauses(roster):
    return [tuple(-n if b else n for n, b in zip(row, word))
            for row in roster for word in product((0, 1), repeat=8) if sum(word) not in WEIGHTS]


def signed(names, word):
    return [n if int(b) else -n for n, b in zip(names, word)]


def early_makers(roster):
    made = {}
    learned = []
    for i, row in enumerate(roster):
        learned.append(tuple(made[n] for n in row[:2]) if i else ())
        for n in row:
            made.setdefault(n, i)
    return made, learned
