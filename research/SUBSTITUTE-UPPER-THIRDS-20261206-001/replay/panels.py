"""Enumerate the declared nearby panels without enumerating every large word table."""

from dataclasses import dataclass
from itertools import combinations
import sys

from pysat.solvers import Cadical195

from substitution import cnf, menus, prior, read_word


elimination = sys.modules['measured_projection'].elimination


@dataclass(frozen=True)
class Read:
    axes: tuple
    losses: tuple
    found_by: str
    certificate: dict


def complement(word):
    return word.translate(menus.FLIP)


def sparsity_formula(clauses, active, expected_width):
    if not clauses:
        return None, 'full_after'
    reduced = sorted({tuple(sorted(c)) for c in clauses})
    invalid = next((r for r in reduced if len(r) < expected_width), None)
    if invalid is not None:
        return invalid, 'proper_projection_restricted'
    if len(reduced) != 2:
        return len(reduced), 'wrong_number_of_after_words'
    denied = []
    for clause in reduced:
        code = {abs(x): str(int(x < 0)) for x in clause}
        denied.append(''.join(code[v] for v in active))
    denied = tuple(sorted(denied))
    assert denied[1] == complement(denied[0])
    return denied, 'candidate'


def forget_one(formula, atom):
    pos, neg, retained = [], [], []
    for row in formula:
        if atom in row:
            pos.append(row)
        elif -atom in row:
            neg.append(row)
        else:
            retained.append(row)
    seen = set(map(tuple, retained))
    for p in pos:
        for q in neg:
            made = (set(p) | set(q)) - {atom, -atom}
            if all(-x not in made for x in made):
                seen.add(tuple(sorted(made)))
    return seen


def exact_missing(board, axes):
    count = 1 << (len(axes)-1)
    found = []
    for i in range(count):
        word = f'{i:0{len(axes)}b}'
        if read_word(board, axes, word) is None:
            found.append(word)
            if len(found) > 1:
                break
    if not found:
        return None, 'full_after'
    if len(found) > 1:
        return None, 'wrong_number_of_after_words'
    return (found[0], complement(found[0])), 'candidate'


def panels(before, after, points, *, additions=None, original_prime_points=()):
    """Exact sparse reads on the reference, every one-axis exchange and witnessed supports."""
    assert set(before) <= set(after)
    points = tuple(sorted(points))
    hold = set(v for t in after for v in t)
    base = set(points)
    assert base <= hold
    additions = sorted(hold - base if additions is None else set(additions) - base)
    encoded = cnf(after)
    levels, dispositions = {}, []
    raw_menu = {points}

    def accept(axes, formula, used_by):
        active = tuple(x+1 for x in axes)
        if formula is None:
            denied, tag = exact_missing(post, axes)
            info = {'method': 'literal_tables_with_complement_symmetry'}
        else:
            denied, tag = sparsity_formula(formula, active, len(axes))
            info = {'method': 'complete_existential_elimination', 'residual_clause_count': len(formula)}
        if tag == 'candidate':
            models = {w: read_word(pre, axes, w) for w in denied}
            if all(s is not None for s in models.values()):
                assert all(read_word(post, axes, w) is None for w in denied)
                assert all(prior.faithful.realizes(before, s) for s in models.values())
                levels[axes] = Read(axes, denied, used_by, info | {'both_preclosing_states': {k:hex(v) for k,v in models.items()}})
                return
            tag = 'already_restricted_before_closing'
        dispositions.append((axes, used_by, tag))

    def solve(axes, *, search_scope):
        receipt = elimination(encoded, tuple(v+1 for v in axes), None)
        formula = receipt.get('residual_clauses')
        if formula is None:
            dispositions.append((axes, search_scope, 'elimination_resource_fallback'))
        return formula

    with Cadical195(bootstrap_with=cnf(before)) as pre, Cadical195(bootstrap_with=encoded) as post:
        accept(points, solve(points, search_scope='archived_axes'), 'archived_axes')
        for extra in additions:
            axes = tuple(sorted((*points, extra)))
            projection = solve(axes, search_scope='one_exchange_joint_scope')
            for forgotten in points:
                wanted = tuple(v for v in axes if v!=forgotten)
                assert wanted not in raw_menu
                raw_menu.add(wanted)
                reduced = None if projection is None else forget_one(projection, forgotten+1)
                accept(wanted, reduced, 'all_one_axis_exchanges')
        if original_prime_points:
            expanded = tuple(sorted(set(original_prime_points)))
            assert set(expanded) <= hold
            clauses = solve(expanded, search_scope='causal_original_and_grown_scope')
            if clauses is not None:
                support = sorted({tuple(sorted(abs(atom)-1 for atom in row)) for row in clauses})
                for axes in support:
                    if not 4 <= len(axes) <= len(points) or axes in raw_menu:
                        continue
                    raw_menu.add(axes)
                    accept(axes, solve(axes, search_scope='derived_signed_support'), 'derived_signed_support')
    return tuple(levels.values()), dispositions, len(raw_menu)
