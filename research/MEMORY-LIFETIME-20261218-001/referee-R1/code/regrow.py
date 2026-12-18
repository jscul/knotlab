"""Referee R1, claim 3: regrow free continuations from the stated seeds with the referee's code.

The frozen weighting as the preregistration states it: a uniformly drawn eligible first name among
all living names (the exterior included), then a uniformly drawn legal partner, random.Random(seed).
The candidate order follows the study's runs (parts in rcore.World order, names descending,
partners ascending), so a seed gives the same draws; the regrown pairs are compared with the
study's logs (read only).  At every descendant draw: the four outputs' readings (asserting that a
refused intact output never pays again), whether every descendant part is a parity part (exact,
by transposition classes), the lineage lists' set (a label), and how many of the 92 names alive at
the choice still live.  Writes out/regrow_b<branch>_s<seed>.json.

    systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B \
        research/MEMORY-LIFETIME-20261218-001/referee-R1/code/regrow.py --branch 1 --seed 1 --horizon 200
"""
from fractions import Fraction as F
from itertools import permutations
from pathlib import Path
import argparse
import json
import random
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rcore as R  # noqa: E402

law = R.law
T0 = time.time()
STUDY = HERE.parents[1] / 'bench' / 'out'
REG = R.Registry()


def lists(w):
    out = {(0, 0, 0, 0)}
    for i in w.desc_parts():
        names = set(w.menu(i)[0])
        blocks = [[x for x in names if w.lin.get(x) == X] for X in R.ISS]
        pv = R.parity_vectors(w.parts[i], blocks)
        out = {tuple(a ^ b for a, b in zip(u, v)) for u in out for v in pv}
    return out


def shape(vs):
    best = None
    for base in vs:
        tr = [tuple(a ^ b for a, b in zip(v, base)) for v in vs]
        for p in permutations(range(4)):
            t = tuple(sorted(''.join(str(v[i]) for i in p) for v in tr))
            if best is None or t < best:
                best = t
    return ','.join(best)


def settled_by_groups(w):
    """Exact test that every descendant part is the parity part over its natural groups (groups
    of two or more names mixed, single names free, total parity fixed): the words lie in that set
    (projections) and the counts agree.  Natural groups lie inside transposition classes, so a
    True here is a parity part; it is confirmed by classes at the first settled draw."""
    from math import comb
    for i in w.desc_parts():
        f = w.parts[i]
        names = list(w.menu(i)[0])
        if len(R.parity_set(f, names)) != 1:
            return False
        c = next(iter(R.parity_set(f, names)))
        gs = {}
        for x in names:
            gs.setdefault(w.grp[x], []).append(x)
        ev, od = 1, 0
        for g in gs.values():
            n = len(g)
            if n >= 2:
                # no word constant on the group: both constant cofactors empty
                for v in (0, 1):
                    if law.fixes(f, tuple(sorted(((x, v) for x in g), reverse=True))):
                        return False
                e1 = sum(comb(n, k) for k in range(2, n, 2))
                o1 = sum(comb(n, k) for k in range(1, n, 2))
            else:
                e1 = o1 = 1
            ev, od = ev * e1 + od * o1, ev * o1 + od * e1
        if R.count(f) != (od if c else ev):
            return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--branch', type=int, required=True)
    ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--horizon', type=int, required=True)
    ap.add_argument('--start', default=None)
    a = ap.parse_args()
    starts = {'UP': (490, 514), 'UQ': (490, 538), 'UP2': (501, 525), 'UQ2': (501, 549)}
    start = a.start or ('UP' if a.branch == 1 else 'UQ')
    w0, s = R.world_S()
    w = w0.pay(*starts[start])
    alive = set(w.lin)
    outputs = s['outputs']
    rng = random.Random(a.seed)
    sfile = STUDY / ('cont_b%d_s%d%s.json' % (a.branch, a.seed, '' if a.start is None else '_' + a.start))
    theirs = json.loads(sfile.read_text()) if sfile.exists() else None
    tlog = {r['t']: r for r in theirs['draws']} if theirs else {}
    reads = {X: R.output_reading(w, six) for X, six in outputs.items()}
    refused = {X for X, v in reads.items() if v == 'refused'}
    paying0 = sum(v == 'pays' for v in reads.values())
    rows = []
    paid_end = first_settled = None
    mism = []
    shape0 = shape(lists(w))
    shape_changes = []
    nD = 0
    t = 0
    while t < a.horizon:
        cand = []
        for i in range(len(w.parts)):
            adj, deg, _, _ = w.menu(i)
            for x in adj:
                if deg[x]:
                    cand.append((i, x))
        i, x = cand[rng.randrange(len(cand))]
        partners = list(law.positions(w.menu(i)[0][x]))
        y = partners[rng.randrange(len(partners))]
        ch = w.chance(x, y)
        isd = x in w.lin
        w = w.pay(x, y)
        t += 1
        row = dict(t=t, pair=[x, y], desc=isd, chance=str(ch))
        if tlog:
            tr = tlog.get(t)
            if tr is None or tr['pair'] != [x, y] or tr['chance'] != str(ch):
                mism.append(t)
        if isd:
            nD += 1
            reads = {X: R.output_reading(w, six) for X, six in outputs.items()}
            for X, v in reads.items():
                assert not (X in refused and v == 'pays'), ('a refused output pays again', X, t)
                if v == 'refused':
                    refused.add(X)
            paying = sum(v == 'pays' for v in reads.values())
            settled = settled_by_groups(w)
            sh = shape(lists(w))
            living = set().union(*(set(w.menu(j)[0]) for j in w.desc_parts()))
            row.update(paying=paying, reads=reads, settled=settled, shape=sh, alive_at_choice=len(alive & living))
            if sh != (shape_changes[-1][1] if shape_changes else shape0):
                shape_changes.append((t, sh))
            if paying == 0 and paid_end is None:
                paid_end = dict(t=t, nD=nD, reads=reads, settled=settled, alive_at_choice=len(alive & living),
                                pair=[x, y])
            if settled and first_settled is None:
                assert all(REG.part(w.parts[j]).parity is not None for j in w.desc_parts()), 'classes disagree'
                first_settled = dict(t=t, nD=nD, forms=sorted([list(REG.part(w.parts[j]).parity[0]),
                                                                REG.part(w.parts[j]).parity[1],
                                                                REG.part(w.parts[j]).parity[2]]
                                                               for j in w.desc_parts()))
        rows.append(row)
    comp = None
    if theirs:
        comp = dict(draws_compared=min(len(theirs['draws']), t), mismatching_draws=mism[:20],
                    their_paid_zero=theirs['paid_zero'], their_first_settled=theirs['first_settled'],
                    paid_zero_agrees=(theirs['paid_zero'] == (dict(t=paid_end['t'], nD=paid_end['nD']) if paid_end else None)),
                    first_settled_t_agrees=((theirs['first_settled'] or {}).get('t') == (first_settled or {}).get('t'))
                    if (first_settled or (theirs['first_settled'] and theirs['first_settled']['t'] <= t)) else 'beyond horizon')
        if first_settled and theirs['first_settled']:
            mine = sorted([f[0] + [1] * f[1] if False else f for f in first_settled['forms']])
            comp['their_first_settled_parts'] = theirs['first_settled']['parts']
    out = dict(branch=a.branch, seed=a.seed, start=start, horizon=a.horizon, paying_at_start=paying0,
               paid_end=paid_end, first_settled=first_settled, shape_start=shape0, shape_changes=shape_changes,
               comparison=comp, draws=rows,
               compute=dict(seconds=round(time.time() - T0, 1),
                            peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, nodes=len(law.nodes)))
    name = 'regrow_b%d_s%d%s.json' % (a.branch, a.seed, '' if a.start is None else '_' + a.start)
    (HERE.parent / 'out' / name).write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps(dict(seed=a.seed, branch=a.branch, paid_end=paid_end and {k: paid_end[k] for k in ('t', 'nD', 'reads', 'settled', 'alive_at_choice')},
                          first_settled=first_settled, shape_changes=shape_changes, comparison=comp,
                          seconds=round(time.time() - T0, 1)), default=str))


if __name__ == '__main__':
    main()
