"""Referee's own SAT recheck of the OWN-OUTPUT-JOINS readings on literal stages rebuilt from the tapes.

No authors' module is imported. The stage is the lower (from the tape's 'base' field; the bare tape, which has
none, uses the identical lower stored on the after-ten tapes) plus the tape's accepted knots in order, each knot a
not-all-equal relation on its three names. One CaDiCaL 1.9.5 solver per stage holds every knot behind a selector
literal, so omissions are assumptions (a different method from the authors' rebuild per omission); z3 repeats
the control and four rows.

For each reading (tape, birth, axes, word, causes) it checks:
  knot   : the tape's birth-th accepted knot is the write
  names  : names present before the write
  full   : every assignment of the axes is allowed before the write
  table  : after the write exactly the word and its complement are forbidden
  prime  : every proper projection of the word stays allowed after the write
  causes : each listed cause is a lower knot whose omission alone returns the word
  all_lower_returning / upper_returning : every lower / upper knot whose omission alone returns the word
Run from the repository root: .venv/bin/python -B research/NEIGHBOUR-THIRD-20261208-001/referee-R1/sat_check.py
"""
import json, os, sys, time
from pysat.solvers import Solver
import z3

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
H = os.path.dirname(os.path.abspath(__file__))
REG = f'{ROOT}/research/OWN-OUTPUT-JOINS-20261208-001/regrade'
LOWER = [tuple(k) for k in json.load(open(f'{ROOT}/research/RUNNING-CLOSINGS-20261207-001/tapes/after10_s3.json'))['base']]


class Stage:
    def __init__(self, knots):
        self.knots = [tuple(sorted(k)) for k in knots]
        self.top = max(max(k) for k in self.knots) + 1
        self.s = Solver(name='cd19')
        for i, (a, b, c) in enumerate(self.knots):
            sel = self.sel(i)
            self.s.add_clause([a + 1, b + 1, c + 1, -sel])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -sel])

    def sel(self, i):
        return 100000 + i

    def allowed(self, lits, omit=None, upto=None):
        n = len(self.knots) if upto is None else upto
        on = [self.sel(i) if i != omit else -self.sel(i) for i in range(n)]
        off = [-self.sel(i) for i in range(n, len(self.knots))]
        return self.s.solve(assumptions=on + off + lits)


def lit(v, bit):
    return (v + 1) if bit else -(v + 1)


def check(tape_path, birth, axes, word, causes):
    d = json.load(open(tape_path))
    base = [tuple(k) for k in d['base']] if 'base' in d else LOWER
    acc = [tuple(sorted(k)) for k, _ in d['accepted']]
    before = base + acc[:birth - 1]
    write = acc[birth - 1]
    st = Stage(before + [write])
    nb = len(before)
    names = max(max(k) for k in before) + 1
    w = [lit(v, c == '1') for v, c in zip(axes, word)]
    comp = [-x for x in w]
    full = True; table = True
    for m in range(1 << len(axes)):
        a = [lit(v, bool(m >> i & 1)) for i, v in enumerate(axes)]
        if not st.allowed(a, upto=nb):
            full = False
        lost = not st.allowed(a)
        if lost != (a == w or a == comp):
            table = False
    prime = all(st.allowed(w[:i] + w[i + 1:]) for i in range(len(w)))
    lost_after = not st.allowed(w)
    ret_lower = [k for k in range(len(base)) if st.allowed(w, omit=k)]
    ret_upper = [k for k in range(len(base), nb) if st.allowed(w, omit=k)]
    return {'tape': os.path.relpath(tape_path, ROOT), 'birth': birth, 'write': list(write), 'names_before': names,
            'axes': axes, 'word': word, 'full_before': full, 'table': table, 'prime': prime, 'word_lost_after': lost_after,
            'causes': causes, 'causes_lower': all(k < len(base) for k in causes),
            'causes_return': all(k in ret_lower for k in causes),
            'all_lower_returning': ret_lower, 'upper_returning': [[k, list(before[k])] for k in ret_upper],
            'stage': [st, before, write, w, base]}


def z3_check(before, write, axes, word, causes):
    """Second solver: z3, NAE knots as Bool constraints, omission by rebuilding."""
    def build(knots):
        s = z3.Solver(); X = {}
        def x(v):
            if v not in X: X[v] = z3.Bool(f'x{v}')
            return X[v]
        for a, b, c in knots:
            s.add(z3.Or(x(a), x(b), x(c))); s.add(z3.Or(z3.Not(x(a)), z3.Not(x(b)), z3.Not(x(c))))
        return s, x
    def ok(knots, assign):
        s, x = build(knots)
        return s.check([x(v) if bit else z3.Not(x(v)) for v, bit in assign]) == z3.sat
    target = [(v, c == '1') for v, c in zip(axes, word)]
    compl = [(v, not b) for v, b in target]
    after = before + [write]
    res = {'lost_after': not ok(after, target), 'comp_lost_after': not ok(after, compl), 'allowed_before': ok(before, target),
           'causes_return': [ok([k for i, k in enumerate(after) if i != c], target) for c in causes]}
    full = True; table = True
    for m in range(1 << len(axes)):
        a = [(v, bool(m >> i & 1)) for i, v in enumerate(axes)]
        if not ok(before, a): full = False
        if (not ok(after, a)) != (a == target or a == compl): table = False
    res.update(full_before=full, table=table)
    return res


def main():
    jobs = []
    for f in sorted(os.listdir(REG)):
        if not f.endswith('.json') or f.startswith('advisor'):
            continue
        d = json.load(open(f'{REG}/{f}'))
        for r in d['rows']:
            if r['credited']:
                jobs.append(('cap48' if not f.startswith('control') else 'control', f'{ROOT}/{d["tape"]}', r['birth'], r['axes'], r['word'], r['causes'], r['depth']))
    # the census's own cap-12 readings of the 15 near-misses
    C = f'{ROOT}/research/RUNNING-CLOSINGS-20261207-001/census'
    for f in sorted(os.listdir(C)):
        if not f.endswith('.json') or f == 'summary.json':
            continue
        d = json.load(open(f'{C}/{f}'))
        for r in d['closings']:
            if r['nominal_depth'] >= 2 and r['depth'] == 1:
                jobs.append(('census_cap12', f'{ROOT}/{d["tape"]}', r['birth'], r['axes'], r['word'], r['causes'], r['depth']))
    out = []
    z3_done = 0
    t0 = time.time()
    for kind, tape, birth, axes, word, causes, depth in jobs:
        r = check(tape, birth, axes, word, causes)
        st, before, write, w, base = r.pop('stage')
        r['kind'] = kind; r['claimed_depth'] = depth
        r['passes'] = r['full_before'] and r['table'] and r['prime'] and r['causes_lower'] and r['causes_return'] and len(causes) == 2 ** depth
        r['lower_returning_count'] = len(r['all_lower_returning'])
        if kind == 'control' or (kind == 'cap48' and z3_done < 4):
            r['z3'] = z3_check(before, write, axes, word, causes)
            z3_done += kind == 'cap48'
        st.s.delete()
        r['seconds'] = round(time.time() - t0, 1)
        out.append(r)
        print(kind, os.path.basename(tape), birth, 'passes', r['passes'], 'full', r['full_before'], 'table', r['table'], 'prime', r['prime'],
              'causes', causes, 'lower returning', r['all_lower_returning'], 'upper returning', len(r['upper_returning']),
              'z3' if 'z3' in r else '', r.get('z3', ''), r['seconds'], flush=True)
    # the advisor's by-hand panel at birth 978 of bare seed 1: is it full before the write?
    tape = f'{ROOT}/research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/run_47_s1_b3000.json'
    d = json.load(open(tape)); acc = [tuple(sorted(k)) for k, _ in d['accepted']]
    before = LOWER + acc[:977]
    st = Stage(before)
    axes = [5, 7, 18, 21, 25, 325]
    missing = []
    for m in range(1 << len(axes)):
        a = [lit(v, bool(m >> i & 1)) for i, v in enumerate(axes)]
        if not st.allowed(a):
            missing.append(''.join('1' if m >> i & 1 else '0' for i in range(len(axes))))
    adv = {'write': list(acc[977]), 'axes': axes, 'forbidden_before_write': missing, 'full_before': not missing,
           'name_325_present_before': 325 < max(max(k) for k in before) + 1}
    print('advisor panel 978', adv)
    json.dump({'rows': out, 'advisor_978': adv}, open(os.path.join(H, 'sat_check.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
