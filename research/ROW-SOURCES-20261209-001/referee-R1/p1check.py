"""Referee R1, Part 1: the no-plant test recomputed with own code, plus the copy study's second test on an unchecked plant.

For each census row of class (0, 2) on one stage (a, b the write's tied names, t its third, (c, d) the row's other pair):
  - verify the row: 16 words on P (the stage before the write), and after the write exactly the four words with a = b and
    c = d missing, every part free;
  - for every knot (x, y, t) of P with x, y outside {a, b}: Q = (a, b, x, y) after the write (missing words, parts free);
    S1 (P minus the knot, plus the write: the four row words all have states); S2 (P minus the knot, with Q's missing
    words forbidden: none of the four has a state); the six-name relation on P and on P minus the knot;
  - the plant, with the gate set aside: fresh h, k; for both roles (copy through c, closing on d, or the reverse) and up
    to two names u held with the copied name, the writes (c, u, h), (c, h, k), (d, h, k); on the final stage F the copy
    study's four conditions for each one-pair candidate: deleting the write restores all four target words; deleting the
    carrier restores them; deleting both and forbidding Q's missing words leaves exactly the four missing; deleting the
    closing restores them. The test is run on held rows too, where the archived gate refuses the closing.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/ROW-SOURCES-20261209-001/referee-R1/p1check.py NAME [NAME ...]
"""
from itertools import product
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HERE, Sat, forbid, load, rows02   # noqa: E402


def six_name(knots, a, b, c, d, x, y):
    """'a = b and c = d force x = y = 1 - a' for both signs and both values (premises with no state are skipped)."""
    s = Sat(knots); ok = True; premises = 0
    for al, v in product((0, 1), repeat=2):
        pins = [(a, al), (b, al), (c, v), (d, v)]
        if not s.ok(pins):
            continue
        premises += 1
        if s.ok(pins + [(x, al)]) or s.ok(pins + [(y, al)]):
            ok = False
    s.close()
    return ok, premises


def plant_tests(P, write, row, cand, nplant=2):
    a, b = row['pair']; t = row['third']
    c0, d0 = [v for v in row['set'] if v not in (a, b)]
    Pw = P + [write]
    n = 1 + max(max(k) for k in Pw); h, k_ = n, n + 1
    T = sorted((a, b, h, k_))
    car = cand['carrier']; Q = cand['Q']; qm = cand['Q_missing']
    res = []
    for c, d in ((c0, d0), (d0, c0)):
        us = sorted({u for kk in Pw if c in kk for u in kk if u != c})[:nplant]
        for u in us:
            w1, w2, w3 = tuple(sorted((c, u, h))), tuple(sorted((c, h, k_))), tuple(sorted((d, h, k_)))
            F = Pw + [w1, w2, w3]
            s = Sat(F); target = s.missing(T); tfree = s.free(T); s.close()
            r = {'through': c, 'u': u, 'target': target, 'target_free': tfree}
            G = [kk for kk in F if kk != write]
            s = Sat(G); r['del_write'] = not s.missing(T); s.close()
            G = [kk for kk in F if kk != car]
            s = Sat(G); r['del_carrier'] = not s.missing(T); s.close()
            G = [kk for kk in F if kk not in (write, car)]
            s = Sat(G, forbid(Q, qm)); r['reimpose_Q'] = s.missing(T) == target; s.close()
            G = [kk for kk in F if kk != w3]
            s = Sat(G); r['del_closing'] = not s.missing(T); s.close()
            r['second_test'] = r['del_write'] and r['del_carrier'] and r['reimpose_Q'] and r['del_closing']
            res.append(r)
    return res


def check_stage(name):
    lower, upper = load(name)
    out = []
    for row in rows02(name):
        i = row['birth']; write = tuple(sorted(row['write']))
        P = lower + upper[:i]
        a, b = row['pair']; t = row['third']
        S = sorted(row['set']); assert S == row['set']
        c, d = [v for v in S if v not in (a, b)]
        rec = {'set': S, 'write': list(write), 'birth': i}
        rec['write_is_stored_birth'] = (i >= 1 and upper[i - 1] == write) or (i < len(upper) and upper[i] == write)
        rec['write_index'] = 'upper[i]' if (i < len(upper) and upper[i] == write) else ('upper[i-1]' if upper[i - 1] == write else None)
        rec['write_not_in_P'] = write not in P
        rec['held'] = any(c in k and d in k for k in P)
        s = Sat(P); before = s.missing(S); s.close()
        sw = Sat(P + [write]); after = sw.missing(S); free_after = sw.free(S)
        expect = sorted(w for w in (''.join(map(str, z)) for z in product((0, 1), repeat=4))
                        if w[S.index(a)] == w[S.index(b)] and w[S.index(c)] == w[S.index(d)])
        rec['row_ok'] = before == [] and after == expect == sorted(row['missing_after']) and free_after
        cands = []
        for k in P:
            if t not in k:
                continue
            x, y = [v for v in k if v != t]
            if {x, y} & {a, b}:
                continue
            Q = sorted((a, b, x, y))
            qm = sw.missing(Q); qfree = sw.free(Q)
            cd = {'carrier': list(k), 'Q': Q, 'Q_missing': qm, 'Q_one_pair': len(qm) == 2 and qfree}
            if cd['Q_one_pair']:
                # the carrier-induced pair: a = b = al with x = y = 1 - al
                ind = sorted(''.join(str(al if v in (a, b) else 1 - al) for v in Q) for al in (0, 1))
                cd['Q_pair_is_carrier_pair'] = qm == ind
                Pk = [kk for kk in P if kk != k]
                s1 = Sat(Pk + [write]); cd['S1'] = all(s1.word_ok(S, w) for w in after); s1.close()
                s2 = Sat(Pk, forbid(Q, qm)); cd['S2'] = not any(s2.word_ok(S, w) for w in after); s2.close()
                cd['rel_on_P'], _ = six_name(P, a, b, c, d, x, y)
                cd['rel_without_carrier'], cd['premises_without_carrier'] = six_name(Pk, a, b, c, d, x, y)
                cd['passes'] = cd['S1'] and cd['S2']
            cands.append(cd)
        sw.close()
        rec['candidates'] = cands
        rec['passes'] = any(cd.get('passes') for cd in cands)
        # the plant with the gate set aside, on every one-pair candidate
        for cd in cands:
            if cd['Q_one_pair']:
                cd['plants'] = plant_tests(P, write, row, {'carrier': tuple(cd['carrier']), 'Q': cd['Q'], 'Q_missing': cd['Q_missing']})
        out.append(rec)
    return out


def main():
    for name in sys.argv[1:]:
        t0 = time.time()
        res = check_stage(name)
        (HERE / 'p1').mkdir(exist_ok=True)
        (HERE / 'p1' / (name + '.json')).write_text(json.dumps({'stage': name, 'rows': res, 'seconds': round(time.time() - t0, 1)}) + '\n')
        print(name, len(res), 'rows', sum(r['passes'] for r in res), 'passing', round(time.time() - t0, 1), 's', flush=True)


if __name__ == '__main__':
    main()
