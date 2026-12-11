"""Probe the family in every ordinary case and challenge selection by unused inputs.
From the repository root with .venv/bin/python -B. Requires the earlier readers.
"""
import argparse
from itertools import product
import json
from pathlib import Path
from runpy import run_path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
prior = run_path(str(HERE.parent / 'WRITTEN-CHOICES-20261211-001/replay/check.py'))
base = prior['BASE']
whole = prior['PRIOR']


def offered(rows, seed):
    reading = base.read_knots(rows, seed_count=seed)
    assert reading.error is None
    return set(reading.pairs)


def append_legal(rows, writes, seed):
    for row in writes:
        assert row[2] not in set().union(*rows)
        assert frozenset(row[:2]) in offered(rows, seed)
        rows.append(row)


def read(rows):
    recovered, made, waiting = prior['decide'](rows)
    assert not waiting
    assert recovered['local_hidden'] == recovered['ancestry_hidden']
    return recovered['local_hidden'], made


def assess(rows, a, z, h, v, y, past):
    """Run both recognition rules anew, including on the hypothetical stage."""
    trial = rows + [(v, y, z-1), (z-1, a, z)]
    info, made = read(trial)
    for key in ('pairs', 'sources', 'first_return'):
        assert info[key] == past[key]
    assert info['offer'] == {h, z} and info['matches'] == 1
    arrows, _, _ = whole.evidence(a, past['sources'], made)
    assert arrows == {(v, z)}
    assert whole.locate_h(v, made)[0] == h
    both = [(h, z), (z, h)]
    assert prior['classify_local'](made, both) == {(h, z)}
    # A different, optional recognition test also excludes a two-use shortcut.
    expected = set() if h in made[v] else {(h, z)}
    assert prior['classify_ancestry'](made, both) == expected
    return trial, bool(expected)


def extra_letter(rows, z, a, S, v, y):
    """Examine one assigned word and its opposite on one larger set."""
    names = [a, *sorted(S), v, y, z]
    word = '0' * (len(S)+1) + '110'
    lits = [n if b == '1' else -n for n, b in zip(names, word, strict=True)]
    with Solver(bootstrap_with=base.formulas(rows)) as sat:
        possible = [sat.solve(assumptions=[sign*x for x in lits]) for sign in (1, -1)]
        quartet = [a, v, y, z]
        missing = [''.join(bits) for bits in product('01', repeat=4)
                   if not sat.solve(assumptions=base.word_literals(quartet, bits))]
        if possible[0]:
            assert missing == []
        else:
            assert missing == ['0110', '1001']
            whole.BINDING.expected(4)  # canonical check of this projected relation
    assert possible[0] == possible[1]
    return dict(names=names, word=word, allowed_both_signs=possible[0],
                quartet=quartet, missing=missing)


def one(seed, t):
    trace = base.Trace(cyclic=seed == 5).line(t.bit_length())
    name = trace.name
    _, j, x = base.selected(t)
    v_key, y_key = trace.birth[x].inputs
    a, z, h, v, y = trace.a, name(x), name(('H', t, 0)), name(v_key), name(y_key)
    before = sorted((r for r in trace.raw if max(r) < z-1), key=max)
    past, made = read(before)
    assert past['offer'] is None and past['matches'] == 0
    old_offers = offered(before, seed)
    # The complete rectangle of advances guaranteed at this stage.
    vs = [name(('V', t, step)) for step in range(1, j+1)]
    ys = []
    cursor = y_key
    for _ in range(t//2):
        ys.append(name(cursor))
        cursor = trace.birth[cursor].inputs[0]
    ys.reverse()
    assert cursor == base.selected(t//2)[2]
    assert (vs[-1], ys[-1]) == (v, y) and set(vs).isdisjoint(ys)
    assert set(vs + ys) <= set(made)
    actual = frozenset((v, y))
    family = {frozenset(pair) for pair in product(vs, ys)}
    assert not family.intersection(made.values())
    assert family & old_offers == {actual}
    passed_both = 0
    for i, k in product(vs, ys):
        _, indirect = assess(before, a, z, h, i, k, past)
        assert indirect == (i != vs[0])
        passed_both += indirect
    # Check both original births and the recovered follow-up against the actual law.
    after = before.copy()
    append_legal(after, trace.birth[x].knots, seed)
    assert frozenset((h, z)) in offered(after, seed)
    rival, _ = assess(before, a, z, h, v, ys[-2], past)
    wide = [extra_letter(knots, z, a, past['sources'], v, y) for knots in (after, rival)]
    assert [q['allowed_both_signs'] for q in wide] == [False, True]

    # At each delayed stage all actual offers are read from the actual knots.
    def ends(pairs, makers):
        used = set().union(*makers.values())
        return {pair for pair in pairs if not used.intersection(pair)}

    assert ends(family, made) == {actual}
    successor_y = trace.advance(y_key)
    successor_v = trace.advance(v_key)
    delayed = []
    for extra in ((successor_y,), (successor_v,), (successor_y, successor_v)):
        stage = before.copy()
        for step in extra:
            append_legal(stage, trace.birth[step].knots, seed)
        new_past, new_made = read(stage)
        assert new_past['sources'] == past['sources'] and not new_past['matches']
        vx = name(successor_v) if successor_v in extra else v
        yx = name(successor_y) if successor_y in extra else y
        expanded = {frozenset((l, r)) for l, r in product({*vs, vx}, {*ys, yx})}
        assert ends(expanded, new_made) == {frozenset((vx, yx))}
        assert expanded & offered(stage, seed) == {actual}
        assess(stage, a, z, h, v, y, past)
        assess(stage, a, z, h, vx, yx, past)
        append_legal(stage, trace.birth[x].knots, seed)
        assert frozenset((h, z)) in offered(stage, seed)
        delayed.append(dict(extra_writes=[trace.birth[k].knots for k in extra],
                            unused_passing_but_refused=[vx, yx], actual_passing_and_legal=[v, y]))
    return dict(start=seed, count=t, knots=len(before), requirements=sorted(past['sources']),
                true_inputs=[v, y], predecessor=[v, ys[-2]], partner=h, product=z,
                V=vs, Y=ys, family_passing=len(family), family_offered=1, both_tests=passed_both,
                larger_reading=wide, delayed=delayed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    cases = [(5, 4)] if args.pilot else product((5, 6), (4, 8, 16))
    results = []
    for case in cases:
        result = one(*case)
        results.append(result)
        print(*case, result['true_inputs'], result['predecessor'], result['family_passing'], flush=True)
    if not args.pilot:
        (HERE/'controls.json').write_text(json.dumps(results, indent=2)+'\n')
