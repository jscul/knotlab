"""Certify a wide physical projection by existential elimination of hidden names."""

from collections import defaultdict
from itertools import product

from pysat.solvers import Glucose4, Minisat22


def clauses(stage):
    return tuple(tuple(sign * (n + 1) for n in row) for row in stage for sign in (1, -1))


def assumptions(axes, word):
    return tuple(n + 1 if bit == '1' else -n - 1 for n, bit in zip(axes, word, strict=True))


def new_counterword(axis_order, clause, expected):
    false_literals = {abs(v): '0' if v > 0 else '1' for v in clause}
    free = tuple(v for v in axis_order if v not in false_literals)
    for value in product('01', repeat=len(free)):
        filled = false_literals | dict(zip(free, value, strict=True))
        word = ''.join(filled[v] for v in axis_order)
        if word not in expected:
            return word
    return None


def elimination(encoded, axes, expected, *, inverse=False, pair_limit=210_000, clause_limit=35_000):
    """Davis–Putnam elimination, retaining a replayable deterministic pivot order."""
    roster = {frozenset(c) for c in encoded}
    occurrences = defaultdict(set)
    for c in roster:
        for atom in c:
            occurrences[atom].add(c)
    hidden = {abs(atom) for atom in occurrences} - set(axes)
    observed = set(axes)
    pivots, attempts = [], 0
    while hidden:
        def price(i):
            left, right = len(occurrences[i]), len(occurrences[-i])
            return left * right, left + right, -i if inverse else i
        variable = min(hidden, key=price)
        hidden.remove(variable)
        p, m = occurrences[variable], occurrences[-variable]
        attempts += len(p) * len(m)
        if attempts > pair_limit:
            return {'status': 'unresolved', 'pivots': pivots, 'attempted_resolutions': attempts, 'cap': 'pair_limit'}
        additions = set()
        for a in sorted(p, key=lambda c: tuple(sorted(c))):
            for b in sorted(m, key=lambda c: tuple(sorted(c))):
                joined = (a | b) - {variable, -variable}
                if any(-v in joined for v in joined):
                    continue
                if expected is not None and {abs(v) for v in joined} <= observed:
                    word = new_counterword(axes, joined, expected)
                    if word is not None:
                        return {'status': 'missing_unintended_word', 'word': word, 'pivots': pivots,
                                'derived_clause': sorted(joined), 'attempted_resolutions': attempts}
                if joined in roster or joined in additions:
                    continue
                # Small clauses and their immediate subclauses eliminate most duplicate work.
                if any(joined - {a} in roster or joined - {a} in additions for a in joined):
                    continue
                additions.add(joined)
        for c in p | m:
            roster.remove(c)
            for atom in c:
                occurrences[atom].remove(c)
        for c in additions:
            roster.add(c)
            for atom in c:
                occurrences[atom].add(c)
        pivots.append((variable, len(roster), len(additions)))
        if len(roster) > clause_limit:
            return {'status': 'unresolved', 'pivots': pivots, 'attempted_resolutions': attempts, 'cap': 'clause_limit'}
    if expected is not None:
        for c in sorted(roster, key=lambda c: tuple(sorted(c))):
            word = new_counterword(axes, c, expected)
            if word is not None:
                return {'status': 'missing_unintended_word', 'word': word, 'pivots': pivots,
                        'derived_clause': sorted(c), 'attempted_resolutions': attempts}
    return {'status': 'no_additional_losses', 'pivots': pivots, 'attempted_resolutions': attempts,
            'residual_clauses': sorted(sorted(c) for c in roster)}


def project(stage, axes, missing, *, fallback=4_096):
    """The result is exact only with both named losses and a completeness certificate."""
    missing = frozenset(missing)
    signed = tuple(n + 1 for n in axes)
    encoded = clauses(stage)
    assert len(set(axes)) == len(axes) and all(len(word) == len(axes) for word in missing)
    solver_pair = (Glucose4, Minisat22)
    for solver in solver_pair:
        with solver(bootstrap_with=encoded) as board:
            for word in sorted(missing):
                if board.solve(assumptions=assumptions(axes, word)):
                    return {'status': 'claimed_loss_still_possible', 'word': word, 'solver': solver.__name__,
                            'complete_state_hex': hex(sum(1 << (v - 1) for v in board.get_model() if v > 0))}
    # The starting clauses can already restrict the requested projection.
    for raw in encoded:
        if all(abs(atom) in signed for atom in raw):
            word = new_counterword(signed, raw, missing)
            if word is not None:
                proof = {'status': 'missing_unintended_word', 'word': word, 'derived_clause': raw, 'pivots': []}
                break
    else:
        proof = elimination(encoded, signed, missing)
    if proof['status'] == 'missing_unintended_word':
        with Minisat22(bootstrap_with=encoded) as board:
            assert not board.solve(assumptions=assumptions(axes, proof['word']))
    if proof['status'] == 'no_additional_losses':
        second = elimination(encoded, signed, missing, inverse=True)
        assert second['status'] != 'missing_unintended_word'
        proof['different_elimination_order'] = second
        if second['status'] == 'no_additional_losses':
            return {'status': 'exact', 'method': 'two_complete_existential_eliminations', 'proof': proof,
                    'allowed_count': (1 << len(axes)) - len(missing), 'expected_complementary_exception': sorted(missing)}
    if proof['status'] == 'unresolved' or proof['status'] == 'no_additional_losses':
        count = 1 << (len(axes) - 1)
        inspected = min(fallback, count)
        assert all(word.translate(str.maketrans('01', '10')) in missing for word in missing)
        with Glucose4(bootstrap_with=encoded) as board, Minisat22(bootstrap_with=encoded) as referee:
            for position in range(inspected):
                word = f'{position:0{len(axes)}b}'
                if word not in missing and not board.solve(assumptions=assumptions(axes, word)):
                    assert not referee.solve(assumptions=assumptions(axes, word))
                    return {'status': 'missing_unintended_word', 'word': word, 'proof': proof}
                if inspected == count and word not in missing:
                    assert referee.solve(assumptions=assumptions(axes, word))
        if inspected == count:
            return {'status': 'exact', 'method': 'two_complete_literal_tables', 'proof': proof,
                    'allowed_count': (1 << len(axes)) - len(missing), 'expected_complementary_exception': sorted(missing)}
        return {'status': 'unresolved', 'checked_complement_representatives': inspected, 'proof': proof}
    return proof
