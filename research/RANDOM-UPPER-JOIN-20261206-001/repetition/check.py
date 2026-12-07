"""Small exact truth tables and checks of the enrolled number of old writes."""

from fractions import Fraction
from itertools import combinations
from pathlib import Path
from time import perf_counter
import json


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules'


def faithful(rows, names):
    patterns = {tuple(row) for row in rows}
    triples = tuple(combinations(range(names), 3))
    allowed = tuple(w for w in range(1 << names)
                    if all(len({(w >> x) & 1 for x in k}) == 2 for k in patterns))
    for k in triples:
        words = {tuple((w >> x) & 1 for x in k) for w in allowed}
        if len(words) != (6 if k in patterns else 8):
            return False
    return True


def fresh_payers(rows, names):
    assert faithful(rows, names)
    held = sorted({p for k in rows for p in combinations(k, 2)})
    good = [p for p in held if faithful([*rows, (*p, names)], names + 1)]
    return {'names': names, 'held_pairs': len(held), 'fresh_admitting_pairs': good}


def main():
    start = perf_counter()
    four = fresh_payers(list(combinations(range(4), 3)), 4)
    five = fresh_payers([(0, *p) for p in combinations(range(1, 5), 2)], 5)
    assert not four['fresh_admitting_pairs']
    assert five['fresh_admitting_pairs'] == [(0, x) for x in range(1, 5)]
    module = json.loads((SOURCE / 'module.json').read_text())['source_module']
    moves = module['physical_parent']['moves']
    assert len(module['base']) == 54 and len(moves) == 10
    old_at = [i for i, move in enumerate(moves, 1) if not move[2]]
    assert old_at == [4, 8, 10]
    higher = {}
    for depth in (3, 5):
        data = json.loads((SOURCE / f'depth{depth}.json').read_text())
        upper = data['upper']
        m = 2 ** (depth - 2)
        fresh = sum(row[2] for row in upper)
        assert len(upper) == 12*m - 2 and len(upper) - fresh == 4*m - 1
        higher[str(depth)] = {'constituents': m, 'fresh': fresh, 'old': len(upper) - fresh}
    for n in (5, 47):
        assert sum(Fraction(1, l*(l-1)) for l in range(n, 2*n+1)) == Fraction(1, n-1) - Fraction(1, 2*n)
    print(json.dumps({'four_name_exception':four, 'five_name_sharp_example':five, 'leaf_old_write_numbers':old_at,
                      'named_payer_leaf_lifetime_upper_at_47':str(Fraction(9,46)**3),
                      'two_and_eight_constituents':higher, 'seconds':perf_counter()-start}, indent=2))


if __name__ == '__main__':
    main()
