"""Item 1: the one parity check, l94_closed_s15 at birth 300, names [5, 9, 64, 91, 126, 164].

Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/KINDS-UP-20261208-001/referee-R1/check1_parity.py
"""
from itertools import combinations, product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflib as R   # noqa: E402
from pysat.examples.rc2 import RC2   # noqa: E402
from pysat.formula import WCNF   # noqa: E402
from pysat.solvers import Glucose4   # noqa: E402
import z3   # noqa: E402

TAPE = 'research/MISSING-CELLS-20261208-001/tapes/l94_closed_s15.json'
S = [5, 9, 64, 91, 126, 164]
STATED = ["010000", "010101", "011011", "011110", "100001", "100100", "101010", "101111"]


def z3_allowed(knots, names):
    """Second, independent enumeration with z3 booleans."""
    vs = {}
    def b(v):
        if v not in vs:
            vs[v] = z3.Bool(f'x{v}')
        return vs[v]
    s = z3.Solver()
    for a, c, d in knots:
        s.add(z3.Or(b(a), b(c), b(d)))
        s.add(z3.Or(z3.Not(b(a)), z3.Not(b(c)), z3.Not(b(d))))
    out = set()
    for bits in product((0, 1), repeat=len(names)):
        s.push()
        for v, x in zip(names, bits):
            s.add(b(v) if x else z3.Not(b(v)))
        if s.check() == z3.sat:
            out.add(''.join(map(str, bits)))
        s.pop()
    return out


def min_removal(knots, word):
    """Least number of knots whose removal gives the word a state (MaxSAT), and the knots."""
    w = WCNF()
    n = max(v for k in knots for v in k) + 1
    sel = []
    for i, k in enumerate(knots):
        s = n + 1 + i            # selector literal (1-based)
        sel.append(s)
        w.append([-s] + [v + 1 for v in k])
        w.append([-s] + [-(v + 1) for v in k])
        w.append([s], weight=1)
    for v, x in word.items():
        w.append([(v + 1) if x else -(v + 1)])
    with RC2(w) as rc:
        m = rc.compute()
        cost = rc.cost
    off = [i for i, s in enumerate(sel) if m[s - 1] < 0]
    return cost, off


def all_min_removals(knots, word, size):
    """Every set of `size` knots whose removal restores the word, by enumerating MaxSAT optima with blocking."""
    w = WCNF()
    n = max(v for k in knots for v in k) + 1
    sel = [n + 1 + i for i in range(len(knots))]
    for i, k in enumerate(knots):
        w.append([-sel[i]] + [v + 1 for v in k]); w.append([-sel[i]] + [-(v + 1) for v in k])
        w.append([sel[i]], weight=1)
    for v, x in word.items():
        w.append([(v + 1) if x else -(v + 1)])
    sols = []
    with RC2(w) as rc:
        for m in rc.enumerate():
            if rc.cost > size:
                break
            off = tuple(i for i, s in enumerate(sel) if m[s - 1] < 0)
            sols.append(off)
            if len(sols) > 200:
                break
    return sols


def single_knot_restorers(knots, word):
    """Every knot whose removal alone gives the word a state."""
    out = []
    asm = [(v + 1) if x else -(v + 1) for v, x in word.items()]
    for i in range(len(knots)):
        with Glucose4(bootstrap_with=R.nae_clauses(knots[:i] + knots[i + 1:])) as g:
            if g.solve(assumptions=asm):
                out.append(i)
    return out


def mus(knots, word):
    """A minimal set of knots (deletion-based) that with the word has no state: the knots that make this word missed."""
    keep = list(range(len(knots)))
    def unsat(idx):
        with Glucose4(bootstrap_with=R.nae_clauses([knots[i] for i in idx])) as g:
            return not g.solve(assumptions=[(v + 1) if x else -(v + 1) for v, x in word.items()])
    assert unsat(keep)
    i = 0
    while i < len(keep):
        trial = keep[:i] + keep[i + 1:]
        if unsat(trial):
            keep = trial
        else:
            i += 1
    return keep


def main():
    V, base, stage, upper = R.load_tape(TAPE, 300)
    nb = len(base)
    out = {'tape': TAPE, 'birth': 300, 'lower_names': V, 'base_knots': nb, 'stage_knots': len(stage), 'set': S}
    B = R.Board(stage)
    allowed = B.allowed(S)
    miss = sorted(w for w in (''.join(b) for b in product('01', repeat=6)) if w not in allowed)
    out['missed_glucose_allsat'] = miss
    out['missed_z3'] = sorted(w for w in (''.join(b) for b in product('01', repeat=6)) if w not in z3_allowed(stage, S))
    out['missed_equals_stated'] = miss == sorted(STATED) and out['missed_z3'] == sorted(STATED)
    # every 5-name projection full
    out['five_name_projections_full'] = {str(list(T)): len(B.allowed(list(T))) == 32 for T in combinations(S, 5)}
    out['implied_knot'] = R.is_implied_knot(miss)
    cl = R.classify(miss, 6)
    out['classify'] = cl
    # the affine structure spelled out
    ws = [int(w, 2) for w in miss]
    diffs = sorted({w ^ ws[0] for w in ws})
    rows, piv = R.rref(diffs, 6)
    dual = [c for c in range(1, 64) if not any(bin(c & d).count('1') & 1 for d in rows)]
    def names_of(c):
        return [S[i] for i in range(6) if (c >> (5 - i)) & 1]
    out['difference_space_dim'] = len(rows)
    out['checks_holding'] = [{'names': names_of(c), 'value': bin(c & ws[0]).count('1') & 1} for c in dual]
    # two-name equalities holding on missed words, and whether the weight-four checks lie in their span
    eq = [c for c in dual if bin(c).count('1') == 2]
    er, ep = R.rref(eq, 6)
    out['two_name_equalities'] = [names_of(c) for c in eq]
    out['weight4_checks_outside_equality_span'] = [names_of(c) for c in dual if bin(c).count('1') == 4 and not R.in_span(c, er, ep)]
    out['upper_born'] = {v: v >= V for v in S}
    # which knots make the fact
    per_word = {}
    for w in miss:
        if w > ''.join('1' if c == '0' else '0' for c in w):
            continue   # complements share knots (the stage is complement-closed)
        word = dict(zip(S, map(int, w)))
        cost, off = min_removal(stage, word)
        sols = single_knot_restorers(stage, word)
        m = mus(stage, word)
        per_word[w] = {
            'least_knots_whose_removal_restores_it': cost,
            'one_such_set': [{'index': i, 'knot': stage[i], 'layer': 'lower' if i < nb else f'birth {i - nb + 1}'} for i in off],
            'every_single_knot_whose_removal_restores_it': [('lower' if i < nb else f'birth {i - nb + 1}') + f':{list(stage[i])}' for i in sols],
            'a_minimal_unsat_core': [{'index': i, 'knot': stage[i], 'layer': 'lower' if i < nb else f'birth {i - nb + 1}'} for i in m],
        }
    out['per_missed_pair'] = per_word
    # birth at which each pair is first missed, and on the bare lower
    L = R.Board(base)
    out['missed_on_bare_lower'] = L.missing(S)
    L.close()
    first = {}
    for w in miss:
        lo, hi = 0, 300     # missed at prefix hi; find least prefix p with the word missed
        def missed_at(p):
            with Glucose4(bootstrap_with=R.nae_clauses(base + upper[:p])) as g:
                return not g.solve(assumptions=[(v + 1) if int(x) else -(v + 1) for v, x in zip(S, w)])
        assert missed_at(300)
        if missed_at(0):
            first[w] = 0
            continue
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if missed_at(mid):
                hi = mid
            else:
                lo = mid
        first[w] = hi
    out['first_birth_missing_each_word'] = first
    out['knots_born_at_those_births'] = {b: list(upper[b - 1]) for b in sorted(set(first.values())) if b > 0}
    # the four-name check: does it hold on the stage's allowed states? (it is a check on the MISSED words only)
    B.close()
    (HERE / 'check1_parity.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
    print(json.dumps({k: out[k] for k in ('missed_equals_stated', 'implied_knot', 'classify', 'two_name_equalities',
                                         'weight4_checks_outside_equality_span', 'upper_born', 'missed_on_bare_lower',
                                         'first_birth_missing_each_word', 'knots_born_at_those_births')}, indent=1, default=str))
    print('five-name projections all full:', all(out['five_name_projections_full'].values()))
    for w, d in per_word.items():
        print(w, 'least removal', d['least_knots_whose_removal_restores_it'], 'single knots restoring it', d['every_single_knot_whose_removal_restores_it'])
        core = d['a_minimal_unsat_core']
        print('   an irreducible core:', len(core), 'knots,', sum(1 for x in core if x['layer'] == 'lower'), 'of them lower')


if __name__ == '__main__':
    main()
