"""DRAWN-COMBINE-20261218-001: every pair of drawn classes, exactly, with the law's engine.

Run from the repository root, each phase in its own process under
    systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B <this file> <phase> <prep> [I N]
Preparations (PREP):
  S      the state just after the across transfer (DRAWN-CHOICE's state; six lists)
  wT     the same with the transfer made with the within copy (scaffold test; readings only)
  seven  the seed paid in four doubles, then the across transfer (seven lists: even less 1111)
  odd    the opening's five payments, then the across transfer (all eight odd lists)
Phases:
  setup P            renamings, transpositions, the every-mixed-word check, the classes -> out/setup_P.json
  run P I N          the I-th of N chunks of class representatives                  -> out/run_P_I.json
  merge P            merge the chunks, joint effects, checks                         -> out/search_P.json
  readers P          the actual payments on every joint effect at all four states    -> out/readers_P.json
  chance P           exact chance, under the frozen weighting, that the first two
                     free draws make a configuration with a joint effect            -> out/chance_P.json
  control P          a second representative of every class                          -> out/control_P.json
  parts S            one payment in the 88-part and one in an exterior part          -> out/parts_S.json

Definitions are in preregistration.md.  Nothing here imports FOUR-RECEIVERS code: state.py and
words.py are copies (state.py from DRAWN-CHOICE-20261218-001/bench, sha256 7940cba2...1525;
words.py byte for byte from COMBINE-AGAIN-20261215-001, sha256 d17e5805...3bde).
"""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import state as S  # noqa: E402
import model  # noqa: E402
import seven  # noqa: E402

law = S.law
OUT = HERE / 'out'
SMOKE = False   # set only by a smoke test of the code paths (outputs discarded unread)
T0 = time.time()
LISTS = dict(S='six', wT=None, seven='seven', odd='odd')


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=1, sort_keys=True))


def load(name):
    return json.loads((OUT / name).read_text())


# ---------------------------------------------------------------- the state and its classes

def base(prep):
    if prep in ('S', 'wT'):
        st = S.state_at_the_choice(1, within=(prep == 'wT'))
    elif prep == 'seven':
        st = seven.build(seven.doubles_plan)
    elif prep == 'odd':
        st = seven.build(seven.odd_plan)
    else:
        raise ValueError(prep)
    h, k = st['h'], st['k']
    cp = st['copies']
    groups = [list(g) for X in S.ISSUES for g in cp[X]['groups']]
    gi = {x: n for n, g in enumerate(groups) for x in g}
    sixes = [n for n, g in enumerate(groups)
             if len(g) == 6 and len({law.issue(x) for x in g}) == 1 and g == list(range(g[0], g[0] + 6))]
    return dict(prep=prep, h=h, k=k, groups=groups, gi=gi, sixes=sixes, names=sorted(gi),
                within=(prep == 'wT'), full=(prep != 'wT'), lists=LISTS[prep])


def vectors(B):
    return {sum(bit << j for j, bit in enumerate(v)) for v in S.parity_projection(B['h'], B['groups'])}


def group_automorphisms(pv, sizes):
    """Copied from DRAWN-CHOICE-20261218-001/bench/check_claims.py (sha256 1f272d8e...a5): every
    permutation phi of the groups with equal sizes that maps the set of parity vectors onto itself."""
    n = len(sizes)
    vecs = list(pv)
    autos = []

    def proj(gs):
        return {tuple(v[g] for g in gs) for v in vecs}

    def rec(phi):
        m = len(phi)
        if m == n:
            if {tuple(v[phi.index(t)] for t in range(n)) for v in vecs} == pv:
                autos.append(tuple(phi))
            return
        for t in range(n):
            if t in phi or sizes[t] != sizes[m]:
                continue
            cand = phi + [t]
            if proj(list(range(m + 1))) == proj(cand):
                rec(cand)
    rec([])
    for phi in autos:
        img_ = set()
        for v in vecs:
            w = [0] * n
            for g in range(n):
                w[phi[g]] = v[g]
            img_.add(tuple(w))
        assert img_ == pv
    return autos


def lineage_exchanges():
    """U<->P and Q<->R on whole lineages (renamings by Lemma 3 and the symmetry of the six lists)."""
    out = []
    for up in (0, 1):
        for qr in (0, 1):
            perm = [0, 1, 2, 3]
            if up:
                perm[0], perm[1] = 1, 0
            if qr:
                perm[2], perm[3] = 3, 2
            out.append(tuple(4 * perm[g // 4] + g % 4 for g in range(16)))
    return out


GP = [(g, h) for g in range(16) for h in range(16) if g <= h]


def img(phi, G):
    return tuple(sorted((phi[G[0]], phi[G[1]])))


def canon(phi_list, Ga, Gb):
    return min(tuple(sorted((img(p, Ga), img(p, Gb)))) for p in phi_list)


def classes(phi_list):
    reps = {}
    for i, A in enumerate(GP):
        for B in GP[i:]:
            reps.setdefault(canon(phi_list, A, B), []).append((A, B))
    return reps


def choose(groups, G, used, high=False):
    g, h = G
    pool = lambda n: [x for x in (reversed(groups[n]) if high else groups[n]) if x not in used]
    if g == h:
        return tuple(sorted(pool(g)[:2]))
    return tuple(sorted((pool(g)[0], pool(h)[0])))


def mixed(n, b):
    return 2 ** (n - 1) - (b == 0) - (n % 2 == b)


def every_mixed_word(B, pv):
    """Is the table on the descendants every mixed word of its group-parity vectors (at one exterior)?"""
    h = B['h']
    fr = S.frontier(h, set(B['names']))
    assert len(fr) == 1, 'the descendants are not a separate factor'
    ext = S.count_words(next(iter(fr)))
    tot = S.count_words(h)
    assert tot % ext == 0
    want = 0
    for v in pv:
        p = 1
        for g, bit in zip(B['groups'], v):
            p *= mixed(len(g), bit)
        want += p
    return tot // ext == want, tot // ext, want


def setup(prep):
    B = base(prep)
    h = B['h']
    pv = S.parity_projection(h, B['groups'])
    form = every_mixed_word(B, pv)
    swaps = [law.swap(h, x, y) for g in B['groups'] for x, y in combinations(g, 2)]
    adj, deg, e, _ = law.menu(h)
    if form[0]:
        autos = group_automorphisms(pv, [len(g) for g in B['groups']])
        how = 'every permutation of the groups keeping sizes and the parity vectors (the table is every mixed word of them)'
    else:
        autos = lineage_exchanges()
        how = 'the lineage exchanges U<->P and Q<->R only (proof: Lemma 3, one factor per issue, the lists symmetric)'
        # necessary checks on the exchanges: parity vectors and degrees carried onto themselves
        for p in autos:
            imgs = {tuple(v[p.index(t)] for t in range(16)) for v in pv}
            assert imgs == pv, 'an exchange does not keep the parity vectors'
            for g in range(16):
                assert {deg[x] for x in B['groups'][g]} == {deg[x] for x in B['groups'][p[g]]}
    reps = classes(autos)
    out = dict(prep=prep, living=len(law.labels(h)), next_birth=B['k'], parity_vectors=len(pv),
               every_mixed_word=form[0], missing_words_on_descendants=form[1], every_mixed_count=form[2],
               renamings=len(autos), renamings_how=how, autos=autos, sixes=B['sixes'], groups=B['groups'],
               transpositions_inside_groups_preserve=all(swaps), inside_pairs=len(swaps),
               descendants_eligible=all(deg[x] > 0 for x in B['names']),
               configurations=sum(len(v) for v in reps.values()), classes=len(reps),
               class_list=[[list(map(list, c)), len(v)] for c, v in sorted(reps.items())],
               seconds=round(time.time() - T0, 1))
    dump(OUT / ('setup_%s.json' % prep), out)
    print({k: v for k, v in out.items() if k not in ('autos', 'class_list', 'groups')})


# ---------------------------------------------------------------- readings at one state

def projection(H, sets):
    return S.parity_projection(H, sets) if H else set()


def readings(H, B, sixes, names, largest=None):
    """The paid readings on the items common to the four states: the reader verdict on each intact
    six, the verdict of readers in turn on each set of them (sets of at most `largest` sixes, all
    sets when None), and the legality of every single payment of two common names."""
    pv = projection(H, [B['groups'][s] for s in sixes])
    six = {str(s): any(v[i] for v in pv) for i, s in enumerate(sixes)}
    together = {}
    for n in range(2, (largest or len(sixes)) + 1):
        for T in combinations(range(len(sixes)), n):
            together['+'.join(str(sixes[i]) for i in T)] = any(all(v[i] for i in T) for v in pv)
    illegal = []
    if H:
        adj = law.menu(H)[0]
        for x, y in combinations(names, 2):
            if not (adj[x] >> y & 1):
                illegal.append((x, y))
    return dict(six=six, together=together, illegal=illegal, vectors=len(pv))


def kept(H, B, payments, first):
    """Pull every missing word of H back through the payments (last first) to the 16 groups of the
    preparation's state; returns the set of parity vectors kept (as 16-bit integers)."""
    if not H:
        return set()
    removed = {x for p in payments for x in p}
    gs = [[x for x in g if x not in removed] for g in B['groups']]
    zs = [list(range(first + 6 * t, first + 6 * t + 6)) for t in range(len(payments))]
    pv = S.parity_projection(H, gs + zs)
    cur = {sum(bit << i for i, bit in enumerate(v)) for v in pv}
    for t in reversed(range(len(payments))):
        x, y = payments[t]
        gx, gy = B['gi'][x], B['gi'][y]
        zbit = 16 + t
        nxt = set()
        for v in cur:
            zeta = v >> zbit & 1
            for px in (0, 1):
                py = px ^ 1 ^ zeta
                w = v & ~(1 << zbit)
                w ^= px << gx
                w ^= py << gy
                nxt.add(w)
        cur = nxt
    return cur


def lin(vs):
    return sorted({''.join(str((bin(v >> (4 * i) & 15).count('1')) % 2) for i in range(4)) for v in vs})


def parts_desc(H, desc):
    if not H:
        return []
    return sorted((len(p) for p in S.parts(H) if p & desc), reverse=True)


def fvec16(B, p):
    x, y = p
    return (1 << B['gi'][x]) ^ (1 << B['gi'][y])


def singles(V):
    """The kept set of every single payment, by the composition formula (checked on every class)."""
    return {frozenset(v for v in V if v ^ ((1 << g) ^ (1 << h)) in V) for g, h in GP}


def reader(H, nextname, six):
    z = law.solo(H, nextname, six[0])
    return dict(pays=z['named'] != '0', named=z['named'],
                refused_at=next((n + 1 for n, r in enumerate(z['steps']) if r['named'] == '0'), None))


def one_config(B, V, Ga, Gb, high=False, phi=None, full=True, ones=None):
    h, k = B['h'], B['k']
    groups = B['groups']
    if phi is not None:
        Ga, Gb = img(phi, Ga), img(phi, Gb)
    a = choose(groups, Ga, set(), high)
    b = choose(groups, Gb, set(a), high)
    first = S.first_name(k)
    ha, ra = law.step(h, a, first)
    hb, rb = law.step(h, b, first)
    hab, rab = law.step(ha, b, first + 6) if ha else (0, None)
    hba, rba = law.step(hb, a, first + 6) if hb else (0, None)
    paid = set(a) | set(b)
    sixes = [s for s in B['sixes'] if not (set(groups[s]) & paid)]
    names = [x for x in B['names'] if x not in paid]
    largest = 3 if B['within'] else None
    R = {lab: readings(H, B, sixes, names, largest) for lab, H in (('S', h), ('a', ha), ('b', hb), ('ab', hab))}
    out = dict(Ga=list(Ga), Gb=list(Gb), a=list(a), b=list(b), legal_a=bool(ha), legal_b=bool(hb),
               legal_ab=bool(hab), legal_ba=bool(hba), price_a=ra['named'], price_b=rb['named'],
               price_b_after_a=rab['named'] if rab else '0', price_a_after_b=rba['named'] if rba else '0',
               sixes=sixes)
    # joint effects and monotonicity
    jt, mono_bad = [], []
    for fam in ('six', 'together'):
        for key in R['S'][fam]:
            vS, va, vb, vab = (R[t][fam][key] for t in ('S', 'a', 'b', 'ab'))
            if not (vS >= va and vS >= vb and (not hab or (va >= vab and vb >= vab))):
                mono_bad.append([fam, key, vS, va, vb, vab])
            if hab and va == vS and vb == vS and vab != vS:
                jt.append([fam, key, vS, va, vb, vab])
    ill = {t: set(map(tuple, R[t]['illegal'])) for t in R}
    for p in sorted(ill['ab'] - ill['a'] - ill['b'] - ill['S']) if hab else []:
        jt.append(['pay', '%d-%d' % p, True, True, True, False])
    for t in ('a', 'b', 'ab'):
        if not ill['S'] <= ill[t] and R[t]['vectors']:
            mono_bad.append(['pay', t, 'a payment illegal before became legal'])
    if hab and not (ill['a'] <= ill['ab'] and ill['b'] <= ill['ab']):
        mono_bad.append(['pay', 'ab', 'a payment illegal after one payment became legal after both'])
    out['joint'] = jt
    out['monotone_violations'] = mono_bad
    out['readers'] = {t: R[t]['six'] for t in R}
    out['readers_S_all_pay'] = all(R['S']['six'].values()) and not ill['S']
    out['together_refused'] = {t: sorted(k2 for k2, v in R[t]['together'].items() if not v) for t in R}
    out['illegal_counts'] = {t: len(ill[t]) for t in ill}
    out['joint_pay_group_pairs'] = sorted({tuple(sorted((B['gi'][int(j[1].split('-')[0])],
                                                          B['gi'][int(j[1].split('-')[1])])))
                                           for j in jt if j[0] == 'pay'})
    if not full:
        return out
    # the actual four-payment reader on every common six after both payments
    if hab:
        out['paid_ab'] = {str(s): reader(hab, first + 12, groups[s])['pays'] for s in sixes}
        out['paid_ab_agrees'] = all(out['paid_ab'][str(s)] == R['ab']['six'][str(s)] for s in sixes)
    # commutation: b then a gives the same readings on the common items
    Rba = readings(hba, B, sixes, names, largest)
    out['commutes'] = (bool(hab) == bool(hba) and Rba['six'] == R['ab']['six']
                       and Rba['together'] == R['ab']['together'] and set(map(tuple, Rba['illegal'])) == ill['ab'])
    if hab and hba:
        za, zb = list(range(first, first + 6)), list(range(first + 6, first + 12))
        p1 = projection(hab, [groups[s] for s in sixes] + [za, zb])
        p2 = projection(hba, [groups[s] for s in sixes] + [zb, za])
        out['commutes'] = out['commutes'] and p1 == p2
    # the composition and the lists
    fa, fb = fvec16(B, a), fvec16(B, b)
    Ka, Kb = kept(ha, B, [a], first), kept(hb, B, [b], first)
    Kab = kept(hab, B, [a, b], first)
    pred_a = {v for v in V if v ^ fa in V}
    pred_b = {v for v in V if v ^ fb in V}
    pred_ab = {v for v in pred_a if v ^ fb in V and v ^ fa ^ fb in V}
    out['composition'] = dict(a=Ka == pred_a, b=Kb == pred_b, ab=Kab == pred_ab,
                              legal_ab_iff_nonempty=bool(hab) == bool(pred_ab), kept=[len(Ka), len(Kb), len(Kab)])
    out['group_joint_removal'] = bool(hab) and Kab != (Ka & Kb)
    La, Lb, Lab = lin(Ka), lin(Kb), lin(Kab)
    out['lists'] = dict(a=La, b=Lb, ab=Lab)
    out['lineage_joint_removal'] = bool(hab) and set(Lab) != (set(La) & set(Lb))
    if hab and ones is not None:
        out['table_after_both_left_by_one_payment'] = frozenset(Kab) in ones
        out['lists_after_both_left_by_one_payment'] = tuple(Lab) in {tuple(lin(s)) for s in ones}
    gi = B['gi']
    desc = set(B['names']) | set(range(first, first + 12))
    out['parts'] = {t: parts_desc(H, desc) for t, H in (('a', ha), ('b', hb), ('ab', hab))}
    # the issue-level model, scored on every reading
    pairs_groups = sorted({tuple(sorted((gi[x], gi[y]))) for x, y in combinations(names, 2)})
    pred = model.predict(model.LISTS[B['lists']], Ga, Gb, sixes, pairs_groups)
    agree = True
    for t in ('S', 'a', 'b', 'ab'):
        if t == 'ab' and not hab:
            continue
        for s in sixes:
            agree &= pred[t]['six %d' % s] == R[t]['six'][str(s)]
        for key, v in R[t]['together'].items():
            agree &= pred[t]['together ' + key] == v
        for x, y in combinations(names, 2):
            g1, g2 = sorted((gi[x], gi[y]))
            agree &= pred[t]['pair %d-%d' % (g1, g2)] == ((x, y) not in ill[t])
    out['model_agrees'] = bool(agree) and pred['legal_ab'] == bool(hab)
    out['model_joint'] = model.joint(pred)
    out['_kept'] = (Ka, Kb, Kab)
    return out


def perm_bits(phi, v):
    return sum(((v >> g) & 1) << phi[g] for g in range(16))


def crossing(G):
    return G[0] // 4 != G[1] // 4


def member_checks(r, autos, Ga, Gb):
    """The advisor's lineage claim on every member of the class whose two payments both cross
    lineages of origin (origin is a fact of the record, not of the table, so members of one class
    can differ in it).  Kept vectors are carried by the renaming; the lists are recomputed."""
    Ka, Kb, Kab = r.pop('_kept')
    seen = {}
    for p in autos:
        A2, B2 = img(p, Ga), img(p, Gb)
        m = tuple(sorted((A2, B2)))
        if m not in seen:
            seen[m] = (p, A2, B2)
    cross, indep, nested, removal = 0, True, True, 0
    for m, (p, A2, B2) in seen.items():
        if not (crossing(A2) and crossing(B2)):
            continue
        cross += 1
        if not r['legal_ab']:
            continue
        La = set(lin({perm_bits(p, v) for v in Ka}))
        Lb = set(lin({perm_bits(p, v) for v in Kb}))
        Lab = set(lin({perm_bits(p, v) for v in Kab}))
        if Lab != (La & Lb):
            indep = False
            removal += 1
        if not (La <= Lb or Lb <= La):
            nested = False
    r['members'] = len(seen)
    r['crossing_members'] = cross
    r['crossing_members_lineage_independent_or_illegal'] = indep
    r['crossing_members_lists_nested_or_illegal'] = nested
    r['crossing_members_lineage_joint_removal'] = removal


def run(prep, i, n):
    B = base(prep)
    st = load('setup_%s.json' % prep)
    V = vectors(B) if B['full'] else None
    ones = singles(V) if B['full'] else None
    autos = [tuple(p) for p in st['autos']]
    rows = []
    for c, (cfg, size) in enumerate(st['class_list']):
        if c % n != i:
            continue
        Ga, Gb = tuple(cfg[0]), tuple(cfg[1])
        r = one_config(B, V, Ga, Gb, full=B['full'], ones=ones)
        if B['full']:
            member_checks(r, autos, Ga, Gb)
        r['class'] = c
        r['class_size'] = size
        rows.append(r)
    dump(OUT / ('run_%s_%d.json' % (prep, i)),
         dict(rows=rows, seconds=round(time.time() - T0, 1),
              peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, nodes=len(law.nodes)))
    print('prep', prep, 'chunk', i, 'of', n, len(rows), 'classes', round(time.time() - T0, 1), 's')


def merge(prep):
    rows = []
    for p in sorted(OUT.glob('run_%s_*.json' % prep)):
        rows += json.loads(p.read_text())['rows']
    rows.sort(key=lambda r: r['class'])
    st = load('setup_%s.json' % prep)
    assert len(rows) == st['classes'] or SMOKE, 'missing chunks'
    J = [r for r in rows if r['joint']]
    summ = dict(prep=prep, classes=len(rows), configurations=sum(r['class_size'] for r in rows),
                second_legal=sum(r['legal_ab'] for r in rows),
                second_illegal=sum(not r['legal_ab'] for r in rows),
                every_reading_pays_before=all(r['readers_S_all_pay'] for r in rows),
                classes_with_joint=len(J), configurations_with_joint=sum(r['class_size'] for r in J),
                classes_with_joint_reader=sum(any(j[0] == 'six' for j in r['joint']) for r in rows),
                classes_with_joint_together=sum(any(j[0] == 'together' for j in r['joint']) for r in rows),
                classes_with_joint_pay=sum(any(j[0] == 'pay' for j in r['joint']) for r in rows),
                monotone_violations=sum(bool(r['monotone_violations']) for r in rows))
    if prep != 'wT':
        cross = [r for r in rows if r['crossing_members']]
        summ.update(
            composition_holds=all(all(v for k2, v in r['composition'].items() if k2 != 'kept') for r in rows),
            commutes=all(r['commutes'] for r in rows),
            paid_readers_after_both=sum(len(r.get('paid_ab', {})) for r in rows),
            paid_readers_after_both_agree=all(r.get('paid_ab_agrees', True) for r in rows),
            model_agrees=all(r['model_agrees'] for r in rows),
            model_joint_equals_engine=all(bool(r['model_joint']) == bool(r['joint']) for r in rows),
            members_equal_class_sizes=all(r['members'] == r['class_size'] for r in rows),
            classes_with_a_two_crossing_member=len(cross),
            two_crossing_members=sum(r['crossing_members'] for r in rows),
            classes_with_a_two_crossing_member_and_joint=sum(bool(r['joint']) for r in cross),
            two_crossing_members_lineage_independent_or_illegal=all(
                r['crossing_members_lineage_independent_or_illegal'] for r in cross),
            two_crossing_members_lists_nested_or_illegal=all(r['crossing_members_lists_nested_or_illegal'] for r in cross),
            two_crossing_members_lineage_joint_removal=sum(r['crossing_members_lineage_joint_removal'] for r in rows),
            lineage_joint_removal_classes=sum(r['lineage_joint_removal'] for r in rows),
            group_joint_removal_classes=sum(r['group_joint_removal'] for r in rows),
            joint_classes_with_group_joint_removal=sum(r['group_joint_removal'] for r in J),
            joint_classes_whose_table_after_both_one_payment_leaves=sum(
                r.get('table_after_both_left_by_one_payment', False) for r in J),
            joint_classes_whose_lists_after_both_one_payment_leaves=sum(
                r.get('lists_after_both_left_by_one_payment', False) for r in J))
    dump(OUT / ('search_%s.json' % prep), dict(summary=summ, rows=rows))
    print(json.dumps(summ, indent=1))


# ---------------------------------------------------------------- the paid readings on joint effects

def readers_phase(prep):
    B = base(prep)
    h, k, groups = B['h'], B['k'], B['groups']
    res = load('search_%s.json' % prep)['rows']
    first = S.first_name(k)
    out = []
    for r in res:
        if not r['joint']:
            continue
        a, b = tuple(r['a']), tuple(r['b'])
        ha = law.step(h, a, first)[0]
        hb = law.step(h, b, first)[0]
        hab = law.step(ha, b, first + 6)[0]
        states = dict(S=(h, first), a=(ha, first + 6), b=(hb, first + 6), ab=(hab, first + 12))
        births = dict(S=k, a=k + 1, b=k + 1, ab=k + 2)
        row = dict(**{kk: r[kk] for kk in ('class', 'Ga', 'Gb', 'a', 'b')}, readers={}, five={}, pays={},
                   together={}, together_from_the_table_only=0)
        for j in r['joint']:
            if j[0] == 'six':
                six = groups[int(j[1])]
                row['readers'][j[1]] = {t: reader(H, n0, six) for t, (H, n0) in states.items()}
                five = {}
                for t, (H, n0) in states.items():
                    plan = S.Plan(next_birth=births[t])
                    plan.five(six, 'five-payment test')
                    try:
                        ex = S.execute(H, births[t], plan.steps)
                        five[t] = dict(pays=ex['ok'], refused_at=(ex['refused'] or {}).get('at'))
                    except AssertionError as err:
                        five[t] = dict(pays=None, error=str(err))
                row['five'][j[1]] = five
            elif j[0] == 'pay':
                x, y = map(int, j[1].split('-'))
                v = {}
                for t, (H, n0) in states.items():
                    adj = law.menu(H)[0]
                    nxt, rr = law.step(H, (x, y), n0)
                    w = law.witness(H, x, y)
                    assert bool(nxt) == bool(adj[x] >> y & 1) == (w is not None)
                    v[t] = dict(legal=bool(nxt), named=rr['named'])
                row['pays'][j[1]] = v
            else:
                ss = [groups[int(s)] for s in j[1].split('+')]
                if len(ss) > 3:
                    row['together_from_the_table_only'] += 1
                    continue
                v = {}
                for t, (H, n0) in states.items():
                    cur, nn, ok, named = H, n0, True, Q(1)
                    for six in ss:
                        z = law.solo(cur, nn, six[0])
                        named *= Q(z['named'])
                        if z['named'] == '0':
                            ok = False
                            break
                        for m, p in enumerate([(six[0], six[1]), (six[2], six[3]), (six[4], nn), (six[5], nn + 6)]):
                            cur = law.step(cur, p, nn + 6 * m)[0]
                        nn += 24
                    v[t] = dict(pays=ok, named=str(named))
                row['together'][j[1]] = v
        out.append(row)
    pattern = lambda v, key: v['S'][key] and v['a'][key] and v['b'][key] and v['ab'][key] is False
    summ = dict(prep=prep, classes=len(out),
                readers_confirmed=all(pattern(v, 'pays') for row in out for v in row['readers'].values()),
                readers_checked=sum(len(row['readers']) for row in out),
                five_payment_test_agrees=all(pattern(v, 'pays') for row in out for v in row['five'].values()),
                single_payments_confirmed=all(pattern(v, 'legal') for row in out for v in row['pays'].values()),
                single_payments_checked=sum(len(row['pays']) for row in out),
                readers_in_turn_confirmed=all(pattern(v, 'pays') for row in out for v in row['together'].values()),
                readers_in_turn_checked=sum(len(row['together']) for row in out),
                readers_in_turn_from_the_table_only=sum(row['together_from_the_table_only'] for row in out),
                seconds=round(time.time() - T0, 1))
    dump(OUT / ('readers_%s.json' % prep), dict(summary=summ, rows=out))
    print(json.dumps(summ, indent=1))


# ---------------------------------------------------------------- the chance of a joint effect

def chance(prep):
    B = base(prep)
    h, k, groups = B['h'], B['k'], B['groups']
    st = load('setup_%s.json' % prep)
    res = load('search_%s.json' % prep)['rows']
    autos = [tuple(p) for p in st['autos']]
    flag = {canon(autos, tuple(r['Ga']), tuple(r['Gb'])): {j[0] for j in r['joint']} for r in res}
    first = S.first_name(k)
    adj0, deg0, e0, _ = law.menu(h)
    tot = {f: Q(0) for f in ('any', 'six', 'together', 'pay', 'second legal')}
    first_in_part = Q(0)
    missing = 0
    for Ga in GP:
        a = choose(groups, Ga, set())
        g, hh = Ga
        na = len(groups[g]) * len(groups[hh]) if g != hh else len(groups[g]) * (len(groups[g]) - 1) // 2
        pa = (Q(1, deg0[a[0]]) + Q(1, deg0[a[1]])) / e0
        first_in_part += na * pa
        ha = law.step(h, a, first)[0]
        adj, deg, e, _ = law.menu(ha)
        for g0 in groups:
            rest = [x for x in g0 if x not in a]
            assert len({deg[x] for x in rest}) == 1, 'degrees differ inside a group'
        for Gb in GP:
            used = {n: sum(1 for x in a if x in groups[n]) for n in Gb}
            g2, h2 = Gb
            if g2 != h2:
                nb = (len(groups[g2]) - used[g2]) * (len(groups[h2]) - used[h2])
            else:
                m = len(groups[g2]) - used[g2]
                nb = m * (m - 1) // 2
            if nb <= 0:
                continue
            b = choose(groups, Gb, set(a))
            if not (adj[b[0]] >> b[1] & 1):
                continue
            pb = (Q(1, deg[b[0]]) + Q(1, deg[b[1]])) / e
            w = na * pa * nb * pb
            tot['second legal'] += w
            fams = flag.get(canon(autos, Ga, Gb))
            if fams is None:
                missing += 1
                continue
            if fams:
                tot['any'] += w
            for f in ('six', 'together', 'pay'):
                if f in fams:
                    tot[f] += w
    out = dict(prep=prep, first_draw_in_the_descendant_part=str(first_in_part), missing_classes=missing,
               **{'first_two_draws_' + f.replace(' ', '_'): str(v) for f, v in tot.items()},
               decimal={f: float(v) for f, v in tot.items()}, seconds=round(time.time() - T0, 1))
    dump(OUT / ('chance_%s.json' % prep), out)
    print(json.dumps(out, indent=1))


# ---------------------------------------------------------------- controls

def control(prep):
    B = base(prep)
    st = load('setup_%s.json' % prep)
    res = load('search_%s.json' % prep)['rows']
    V = vectors(B)
    autos = [tuple(p) for p in st['autos']]
    target = tuple(4 * [1, 0, 3, 2][g // 4] + [1, 0, 2, 3][g % 4] for g in range(16))
    phi = target if target in autos else max(autos, key=lambda p: (sum(p[g] != g for g in range(16)), p))
    rows = []
    for r in res:
        o = one_config(B, V, tuple(r['Ga']), tuple(r['Gb']), high=True, phi=phi, full=False)
        mapped = sorted([j[0], '+'.join(str(t) for t in sorted(phi[int(s)] for s in j[1].split('+')))]
                        for j in r['joint'] if j[0] != 'pay')
        got = sorted([j[0], j[1]] for j in o['joint'] if j[0] != 'pay')
        pay_img = sorted(tuple(sorted((phi[g1], phi[g2]))) for g1, g2 in r['joint_pay_group_pairs'])
        rows.append(dict(cls=r['class'], a=o['a'], b=o['b'], same_readers=mapped == got,
                         same_pay_classes=sorted(map(tuple, o['joint_pay_group_pairs'])) == pay_img,
                         same_legal=o['legal_ab'] == r['legal_ab']))
    ok = all(x['same_readers'] and x['same_pay_classes'] and x['same_legal'] for x in rows)
    dump(OUT / ('control_%s.json' % prep), dict(prep=prep, renaming=list(phi), all_agree=ok, rows=rows,
                                               seconds=round(time.time() - T0, 1)))
    print('prep', prep, 'second representatives agree:', ok, round(time.time() - T0, 1), 's')


def parts_control():
    """A payment in the 88-part together with one in an exterior part: no reading of the 88-part
    changes (parts never join), one instance per exterior part size and three 88-part payments."""
    B = base('S')
    h, k = B['h'], B['k']
    first = S.first_name(k)
    ext = [p for p in S.parts(h) if not (p & set(B['names']))]
    adj0 = law.menu(h)[0]
    picks = {}
    for p in ext:
        q = sorted(p)
        pair = next((x, y) for x, y in combinations(q, 2) if adj0[x] >> y & 1)
        picks.setdefault(len(p), pair)
    rows = []
    for size, e in sorted(picks.items()):
        for a in [(490, 501), (490, 514), (501, 507)]:
            b = tuple(e)
            ha = law.step(h, a, first)[0]
            hb = law.step(h, b, first)[0]
            hab = law.step(ha, b, first + 6)[0]
            paid = set(a)
            sixes = [s for s in B['sixes'] if not (set(B['groups'][s]) & paid)]
            names = [x for x in B['names'] if x not in paid]
            R0, Rb = readings(h, B, sixes, names), readings(hb, B, sixes, names)
            Ra, Rab = readings(ha, B, sixes, names), readings(hab, B, sixes, names)
            same = lambda X, Y: X['six'] == Y['six'] and X['together'] == Y['together'] and X['illegal'] == Y['illegal']
            rows.append(dict(exterior_part=size, a=a, b=b, legal_b=bool(hb), legal_ab=bool(hab),
                             b_alone_changes_nothing=same(R0, Rb), b_after_a_changes_nothing=same(Ra, Rab)))
    ok = all(r['b_alone_changes_nothing'] and r['b_after_a_changes_nothing'] for r in rows)
    dump(OUT / 'parts_S.json', dict(rows=rows, all_same=ok))
    print('exterior payments change no reading of the 88-part:', ok)


if __name__ == '__main__':
    cmd, prep = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else 'S')
    if cmd == 'setup':
        setup(prep)
    elif cmd == 'run':
        run(prep, int(sys.argv[3]), int(sys.argv[4]))
    elif cmd == 'merge':
        merge(prep)
    elif cmd == 'readers':
        readers_phase(prep)
    elif cmd == 'chance':
        chance(prep)
    elif cmd == 'control':
        control(prep)
    elif cmd == 'parts':
        parts_control()
    else:
        raise SystemExit('unknown phase')
