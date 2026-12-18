"""Referee R1, claim 1: every class of the next draw from each branch state, labelled by the law.

Branch 1 pays (490, 514) at S, branch 2 pays (490, 538).  From each branch state, every pair of
transposition classes of one part (and every class of two or more names with itself) is tried with
one representative pair; legal ones are paid with the law.  Each outcome is described by the exact
renaming class of every part (rcore.Registry), the descendant parts' parity forms, the four outputs'
readings and the lineage lists.  Labels, as the finding defines them:
  erasing  the table after it is a renaming of a table after some one draw of the other branch
           (all parts compared, the exterior included: equal multisets of exact renaming classes);
  fixing   not erasing, and every descendant part a parity part;
  neutral  anything else.
Then, after every fixing draw, every still-living pair of names of the branch's erasing classes is
tested for legality.  Writes out/step1r.json.
"""
from collections import Counter
from fractions import Fraction as F
from math import comb
from pathlib import Path
import json
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcore as R  # noqa: E402

law = R.law
T0 = time.time()
REG = R.Registry()
BR = {'1': (490, 514), '2': (490, 538)}


def tick(m):
    print('%7.1f s  %s' % (time.time() - T0, m), flush=True)


def describe(w, outputs):
    ids = Counter(REG.cid(f) for f in w.parts)
    dp = [REG.part(w.parts[i]) for i in w.desc_parts()]
    forms = [P.parity for P in dp]
    settled = all(p is not None for p in forms)
    reads = {X: R.output_reading(w, six) for X, six in outputs.items()}
    # lineage lists (labels): parity vectors of the four lineages' totals, combined over parts
    out = {(0, 0, 0, 0)}
    for i in w.desc_parts():
        names = set(w.menu(i)[0])
        blocks = [[x for x in names if w.lin.get(x) == X] for X in R.ISS]
        pv = R.parity_vectors(w.parts[i], blocks)
        out = {tuple(a ^ b for a, b in zip(u, v)) for u in out for v in pv}
    lists = sorted(''.join(map(str, v)) for v in out)
    guards = [dict(n=P.n, lineages=''.join(sorted({w.lin[x] for x in P.names})))
              for P in dp if P.parity is None]
    return dict(key=tuple(sorted(ids.items())), settled=settled,
                parts=sorted((P.n for P in dp), reverse=True),
                forms=sorted([list(p[0]), p[1], p[2]] for p in forms if p is not None),
                reads=reads, lists=lists, nonparity_parts=guards)


def main():
    w0, s = R.world_S()
    lab = {x: '%s.%s' % k for k, g in s['groups'].items() for x in g}
    outputs = s['outputs']
    z0 = R.fname(w0.k)
    for z in range(z0, z0 + 6):
        lab[z] = 'Z1'
    res, rows_by = {}, {}
    for b, pair in BR.items():
        wb = w0.pay(*pair)
        E = wb.eligible()
        db = describe(wb, outputs)
        tick('branch %s: parts %s reads %s lists %s' % (b, db['parts'], db['reads'], db['lists']))
        rows = []
        for i in range(len(wb.parts)):
            P = REG.part(wb.parts[i])
            adj, deg, _, _ = wb.menu(i)
            isd = next(iter(adj)) in wb.lin
            for a in range(len(P.cls)):
                for c in range(a, len(P.cls)):
                    ga, gc = P.cls[a], P.cls[c]
                    if a == c and len(ga) < 2:
                        continue
                    x, y = (ga[0], ga[1]) if a == c else (ga[0], gc[0])
                    if not (adj[x] >> y & 1):
                        # every pair of these two classes is refused alike
                        continue
                    npairs = comb(len(ga), 2) if a == c else len(ga) * len(gc)
                    ch = npairs * (F(1, deg[x]) + F(1, deg[y])) / E
                    o = wb.pay(x, y)
                    d = describe(o, outputs)
                    rows.append(dict(part=i, desc=isd, pair=[x, y], pairs=npairs, chance=ch,
                                     groups=sorted([lab.get(x, 'ext'), lab.get(y, 'ext')]) if isd else ['ext', 'ext'],
                                     cls=[ga, gc], after=d))
        assert sum((r['chance'] for r in rows), F(0)) == 1, 'chances do not sum to one'
        rows_by[b] = (wb, rows)
        tick('branch %s: %d classes, %d among descendants; isos %d' % (
            b, len(rows), sum(r['desc'] for r in rows), REG.isos))
    # labels
    keys = {b: Counter(r['after']['key'] for r in rows_by[b][1]) for b in BR}
    for b, ob in (('1', '2'), ('2', '1')):
        for r in rows_by[b][1]:
            r['erasing'] = r['after']['key'] in keys[ob]
            r['label'] = 'erasing' if r['erasing'] else ('fixing' if r['after']['settled'] else 'neutral')
    # fixcheck
    for b in BR:
        wb, rows = rows_by[b]
        er = [r for r in rows if r['label'] == 'erasing']
        fx = [r for r in rows if r['label'] == 'fixing']
        res_fix = []
        for r in fx:
            o = wb.pay(*r['pair'])
            tried = legal = 0
            for e in er:
                ga, gc = e['cls']
                same = ga == gc
                for x in ga:
                    for y in gc:
                        if x == y or (same and y < x):
                            continue
                        i = o.where(x)
                        j = o.where(y)
                        if i is None or j is None:
                            continue
                        tried += 1
                        if i == j and o.menu(i)[0][x] >> y & 1:
                            legal += 1
            res_fix.append(dict(fixing=r['groups'], tried=tried, legal=legal))
        rows_by[b] = (wb, rows, res_fix)
    for b in BR:
        wb, rows, res_fix = rows_by[b]
        summ = {}
        for lab_ in ('erasing', 'fixing', 'neutral'):
            for where in (True, False):
                sel = [r for r in rows if r['label'] == lab_ and r['desc'] == where]
                summ['%s %s' % (lab_, 'desc' if where else 'exterior')] = dict(
                    classes=len(sel), pairs=sum(r['pairs'] for r in sel),
                    chance=str(sum((r['chance'] for r in sel), F(0))))
        er = sum(r['pairs'] for r in rows if r['label'] == 'erasing')
        fxp = sum(r['pairs'] for r in rows if r['label'] == 'fixing')
        erc = sum((r['chance'] for r in rows if r['label'] == 'erasing'), F(0))
        fxc = sum((r['chance'] for r in rows if r['label'] == 'fixing'), F(0))
        dec = [r for r in rows if r['label'] in ('erasing', 'fixing')]
        neu = [r for r in rows if r['label'] == 'neutral']
        fixed_states = Counter(tuple(sorted((tuple(f[0]), f[1], f[2]) for f in r['after']['forms']))
                               for r in rows if r['label'] == 'fixing')
        res['branch ' + b] = dict(
            pair=list(BR[b]), summary=summ, classes_total=len(rows),
            classes_desc=sum(r['desc'] for r in rows),
            erasing_share_of_first_decisive_draw=str(erc / (erc + fxc)),
            erasing_vs_fixing_pairs=[er, fxp],
            every_decisive_outcome_settled=all(r['after']['settled'] for r in dec),
            settled_parity_parts_all_even=all(f[2] == 0 for r in dec for f in r['after']['forms']),
            no_neutral_outcome_settled=not any(r['after']['settled'] for r in neu),
            distinct_fixed_states=len(fixed_states),
            fixed_states=[dict(parts=[[list(p[0]), p[1], p[2]] for p in k], classes=v)
                          for k, v in fixed_states.items()],
            after_fixing_erasing_pairs=res_fix,
            all_erasing_pairs_refused_after_fixing=all(x['legal'] == 0 for x in res_fix),
            classes=[dict(groups=r['groups'], pair=r['pair'], pairs=r['pairs'], chance=str(r['chance']),
                          label=r['label'], desc=r['desc'], settled=r['after']['settled'],
                          parts=r['after']['parts'], reads=r['after']['reads'], lists=r['after']['lists'],
                          nonparity=r['after']['nonparity_parts'])
                     for r in rows])
        tick('branch %s: %s' % (b, json.dumps(summ)))
    res['compute'] = dict(seconds=round(time.time() - T0, 1), isos=REG.isos,
                          peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, nodes=len(law.nodes))
    (HERE.parent / 'out' / 'step1r.json').write_text(json.dumps(res, indent=1, default=str))
    tick('written')


if __name__ == '__main__':
    main()
