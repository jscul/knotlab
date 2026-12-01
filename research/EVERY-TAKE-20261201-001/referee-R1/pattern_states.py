"""Independent word projections using pairs of pinned raw distinctions only."""

from collections import defaultdict
from itertools import combinations, product

from pysat.solvers import Solver


def sign_pairs(rosters):
    """Enumerate unordered pairs of distinct triples with exactly five disjoint blocks."""
    triples = sorted({tuple(sorted(tuple(sorted(b)) for b in roster)) for roster in rosters})
    through = defaultdict(list)
    for r in triples:
        assert len(set(x for b in r for x in b)) == 9
        for b in r:
            through[b].append((sum(1 << x for c in r if c != b for x in c), r))
    for rows in through.values():
        for (u, first), (v, second) in combinations(rows, 2):
            if u & v == 0:
                yield (first, second)


class RawStates:
    """Satisfiability over raw laws; no block-output, assumption-selector or duplicate-stage variables."""

    def __init__(self, stage):
        self.rows = tuple(tuple(v + 1 for v in sorted(row)) for row in stage)
        self.names = set(v for row in stage for v in row)
        self.solver = Solver(bootstrap_with=[signed for row in self.rows for signed in (row, [-x for x in row])])
        self.ambiguities = {}
        self.words = {}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.solver.delete()

    def allowed(self, signs, pinned=()):
        # Choosing any two equal raw values suffices for the majority.
        for choices in product(*(combinations(signed, 2) for signed in signs)):
            values = [*pinned, *(x for pair in choices for x in pair)]
            if self.solver.solve(assumptions=values):
                return True
        return False

    def projection(self, roster):
        if roster not in self.words:
            words = []
            for word in product((0, 1), repeat=3):
                signs = [tuple((x+1) * (2*value-1) for x in block) for block, value in zip(roster, word)]
                if self.allowed(signs):
                    words.append("".join(map(str, word)))
            self.words[roster] = tuple(words)
        return self.words[roster]

    def ambiguous(self, block):
        if block in self.ambiguities:
            return self.ambiguities[block]
        if not set(block) <= self.names:
            return False
        pos = tuple(x + 1 for x in block)
        neg = tuple(-x for x in pos)
        for row in self.rows:
            if len(set(pos).intersection(row)) > 1:
                return False
            # A nonconstant local assignment with its first bit zero suffices:
            # global complementation preserves all unsigned laws and swaps both majorities.
            for tail in product((0, 1), repeat=len(row) - 1):
                if not any(tail):
                    continue
                pins = [-row[0], *(x if v else -x for x, v in zip(row[1:], tail))]
                if self.allowed((neg,), pins) and self.allowed((pos,), pins):
                    break
            else:
                self.ambiguities[block] = False
                return False
        self.ambiguities[block] = True
        return True

    def check(self, roster):
        expected = ("001", "010", "011", "100", "101", "110")
        assert len(set(x for b in roster for x in b)) == 9
        assert self.projection(roster) == expected, (roster, self.projection(roster))
        assert all(self.ambiguous(b) for b in roster), roster

    def check_pair(self, pair):
        first, second = pair
        blocks = set(first) | set(second)
        assert len(blocks) == 5 and len({x for block in blocks for x in block}) == 15
        for roster in pair:
            self.check(roster)
