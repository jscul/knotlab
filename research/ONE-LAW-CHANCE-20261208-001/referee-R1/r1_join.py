"""Referee R1, item 2: the reader-found depth-two join on tape A_c0.5_s5 at birth 545, checked with my own SAT code.

Nothing of the authors' is imported. Literal stage: knot (a,b,c) -> [a+1,b+1,c+1] and [-(a+1),-(b+1),-(c+1)]; the stage
before birth b is the tape's base followed by the first b-1 accepted knots; a cause index indexes that combined list; a
closing at birth p sits at index len(base)+p-1. Solver: CaDiCaL 1.9.5 through pysat (the authors use Glucose/MiniSat),
with every key fact repeated under Lingeling.

Beyond the six tests on the join, it splits the panel into the two sides (which originals force each operand, which
lower causes belong to each side, through which earlier closing) and asks whether each side is a valid depth-one
reading at its parent birth under the census's rule: the word is allowed before the parent write and lost after it,
prime after it, full panel before and exactly the word and its complement lost after, and at least one lower knot on
each operand's side (two in all) whose omission alone returns the word; free name upper-born; parts separate.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/referee-R1/r1_join.py
"""
from itertools import combinations, product
from pathlib import Path
import json

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
V = 100
TAPE = STUDY / 'tapes/A_c0.5_s5.json'
B = 545
SOLVERS = ('cadical195', 'lingeling')


def cls(knots, shift=lambda v: v + 1):
    out = []
    for a, b, c in knots:
        out.append([shift(a), shift(b), shift(c)])
        out.append([-shift(a), -shift(b), -shift(c)])
    return out


def allowed(knots, assign, name='cadical195'):
    with Solver(name=name, bootstrap_with=cls(knots)) as s:
        return bool(s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in assign.items()]))


def allowed2(knots, assign):
    """The same question under two solvers; refuse to go on if they disagree."""
    r = [allowed(knots, assign, n) for n in SOLVERS]
    assert r[0] == r[1], ('solvers disagree', assign)
    return r[0]


def forced(knots, assign, name, val):
    """True when the knots and the assignment force name = val."""
    return not allowed(knots, {**assign, name: 1 - val})


def table(before, after, axes):
    words = [''.join(map(str, bits)) for bits in product((0, 1), repeat=len(axes))]
    full = all(allowed(before, dict(zip(axes, map(int, w)))) for w in words)
    missing = sorted(w for w in words if not allowed(after, dict(zip(axes, map(int, w)))))
    return full, missing


def four_to_three(before, after, x, y, z, sign):
    """Four copies of the stage before the write share every original (< V) and differ elsewhere; in copy c the pair
    (x, y) takes value c and z = sign. A model gives a complete original at which before allows all four values;
    then the after-stage is asked at that original."""
    top = max(max(k) for k in before) + 2
    allc = []
    for c, (a, b) in enumerate(product((0, 1), repeat=2)):
        sh = (lambda v, c=c: v + 1 if v < V else v + 1 + (c + 1) * top)
        allc += cls(before, sh)
        for v, val in ((x, a), (y, b), (z, sign)):
            allc.append([sh(v) if val else -sh(v)])
    with Solver(name='cadical195', bootstrap_with=allc) as s:
        if not s.solve():
            return {'passes': False, 'reason': 'no complete original with all four values before'}
        m = set(l for l in s.get_model() if abs(l) <= V)
    orig = {v: int((v + 1) in m) for v in range(V)}
    pre = {f'{a}{b}': allowed2(before, {**orig, x: a, y: b, z: sign}) for a, b in product((0, 1), repeat=2)}
    post = {f'{a}{b}': allowed2(after, {**orig, x: a, y: b, z: sign}) for a, b in product((0, 1), repeat=2)}
    ok = all(pre.values()) and sorted(w for w, v in post.items() if v) == sorted(w for w in pre if w != f'{sign}{sign}')
    return {'passes': ok, 'before': pre, 'after': post, 'original_ones': sum(orig.values())}


def minimal_forcing_sets(knots, lits, name, val, size_cap=7):
    """All inclusion-minimal subsets of the literals that force name = val on these knots."""
    items = sorted(lits.items())
    found = []
    for r in range(0, min(size_cap, len(items)) + 1):
        for sub in combinations(items, r):
            s = dict(sub)
            if any(set(f) <= set(s) for f in found):
                continue
            if forced(knots, s, name, val):
                found.append(tuple(sorted(s)))
    return [dict((o, lits[o]) for o in f) for f in found]


def depth_one(base, upper, p, side_lits, out_name, out_val, lower_ids):
    """Is (side_lits, out_name = 1 - out_val) a credited depth-one closing at parent birth p, read semantically?"""
    before, after = base + upper[:p - 1], base + upper[:p]
    knot = upper[p - 1]
    ops = [v for v in knot if v != out_name]
    s = 1 - out_val                      # operands forced to s, the lost word has out_name = s
    word = {**side_lits, out_name: s}
    axes = sorted(side_lits) + [out_name]
    w = ''.join(str(word[a]) for a in axes)
    measured = [o for o in ops if o in side_lits]   # an operand read directly on the panel has a support with no lower knot
    rec = {'parent_birth': p, 'parent_knot': list(knot), 'operands': ops, 'axes': axes, 'word': w,
           'operands_measured_on_panel': {o: side_lits[o] for o in measured},
           'operands_forced_before': {o: ('measured' if o in measured else forced(before, side_lits, o, s)) for o in ops},
           'operand_min_sets_before': {o: minimal_forcing_sets(before, {a: v for a, v in side_lits.items() if a != o}, o, s)
                                       for o in ops},
           'out_forced_before_parent': forced(before, side_lits, out_name, out_val),
           'allowed_before': allowed2(before, word), 'lost_after': not allowed2(after, word)}
    rec['prime'] = all(allowed(after, {a: word[a] for a in axes if a != drop}) for drop in axes)
    full, missing = table(before, after, axes)
    comp = ''.join('1' if c == '0' else '0' for c in w)
    rec['full_before'], rec['missing_after'] = full, missing
    rec['exact_table'] = missing == sorted([w, comp])
    # lower knots whose omission alone returns the word (at the stage after the parent write)
    returning = [k for k in lower_ids if allowed([kn for i, kn in enumerate(after) if i != k], word)]
    rec['returning_lower'] = returning
    # which operand's forcing each returning lower knot serves (omit it from the stage before the parent)
    side_of = {}
    for k in returning:
        bb = [kn for i, kn in enumerate(before) if i != k]
        side_of[k] = [o for o in ops if o not in measured and not forced(bb, side_lits, o, s)]
    rec['returning_breaks_operand'] = side_of
    per_op = {o: [k for k in returning if o in side_of[k]] for o in ops}
    rec['causes_per_operand'] = per_op
    rec['causes_rule'] = all(len(v) >= 1 for v in per_op.values()) and len(set(returning)) >= 2
    rec['free_upper_born'] = out_name >= V
    rec['valid_depth_one'] = (rec['allowed_before'] and rec['lost_after'] and rec['prime'] and rec['exact_table']
                              and rec['causes_rule'] and rec['free_upper_born'])
    return rec


def main():
    tape = json.loads(TAPE.read_text())
    base = [tuple(k) for k in tape['base']]
    upper = [tuple(k) for k, _ in tape['accepted']]
    kinds = [k for _, k in tape['accepted']]
    cen = json.loads((STUDY / 'census/A_c0.5_s5.json').read_text())
    row = next(r for r in cen['closings'] if r['birth'] == B)
    axes, word, causes, x, y, z = row['axes'], row['word'], row['causes'], *row['operands'], row['free']
    parents = [172, 205]
    L = len(base)
    before, after = base + upper[:B - 1], base + upper[:B]
    out = {'tape': TAPE.name, 'birth': B, 'write': list(upper[B - 1]), 'kind': kinds[B - 1], 'row': row}
    assert sorted(upper[B - 1]) == sorted([x, y, z])
    comp = ''.join('1' if c == '0' else '0' for c in word)
    wd = dict(zip(axes, map(int, word)))
    # the six tests on the join
    full, missing = table(before, after, axes)
    out['full_before'] = full
    out['missing_after'] = missing
    out['exactly_word_and_complement'] = missing == sorted([word, comp])
    out['prime_after'] = all(allowed2(after, {a: wd[a] for a in axes if a != d}) for d in axes)
    out['cause_returns'] = {k: allowed2([kn for i, kn in enumerate(after) if i != k], wd) for k in causes}
    out['cause_returns_complement'] = {k: allowed2([kn for i, kn in enumerate(after) if i != k],
                                                   {a: 1 - v for a, v in wd.items()}) for k in causes}
    out['causes_are_lower'] = all(k < L for k in causes)
    out['parent_index'] = {p: L + p - 1 for p in parents}
    out['parent_knots'] = {p: list(upper[p - 1]) for p in parents}
    out['parent_kinds'] = {p: kinds[p - 1] for p in parents}
    out['parent_returns'] = {p: allowed2([kn for i, kn in enumerate(after) if i != L + p - 1], wd) for p in parents}
    # which upper knots are necessary for the loss at all (omission alone returns the word)
    out['upper_whose_omission_returns'] = [i - L + 1 for i in range(L, len(after) - 1)
                                           if allowed([kn for j, kn in enumerate(after) if j != i], wd)]
    out['lower_whose_omission_returns'] = [i for i in range(L) if allowed([kn for j, kn in enumerate(after) if j != i], wd)]
    out['four_to_three'] = {w: four_to_three(before, after, x, y, z, int(w[-1])) for w in (word, comp)}
    out['pair_held_before'] = [list(k) for k in before if x in k and y in k]
    out['operands_upper_born'] = [x >= V, y >= V, z >= V]
    out['passes_six'] = (full and out['exactly_word_and_complement'] and all(out['cause_returns'].values())
                         and all(out['parent_returns'].values()) and all(t['passes'] for t in out['four_to_three'].values()))
    # the sides: which originals of the panel force each operand to the value the word needs
    # the word has z = word[-1]; NAE on the write loses z = v only when x = y = v, so the operands are forced to word[-1]
    s = int(word[-1])
    origs = {a: wd[a] for a in axes if a < V}
    out['operand_value'] = s
    par_of = {o: next(p for p in parents if o in upper[p - 1]) for o in (x, y)}
    sides = {}
    for o in (x, y):
        sides[o] = {'min_sets_before_join': minimal_forcing_sets(before, origs, o, s),
                    'min_sets_after_parent': minimal_forcing_sets(base + upper[:par_of[o]], origs, o, s)}
    out['sides'] = sides
    # each cause: which operand's forcing it breaks (omitted from the stage before the join), for each minimal set
    cause_side = {}
    for k in causes:
        bb = [kn for i, kn in enumerate(before) if i != k]
        cause_side[k] = {o: [not forced(bb, m, o, s) for m in sides[o]['min_sets_before_join']] for o in (x, y)}
    out['cause_breaks'] = cause_side
    parent_side = {}
    for p in parents:
        bb = [kn for i, kn in enumerate(before) if i != L + p - 1]
        parent_side[p] = {o: [not forced(bb, m, o, s) for m in sides[o]['min_sets_before_join']] for o in (x, y)}
    out['parent_breaks'] = parent_side
    # depth-one validity of each side at its parent, for every minimal forcing set of that side
    out['parent_of'] = par_of
    d1 = {}
    for o in (x, y):
        recs = []
        for m in sides[o]['min_sets_before_join']:
            recs.append(depth_one(base, upper, par_of[o], m, o, s, range(L)))
        d1[o] = recs
    out['depth_one'] = d1
    # the stored census readings of each operand before the join, for comparison
    out['stored_readings'] = {o: [{k: r[k] for k in ('birth', 'operands', 'axes', 'word', 'causes')}
                                  for r in cen['closings'] if r['free'] == o and r['birth'] < B] for o in (x, y)}
    (HERE / 'r1_join.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k not in ('depth_one', 'row')}, default=str))
    for o in (x, y):
        for r in d1[o]:
            print(o, json.dumps(r, default=str))


if __name__ == '__main__':
    main()
