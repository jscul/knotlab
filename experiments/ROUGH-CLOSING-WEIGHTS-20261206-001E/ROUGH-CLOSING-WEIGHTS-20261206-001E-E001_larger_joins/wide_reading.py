"""Exact sparse missing-word tables and an independent literal reality check."""

import sys

from pysat.solvers import Glucose4, Minisat22

from earlier import ROOT
from faithful_replay import menus, signed_word, realizes
from measured_projection import assumptions, clauses, elimination, new_counterword, project


class FiniteReading:
    """A relation given by the exact finite set of missing measured words."""

    def __init__(self, variables, missing):
        self.variables = tuple(variables)
        self.missing = tuple(sorted(set(missing)))

    def is_empty(self):
        return len(self.missing) == 1 << len(self.variables)

    def is_full(self):
        return not self.missing

    def excluded(self):
        return tuple(tuple(bit == '1' for bit in word) for word in self.missing)

    def project(self, names):
        from collections import Counter
        names = tuple(names)
        axis = tuple(self.variables.index(v) for v in names)
        frequency = Counter(''.join(w[i] for i in axis) for w in self.missing)
        cut = 1 << (len(self.variables) - len(axis))
        return FiniteReading(names, [word for word, count in frequency.items() if count == cut])

    def minimum_width(self):
        if self.is_full():
            return 0
        assert all(self.project([x for x in self.variables if x != v]).is_full() for v in self.variables)
        return len(self.variables)

    def is_majority_closed(self):
        if self.is_full():
            return True
        first = self.missing[0]
        opposite = str.maketrans('01', '10')
        neighbours = tuple(first[:i] + first[i].translate(opposite) + first[i + 1:] for i in range(3))
        assert all(w not in self.missing for w in neighbours)
        return False


def check_canonical(axes, missing):
    existing = sys.path[:]
    try:
        sys.path.insert(0, str(ROOT / 'tools'))
        from knotlab.knots import check_knot
    finally:
        sys.path[:] = existing
    measured = tuple(f'v{n}' for n in axes)
    result = check_knot(FiniteReading(measured, missing), measured[:-1], measured[-1])
    assert result.is_knot and result.minimum_width == len(axes)
    return result.as_dict()


def full_or_isolated(after, axes, losses):
    exact = project(after, axes, losses)
    if exact['status'] == 'exact':
        return tuple(sorted(losses)), exact
    if exact['status'] == 'claimed_loss_still_possible':
        return None, exact
    ordered = tuple(v + 1 for v in axes)
    encoded = clauses(after)
    primary = elimination(encoded, ordered, None)
    if primary['status'] != 'no_additional_losses':
        return None, {'status': 'unresolved', 'signed_pair_read': exact, 'projection': primary}
    invalid = next((p for p in primary['residual_clauses'] if len(p) < len(axes)), None)
    if invalid is not None:
        word = new_counterword(ordered, invalid, ())
        other_axis = next(i for i, x in enumerate(ordered) if x not in map(abs, invalid))
        sibling = word[:other_axis] + str(1 - int(word[other_axis])) + word[other_axis + 1:]
        with Minisat22(bootstrap_with=encoded) as board:
            assert all(not board.solve(assumptions=assumptions(axes, w)) for w in (word, sibling))
        return None, {'status': 'nonfree_proper_projection', 'forgotten_name': axes[other_axis],
                      'literal_missing_words': (word, sibling), 'short_implied_clause': invalid}
    missing = tuple(sorted(new_counterword(ordered, clause, ()) for clause in primary['residual_clauses']))
    assert set(losses) <= set(missing)
    all_missing = set(missing)
    for word in missing:
        for i, bit in enumerate(word):
            sibling = word[:i] + str(1 - int(bit)) + word[i + 1:]
            if sibling in all_missing:
                return None, {'status': 'nonfree_proper_projection', 'forgotten_name': axes[i],
                              'literal_missing_words': (word, sibling), 'projection': primary}
    second = project(after, axes, missing)
    if second['status'] != 'exact':
        return None, {'status': 'unresolved', 'complete_candidate_holes': missing, 'alternate_order': second}
    return missing, second


def exact_table(before, after, axes, losses):
    missing, proof = full_or_isolated(after, axes, losses)
    if missing is None:
        return {'passes': False, 'stage': proof['status'], 'proof': proof}
    with Glucose4(bootstrap_with=clauses(before)) as old:
        pre = tuple(word for word in missing if not old.solve(assumptions=assumptions(axes, word)))
    assert not set(pre) & set(losses)
    gap = tuple(word for word in missing if word not in pre)
    # Physical before is a literal subset of the after laws and hence can
    # only have holes among the exactly enumerated after holes.
    assert set(before) <= set(after)
    count = 1 << len(axes)
    return {'passes': True, 'width': len(axes), 'before_full': not pre, 'before_count': count - len(pre),
            'after_count': count - len(missing), 'before_missing': pre, 'after_missing': missing,
            'newly_excluded': gap, 'newly_excluded_exactly_signed_pair': set(gap) == set(losses),
            'maximal_proper_missing_words': tuple(() for _ in axes), 'canonical': check_canonical(axes, missing),
            'projection_certificate': proof}


def independent_words(n, base, proposal, op):
    axes, tape = proposal['axes'], proposal['tape']
    before, after = base + menus.laws(tape[:-1]), base + menus.laws(tape)
    checked = 0
    for row in op['signs']:
        u = int(row['original'], 16)
        original_mask = (1 << n) - 1
        for stage, word, state in ((before, row['word'], row['before']), (after, row['sibling_word'], row['after_sibling'])):
            complete = int(state, 16)
            assert complete & original_mask == u and realizes(stage, complete) and signed_word(complete, axes) == word
            with Minisat22(bootstrap_with=clauses(stage)) as board:
                fixed = tuple(i + 1 if u >> i & 1 else -i - 1 for i in range(n))
                assert board.solve(assumptions=assumptions(axes, word) + fixed)
            checked += 1
        with Minisat22(bootstrap_with=clauses(after)) as board:
            assert not board.solve(assumptions=assumptions(axes, row['word']))
        four = row['distinct_fixed_original_four_to_three']
        assert four['passes'] and int(four['complete_original'], 16) != u
        previous = int(four['complete_original'], 16)
        orientation = row['word'][axes.index(proposal['third'])]
        for stage, phase in ((before, 'before'), (after, 'after')):
            fixed = tuple(i + 1 if previous >> i & 1 else -i - 1 for i in range(n))
            with Minisat22(bootstrap_with=clauses(stage)) as checker:
                for w, saved in four[phase].items():
                    pins = assumptions((*proposal['outputs'], proposal['third']), w + orientation)
                    assert bool(saved) == checker.solve(assumptions=(*pins, *fixed))
                    if saved:
                        full = int(saved, 16)
                        assert full & original_mask == previous and realizes(stage, full)
                        assert signed_word(full, (*proposal['outputs'], proposal['third'])) == w + orientation
        for label, info in row['cuts'].items():
            low, birth = op['interventions'][label]
            stage = menus.without(base, low) if low is not None else base
            stage += menus.laws(menus.without(tape, birth - 1) if birth is not None else tape)
            candidate = int(info['crossed'], 16)
            assert realizes(stage, candidate) and not realizes((info['removed'],), candidate)
            assert signed_word(candidate, axes) == row['word']
            parent = proposal['parents'][info['nominal_parent']]
            reimpose = tuple(tuple(-a for a in assumptions(parent['axes'], w)) for w in parent['losses'])
            with Minisat22(bootstrap_with=clauses(stage) + reimpose) as referee:
                assert not referee.solve(assumptions=assumptions(axes, row['word']))
            checked += 1
    return {'passes': True, 'independent_signed_checks': checked, 'solver': 'Minisat22', 'canonical': op['table']['canonical']}
