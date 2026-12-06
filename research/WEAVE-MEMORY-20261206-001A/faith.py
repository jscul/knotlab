"""Exact written and unwritten triple tables with complement symmetry."""

from itertools import combinations, product

from pysat.solvers import Glucose4


def mask(model):
    return sum(1 << (literal - 1) for literal in model if literal > 0)


def exact_gate(board, *, witness=False):
    """A full gate on the complete fixed roster, with literal model receipts on request."""
    clauses = [list(t) for row in board.rows
               for t in (tuple(v + 1 for v in row), tuple(-v - 1 for v in row))]
    written = set(board.rows)
    words = {} if witness else None
    calls = 0
    with Glucose4(bootstrap_with=clauses) as solver:
        for t in combinations(range(board.n), 3):
            local = {} if witness else None
            for b, c in product((0, 1), repeat=2):
                wanted = t not in written or bool(b or c)
                assumptions = [t[0] * -1 - 1, (t[1] + 1) * (2 * b - 1), (t[2] + 1) * (2 * c - 1)]
                observed = solver.solve(assumptions=assumptions)
                calls += 1
                word = f'0{b}{c}'
                if observed != wanted:
                    return {'passes': False, 'queries': calls, 'bad_triple': t, 'bad_word': word,
                            'had_written': t in written, 'observed': observed, 'wanted': wanted}
                if witness and observed:
                    state = mask(solver.get_model())
                    assert all(len({(state >> v) & 1 for v in row}) == 2 for row in written)
                    local[word] = f'{state:x}'
                    local['1' + str(1 - b) + str(1 - c)] = f'{state ^ ((1 << board.n) - 1):x}'
            if witness:
                words[','.join(map(str, t))] = local
    return {'passes': True, 'queries': calls, 'words': words}
