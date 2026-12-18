"""Referee R1, added check: how fragile is the difference just after the choice?

From the state just after each branch's drawn payment (UP: (490, 514); UQ: (490, 538)), take every
legal next payment among the descendants, one representative per pair of groups (transpositions
inside a group carry the table onto itself, so every pair of names from the same two groups gives
the same table up to renaming).  For each, record the table just after it by its groups' parity
vectors (checked to be every mixed word of them) and test, for each class of the other branch,
whether a size-keeping bijection of groups carries one set of parity vectors onto the other (then
the two tables are renamings of each other: the difference is erased by that one draw).
Report, under the frozen weighting, the chance that the next free draw erases the difference in
each branch, the chance it changes the lists, and the class of the 96 pairs of an R companion with
a name of R's output.  Writes referee-R1/out/erase.json.
"""
from fractions import Fraction as F
from math import comb, prod
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out' / 'erase.json'
T0 = time.time()


def tick(m):
    print('%7.1f s %s' % (time.time() - T0, m), flush=True)


def branch_classes(S, pair, tag):
    keys = core.gkeys()
    groups = {'%s.%s' % k: list(S['groups'][k]) for k in keys}
    lineage = {x: k[0] for k in keys for x in S['groups'][k]}
    run = core.Run(S['h'], S['nxt'])
    Z, row = run.pay(*pair)
    for k in groups:
        groups[k] = [z for z in groups[k] if z not in pair]
    groups['Z1'] = Z
    for z in Z:
        lineage[z] = lineage[pair[1]]
    h1, nxt = run.h, run.nxt
    gk = [k for k in groups if groups[k]]
    adj, deg, e, total = law.menu(h1)
    desc_low = min(lineage)
    lin = [[x for k in gk for x in groups[k] if lineage[x] == X] for X in core.ISS]
    sig0 = sorted(core.s(v) for v in core.parity_vectors(h1, lin))
    classes = []
    for a in range(len(gk)):
        for b in range(a, len(gk)):
            ga, gb = groups[gk[a]], groups[gk[b]]
            if a == b and len(ga) < 2:
                continue
            x, y = (ga[0], ga[1]) if a == b else (ga[0], gb[0])
            npairs = comb(len(ga), 2) if a == b else len(ga) * len(gb)
            legal = bool(adj[x] >> y & 1)
            # every pair of the class has the same legality and degrees (checked on the class)
            for u in ga:
                for v in gb:
                    if u < v or (a != b):
                        if u != v:
                            assert bool(adj[u] >> v & 1) == legal
            if not legal:
                continue
            assert len({deg[u] for u in ga}) == 1 and len({deg[v] for v in gb}) == 1
            chance = npairs * (F(1, deg[x]) + F(1, deg[y])) / e
            h2 = law.pay(h1, x, y, nxt)
            G2 = [[z for z in groups[k] if z not in (x, y)] for k in gk] + [list(range(nxt, nxt + 6))]
            G2 = [g for g in G2 if g]
            pv = core.parity_vectors(h2, G2)
            fr = core.frontier(h2, desc_low)
            form = None
            if len(fr) == 1:
                cnt = core.count_to(h2, next(iter(fr)))
                form = cnt == sum(prod(core.mixed(len(g), bb) for g, bb in zip(G2, v)) for v in pv)
            Z2 = list(range(nxt, nxt + 6))
            lin2 = [[z for z in L if z not in (x, y)] for L in lin] + [Z2]
            i, j = core.ISS.index(lineage[x]), core.ISS.index(lineage[y])
            kept = set()
            for v in core.parity_vectors(h2, lin2):
                tt, zeta = list(v[:4]), v[4]
                for px in (0, 1):
                    py = (1 + zeta + px) % 2
                    sg = tt[:]
                    sg[i] ^= px
                    sg[j] ^= py
                    kept.add(core.s(sg))
            assert kept <= set(sig0)
            sig = sorted(kept)
            classes.append(dict(groups=[gk[a], gk[b]], pairs=npairs, chance=chance, form=form,
                                sizes=[len(g) for g in G2], pv=pv, lists_after=sig,
                                parts=sorted((len(p) for p in core.parts(h2) if p & set(z for g in G2 for z in g)), reverse=True)))
    tick('%s: %d classes' % (tag, len(classes)))
    return dict(classes=classes, e=e, lists=sig0)


def main():
    S = core.build_S()
    B = {'UP': branch_classes(S, (490, 514), 'UP'), 'UQ': branch_classes(S, (490, 538), 'UQ')}
    # cross-branch coincidences
    res = {}
    for t1, t2 in (('UP', 'UQ'), ('UQ', 'UP')):
        er = F(0)
        er_classes = []
        for c1 in B[t1]['classes']:
            hit = None
            for c2 in B[t2]['classes']:
                if sorted(c1['sizes']) != sorted(c2['sizes']) or len(c1['pv']) != len(c2['pv']) \
                        or c1['parts'] != c2['parts']:
                    continue
                if not (c1['form'] and c2['form']):
                    continue
                phi, why = core.group_iso(c1['pv'], c1['sizes'], c2['pv'], c2['sizes'])
                if phi is not None:
                    hit = c2['groups']
                    break
            if hit:
                er += c1['chance']
                er_classes.append(dict(groups=c1['groups'], pairs=c1['pairs'], chance=str(c1['chance']), partner=hit))
        res[t1] = dict(erasing_chance=str(er), erasing_chance_float=float(er), erasing_classes=er_classes)
    for t in B:
        cl = B[t]['classes']
        tot = sum((c['chance'] for c in cl), F(0))
        ch = sum((c['chance'] for c in cl if c['lists_after'] != B[t]['lists'] and True), F(0))
        r96 = [c for c in cl if set(c['groups']) & {'R.D'} and any(g in c['groups'] for g in ('R.A5', 'R.B5', 'R.C'))]
        res[t].update(eligible=B[t]['e'], lists=B[t]['lists'],
                      descendant_pair_classes=len(cl), chance_next_draw_among_descendants=str(tot),
                      every_class_form=all(c['form'] for c in cl),
                      R_companion_with_R_output=dict(pairs=sum(c['pairs'] for c in r96),
                                                     chance=str(sum((c['chance'] for c in r96), F(0)))),
                      classes=[dict(groups=c['groups'], pairs=c['pairs'], chance=str(c['chance']), form=c['form'],
                                    parts=c['parts'], lists_after=c['lists_after']) for c in cl])
    res['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    OUT.write_text(json.dumps(res, indent=1, default=list))
    for t in ('UP', 'UQ'):
        print(t, {k: v for k, v in res[t].items() if k != 'classes'})


if __name__ == '__main__':
    main()
