"""Independent referee: rebuild the 70-payment preparation from the seed, both
collection arms, both readers in all six orders, and every price.

Input read from the record: only the list of 70 paid pairs and the issued
names of research/KEEP-THE-BLOCK-20261215-001/paired/physical.json, plus its
stated global prices, which are compared with the prices computed here.

Usage: python -B prep70.py [--pilot]
"""
import sys, json, time
from fractions import Fraction as Q
from itertools import permutations
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw

ROOT = __file__.rsplit('/research/', 1)[0]
REC = ROOT + '/research/KEEP-THE-BLOCK-20261215-001/paired/physical.json'

E6 = (393, 394, 395, 396, 397, 398)
O6 = (62, 200, 212, 218, 242, 248)


def family_names(state, roots):
    """Living descendants of the names in roots (roots themselves included)."""
    fam = set(roots)
    for b in sorted(state.births):
        info = state.births[b]
        if info['payers'] and (info['payers'][0] in fam or info['payers'][1] in fam):
            fam.update(info['names'])
    live = set(state.living())
    return sorted(fam & live), fam


def survivors_of_birth(state, b):
    return [x for x in state.births[b]['names'] if x in state.loc()]


def multiplicity(state, i, j):
    """Named pairs with the same birth origins as (i, j)."""
    bi, bj = state.birth_of(i), state.birth_of(j)
    si, sj = survivors_of_birth(state, bi), survivors_of_birth(state, bj)
    if bi == bj:
        return len(si) * (len(si) - 1) // 2
    return len(si) * len(sj)


def origin_price(state, i, j):
    """Probability of the origin event (births of i, j) under the global draw:
    the sum of the named prices of every pair with those births."""
    bi, bj = state.birth_of(i), state.birth_of(j)
    si, sj = survivors_of_birth(state, bi), survivors_of_birth(state, bj)
    tot = Q(0)
    if bi == bj:
        for a in range(len(si)):
            for b in range(a + 1, len(si)):
                tot += state.price(si[a], si[b])
    else:
        for a in si:
            for b in sj:
                tot += state.price(a, b)
    return tot


def sizes(state):
    return sorted(len(c) for c in state.components())


def step_row(state, i, j, roots, pooled=None):
    fam, _ = family_names(state, roots)
    deg = state.menu()[0]
    e = state.eligible()
    fam_elig = sum(1 for x in fam if deg[x] > 0)
    g = state.price(i, j)
    loc = (Q(1, fam_elig) * (Q(1, deg[i]) + Q(1, deg[j]))) if g else Q(0)
    comp = next(c for c in state.components() if i in c)
    famparts = sorted(len(c) for c in state.components() if c[0] in fam)
    row = dict(pair=[i, j], N=len(state.living()), eligible=e, family=len(fam),
               family_eligible=fam_elig, degrees=[deg[i], deg[j]],
               part_of_i=len(comp), same_part=(j in comp),
               family_parts=famparts,
               global_named=str(g), local_named=str(loc),
               mult=multiplicity(state, i, j),
               global_origin=str(origin_price(state, i, j)))
    row['local_origin'] = str(loc * row['mult'])
    # check the closed forms 2/[N(c-1)] and 2/[(6+4j)(c-1)]
    if g:
        c = len(comp)
        row['closed_global_ok'] = (g == Q(2, len(state.living()) * (c - 1)))
        row['closed_local_ok'] = (loc == Q(2, len(fam) * (c - 1)))
    return row


def prod(xs):
    p = Q(1)
    for x in xs:
        p *= Q(x)
    return p


def rebuild(pilot):
    rec = json.load(open(REC))
    s = wlaw.State.seed()
    rows = []
    for r in rec['all_prices'][: (31 if pilot else 70)]:
        i, j = r['paid']
        assert s.nxt == r['new'][0]
        g = s.price(i, j)
        assert g > 0, ('refused', r)
        rows.append(dict(rank=r['rank'], pair=[i, j], ours=str(g), record=r['global_price'],
                         agree=(g == Q(r['global_price'])),
                         eligible=s.eligible(), N=len(s.living())))
        s = s.pay(i, j)
        assert s is not None
    return s, rows, rec


def sign_table(state, issue_firsts):
    """Classes of the three issues in the factor holding them (must be one factor
    with exactly those three cells)."""
    F = state.factor_of(issue_firsts[0])
    cells = [c for c in F.cells]
    births = [state.birth_of(x) for x in issue_firsts]
    assert sorted(b for b, _ in cells) == sorted(births), 'part is not exactly the issues'
    order = [next(k for k, c in enumerate(cells) if c[0] == b) for b in births]
    signs = sorted(''.join(str(t[k] - 2) if t[k] >= 2 else 'C' for k in order) for t in F.T)
    return signs


def arm(s70, which, order, cross_check=True):
    six = E6 if which == 'E' else O6
    collect = [(six[0], six[1]), (six[2], six[3]), (six[4], six[5])]
    s = s70
    rows = []
    for (i, j) in collect:
        rows.append(step_row(s, i, j, six))
        s = s.pay(i, j)
        assert s is not None
    issues = [429, 435, 441]
    # the receivers: one factor of exactly three intact cells?
    F = s.factor_of(429)
    signs = sign_table(s, issues)
    receivers = dict(factor_cells=[(b, list(n)) for b, n in F.cells], signs=signs,
                     part_sizes=sizes(s), N=len(s.living()))
    cut300 = s
    u1, u2, u3 = (issues[k] for k in order)
    nxt = s.nxt
    reader1 = [(u1, u1 + 1), (u1 + 2, u1 + 3), (u1 + 4, nxt), (u1 + 5, nxt + 6)]
    nxt2 = nxt + 24
    reader2 = [(u2, u2 + 1), (u2 + 2, u2 + 3), (u2 + 4, nxt2), (u2 + 5, nxt2 + 6)]
    menus = []
    after_first = None
    cross = None
    for k, (i, j) in enumerate(reader1 + reader2):
        menus.append(sizes(s))
        if k == 4:
            after_first = s
            # the optional earlier cross between the two other issues
            if cross_check:
                cr = step_row(s, u2, u3, six)
                cr['named_pairs'] = 36
                cr['local_origin_total'] = str(Q(cr['local_named']) * 36)
                cr['global_origin_total'] = str(Q(cr['global_named']) * 36)
                cross = cr
            two = None
            # two-issue part after the first reader
            F2 = s.factor_of(u2)
            two = dict(cells=[(b, len(n)) for b, n in F2.cells],
                       T=sorted(''.join(map(str, t)) for t in F2.T))
        row = step_row(s, i, j, six)
        rows.append(row)
        s2 = s.pay(i, j)
        if s2 is None:
            row['refused'] = True
            row['alive'] = [i in s.loc(), j in s.loc()]
            break
        s = s2
    return dict(rows=rows, receivers=receivers, menus=menus, cross=cross,
                two_issue_after_first=two), cut300, after_first


def summarize(rows, upto=None):
    rs = rows[:upto] if upto else rows
    return dict(local_named=str(prod(r['local_named'] for r in rs)),
                local_origin=str(prod(r['local_origin'] for r in rs)),
                global_named=str(prod(r['global_named'] for r in rs)),
                global_origin=str(prod(r['global_origin'] for r in rs)),
                pooled_local=str(prod(r['local_named'] for r in rs) *
                                 prod(([15, 6, 1] + [r['mult'] for r in rs[3:]])[:len(rs)])))


def main(pilot):
    t0 = time.time()
    s70, rows70, rec = rebuild(pilot)
    out = dict(prep=dict(all_agree=all(r['agree'] for r in rows70), steps=len(rows70),
                         disagreements=[r for r in rows70 if not r['agree']]))
    if pilot:
        out['seconds'] = round(time.time() - t0, 2)
        return out
    out['prep']['eligible_always_N'] = all(r['eligible'] == r['N'] for r in rows70)
    out['prep']['part_sizes_288'] = sizes(s70)
    out['prep']['record_parts'] = rec['parts']
    out['prep']['factors_288'] = sorted((F.size(), len(F.cells), len(F.T)) for F in s70.factors)
    out['prep']['complete_menus'] = s70.complete_menus()
    # the two sixes
    for name, six in (('E', E6), ('O', O6)):
        F = s70.factor_of(six[0])
        out['prep'][name] = dict(names=sorted(F.names()), cells=[(b, list(n)) for b, n in F.cells],
                                 T=sorted(''.join(map(str, t)) for t in F.T),
                                 births=[s70.birth_of(x) for x in six],
                                 survivors=[len(survivors_of_birth(s70, s70.birth_of(x))) for x in six])
    # product of the 70 recorded prices (named) as a check
    out['prep']['product_named_70'] = str(prod(r['ours'] for r in rows70))
    out['prep']['record_seed_to_cut'] = rec['exact_seed_to_cut_price']
    arms = {}
    for order in permutations(range(3)):
        key = ''.join(map(str, order))
        arms[key] = {}
        for which in ('E', 'O'):
            a, cut, af = arm(s70, which, order)
            a['summary_through_10'] = summarize(a['rows'], 10)
            a['summary_all'] = summarize(a['rows'])
            a['length'] = len(a['rows'])
            arms[key][which] = a
        E, O = arms[key]['E'], arms[key]['O']
        first_menu = next((k + 1 for k in range(min(len(E['menus']), len(O['menus'])))
                           if E['menus'][k] != O['menus'][k]), None)
        first_price = next((k + 1 for k in range(min(len(E['rows']), len(O['rows'])))
                            if E['rows'][k]['global_named'] != O['rows'][k]['global_named']), None)
        arms[key]['first_menu_difference_reader_step'] = first_menu
        arms[key]['first_named_price_difference_step'] = first_price
    out['arms'] = arms
    out['seconds'] = round(time.time() - t0, 2)
    return out


if __name__ == '__main__':
    print(json.dumps(main('--pilot' in sys.argv), indent=1, sort_keys=True))
