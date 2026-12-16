"""Independent referee: literal checks of the factored representation where
parts split and payments are refused.

From the seed nothing splits before the fifth payment (28 names), so the
seed-based check in referee_literal.py exercises neither splitting nor
refusal.  This file
  (1) takes reached parts of up to 18 names (from the 70-payment preparation,
      from both collection arms and readers, and from five-payment openings
      that split), writes each one out as a literal table, and then follows
      every representative payment inside it to a bounded depth, comparing the
      literal update (by the law as stated: join by the rule, forget the
      payers) with the factored one: tables, refusals, menus, degrees,
      products over factors, factors against menu components, and
      interchangeability inside cells;
  (2) compares a handful of whole 28-name openings literally (tables only,
      streamed in chunks).

Usage: python -B referee_literal_parts.py [--pilot]
"""
import sys, json, time
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw
from referee_literal import Lit, expand, compare, rep_pairs, rule
import prep70

R6 = rule(6)


def sub_state(state, F):
    births = {b: state.births[b] for b, _ in F.cells}
    births[max(state.births)] = state.births[max(state.births)]
    return wlaw.State([F], births, state.nxt, state.q)


def lit_of(state):
    names = state.living()
    H = expand(state, names)
    return Lit(names, H)


def explore(state, lit, maxn, stats, depth=0, maxdepth=9):
    res = compare(state, lit, check_menu=len(lit.names) <= 22)
    stats['states'] += 1
    stats['max_names'] = max(stats['max_names'], len(lit.names))
    if len(state.factors) > 1:
        stats['split_states'] += 1
    if not res.get('complete', True):
        stats['incomplete'] += 1
    if not res.get('product_over_components', True):
        stats['nonproduct'] += 1
    if not res.get('factors_are_components', True):
        stats['factor_ne_component'] += 1
    if depth == maxdepth or len(lit.names) + 4 > maxn:
        return
    for (i, j) in rep_pairs(state):
        new = list(range(state.nxt, state.nxt + 6))
        ok, raw = lit.pay(i, j, new, R=R6)
        assert lit.legal_formula(i, j) == (ok is not None) == lit.legal_differ(i, j)
        s2 = state.pay(i, j)
        assert (s2 is None) == (ok is None), ('legality differs', i, j)
        if s2 is None:
            stats['refusals'] += 1
            continue
        stats['payments'] += 1
        explore(s2, ok, maxn, stats, depth + 1, maxdepth)


def starts(pilot):
    out = []
    s70, rows, rec = prep70.rebuild(False)
    seen = set()
    for F in s70.factors:
        key = (F.size(), len(F.cells), len(F.T))
        if F.size() <= 18 and key not in seen:
            seen.add(key)
            out.append(('prep288', sub_state(s70, F)))
    for which in ('E', 'O'):
        a, cut, af = prep70.arm(s70, which, (0, 1, 2), cross_check=False)
        out.append(('receivers18_' + which, sub_state(cut, cut.factor_of(429))))
        # parts of the family after the first reader, up to 18 names
        for F in af.factors:
            if F.size() <= 18 and any(x >= 429 for x in F.names()):
                out.append(('after_first_reader_' + which, sub_state(af, F)))
    # five-payment openings that split: keep their parts up to 18 names
    lvl = [wlaw.State.seed()]
    for d in range(5):
        nxt = []
        for s in lvl:
            for (i, j) in rep_pairs(s):
                t = s.pay(i, j)
                if t is not None:
                    nxt.append(t)
        lvl = nxt
    seenT = set()
    for s in lvl:
        if len(s.factors) > 1:
            for F in s.factors:
                key = (tuple((len(c[1])) for c in F.cells), F.T)
                if F.size() <= 18 and key not in seenT:
                    seenT.add(key)
                    out.append(('opening5', sub_state(s, F)))
    return (out[:3] if pilot else out), lvl


def whole28(states, k):
    """Literal comparison of whole 28-name openings that split (tables only)."""
    done = []
    for s in states[:k]:
        names = s.living()
        assert len(names) == 28
        # rebuild literally from the seed along the recorded payments
        lit = Lit.seed()
        for b in sorted(s.births):
            if b == 0:
                continue
            i, j = s.births[b]['payers']
            ok, raw = lit.pay(i, j, list(s.births[b]['names']), R=R6)
            assert ok is not None
            lit = ok
        assert lit.names == names
        # compare in chunks over the first four axes
        Hf = lit.H.reshape(16, -1)
        n = 28
        sub = np.arange(1 << (n - 4), dtype=np.int64)
        good = True
        for c in range(16):
            idx = (c << (n - 4)) | sub
            bit = {x: ((idx >> (n - 1 - q)) & 1).astype(np.int8) for q, x in enumerate(names)}
            Hc = np.ones(idx.shape[0], dtype=bool)
            for F in s.factors:
                code = np.zeros(idx.shape[0], dtype=np.int64)
                for (b, cn) in F.cells:
                    w = np.zeros(idx.shape[0], dtype=np.int16)
                    for x in cn:
                        w += bit[x]
                    m = len(cn)
                    cls = np.where(w == 0, 0, np.where(w == m, 1, np.where(w % 2 == 0, 2, 3)))
                    code = code * 4 + cls
                table = np.zeros(4 ** len(F.cells), dtype=bool)
                for t in F.T:
                    v = 0
                    for z in t:
                        v = v * 4 + z
                    table[v] = True
                Hc &= table[code]
            if not np.array_equal(Hc, Hf[c]):
                good = False
                break
        done.append(dict(parts=sorted(F.size() for F in s.factors), equal=good,
                         missing=int(lit.H.sum())))
        assert good
        del lit, Hf
    return done


def main(pilot):
    t0 = time.time()
    st, lvl5 = starts(pilot)
    report = []
    for label, s in st:
        stats = dict(states=0, payments=0, refusals=0, split_states=0, incomplete=0,
                     nonproduct=0, factor_ne_component=0, max_names=0)
        n0 = len(s.living())
        maxn = min(22, n0 + 12 if n0 <= 6 else n0 + 8 if n0 <= 12 else n0 + 4)
        explore(s, lit_of(s), maxn if not pilot else n0 + 4, stats)
        report.append(dict(start=label, names=n0, cells=[len(c[1]) for c in s.factors[0].cells],
                           T=len(s.factors[0].T), **stats))
    split5 = [s for s in lvl5 if len(s.factors) > 1]
    # one of each split shape
    shapes = {}
    for s in split5:
        shapes.setdefault(tuple(sorted(F.size() for F in s.factors)), s)
    w = whole28(list(shapes.values()), 1 if pilot else 5)
    tot = {k: sum(r[k] for r in report) for k in ('states', 'payments', 'refusals', 'split_states',
                                                  'incomplete', 'nonproduct', 'factor_ne_component')}
    return dict(starts=report, totals=tot, whole28=w, seconds=round(time.time() - t0, 2))


if __name__ == '__main__':
    print(json.dumps(main('--pilot' in sys.argv), indent=1))
