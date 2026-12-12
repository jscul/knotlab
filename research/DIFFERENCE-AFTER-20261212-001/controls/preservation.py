"""Small check on the proof about arbitrary internal continuations.

Use physical allowed-word tables at fixed exterior parity. No preferences or
symmetry between different supplying groups are used here.
"""
import argparse
from collections import Counter
from itertools import combinations_with_replacement
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'LIVE-READING-20261211-001/replay'))
from diagram import Diagram

PHYSICAL = (0, 1, 3, 5, 7, 8)


def run(depth, check=None):
    d = Diagram()
    q = tuple(range(6))
    even = d.negate(d.weight(q, (2, 4)))
    odd = d.negate(d.weight(q, (1, 3, 5)))
    totals = [Counter() for _ in range(depth + 1)]

    def visit(previous, allowed, groups, level, history):
        if check is not None:
            check(q, history, previous, allowed)
        c = totals[level]
        c['live'] += 1
        if level == depth:
            return
        new = tuple(range(6 * (level + 1), 6 * (level + 2)))
        for i, j in combinations_with_replacement(range(len(groups)), 2):
            if not groups[i] or not groups[j] or (i == j and len(groups[i]) < 2):
                continue
            a, b = groups[i][0], groups[j][-1]
            cut = {a, b}
            dd = Diagram()
            knot = dd.weight((a, b, *new), PHYSICAL)
            values = []
            for old in allowed:
                together = dd.both(previous.copy_to(old, dd), knot)
                values.append(dd.hide(dd.hide(together, a), b))
            if values[0] == 1:
                c['even_lost_odd_kept' if values[1] != 1 else 'both_lost'] += 1
                continue
            assert values[1] != 1
            # Fixed internal parity differs. Every pair of conditional
            # missing sets must be disjoint and both must remain nonempty.
            assert dd.either(*values) == 1
            survivors = [tuple(n for n in g if n not in cut) for g in groups]
            visit(dd, values, [*survivors, new], level + 1, history + [(a, b, *new)])

    visit(d, [even, odd], [q], 0, [])
    return [dict(length=k, **c) for k, c in enumerate(totals)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    print(json.dumps(run(3 if parser.parse_args().pilot else 5), indent=2))
