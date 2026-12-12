"""Named physical projections for the supplied six- and eight-name laws."""

from collections import Counter
from itertools import product
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "LIVE-READING-20261211-001/replay"))
sys.path.insert(0, str(RESEARCH / "BOND-WIDTH-20261211-001/controls"))
from diagram import Diagram, physical_read


def accepts(weight, arity):
    return weight == 0 or weight == arity or weight % 2 == 1


class Physical(Diagram):
    def physical_knot(self, names):
        r = len(names)
        assert len(set(names)) == r and r in (6, 8)
        return self.weight(names, tuple(i for i in range(r + 1) if accepts(i, r)))


def loose(roster):
    return tuple(sorted(n for n, d in Counter(n for row in roster for n in row).items() if d == 1))


def clause_table(roster):
    return [tuple(-n if b else n for n, b in zip(row, word))
            for row in roster for word in product((0, 1), repeat=len(row)) if not accepts(sum(word), len(row))]


def signed(pins):
    return [n if b else -n for n, b in pins.items()]


def read(dd, roster, names):
    return physical_read(dd, roster, frozenset(names))


def bound(dd, root, names):
    return root not in (0, 1) and all(dd.hide(root, n) == 1 for n in names)


def fresh(roster, pair):
    low = max(roster[-1]) + 1
    return (*pair, *range(low, low + len(roster[-1]) - 2))


def try_birth(dd, root, row):
    a, b = row[:2]
    return dd.hide(dd.hide(dd.both(root, dd.physical_knot(row)), a), b)
