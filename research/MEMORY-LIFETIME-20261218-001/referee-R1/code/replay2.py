"""Referee R1, claim 2: rebuild fixed states and replay the study's joinings by names.

Each fixed state is made from the branch state by one draw of its fixing class (the least living
name of each of the two groups).  The joining routes are read from the study's
bench/out/pure_search.json (read only) as moves on parity parts ("cross a,b", "inside n",
"inside n alone", "inside 2" in a part of stated class sizes and total parity); each move is made by
names with the law in a descendant part of that parity form, every draw checked legal.  At the end
the two whole tables (the exterior included) are compared by exact renaming classes of their parts.
Also recorded: each route's chance under the frozen weighting, in two conventions (the drawn pair's
classes in the part used, as the study counts; and summed over every part of that form), and the
lineage lists' shapes at both ends (labels).  Writes out/replay2.json.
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
from regrow import lists, shape  # noqa: E402

law = R.law
T0 = time.time()
REG = R.Registry()
STUDY = HERE.parents[1] / 'bench' / 'out'
FIXPAIR = {
    '1': {'QA5-RA5': ('Q.A5', 'R.A5'), 'QA5-RC': ('Q.A5', 'R.C'), 'QC-RC': ('Q.C', 'R.C'), 'QD-RD': ('Q.D', 'R.D')},
    '2': {'UA5-RA5': ('U.A5', 'R.A5'), 'UA5-RC': ('U.A5', 'R.C'), 'UA5-RD': ('U.A5', 'R.D'),
          'UB5-RA5': ('U.B5', 'R.A5'), 'UB5-RC': ('U.B5', 'R.C'), 'UB5-RD': ('U.B5', 'R.D'),
          'UC-RC': ('U.C', 'R.C'), 'UC-RD': ('U.C', 'R.D')},
}


def my_form(sizes, c):
    sizes = list(sizes)
    return (tuple(sorted(n for n in sizes if n > 1)), sum(1 for n in sizes if n == 1), c)


def pairs_of_kind(P, kind, a=None, b=None):
    """All pairs of names of part P of one kind: cross between a class of a and one of b names
    (free names count as classes of one), or inside a class of a names."""
    cls = [c for c in P.cls]
    free = [c for c in cls if len(c) == 1 or (P.parity and len(c) > 1 and c in free_classes(P))]
    if kind == 'cross':
        out = []
        units = []
        for c in cls:
            if c in free:
                units.extend([[x] for x in c])
            else:
                units.append(c)
        for i in range(len(units)):
            for j in range(len(units)):
                if i == j:
                    continue
                if len(units[i]) == a and len(units[j]) == b and (a != b or i < j):
                    out.extend((x, y) for x in units[i] for y in units[j])
        return out
    out = []
    for c in cls:
        if c not in free and len(c) == a:
            out.extend((c[i], c[j]) for i in range(len(c)) for j in range(i + 1, len(c)))
    return out


def free_classes(P):
    return [c for g, c in enumerate(P.cls) if len(c) == 1 or any(v[g] < 2 for v in P.T)]


def apply(w, move):
    sizes, c = move['part']
    want = my_form(sizes, c)
    lab = move['move'].split()
    kind = 'cross' if lab[0] == 'cross' else 'inside'
    if kind == 'cross':
        a, b = map(int, lab[1].split(','))
    else:
        a, b = int(lab[1]), None
    cands = [i for i in w.desc_parts() if REG.part(w.parts[i]).parity == want]
    assert cands, ('no part of that form', move)
    i = cands[0]
    P = REG.part(w.parts[i])
    prs = pairs_of_kind(P, kind, a, b)
    assert prs, ('no pair of that kind', move)
    x, y = prs[0]
    adj, deg, _, _ = w.menu(i)
    assert adj[x] >> y & 1, ('refused', move)
    E = w.eligible()
    ch_part = sum((F(1, deg[u]) + F(1, deg[v])) / E for u, v in prs)
    ch_all = F(0)
    for j in cands:
        Q = REG.part(w.parts[j])
        adj2, deg2, _, _ = w.menu(j)
        ch_all += sum((F(1, deg2[u]) + F(1, deg2[v])) / E for u, v in pairs_of_kind(Q, kind, a, b))
    nw = w.pay(x, y)
    return nw, ch_part, ch_all


def main():
    w0, s = R.world_S()
    groups = {'%s.%s' % k: g for k, g in s['groups'].items()}
    B = {'1': w0.pay(490, 514), '2': w0.pay(490, 538)}

    def fixed(b, name):
        g1, g2 = FIXPAIR[b][name]
        live = B[b].lin
        x = min(v for v in groups[g1] if v in live)
        y = min(v for v in groups[g2] if v in live)
        return B[b].pay(x, y)
    sr = json.loads((STUDY / 'pure_search.json').read_text())['results']
    out = {}
    for key, r in sr.items():
        n1, n2 = key.split(' against ')
        w1, w2 = fixed('1', n1), fixed('2', n2)
        ends0 = [shape(lists(w1)), shape(lists(w2))]
        p1 = p2 = q1 = q2 = F(1)
        for m in r['branch1_moves']:
            w1, a, b = apply(w1, m)
            p1 *= a
            q1 *= b
        for m in r['branch2_moves']:
            w2, a, b = apply(w2, m)
            p2 *= a
            q2 *= b
        k1 = Counter(REG.cid(f) for f in w1.parts)
        k2 = Counter(REG.cid(f) for f in w2.parts)
        same = k1 == k2
        out[key] = dict(draws_each=[len(r['branch1_moves']), len(r['branch2_moves'])], renamings=same,
                        living=[sum(len(w1.menu(i)[0]) for i in range(len(w1.parts))),
                                sum(len(w2.menu(i)[0]) for i in range(len(w2.parts)))],
                        shapes_at_fixed=ends0, shapes_at_join=[shape(lists(w1)), shape(lists(w2))],
                        route_chance_part=[float(p1), float(p2)], route_chance_all_parts=[float(q1), float(q2)])
        print('%7.1f s %s: renamings %s, chances %.3g %.3g (all parts %.3g %.3g), shapes %s' % (
            time.time() - T0, key, same, p1, p2, q1, q2, out[key]['shapes_at_join']), flush=True)
    res = dict(results=out, all_renamings=all(v['renamings'] for v in out.values()),
               route_chance_range=[min(min(v['route_chance_part']) for v in out.values()),
                                   max(max(v['route_chance_part']) for v in out.values())],
               compute=dict(seconds=round(time.time() - T0, 1),
                            peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
    (HERE.parent / 'out' / 'replay2.json').write_text(json.dumps(res, indent=1))
    print(res['all_renamings'], res['route_chance_range'])


if __name__ == '__main__':
    main()
