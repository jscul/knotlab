"""Referee R1, items 4 and 6: exact checks of depth-two readings with own SAT code on literal stages.

Imports nothing of the authors'.  Stages: base knots of the tape, then the accepted knots in order; the stage
before birth b is base + upper[:b-1]; cause indices index that combined list.  Every knot is not-all-equal:
clauses [a+1, b+1, c+1] and [-(a+1), -(b+1), -(c+1)].  Solvers: Glucose 3 (single stage), MapleChrono (copies).

Checks per reading (operands p, q, free f, panel axes, word, causes, parent births):
  full_before        every word of the panel has a state before the write
  exact_after        after the write exactly the word and its complement have none
  causes_return      omitting each cause alone (from the after stage) gives the word a state
  parents_return     omitting each parent closing alone gives the word (and its complement) a state
  held_before        every knot before the write holding both p and q
  four_to_three      archived procedure, own code: one complete original (all originals fixed) at which, with f = s,
                     (p, q) takes all four values before; then at that original exactly the three values other than
                     (s, s) after; for s = the word's free bit and its complement's
  four_to_three_joint  the same, asking one complete original for all seven conditions at once
  sibling            one complete original at which the word has a state before and the word with f flipped after
                     (word and complement)
  tie_removed_four   four-to-three's before part with each tying knot removed (diagnosis of the cause)
  operand_alone_open each operand takes both values at one complete original before, with f = s
  three_to_two       with the tying original t pinned to 1-s and f = s: (s,s), (s,1-s), (1-s,s) before and only the
                     two unequal values after, at one complete original (joint)
  tie_in_word        omitting the tying knot from the after stage: does the word get a state (if not, the tie takes
                     no part in the lost word)
Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/TWO-CONSTITUENTS-20261208-001/referee-R1/r1_deep.py
"""
from itertools import product
from pathlib import Path
import json

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
V = 94


def nae(knots):
    out = []
    for a, b, c in knots:
        out.append([a + 1, b + 1, c + 1])
        out.append([-(a + 1), -(b + 1), -(c + 1)])
    return out


def lit(v, bit):
    return (v + 1) if bit else -(v + 1)


def word_lits(axes, word):
    return [lit(v, c == '1') for v, c in zip(axes, word)]


def flip(w):
    return w.translate(str.maketrans('01', '10'))


class Stage:
    def __init__(self, knots):
        self.knots = [tuple(k) for k in knots]
        self.s = Solver(name='g3', bootstrap_with=nae(self.knots))

    def sat(self, lits):
        return self.s.solve(assumptions=list(lits))

    def close(self):
        self.s.delete()


def one_shot(knots, lits):
    with Solver(name='g3', bootstrap_with=nae(knots)) as s:
        return s.solve(assumptions=list(lits))


def copies(conds):
    """conds: list of (knots, lits).  Copies share the originals 0..V-1 and have their own upper-born names.
    Returns the shared complete original (dict) or None."""
    top = max(max(max(k) for k in kn) for kn, _ in conds) + 1
    U = top - V

    def var(name, j):
        return name + 1 if name < V else V + j * U + (name - V) + 1

    def mlit(l, j):
        v = abs(l) - 1
        return var(v, j) if l > 0 else -var(v, j)
    clauses = []
    for j, (kn, lits) in enumerate(conds):
        for cl in nae(kn):
            clauses.append([mlit(l, j) for l in cl])
        for l in lits:
            clauses.append([mlit(l, j)])
    with Solver(name='mcb', bootstrap_with=clauses) as s:
        if not s.solve():
            return None
        m = s.get_model()
        return {o: int(m[o] > 0) for o in range(V)}


def orig_lits(orig):
    return [lit(o, b) for o, b in sorted(orig.items())]


def four_to_three(before, after, p, q, f, s, joint=False):
    fixed = [lit(f, s)]
    words = list(product((0, 1), repeat=2))
    conds = [(before, fixed + [lit(p, a), lit(q, b)]) for a, b in words]
    if joint:
        conds += [(after, fixed + [lit(p, a), lit(q, b)]) for a, b in words if (a, b) != (s, s)]
    orig = copies(conds)
    if orig is None:
        return {'passes': False, 'reason': 'no complete original with all four values before'}
    pins = fixed + orig_lits(orig)
    pre = {f'{a}{b}': one_shot(before, pins + [lit(p, a), lit(q, b)]) for a, b in words}
    post = {f'{a}{b}': one_shot(after, pins + [lit(p, a), lit(q, b)]) for a, b in words}
    ok = all(pre.values()) and {w for w, v in post.items() if v} == {f'{a}{b}' for a, b in words if (a, b) != (s, s)}
    return {'passes': ok, 'before': pre, 'after': post}


def check(case):
    tape = json.loads((STUDY / f"tapes/{case['arm']}_s{case['seed']}.json").read_text())
    base = [tuple(k) for k in tape['base']]
    upper = [tuple(k) for k, _ in tape['accepted']]
    b = case['birth']
    write = upper[b - 1]
    before = base + upper[:b - 1]
    after = before + [write]
    p, q = case['operands']
    f = case['free']
    axes, word, causes = case['axes'], case['word'], case['causes']
    assert sorted(write) == sorted([p, q, f]), (write, p, q, f)
    assert axes[-1] == f and len(word) == len(axes)
    s = int(word[-1])
    comp = flip(word)
    res = {k: case[k] for k in ('label', 'arm', 'seed', 'birth', 'operands', 'free', 'axes', 'word', 'causes')}
    res['write'] = list(write)
    res['names_before'] = max(max(k) for k in before) + 1
    pre, post = Stage(before), Stage(after)
    full, exact = True, True
    lost = []
    for m in range(1 << len(axes)):
        w = ''.join('1' if m >> i & 1 else '0' for i in range(len(axes)))
        L = word_lits(axes, w)
        if not pre.sat(L):
            full = False
        if not post.sat(L):
            lost.append(w)
    pre.close(); post.close()
    res['full_before'] = full
    res['lost_after'] = lost
    res['exact_after'] = sorted(lost) == sorted({word, comp})
    res['causes_return'] = {str(i): one_shot([k for j, k in enumerate(after) if j != i], word_lits(axes, word)) for i in causes}
    res['cause_knots'] = {str(i): list(after[i]) for i in causes}
    res['causes_are_lower'] = all(i < len(base) for i in causes)
    pr = {}
    for pb in case['parents']:
        idx = len(base) + pb - 1
        om = [k for j, k in enumerate(after) if j != idx]
        pr[str(pb)] = {'knot': list(after[idx]), 'word': one_shot(om, word_lits(axes, word)),
                       'complement': one_shot(om, word_lits(axes, comp))}
    res['parents_return'] = pr
    ties = [(j, k) for j, k in enumerate(before) if p in k and q in k]
    res['held_before'] = [{'index': j, 'birth': j - len(base) + 1 if j >= len(base) else None, 'knot': list(k),
                           'third': next(v for v in k if v not in (p, q)),
                           'kind': (tape['accepted'][j - len(base)][1] if j >= len(base) else 'lower')} for j, k in ties]
    res['four_to_three'] = {str(sg): four_to_three(before, after, p, q, f, sg) for sg in (s, 1 - s)}
    res['four_to_three_joint'] = {str(sg): four_to_three(before, after, p, q, f, sg, joint=True)['passes'] for sg in (s, 1 - s)}
    res['four_to_three_passes'] = all(v['passes'] for v in res['four_to_three'].values())
    res['pair_four_values_any_f'] = copies([(before, [lit(p, a), lit(q, c)]) for a, c in product((0, 1), repeat=2)]) is not None
    sib = {}
    for w in (word, comp):
        sw = w[:-1] + flip(w[-1])
        sib[w] = copies([(before, word_lits(axes, w)), (after, word_lits(axes, sw))]) is not None
    res['sibling'] = sib
    res['operand_alone_open'] = {str(x): copies([(before, [lit(f, s), lit(x, 0)]), (before, [lit(f, s), lit(x, 1)])]) is not None
                                 for x in (p, q)}
    diag = []
    for j, k in ties:
        t = next(v for v in k if v not in (p, q))
        bt = [kk for jj, kk in enumerate(before) if jj != j]
        at = [kk for jj, kk in enumerate(after) if jj != j]
        d = {'tie': list(k), 'third_is_original': t < V,
             'four_before_without_tie': {str(sg): copies([(bt, [lit(f, sg), lit(p, a), lit(q, c)]) for a, c in product((0, 1), repeat=2)]) is not None
                                         for sg in (s, 1 - s)},
             'word_returns_without_tie': one_shot(at, word_lits(axes, word))}
        if t < V:
            conds = [(before, [lit(f, s), lit(t, 1 - s), lit(p, a), lit(q, c)]) for a, c in ((s, s), (s, 1 - s), (1 - s, s))]
            conds += [(after, [lit(f, s), lit(t, 1 - s), lit(p, a), lit(q, c)]) for a, c in ((s, 1 - s), (1 - s, s))]
            orig = copies(conds)
            ok = orig is not None
            if ok:   # and (s, s) is gone after at that original (it must be: NAE(p, q, f) with f = s)
                ok = not one_shot(after, [lit(f, s), lit(p, s), lit(q, s)] + orig_lits(orig))
            d['three_to_two'] = ok
            # also: is (s,s) open before only when t = 1-s, i.e. does pinning t = s close it
            d['ss_open_before_with_t_equal_s'] = one_shot(before, [lit(f, s), lit(t, s), lit(p, s), lit(q, s)])
        diag.append(d)
    res['tie_diagnosis'] = diag
    res['independent_passes'] = res['full_before'] and res['exact_after'] and all(res['causes_return'].values())
    return res


def credit_case(label, arm, seed, birth, parents):
    cen = json.loads((STUDY / f'census/{arm}_s{seed}.json').read_text())
    r = next(r for r in cen['closings'] if r['birth'] == birth)
    return {'label': label, 'arm': arm, 'seed': seed, 'birth': birth, 'operands': r['operands'], 'free': r['free'],
            'axes': r['axes'], 'word': r['word'], 'causes': r['causes'], 'parents': parents}


def parents_from_census(arm, seed, case):
    """Earlier credited closings whose output is an operand and whose measured word agrees with the case's word."""
    cen = json.loads((STUDY / f'census/{arm}_s{seed}.json').read_text())
    val = dict(zip(case['axes'][:-1], case['word'][:-1]))
    s = case['word'][-1]
    out = []
    for r in cen['closings']:
        if r['birth'] >= case['birth'] or r['free'] not in case['operands']:
            continue
        rv = dict(zip(r['axes'][:-1], r['word'][:-1]))
        # the parent forces its output to the opposite of its own free bit; the child needs it equal to... s
        forced = flip(r['word'][-1])
        for w, fb in ((rv, forced), ({o: flip(v) for o, v in rv.items()}, flip(forced))):
            if fb == s and all(val.get(o) == v for o, v in w.items()) and set(r['causes']) <= set(case['causes']):
                out.append(r['birth'])
    return sorted(set(out))


def main():
    cases = [credit_case('closed s1 birth 263 (credited depth two)', 'closed', 1, 263, []),
             credit_case('closed s2 birth 106 (credited depth two)', 'closed', 2, 106, [])]
    for c in cases:
        c['parents'] = parents_from_census(c['arm'], c['seed'], c)
    cases.append({'label': 'closed s1 birth 96 (uncredited reading, item 6)', 'arm': 'closed', 'seed': 1, 'birth': 96,
                  'operands': [101, 108], 'free': 110, 'axes': [3, 4, 5, 51, 72, 110], 'word': '111111',
                  'causes': [2, 4, 58, 100], 'parents': [31, 49]})
    out = []
    for c in cases:
        r = check(c)
        r['parents_found'] = c['parents']
        out.append(r)
        print(json.dumps(r), flush=True)
    (HERE / 'deep.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
