"""Referee R1, added check: do two drawn payments combine BEFORE the transfer?

The three preparations' four-issue parts, without the across transfer:
  cut   the collected cut (80 payments): receivers U, P, Q, R (465-488), six lists;
  D4    the seed paid in four doubles (1,2), (3,4), (5,6), (7,8): issues 9-32, seven lists;
  O5    the opening's five payments: W, V, S, T (15-38), all eight odd lists.
Groups are the four intact issues.  Every unordered pair of group pairs (55), lowest names, the same
readings and kept sets as joint.py.  For D4 also the exact chance under the frozen weighting that the
first six free draws from the seed are four disjoint doubles of seed names followed by a joint (and
a strong) configuration: by the seed's symmetry and commutation every such history is a renaming of D4.

    pretransfer.py   -> ../out/pretransfer.json
"""
from fractions import Fraction as Q
from itertools import combinations
from math import comb
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import joint  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out'
GP4 = [(g, h) for g in range(4) for h in range(g, 4)]


def state(prep):
    h = law.seed()
    if prep == 'cut':
        s, rec = core.cut_schedule()
        issues = rec
    elif prep == 'D4':
        s = core.Sched()
        issues = [s.pay(2 * i + 1, 2 * i + 2) for i in range(4)]
    else:
        s = core.Sched()
        o = core.opening(s)
        issues = [o['W'], o['V'], o['S'], o['T']]
    h, _ = core.run(h, s.pairs)
    desc = [x for g in issues for x in g]
    F, G = core.factor(h, desc)
    return dict(h=h, F=F, groups=[list(g) for g in issues], desc=desc, first=core.six(s.k)[0])


def price(h, x, y):
    adj, d, e, _ = law.menu(h)
    if not (adj[x] >> y & 1):
        return Q(0)
    return Q(1, e) * (Q(1, d[x]) + Q(1, d[y]))


def config(st, A, B):
    F, groups, first = st['F'], st['groups'], st['first']
    gi = {x: j for j, g in enumerate(groups) for x in g}
    a = core.pick(groups, A, set())
    b = core.pick(groups, B, set(a))
    Fa, Fb = law.pay(F, *a, first), law.pay(F, *b, first)
    Fab = law.pay(Fa, *b, first + 6) if Fa else 0
    paid = set(a) | set(b)
    sixes = [j for j in range(4) if not set(groups[j]) & paid]
    names = [x for x in st['desc'] if x not in paid]
    Za, Zb = list(range(first, first + 6)), list(range(first + 6, first + 12))
    V = st['V']
    Pa = core.projection(Fa, joint.blocks_after(groups, set(a), [Za]))
    Pb = core.projection(Fb, joint.blocks_after(groups, set(b), [Za]))
    Pab = core.projection(Fab, joint.blocks_after(groups, paid, [Za, Zb])) if Fab else set()
    R = {t: joint.reads(H, P, sixes, names, 4) for t, H, P in (('S', F, V), ('a', Fa, Pa), ('b', Fb, Pb))}
    R['ab'] = joint.reads(Fab, Pab, sixes, names, 4) if Fab else None
    jt = []
    for fam in ('one', 'tog'):
        for k, vS in R['S'][fam].items():
            if Fab and R['a'][fam][k] == vS and R['b'][fam][k] == vS and R['ab'][fam][k] != vS:
                jt.append([fam, k])
    if Fab:
        for x, y in combinations(names, 2):
            v = [bool(R[t]['adj'][x] >> y & 1) for t in ('S', 'a', 'b', 'ab')]
            if v[0] == v[1] == v[2] != v[3]:
                jt.append(['legal', [x, y], v[0]])
    Ka = joint.pullback(Pa, gi[a[0]], gi[a[1]], 4)
    Kb = joint.pullback(Pb, gi[b[0]], gi[b[1]], 4)
    Kab = joint.pullback(joint.pullback(Pab, gi[b[0]], gi[b[1]], 5), gi[a[0]], gi[a[1]], 4) if Fab else set()
    fa, fb = core.fvec(groups, a), core.fvec(groups, b)
    pab = {v for v in V if v ^ fa in V and v ^ fb in V and v ^ fa ^ fb in V}
    fmt = lambda K: sorted(format(v, '04b')[::-1] for v in K)   # noqa: E731
    return dict(Ga=list(A), Gb=list(B), a=list(a), b=list(b), legal_a=bool(Fa), legal_b=bool(Fb), legal_ab=bool(Fab),
                joint=jt, kinds={k: sum(j[0] == k for j in jt) for k in ('one', 'tog', 'legal')},
                lists=dict(a=fmt(Ka), b=fmt(Kb), ab=fmt(Kab)), composition_ab=Kab == pab,
                joint_removal=bool(Fab) and Kab != (Ka & Kb), two_crossings=A[0] != A[1] and B[0] != B[1])


def main():
    out = {}
    for prep in ('cut', 'D4', 'O5'):
        st = state(prep)
        st['V'] = core.projection(st['F'], st['groups'])
        rows = [config(st, A, B) for i, A in enumerate(GP4) for B in GP4[i:]]
        J = [r for r in rows if r['joint']]
        out[prep] = dict(lists=sorted(format(v, '04b')[::-1] for v in st['V']), configurations=len(rows),
                         every_pair_legal=all(r['legal_a'] and r['legal_b'] for r in rows),
                         b_illegal=sum(not r['legal_ab'] for r in rows), joint=len(J),
                         joint_on={k: sum(r['kinds'][k] > 0 for r in J) for k in ('one', 'tog', 'legal')},
                         strong=sum(r['joint_removal'] for r in J),
                         joint_removal_any=sum(r['joint_removal'] for r in rows),
                         composition=all(r['composition_ab'] for r in rows),
                         joint_rows=[{k: r[k] for k in ('Ga', 'Gb', 'a', 'b', 'kinds', 'lists', 'joint_removal',
                                                        'two_crossings')} for r in J])
        if prep == 'D4':
            # chance from the seed: four disjoint doubles of seed names, then two draws
            h = law.seed()
            p_d4 = Q(1)
            seeds = list(range(1, 9))
            f = 9
            for k in range(4):
                p_step = sum(price(h, x, y) for x, y in combinations(seeds, 2))
                p_d4 *= p_step
                x, y = seeds[0], seeds[1]
                h = law.pay(h, x, y, f)
                seeds = seeds[2:]
                f += 6
            assert law.labels(h) == law.labels(st['h']) and h == st['h']
            pj = ps = Q(0)
            groups = st['groups']
            for r in rows:
                if not r['legal_ab'] or not r['joint']:
                    continue
                A, B = tuple(r['Ga']), tuple(r['Gb'])
                for X, Y in (((A, B), (B, A)) if A != B else ((A, B),)):
                    a = core.pick(groups, X, set())
                    b = core.pick(groups, Y, set(a))
                    ha = law.pay(h, *a, f)
                    na = comb(6, 2) if X[0] == X[1] else 36
                    g0 = [z for z in groups[Y[0]] if z not in a]
                    g1 = [z for z in groups[Y[1]] if z not in a]
                    nb = comb(len(g0), 2) if Y[0] == Y[1] else len(g0) * len(g1)
                    w = na * price(h, *a) * nb * price(ha, *b)
                    pj += w
                    if r['joint_removal']:
                        ps += w
            out['D4'].update(chance_first_four_draws_are_four_seed_doubles=str(p_d4),
                             chance_two_draws_at_D4_joint=str(pj), chance_two_draws_at_D4_strong=str(ps),
                             chance_six_draws_from_seed_joint=str(p_d4 * pj), chance_six_draws_from_seed_strong=str(p_d4 * ps),
                             floats=[float(p_d4), float(pj), float(ps), float(p_d4 * pj), float(p_d4 * ps)])
        print(prep, json.dumps({k: v for k, v in out[prep].items() if k != 'joint_rows'}), flush=True)
    (OUT / 'pretransfer.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
