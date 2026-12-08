"""Referee R1: independent part-by-part check of depth-two items (no import of the authors' modules).

Encoding: one CaDiCaL solver per tape holding every knot (a, b, c) as two clauses [a+1, b+1, c+1, -g] and
[-(a+1), -(b+1), -(c+1), -g] with its own selector g; a stage (base + first n accepted knots, minus drops) is
chosen by assuming the selectors of its knots, so knots left unassumed are absent.

For an item (write at birth b with operands x, y and free z, panel axes A = originals + z, word w, causes C):
  item     A full before b; after b exactly w and its complement lost; each cause's omission alone returns w.
  parents  every earlier OLD write holding an operand, read as a closing with that operand as output (not only
           the census's credited closings, and not only necessary ones).
  part     for a candidate parent (a, c, x) at birth p:
             direct   a or c is a measured name of A (then it has no lower cause: the part is invalid);
             forced   panel originals at w force a and c to one value f on the stage before b;
             causes   item causes whose omission alone unforces a (resp. c) on the stage before b;
             at birth some subset O of the panel originals forces a = c = f on the stage before p, O + x is full
                      before p and exactly (O, x = f) and its complement are lost at p (minimal forcing sets
                      enumerated by size, all of them unless the cap is hit; the full panel is also tried);
             needed   omitting the parent alone (stage after b) returns w (reported, not required).
  valid    one valid part per operand, distinct knots, and four distinct causes, one per parent operand
           (strict); the guard's looser rule (side cause sets disjoint, two or more each) is reported beside it.
Usage (repository root):
  prlimit --as=8589934592 -- .venv/bin/python -B research/READER-GUARD-20261208-001/referee-R1/refcheck.py OUT.json [all|sample]
"""
from itertools import combinations, product
from pathlib import Path
import json
import sys
import time

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


class Tape:
    def __init__(self, rel):
        t = json.loads((ROOT / rel).read_text())
        self.V = t['lower']
        self.base = [tuple(k) for k in t['base']]
        self.upper = [tuple(k) for k, _ in t['accepted']]
        self.kind = [kd for _, kd in t['accepted']]
        self.NB = len(self.base)
        knots = self.base + self.upper
        self.sel0 = max(max(k) for k in knots) + 2
        self.s = Solver(name='cadical153')
        for i, (a, b, c) in enumerate(knots):
            g = self.sel0 + i
            self.s.add_clause([a + 1, b + 1, c + 1, -g])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
        self.calls = 0

    def sat(self, n_upper, fixed, drop=()):
        lim = self.NB + n_upper
        assume = [self.sel0 + i for i in range(lim) if i not in drop]
        assume += [(v + 1) if bit else -(v + 1) for v, bit in fixed.items()]
        self.calls += 1
        return self.s.solve(assumptions=assume)

    def forced(self, n_upper, fixed, v, drop=()):
        z = self.sat(n_upper, {**fixed, v: 0}, drop)
        o = self.sat(n_upper, {**fixed, v: 1}, drop)
        if z and o:
            return None
        if z:
            return 0
        if o:
            return 1
        return 'dead'

    def lost(self, n_before, names, drop=()):
        """(full before, words lost at the next knot) on names, stage before = n_before upper knots."""
        full, lost = True, []
        for bits in product((0, 1), repeat=len(names)):
            f = dict(zip(names, bits))
            pre = self.sat(n_before, f, drop)
            post = self.sat(n_before + 1, f, drop)
            if not pre:
                full = False
            if pre and not post:
                lost.append(''.join(map(str, bits)))
        return full, sorted(lost)


def comp(w):
    return w.translate(str.maketrans('01', '10'))


def exact_at_birth(T, p, panel, vals, a, c, x, f, cap=6000):
    """Search subsets O of panel originals forcing a = c = f before p with an exact lost word on O + x at p."""
    tried, minimal, hits = 0, [], []

    def forces(O):
        fx = {o: vals[o] for o in O}
        return T.forced(p - 1, fx, a) == f and T.forced(p - 1, fx, c) == f

    def exact(O):
        names = sorted(O) + [x]
        target = ''.join(str(vals[o]) for o in sorted(O)) + str(f)
        full, lost = T.lost(p - 1, names)
        return full and lost == sorted([target, comp(target)]), full, lost, target

    full_panel_forces = forces(panel)
    res = {'full_panel_forces_before_p': full_panel_forces}
    if not full_panel_forces:
        res.update(exact=False, why='the panel does not force the parent operands before its birth')
        return res
    capped = False
    for k in range(0, len(panel) + 1):
        for O in combinations(panel, k):
            if any(set(m) <= set(O) for m in minimal):
                continue
            tried += 1
            if tried > cap:
                capped = True
                break
            if forces(O):
                minimal.append(O)
                ok, full, lost, target = exact(O)
                if ok:
                    hits.append({'O': list(O), 'word': target})
        if capped or hits:
            break
    if not hits:   # also the whole panel
        ok, full, lost, target = exact(panel)
        if ok:
            hits.append({'O': list(panel), 'word': target})
    res.update(exact=bool(hits), witnesses=hits[:3], minimal_forcing_sets=[list(m) for m in minimal[:8]],
               n_minimal=len(minimal), subsets_tried=tried, capped=capped)
    return res


def check(T, b, axes, word, causes, operands, free, known_parents=None, base_causes=False):
    vals = dict(zip(axes, map(int, word)))
    panel = [o for o in axes if o < T.V]
    fixed = {o: vals[o] for o in panel}
    rec = {'birth': b, 'write': list(T.upper[b - 1]), 'operands': list(operands), 'free': free, 'axes': axes,
           'word': word, 'causes': causes, 'known_parents': known_parents}
    assert sorted(T.upper[b - 1]) == sorted(list(operands) + [free]), (b, T.upper[b - 1], operands, free)
    # the item itself
    full, lost = T.lost(b - 1, axes)
    rec['item_full_before'] = full
    rec['item_exact'] = full and lost == sorted([word, comp(word)])
    rec['item_causes_return'] = {k: T.sat(b, vals, drop={k}) for k in causes}
    rec['operands_forced'] = {x: T.forced(b - 1, fixed, x) for x in operands}
    sides = {}
    for x in operands:
        cands = []
        for p in range(1, b):
            k = T.upper[p - 1]
            if T.kind[p - 1] != 'old' or x not in k:
                continue
            a, c = [v for v in k if v != x]
            cd = {'parent_birth': p, 'knot': list(k), 'output': x, 'parent_operands': [a, c]}
            cd['needed'] = T.sat(b, vals, drop={T.NB + p - 1})
            cd['direct'] = [v for v in (a, c) if v in vals]
            fa, fc = T.forced(b - 1, fixed, a), T.forced(b - 1, fixed, c)
            cd['forced'] = [fa, fc]
            cd['forced_equal'] = fa in (0, 1) and fa == fc
            if not cd['direct'] and cd['forced_equal']:
                cd['causes_a'] = [kk for kk in causes if T.forced(b - 1, fixed, a, drop={kk}) is None]
                cd['causes_c'] = [kk for kk in causes if T.forced(b - 1, fixed, c, drop={kk}) is None]
                if base_causes:
                    cd['base_causes_a'] = [kk for kk in range(T.NB) if T.forced(b - 1, fixed, a, drop={kk}) is None]
                    cd['base_causes_c'] = [kk for kk in range(T.NB) if T.forced(b - 1, fixed, c, drop={kk}) is None]
                if cd['causes_a'] and cd['causes_c']:
                    cd['at_birth'] = exact_at_birth(T, p, panel, vals, a, c, x, fa)
            cd['valid_part'] = bool(not cd['direct'] and cd['forced_equal'] and cd.get('causes_a') and cd.get('causes_c')
                                    and cd.get('at_birth', {}).get('exact'))
            if cd['direct']:
                cd['why'] = 'operand read directly on the panel'
            elif not cd['forced_equal']:
                cd['why'] = 'operands not forced equal by the panel'
            elif not (cd['causes_a'] and cd['causes_c']):
                cd['why'] = 'an operand has no lower cause among the item causes'
            elif not cd['valid_part']:
                cd['why'] = 'no exact lost word at its birth'
            cands.append(cd)
        sides[x] = cands
    rec['candidates'] = sides
    good = {x: [c for c in sides[x] if c['valid_part']] for x in operands}
    strict, loose, pairs = False, False, []
    x, y = operands
    for P in good[x]:
        for Q in good[y]:
            if P['parent_birth'] == Q['parent_birth']:
                continue
            s_ok = any(len({k1, k2, k3, k4}) == 4 for k1 in P['causes_a'] for k2 in P['causes_c']
                       for k3 in Q['causes_a'] for k4 in Q['causes_c'])
            c1, c2 = set(P['causes_a']) | set(P['causes_c']), set(Q['causes_a']) | set(Q['causes_c'])
            l_ok = not (c1 & c2) and len(c1) >= 2 and len(c2) >= 2
            pairs.append({'parents': [P['parent_birth'], Q['parent_birth']], 'strict': s_ok, 'guard_rule': l_ok,
                          'both_needed': P['needed'] and Q['needed']})
            strict |= s_ok
            loose |= l_ok
    rec['valid_parent_pairs'] = pairs
    rec['valid_strict'] = strict
    rec['valid_guard_rule'] = loose
    rec['valid_strict_needed_parents'] = any(pp['strict'] and pp['both_needed'] for pp in pairs)
    return rec


def items(which):
    g = json.loads((ROOT / 'research/READER-GUARD-20261208-001/guard.json').read_text())
    out = []
    for r in g:
        out.append({'source': f"{r['kind']} / {r['study']}", 'tape': r['tape'], 'birth': r['birth'], 'axes': r['axes'],
                    'word': r['word'], 'causes': r['causes'], 'operands': r['operands'], 'free': r['free'],
                    'guard_valid': r['valid'], 'guard_reason': r.get('reason'),
                    'known_parents': r['parents']})
    out.append({'source': 'cap-48 reader reading (TWO-CONSTITUENTS referee rerun)',
                'tape': 'research/TWO-CONSTITUENTS-20261208-001/tapes/closed_s1.json', 'birth': 96,
                'axes': [2, 4, 7, 50, 72, 110], 'word': '110100', 'causes': [2, 6, 58, 100], 'operands': [101, 108],
                'free': 110, 'guard_valid': False, 'guard_reason': 'finding: an operand read directly in both parents',
                'known_parents': [17, 49]})
    if which == 'all':
        return out
    # dedupe the 16 identical built joins at birth 10: keep one tape of each kind for 'sample'
    seen, keep = set(), []
    for it in out:
        key = (it['source'], it['birth'], it['word']) if it['birth'] == 10 else id(it)
        if key in seen:
            continue
        seen.add(key)
        keep.append(it)
    return keep


def main():
    out_path = Path(sys.argv[1])
    which = sys.argv[2] if len(sys.argv) > 2 else 'sample'
    its = items(which)
    if len(sys.argv) > 3:
        sel = set(sys.argv[3].split(','))
        its = [it for i, it in enumerate(its) if str(i) in sel]
    tapes, res = {}, []
    t0 = time.time()
    for it in its:
        if it['tape'] not in tapes:
            for T in tapes.values():
                T.s.delete()
            tapes = {it['tape']: Tape(it['tape'])}
        T = tapes[it['tape']]
        t1 = time.time()
        r = check(T, it['birth'], it['axes'], it['word'], it['causes'], it['operands'], it['free'], it['known_parents'])
        r.update(source=it['source'], tape=it['tape'], guard_valid=it['guard_valid'], guard_reason=it['guard_reason'],
                 seconds=round(time.time() - t1, 2))
        res.append(r)
        print(json.dumps({k: r[k] for k in ('source', 'tape', 'birth', 'guard_valid', 'valid_strict', 'valid_guard_rule',
                                              'item_exact', 'seconds')}), flush=True)
        out_path.write_text(json.dumps(res, indent=1) + '\n')
    print('total seconds', round(time.time() - t0, 1), file=sys.stderr)


if __name__ == '__main__':
    main()
