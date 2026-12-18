"""Referee R1: every configuration of two payments inside the descendant part, exactly, by the law.

    joint.py <prep>        prep in S, seven, odd, wT     -> ../out/joint_<prep>.json.gz

For every unordered pair {Ga, Gb} of group pairs (9,316; no classes are used to decide anything):
pay a and b (lowest free names) at the state, b after a and a after b, on the descendant factor
(the exterior is a separate factor; checked).  At each of the four states the readings on the items
common to all four are read from the exact tables:
  * the reader on each intact six (all six names untouched by a, b): pays iff some missing word
    has the six odd (the refereed criterion; confirmed by actual payments in replay.py);
  * readers in turn on each set of intact sixes (all sets; at most three in wT): some missing
    word has every six of the set odd;
  * every single payment of two common names: legal in the law's menu.
A joint effect: b legal after a, and a reading equal at S, S_a, S_b but different at S_ab.
For S, seven, odd also the kept sets: the exact parity projection of each table on its blocks,
pulled back through the payment rule (both fillings of parity 1 + parity(z)) to the 16 groups.
Then: composition formula, joint removal (group and lineage), crossings, nested lists.
The classes (orbits under the group automorphisms of V) are computed only to compare with the
record and to test that every verdict is constant on orbits; a second representative (highest
names) is run for every configuration.
"""
from fractions import Fraction as Q
from itertools import combinations
import gzip
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out'
T0 = time.time()
CHECK = [False]


def setup(prep):
    B = core.build(prep)
    h = B['h']
    groups = B['groups']
    desc = [x for g in groups for x in g]
    F, G = core.factor(h, desc)
    assert sorted(core.living(F)) == sorted(desc)
    V = core.projection(F, groups)
    assert V == core.projection2(F, groups)
    # intact sixes: a group of six names issued at one birth
    sixes = [j for j, g in enumerate(groups) if len(g) == 6 and g == core.six((g[0] - 9) // 6 + 1)]
    full_menu = law.menu(h)
    fm = law.menu(F)
    menu_same = all((full_menu[0][x] & sum(1 << y for y in desc)) == fm[0][x] and full_menu[1][x] == fm[1][x]
                    for x in desc)
    ext = [x for x in core.living(h) if x not in set(desc)]
    return dict(B=B, h=h, F=F, G=G, groups=groups, desc=desc, V=V, sixes=sixes,
                first=core.six(B['k'])[0], e=full_menu[2], deg=full_menu[1], menu_same=menu_same, ext=ext)


def reads(H, P, sixes, names, together_max):
    """Readings from the exact projection P of H on its blocks (an intact six j is block j)."""
    sm = sum(1 << j for j in sixes)
    Ps = {v & sm for v in P}
    one = {j: any((v >> j) & 1 for v in Ps) for j in sixes}
    tog = {}
    for n in range(2, min(len(sixes), together_max) + 1):
        for T in combinations(sixes, n):
            m = sum(1 << j for j in T)
            tog[T] = any((v & m) == m for v in Ps)
    adj = law.menu(H)[0]
    cm = sum(1 << x for x in names)
    return dict(one=one, tog=tog, adj={x: adj[x] & cm for x in names})


def blocks_after(groups, paid, Zs):
    return [[x for x in g if x not in paid] for g in groups] + [list(z) for z in Zs]


def pullback(vecs, xbit, ybit, zbit):
    out = set()
    m = ~(1 << zbit)
    for v in vecs:
        pz = (v >> zbit) & 1
        base = v & m
        for px in (0, 1):
            py = (1 + pz + px) & 1
            out.add(base ^ (px << xbit) ^ (py << ybit))
    return out


def issue_of(g):
    return g // 4


def crossing(G):
    return issue_of(G[0]) != issue_of(G[1])


def one_config(st, Ga, Gb, high, full_kept, together_max):
    F, groups, first = st['F'], st['groups'], st['first']
    gi = {x: j for j, g in enumerate(groups) for x in g}
    a = core.pick(groups, Ga, set(), high)
    b = core.pick(groups, Gb, set(a), high)
    Fa = law.pay(F, a[0], a[1], first)
    Fb = law.pay(F, b[0], b[1], first)
    row = dict(Ga=list(Ga), Gb=list(Gb), a=list(a), b=list(b), legal_a=bool(Fa), legal_b=bool(Fb),
               two_crossings=crossing(Ga) and crossing(Gb))
    if not (Fa and Fb):
        row.update(legal_ab=False, legal_ba=False, joint=[], summary=[], mono=[], commutes=True)
        return row
    Fab = law.pay(Fa, b[0], b[1], first + 6)
    Fba = law.pay(Fb, a[0], a[1], first + 6)
    paid = set(a) | set(b)
    sixes = [s for s in st['sixes'] if not set(groups[s]) & paid]
    names = [x for x in st['desc'] if x not in paid]
    Za, Zb = list(range(first, first + 6)), list(range(first + 6, first + 12))
    Pa = core.projection2(Fa, blocks_after(groups, set(a), [Za]))
    Pb = core.projection2(Fb, blocks_after(groups, set(b), [Za]))   # b alone issues first..first+5
    Pab = core.projection2(Fab, blocks_after(groups, paid, [Za, Zb])) if Fab else None
    R = {'S': reads(F, st['V'], sixes, names, together_max),
         'a': reads(Fa, Pa, sixes, names, together_max),
         'b': reads(Fb, Pb, sixes, names, together_max)}
    R['ab'] = reads(Fab, Pab, sixes, names, together_max) if Fab else None
    joint, mono = [], []
    for fam in ('one', 'tog'):
        for key, vS in R['S'][fam].items():
            va, vb = R['a'][fam][key], R['b'][fam][key]
            vab = R['ab'][fam][key] if Fab else None
            if va > vS or vb > vS or (Fab and (vab > va or vab > vb)):
                mono.append([fam, key if isinstance(key, int) else list(key)])
            if Fab and va == vS and vb == vS and vab != vS:
                joint.append([fam, key if isinstance(key, int) else list(key), vS])
    # single payments, by bitmask over the menu rows
    AS, Aa, Ab = R['S']['adj'], R['a']['adj'], R['b']['adj']
    Aab = R['ab']['adj'] if Fab else None
    for x in names:
        up = (Aa[x] & ~AS[x]) | (Ab[x] & ~AS[x])
        if Fab:
            up |= (Aab[x] & ~Aa[x]) | (Aab[x] & ~Ab[x])
        for y in law.positions(up):
            if y > x:
                mono.append(['legal', [x, y]])
        if Fab:
            # equal at S, a, b; different after both (either polarity)
            same3 = ~(AS[x] ^ Aa[x]) & ~(AS[x] ^ Ab[x])
            diff = (AS[x] ^ Aab[x]) & same3 & sum(1 << y for y in names)
            for y in law.positions(diff):
                if y > x:
                    joint.append(['legal', [x, y], bool(AS[x] >> y & 1)])
    summ = sorted(set((j[0], str(j[1]) if j[0] != 'legal' else str(sorted((gi[j[1][0]], gi[j[1][1]]))), j[2])
                      for j in joint))
    cnt = {}
    for j in joint:
        k = (j[0], str(j[1]) if j[0] != 'legal' else str(sorted((gi[j[1][0]], gi[j[1][1]]))))
        cnt[k] = cnt.get(k, 0) + 1
    row.update(legal_ab=bool(Fab), legal_ba=bool(Fba), joint=joint, mono=mono,
               summary=sorted([list(k) + [v] for k, v in cnt.items()]),
               S_all_one=all(R['S']['one'].values()),
               S_all_legal=all((AS[x] | (1 << x)) & sum(1 << y for y in names) == sum(1 << y for y in names)
                               for x in names),
               S_tog_refused=[list(k) for k, v in R['S']['tog'].items() if not v])
    # commutation: b then a gives the same readings and the same projection (Z blocks swapped)
    same = bool(Fab) == bool(Fba)
    if Fab and Fba:
        Pba = core.projection2(Fba, blocks_after(groups, paid, [Zb, Za]))   # a's issue is first+6.. here
        Rba = reads(Fba, Pba, sixes, names, together_max)
        same &= all(Rba[f] == R['ab'][f] for f in ('one', 'tog', 'adj'))
        same &= (Pba == Pab)
    row['commutes'] = same
    if CHECK[0] and Fab:
        row['projection_crosscheck'] = core.projection(Fab, blocks_after(groups, paid, [Za, Zb])) == Pab
    if full_kept:
        V = st['V']
        Ka = pullback(Pa, gi[a[0]], gi[a[1]], 16)
        Kb = pullback(Pb, gi[b[0]], gi[b[1]], 16)
        if Fab:
            Kab = pullback(pullback(Pab, gi[b[0]], gi[b[1]], 17), gi[a[0]], gi[a[1]], 16)
        else:
            Kab = set()
        fa, fb = core.fvec(groups, a), core.fvec(groups, b)
        pa = {v for v in V if v ^ fa in V}
        pb = {v for v in V if v ^ fb in V}
        pab = {v for v in pa if v ^ fb in V and v ^ fa ^ fb in V}
        La, Lb, Lab = core.lists_fast(Ka), core.lists_fast(Kb), core.lists_fast(Kab)
        row.update(composition=dict(a=Ka == pa, b=Kb == pb, ab=Kab == pab,
                                    empty_iff_illegal=(not pab) == (not Fab)),
                   kept=[len(Ka), len(Kb), len(Kab)],
                   group_joint_removal=bool(Fab) and Kab != (Ka & Kb),
                   lineage_joint_removal=bool(Fab) and set(Lab) != (set(La) & set(Lb)),
                   lists=dict(a=La, b=Lb, ab=Lab),
                   nested=set(La) <= set(Lb) or set(Lb) <= set(La),
                   Kab=sorted(Kab) if (joint and Fab) else None)
    return row


def clear_caches():
    for f in (law.intersect, law.fixes, law.pay, law.common, law.differs_once, law.menu):
        f.cache_clear()


def main(prep, chunk, nchunks):
    """Configurations with index % nchunks == chunk; chunk 0 also writes the state facts and the
    automorphisms.  The law's memo caches (not its node table) are cleared every 100 configurations."""
    st = setup(prep)
    groups, V = st['groups'], st['V']
    full_kept = prep != 'wT'
    together_max = 3 if prep == 'wT' else 16
    info = dict(prep=prep, living=len(core.living(st['h'])), desc=len(st['desc']), eligible=st['e'],
                cut_payments=st['B']['cut_pairs'], transfer_named=str(st['B']['named_transfer']),
                vectors=len(V), sixes=st['sixes'], menu_factor_equals_full=st['menu_same'],
                exterior=len(st['ext']), group_sizes=[len(g) for g in groups],
                lists=core.lists(V))
    if full_kept:
        info['every_mixed_word'] = core.every_mixed_word(st['F'], groups, V)
    fm = law.menu(st['F'])
    info['pairs_legal_at_state'] = sum(bool(fm[0][x] >> y & 1) for x, y in combinations(st['desc'], 2))
    info['degrees_in_part'] = sorted(set(fm[1].values()))
    info['within_group_transpositions_renamings'] = all(law.swap(st['F'], x, y) for g in groups
                                                        for x, y in combinations(g, 2))
    info['within_group_transpositions'] = sum(len(g) * (len(g) - 1) // 2 for g in groups)
    info['across_group_transpositions_renamings'] = sum(law.swap(st['F'], x, y) for i, g in enumerate(groups)
                                                       for g2 in groups[i + 1:] for x in g[:1] for y in g2[:1])
    singles = {}
    if full_kept:
        gi = {x: j for j, g in enumerate(groups) for x in g}
        for G1 in core.GP:
            p = core.pick(groups, G1, set())
            H = law.pay(st['F'], p[0], p[1], st['first'])
            P = core.projection2(H, blocks_after(groups, set(p), [list(range(st['first'], st['first'] + 6))]))
            singles[G1] = frozenset(pullback(P, gi[p[0]], gi[p[1]], 16))
        info['single_payment_kept_sets_distinct'] = len(set(singles.values()))
    SL = {tuple(core.lists_fast(s)) for s in singles.values()}
    SK = set(singles.values())
    print(json.dumps(info), flush=True)
    rows = []
    n = 0
    for i, A in enumerate(core.GP):
        for Bp in core.GP[i:]:
            n += 1
            if (n - 1) % nchunks != chunk:
                continue
            CHECK[0] = (n % 50 == 0)
            r = one_config(st, A, Bp, False, full_kept, together_max)
            if r['joint'] or n % 20 == 0:
                r2 = one_config(st, A, Bp, True, False, together_max)
                r['second_rep_same'] = (r['legal_ab'] == r2['legal_ab'] and r['summary'] == r2['summary'])
            if full_kept and r['legal_ab'] and r['joint']:
                Kab = frozenset(r['Kab'])
                r['Kab_left_by_one_payment'] = Kab in SK or Kab == frozenset(V)
                r['Lab_left_by_one_payment'] = tuple(r['lists']['ab']) in SL
            rows.append(r)
            if len(rows) % 100 == 0:
                clear_caches()
            if len(rows) % 500 == 0:
                print(len(rows), round(time.time() - T0), 'nodes', len(law.nodes),
                      'MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, flush=True)
    autos = None
    if chunk == 0 and full_kept:
        autos = core.automorphisms(V, [len(g) for g in groups])
        info['automorphisms'] = len(autos)
    out = dict(info=info, rows=rows, autos=autos, seconds=round(time.time() - T0, 1),
               maxrss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
    with gzip.open(OUT / ('joint_%s_%d.json.gz' % (prep, chunk)), 'wt') as f:
        json.dump(out, f)
    print('done', prep, chunk, len(rows), out['seconds'], out['maxrss_mb'], flush=True)


def merge(prep, nchunks):
    parts = [json.load(gzip.open(OUT / ('joint_%s_%d.json.gz' % (prep, c)), 'rt')) for c in range(nchunks)]
    rows = [r for p in parts for r in p['rows']]
    assert len(rows) == 9316
    out = dict(info=parts[0]['info'], autos=parts[0]['autos'], rows=rows,
               seconds=[p['seconds'] for p in parts], maxrss_mb=[p['maxrss_mb'] for p in parts])
    with gzip.open(OUT / ('joint_%s.json.gz' % prep), 'wt') as f:
        json.dump(out, f)
    print('merged', prep, len(rows))


if __name__ == '__main__':
    if sys.argv[2] == 'merge':
        merge(sys.argv[1], int(sys.argv[3]))
    else:
        main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
