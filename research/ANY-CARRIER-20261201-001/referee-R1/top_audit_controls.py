"""Check witnesses on altered carriers and test the archived binding checker's verdict."""

import ast
from itertools import combinations
import itertools
import json
from time import perf_counter
from types import SimpleNamespace

import z3

from top_audit import (
    BINARY_WORDS, STUDY, UNEQUAL, middle_triples, raw_reading, read_archive,
    rebuild_carriers, reconstruct_local_covers, word_text,
)


def archived_verdict_code():
    """Extract the archived expressions and carrier loop without its imports or file operations."""
    source = STUDY / 'bindcheck.py'
    program = ast.parse(source.read_text(), filename=str(source))
    names = {'maj', 'x', 'mid', 'top'}
    definitions = [
        node for node in program.body
        if isinstance(node, ast.Assign) and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names
    ]
    assert {node.targets[0].id for node in definitions} == names
    carrier_loop, = [
        node for node in ast.walk(program)
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Call)
        and isinstance(node.iter.func, ast.Attribute) and node.iter.func.attr == 'carriers_for'
    ]
    return compile(ast.Module(body=[*definitions, carrier_loop], type_ignores=[]), str(source), 'exec')


def exercise_archived_checker(checker, laws, unknown_on=()):
    actual = {}
    reported = {}

    class SolverRecorder:
        def __init__(self):
            self.inner = z3.Solver()

        def __getattr__(self, name):
            return getattr(self.inner, name)

        def check(self):
            word = word_text(BINARY_WORDS[len(actual)])
            result = self.inner.check()
            visible = z3.unknown if word in unknown_on else result
            actual[word] = str(result)
            reported[word] = str(visible)
            return visible

    recorded = SimpleNamespace(And=z3.And, Or=z3.Or, Not=z3.Not, Bool=z3.Bool,
                               sat=z3.sat, Solver=SolverRecorder)
    fixtures = SimpleNamespace(carriers_for=lambda _triples: [(laws, (), ())])
    scope = {'z3': recorded, 'E': fixtures, 'T': (), 'itertools': itertools, 'n': 0, 'bad': 0}
    exec(checker, scope)
    assert scope['n'] == 1 and len(actual) == 8
    return {
        'solver_status': actual,
        'status_delivered_to_verdict': reported,
        'checker_accepts_exact_binding': scope['bad'] == 0,
    }


def supported_readings(laws, expected):
    witnesses = raw_reading(laws)
    assert set(witnesses) == set(expected)
    return {word: word_text(tuple((state >> member) & 1 for member in range(27)))
            for word, state in sorted(witnesses.items())}


def verify_verdicts():
    started = perf_counter()
    classes, _ = read_archive()
    local_covers, _ = reconstruct_local_covers()
    triples = middle_triples(classes[0])
    exact_laws = next(rebuild_carriers(triples, local_covers))
    unequal_words = set(map(word_text, UNEQUAL))
    all_words = set(map(word_text, BINARY_WORDS))

    one_law_cuts = {}
    for law in exact_laws:
        reduced = tuple(item for item in exact_laws if item != law)
        witnesses = raw_reading(reduced)
        assert set(witnesses) in (unequal_words, all_words)
        one_law_cuts[law] = sorted(witnesses)
    removed_law = next(law for law, words in one_law_cuts.items() if set(words) == all_words)
    cut_one = tuple(law for law in exact_laws if law != removed_law)
    cut_cover = tuple(law for law in exact_laws if tuple(member // 3 for member in law) != triples[0])
    assert len(exact_laws) - len(cut_cover) == 4

    # These added laws force opposite readings on the first and second groups.
    # Choose four distinctions in two blocks of each group. Three references
    # in the first group must contain an equal pair, forcing all four second-
    # group distinctions to the opposite value. Two of those then force all
    # four first-group distinctions to agree with their references' majority.
    first_support = (0, 1, 3, 4)
    second_support = (9, 10, 12, 13)
    extra_laws = tuple((*pair, second) for pair in combinations(first_support[:3], 2)
                       for second in second_support) + tuple(
        (first, *second_support[:2]) for first in first_support
    )
    limited_laws = exact_laws + extra_laws
    limited_words = {word_text(word) for word in UNEQUAL if word[0] != word[1]}

    checker = archived_verdict_code()
    fixtures = [
        ('exact_four_cover_carrier', exact_laws, unequal_words, (), True),
        ('one_raw_law_deleted', cut_one, all_words, (), False),
        ('one_whole_cover_deleted', cut_cover, all_words, (), False),
        ('coherent_superset_with_non_crossing_laws', limited_laws, limited_words, (), False),
        ('equal_words_reported_unknown', cut_one, all_words, ('000', '111'), True),
        ('unequal_word_reported_unknown', exact_laws, unequal_words, ('001',), False),
    ]
    results = {}
    for name, laws, expected, unknown_on, accepts in fixtures:
        row = exercise_archived_checker(checker, laws, unknown_on)
        assert row['solver_status'] == {word: ('sat' if word in expected else 'unsat')
                                        for word in sorted(all_words)}
        assert row['checker_accepts_exact_binding'] is accepts
        results[name] = row
    return {
        'crossing_triples': triples,
        'raw_laws': exact_laws,
        'single_law_deletions': [
            {'removed': law, 'allowed_top_words': words} for law, words in one_law_cuts.items()
        ],
        'single_law_deletion_used': removed_law,
        'whole_cover_deletion_used': triples[0],
        'non_crossing_laws_added': extra_laws,
        'independent_raw_witnesses': {
            'exact_four_cover_carrier': supported_readings(exact_laws, unequal_words),
            'one_raw_law_deleted': supported_readings(cut_one, all_words),
            'one_whole_cover_deleted': supported_readings(cut_cover, all_words),
        },
        'archived_verdict_controls': results,
        'saved_result_limitation': 'The archived binding table does not distinguish an unsatisfiable query from an '
                                   'unknown query for an equal word. The exact state replay uses no solver statuses.',
        'seconds': round(perf_counter() - started, 3),
    }


if __name__ == '__main__':
    print(json.dumps(verify_verdicts(), indent=2))
