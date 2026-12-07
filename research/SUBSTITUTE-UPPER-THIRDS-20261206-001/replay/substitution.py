"""Bind an old-for-old substitute to the original prefix and unchanged suffix."""

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import sys
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREDECESSOR = ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/alternatives'
old_paths = sys.path[:]
try:
    sys.path.insert(0, str(PREDECESSOR))
    import same_payer_replay as prior
    import run_alternatives as menus_record
finally:
    sys.path[:] = old_paths

held = prior.faithful.held_pairs
menus = prior.menus
laws = menus.laws
object_sha = prior.object_sha


@dataclass(frozen=True)
class Case:
    n: int
    age: int
    third: int
    intended: bool


def manifest():
    prices, original = menus_record.inputs()
    admitted = [Case(n, age, third, False) for n, age, third, fresh in original if not fresh]
    reference = [Case(r['lower_names'], r['age'], r['intended_old_third'], True) for r in prices]
    source = menus_record.CHECKS
    assert len(admitted) == len(set(admitted)) == 1110 and len(reference) == 10
    assert not set(admitted).intersection(reference)
    required = tuple(sorted((*reference, *admitted), key=lambda c: (c.n, c.age, not c.intended, c.third)))
    assert Counter(c.n for c in admitted) == {47: 130, 139: 980}
    return source, required


def fixed_tape(source, case):
    payer, original, fresh = source.tape[case.age-1]
    assert not fresh and case.intended == (case.third == original)
    swap = (payer, case.third, False)
    stage = source.base + laws(source.tape[:case.age-1])
    assert case.third in {v for row in stage for v in row} and case.third not in payer
    assert payer in held(stage) and menus.law(swap) not in stage
    tape = source.tape[:case.age-1] + (swap,) + source.tape[case.age:]
    assert tuple(i for i,(a,b) in enumerate(zip(tape, source.tape, strict=True), 1) if a!=b) == (() if case.intended else (case.age,))
    gone = menus.law((payer, original, False))
    assert case.intended == (gone in source.base + laws(tape))
    return tape, gone


def cnf(rows):
    return [tuple(sign * (v+1) for v in t) for t in rows for sign in (1,-1)]


def read_word(solver, axes, word):
    fixed = [(v+1) if b=='1' else -(v+1) for v,b in zip(axes, word, strict=True)]
    if not solver.solve(assumptions=fixed):
        return None
    return sum(1 << (x-1) for x in solver.get_model() if x>0)


def verify_gate_refusal(source, tape, line):
    gate = line.get('whole_stage', {})
    if gate.get('failure') != 'whole_stage_missing_word':
        return None
    age = line['birth']
    before = source.base + laws(tape[:age - 1])
    after = source.base + laws(tape[:age])
    axes = gate['triple']
    witness = {}
    if all(v in {name for knot in before for name in knot} for v in axes):
        with Minisat22(bootstrap_with=cnf(before)) as board:
            for word in (gate['word'], gate['word'].translate(menus.FLIP)):
                state = read_word(board, axes, word)
                assert state is not None and prior.faithful.realizes(before, state)
                witness[word] = hex(state)
    for solver in (Minisat22, Cadical195):
        with solver(bootstrap_with=cnf(after)) as board:
            assert all(read_word(board, axes, w) is None for w in (gate['word'], gate['word'].translate(menus.FLIP)))
    return {'measured_triple': axes, 'absent_word_and_complement': (gate['word'], gate['word'].translate(menus.FLIP)),
            'before_complete_assignments': witness, 'last_written_proposal': menus.law(tape[age - 1]),
            'post_prefix_sha256': object_sha(after)}


def physical(source, case, tape, checker):
    start = perf_counter()
    whole = checker.replay(tape)
    if whole['passes']:
        assert len(whole['trace']) == len(source.tape)
    else:
        refusal = whole['first_refusal']
        assert refusal['birth'] > case.age, (case, 'an audited legal entry move was refused', refusal)
        whole['literal_refusal_confirmation'] = verify_gate_refusal(source, tape, refusal)
    return whole | {'seconds': perf_counter()-start}


def square_filter(source, case):
    """At the replaced enclosing close exclude a mathematically impossible 4→3 square."""
    if source.root is None or case.age != len(source.tape) or case.intended:
        return None
    if case.third < source.n:
        return 'fixed_original_third_permits_either_no_effect_or_one_unary_value_cut'
    # Before the enclosing fresh preparer, the two constituents share only
    # original names. The preparer touches just the left. At fixed originals
    # and prepared output, a left-only ending has no effect on the right fiber.
    left_and_preparer = {v for _, v, fresh in source.tape[:10] if fresh}
    left_and_preparer.update(v for _,v,fresh in source.tape[20:21] if fresh)
    if case.third in left_and_preparer:
        return 'same_constituent_third_cannot_cut_exactly_one_output_pair_at_fixed_original'
    assert case.third in {v for _,v,fresh in source.tape[10:20] if fresh}
    return None
