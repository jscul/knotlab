"""Referee R1, item 2: every knob-arm join and both of its parts, rechecked with the referee's own NAE encoding.

Nothing of the authors' code is imported. Stages are rebuilt literally from the stored tapes: the tape's 'base' knots,
then its accepted knots in order; the stage before birth b is base + accepted[:b-1], after it base + accepted[:b];
cause indices index that combined list, and a parent closing at birth p sits at index len(base)+p-1. Knot (a,b,c) is
the two clauses [a+1,b+1,c+1] and [-(a+1),-(b+1),-(c+1)]. Solver: CaDiCaL 1.5.3 through pysat (the authors' code
uses Glucose 4 and MiniSat 2.2), with one selector literal per knot that a check omits.

For each join (a row of rows/ with first_failing None):
  rebuild  the join's panel, word and causes from the two parents' census rows (align the second reading to force
           the same value, merge, check they share no cause and agree on shared originals) and compare with the stored one;
  full     every word of the panel is allowed before the write;
  table    after the write exactly the word and its complement are absent;
  causes   four lower causes (indices below len(base)), two from each part; omitting each alone returns the word;
  parents  omitting either parent's closing knot (index len(base)+p-1, checked to be that parent's write) returns it;
  4-to-3   for the word and its complement, with the free name fixed to the word's bit: a complete assignment of the
           originals 0..V-1 at which the operand pair takes all four values before the write (found by a four-copy
           encoding sharing only the originals, then confirmed by four separate solves), and exactly three after.
For each part (a parent's census row, at its own birth p): the write at p is an old write holding the part's free name,
which is upper-born, and the row's operands; the panel's other names are originals; the word is allowed before and absent
after (lost); every proper projection is allowed after (prime); the panel is full before and loses exactly the word and
its complement after; it has at least two causes, each a lower knot whose omission alone returns the word after p.
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/SPARE-BITS-20261208-001/referee-R1/sat_check.py
"""
from itertools import product
from pathlib import Path
import glob
import json
import math
import time

from pysat.solvers import Solver

ROOT = Path(__file__).resolve().parents[3]
STUDY = ROOT / 'research/SPARE-BITS-20261208-001'
HERE = STUDY / 'referee-R1'
SOLVER = 'cadical153'
K = math.log2(4 / 3)


class Stage:
    """NAE clauses of a knot list; knots in `switch` carry a selector so they can be omitted."""

    def __init__(self, knots, switch):
        self.top = max(max(k) for k in knots) + 1
        self.sel = {}
        self.s = Solver(name=SOLVER)
        for i, k in enumerate(knots):
            pos, neg = [v + 1 for v in k], [-(v + 1) for v in k]
            if i in switch:
                g = self.top + 1 + len(self.sel)
                self.sel[i] = g
                pos, neg = pos + [-g], neg + [-g]
            self.s.add_clause(pos)
            self.s.add_clause(neg)

    def sat(self, fixed, drop=()):
        assume = [(-g if i in drop else g) for i, g in self.sel.items()]
        assume += [(v + 1) if b else -(v + 1) for v, b in fixed.items()]
        return self.s.solve(assumptions=assume)

    def close(self):
        self.s.delete()


def words(axes):
    for bits in product((0, 1), repeat=len(axes)):
        yield ''.join(map(str, bits)), dict(zip(axes, bits))


def comp(w):
    return ''.join('1' if c == '0' else '0' for c in w)


def four_copy_original(V, before_knots, x, y, z, s):
    """A complete assignment of 0..V-1 under which every (x, y) value extends the before stage with z = s, or None."""
    N = max(max(k) for k in before_knots) + 1
    width = N - V

    def var(v, c):
        return v + 1 if v < V else V + c * width + (v - V) + 1
    cls = []
    for c, (a, b) in enumerate(product((0, 1), repeat=2)):
        for k in before_knots:
            cls.append([var(v, c) for v in k])
            cls.append([-var(v, c) for v in k])
        for v, val in ((x, a), (y, b), (z, s)):
            cls.append([var(v, c) if val else -var(v, c)])
    with Solver(name=SOLVER, bootstrap_with=cls) as g:
        if not g.solve():
            return None
        m = g.get_model()
    pos = {abs(l) for l in m if l > 0}
    return {v: int((v + 1) in pos) for v in range(V)}


def load(name):
    tape = json.loads((STUDY / 'tapes' / f'{name}.json').read_text())
    cen = json.loads((STUDY / 'census' / f'{name}.json').read_text())
    rows = json.loads((STUDY / 'rows' / f'{name}.json').read_text())
    assert rows['tape'] == f'research/SPARE-BITS-20261208-001/tapes/{name}.json'
    assert cen['tape'] == rows['tape']
    return tape, cen, rows


def names_present(V, upper, upto):
    n = V
    for k in upper[:upto]:
        n = max(n, max(k) + 1)
    return n


def check_part(V, base, upper, row):
    """A parent's census row checked as a credited closing at its own birth."""
    p = row['birth']
    L = len(base)
    W = L + p - 1
    write = tuple(sorted(upper[p - 1]))
    n_before = names_present(V, upper, p - 1)
    axes, word, causes, f = row['axes'], row['word'], row['causes'], row['free']
    rec = {'birth': p, 'free': f, 'write': list(write), 'axes': axes, 'word': word, 'causes': causes}
    rec['old_write'] = max(write) < n_before
    rec['free_upper_born_and_in_write'] = f >= V and f in write and axes[-1] == f
    rec['operands_and_free_are_write'] = sorted(row['operands'] + [f]) == list(write)
    rec['panel_rest_originals'] = all(v < V for v in axes[:-1])
    rec['causes_lower'] = all(0 <= k < L for k in causes)
    rec['at_least_two_causes'] = len(causes) >= 2
    st = Stage(base + upper[:p], set(causes) | {W})
    wd = {v: int(c) for v, c in zip(axes, word)}
    rec['lost'] = st.sat(wd, drop={W}) and not st.sat(wd)
    rec['prime'] = all(st.sat({v: b for v, b in wd.items() if v != u}) for u in axes)
    full, missing = True, []
    for w, fx in words(axes):
        if not st.sat(fx, drop={W}):
            full = False
        if not st.sat(fx):
            missing.append(w)
    rec['full_before'] = full
    rec['exact_table'] = sorted(missing) == sorted([word, comp(word)])
    rec['causes_return'] = {k: st.sat(wd, drop={k}) for k in causes}
    st.close()
    rec['passes'] = all([rec['old_write'], rec['free_upper_born_and_in_write'], rec['operands_and_free_are_write'],
                         rec['panel_rest_originals'], rec['causes_lower'], rec['at_least_two_causes'], rec['lost'],
                         rec['prime'], rec['full_before'], rec['exact_table'], all(rec['causes_return'].values())])
    return rec


def rebuild(cen, x, y, z, px, py):
    """The join's panel, word and causes from the parents' census rows (x's part at px, y's at py)."""
    def reading(name, birth):
        m = [r for r in cen['closings'] if r['birth'] == birth and r['free'] == name]
        assert len(m) == 1, (name, birth, len(m))
        r = m[0]
        return r, {o: int(c) for o, c in zip(r['axes'][:-1], r['word'][:-1])}, 1 - int(r['word'][-1])
    rx, vx, fx = reading(x, px)
    ry, vy, fy = reading(y, py)
    if fy != fx:
        vy = {o: 1 - b for o, b in vy.items()}
    shared = set(vx) & set(vy)
    compatible = not (set(rx['causes']) & set(ry['causes'])) and all(vx[o] == vy[o] for o in shared)
    vals = {**vx, **vy}
    axes = sorted(vals) + [z]
    word = ''.join(str(vals[o]) for o in sorted(vals)) + str(fx)
    return {'rx': rx, 'ry': ry, 'compatible': compatible, 'axes': axes, 'word': word,
            'causes': sorted(set(rx['causes']) | set(ry['causes'])),
            'two_per_side': len(rx['causes']) == 2 and len(ry['causes']) == 2}


def check_join(name, row):
    tape, cen, _ = load(name)
    V = tape['lower']
    base = [tuple(k) for k in tape['base']]
    upper = [tuple(k) for k, _ in tape['accepted']]
    L = len(base)
    b = row['birth']
    best = row['best']
    x, y = best['operands']
    z = best['free']
    px, py = best['parents']
    W = L + b - 1
    write = tuple(sorted(upper[b - 1]))
    n_before = names_present(V, upper, b - 1)
    rec = {'tape': name, 'birth': b, 'write': list(write), 'operands': [x, y], 'free': z, 'parents': [px, py]}
    rec['write_matches_row'] = list(write) == sorted(row['write']) and sorted([x, y, z]) == list(write)
    rec['old_write'] = max(write) < n_before
    rec['all_three_upper_born'] = min(write) >= V
    rec['spare_bits_before'] = round(n_before - K * (L + b - 1), 2)
    rec['names_before'] = n_before
    held = [k for k in base + upper[:b - 1] if x in k and y in k]
    rec['operand_pair_held_before_with'] = [list(k) for k in held]
    rb = rebuild(cen, x, y, z, px, py)
    rec['rebuilt_matches_stored'] = (rb['axes'] == best['axes'] and rb['word'] == best['word']
                                     and rb['causes'] == sorted(best['causes']))
    rec['compatible'] = rb['compatible']
    rec['two_causes_per_part'] = rb['two_per_side']
    rec['parents_before_join'] = px < b and py < b
    axes, word, causes = best['axes'], best['word'], best['causes']
    rec['causes_lower'] = all(0 <= k < L for k in causes) and len(causes) == 4
    pidx = {p: L + p - 1 for p in (px, py)}
    rec['parent_index_is_parent_write'] = all(tuple(sorted(upper[p - 1])) == tuple(sorted(rb['rx' if p == px else 'ry']['operands'] + [x if p == px else y]))
                                              for p in (px, py))
    t0 = time.time()
    st = Stage(base + upper[:b], set(causes) | set(pidx.values()) | {W})
    full, missing = True, []
    for w, fx in words(axes):
        if not st.sat(fx, drop={W}):
            full = False
        if not st.sat(fx):
            missing.append(w)
    rec['full_before'] = full
    rec['missing_after'] = sorted(missing)
    rec['exact_table'] = sorted(missing) == sorted([word, comp(word)])
    wd = {v: int(c) for v, c in zip(axes, word)}
    rec['causes_return'] = {str(k): st.sat(wd, drop={k}) for k in causes}
    rec['parents_return'] = {str(p): st.sat(wd, drop={i}) for p, i in pidx.items()}
    ftt = []
    before_knots = base + upper[:b - 1]
    for w in (word, comp(word)):
        s = int(w[-1])
        sigma = four_copy_original(V, before_knots, x, y, z, s)
        if sigma is None:
            ftt.append({'word': w, 'passes': False, 'reason': 'no complete original'})
            continue
        pre = {f'{a}{c}': st.sat({**sigma, x: a, y: c, z: s}, drop={W}) for a, c in product((0, 1), repeat=2)}
        post = {f'{a}{c}': st.sat({**sigma, x: a, y: c, z: s}) for a, c in product((0, 1), repeat=2)}
        ok = all(pre.values()) and {k for k, v in post.items() if v} == set(pre) - {f'{s}{s}'}
        ftt.append({'word': w, 'passes': ok, 'before': pre, 'after': post})
    rec['four_to_three'] = ftt
    st.close()
    rec['parts'] = [check_part(V, base, upper, rb['rx']), check_part(V, base, upper, rb['ry'])]
    rec['seconds'] = round(time.time() - t0, 1)
    rec['passes'] = all([rec['write_matches_row'], rec['old_write'], rec['rebuilt_matches_stored'], rec['compatible'],
                         rec['two_causes_per_part'], rec['parents_before_join'], rec['causes_lower'],
                         rec['parent_index_is_parent_write'], rec['full_before'], rec['exact_table'],
                         all(rec['causes_return'].values()), all(rec['parents_return'].values()),
                         all(t['passes'] for t in ftt), all(p['passes'] for p in rec['parts'])])
    return rec


def main():
    out = []
    for f in sorted(glob.glob(str(STUDY / 'rows/*.json'))):
        name = Path(f).stem
        rows = json.loads(Path(f).read_text())
        for r in rows['rows']:
            if r['first_failing'] is None:
                rec = check_join(name, r)
                out.append(rec)
                print(json.dumps({k: rec[k] for k in ('tape', 'birth', 'passes', 'seconds', 'spare_bits_before',
                                                      'operand_pair_held_before_with')}), flush=True)
    summary = {'joins_checked': len(out), 'joins_passing': sum(r['passes'] for r in out),
               'parts_checked': 2 * len(out), 'parts_passing': sum(p['passes'] for r in out for p in r['parts'])}
    (HERE / 'sat_check.json').write_text(json.dumps({'summary': summary, 'joins': out}, indent=1) + '\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
