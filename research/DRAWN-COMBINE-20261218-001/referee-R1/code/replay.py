"""Referee R1: the readings replayed by actual payments of the law.

Readers written here from their definitions (FOUR-RECEIVERS turnover.md, "The readings"):
  * the four-payment reader on a six x1..x6: (x1,x2)->A, (x3,x4)->B, (x5,a1), then the trial (x6,b1);
  * the five-payment test (the opening's odd test): (x1,x2)->Y, (x3,x4)->Z, (y1,y2)->W, (x5,y3), trial (z1,w1);
  * readers in turn: the four-payment reader on each six of the set, one after another on one copy;
  * a single payment: the law's step on the pair.
A reading pays when every one of its payments is legal.

    replay.py        -> ../out/replay.json
Parts: (1) class 911 at S on the whole state, with prices; (2) every joint configuration at S: every
reader at the four states, every joint set of at most three sixes read in turn, and ten joint
single payments drawn per configuration (random.Random(a1*1000+b1)), paid on the descendant factor; (3) the seven-list example (51, 75) then (99, 123);
(4) the wT example (495, 519) then (501, 525); (5) a sample of 40 non-joint configurations at S
(random.Random(11)): every reader at the four states.
"""
from fractions import Fraction as Q
import gzip
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import joint  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out'
T0 = time.time()


def seq(h, f, pairs):
    """Pay pairs in order (names issued from f on); returns (paid, named price, index refused)."""
    named = Q(1)
    for k, (x, y) in enumerate(pairs):
        adj = law.menu(h)[0]
        if x not in adj or y not in adj or not (adj[x] >> y & 1):
            return False, Q(0), k + 1, h, f
        h, row = law.step(h, (x, y), f)
        assert h
        named *= Q(row['named'])
        f += 6
    return True, named, None, h, f


def reader_pairs(X, f):
    return [(X[0], X[1]), (X[2], X[3]), (X[4], f), (X[5], f + 6)]


def five_pairs(X, f):
    return [(X[0], X[1]), (X[2], X[3]), (f, f + 1), (X[4], f + 2), (f + 6, f + 12)]


def read(h, f, X):
    ok, p, at, _, _ = seq(h, f, reader_pairs(X, f))
    return dict(pays=ok, named=str(p), refused_at=at)


def five(h, f, X):
    ok, p, at, _, _ = seq(h, f, five_pairs(X, f))
    return dict(pays=ok, named=str(p), refused_at=at)


def in_turn(h, f, Xs):
    for X in Xs:
        ok, p, at, h, f = seq(h, f, reader_pairs(X, f))
        if not ok:
            return False
    return True


def four_states(h, first, a, b):
    ha = law.pay(h, a[0], a[1], first)
    hb = law.pay(h, b[0], b[1], first)
    hab = law.pay(ha, b[0], b[1], first + 6) if ha else 0
    return {'S': (h, first), 'a': (ha, first + 6), 'b': (hb, first + 6), 'ab': (hab, first + 12)}


def part1(st):
    h, groups, first = st['h'], st['groups'], st['first']
    a, b = (538, 555), (562, 579)
    S4 = four_states(h, first, a, b)
    out = {}
    for t, (H, f) in S4.items():
        if not H:
            out[t] = None
            continue
        e = dict(single_490_507=None)
        adj, d, el, _ = law.menu(H)
        e['eligible'] = el
        for lab, X in (('U_output', groups[3]), ('P_output', groups[7]), ('Q_output', groups[11]),
                       ('R_output', groups[15]), ('U_C', groups[2])):
            if set(X) & (set(a) | set(b)):
                continue
            e[lab] = read(H, f, X)
            e[lab + '_five'] = five(H, f, X)
        if adj[490] >> 507 & 1:
            _, row = law.step(H, (490, 507), f)
            e['single_490_507'] = row['named']
        else:
            e['single_490_507'] = 'refused'
        e['in_turn_U_then_Q'] = in_turn(H, f, [groups[3], groups[11]]) if not set(groups[11]) & (set(a) | set(b)) else None
        out[t] = e
    prices = dict(a_at_S=law.step(h, a, first)[1]['named'], b_at_S=law.step(h, b, first)[1]['named'],
                  b_after_a=law.step(S4['a'][0], b, first + 6)[1]['named'],
                  a_after_b=law.step(S4['b'][0], a, first + 6)[1]['named'])
    pa = joint.one_config(st, (8, 11), (12, 15), False, True, 16)
    return dict(a=a, b=b, prices=prices, states=out, table_view=dict(lists=pa['lists'], a=pa['a'], b=pa['b'],
                                                      joint_kinds={k: sum(j[0] == k for j in pa['joint'])
                                                                   for k in ('one', 'tog', 'legal')}))


def confirm(st, r, sets_max=3, singles=True):
    """Paid confirmation of one configuration's table verdicts at the four states (factor)."""
    F, groups, first = st['F'], st['groups'], st['first']
    a, b = tuple(r['a']), tuple(r['b'])
    S4 = four_states(F, first, a, b)
    paid = set(a) | set(b)
    sixes = [s for s in st['sixes'] if not set(groups[s]) & paid]
    res = dict(readers=0, readers_agree=True, sets=0, sets_agree=True, singles=0, singles_agree=True)
    # table verdicts recomputed here from the projections
    names = [x for x in st['desc'] if x not in paid]
    Za, Zb = list(range(first, first + 6)), list(range(first + 6, first + 12))
    for t, (H, f) in S4.items():
        if not H:
            continue
        P = core.projection2(H, joint.blocks_after(groups, paid if t == 'ab' else (set(a) if t == 'a' else set(b) if t == 'b' else set()),
                                                   [Za, Zb] if t == 'ab' else ([Za] if t in 'ab' else [])))
        R = joint.reads(H, P, sixes, names, sets_max)
        for s in sixes:
            v = read(H, f, groups[s])['pays']
            res['readers'] += 1
            res['readers_agree'] &= (v == R['one'][s])
        jsets = [tuple(j[1]) for j in r['joint'] if j[0] == 'tog' and len(j[1]) <= sets_max]
        for T in jsets:
            v = in_turn(H, f, [groups[s] for s in T])
            res['sets'] += 1
            res['sets_agree'] &= (v == R['tog'][T])
        if singles:
            js = [j for j in r['joint'] if j[0] == 'legal']
            js = random.Random(a[0] * 1000 + b[0]).sample(js, min(10, len(js)))
            for j in js:
                if True:
                    x, y = j[1]
                    v = bool(law.pay(H, x, y, f))
                    res['singles'] += 1
                    res['singles_agree'] &= (v == bool(R['adj'][x] >> y & 1))
    return res


def example(prep, a, b, labels):
    st = joint.setup(prep)
    F, groups, first = st['F'], st['groups'], st['first']
    S4 = four_states(F, first, a, b)
    out = {}
    for t, (H, f) in S4.items():
        if not H:
            out[t] = None
            continue
        e = {}
        for lab, gidx in labels:
            X = groups[gidx]
            if set(X) & (set(a) | set(b)):
                continue
            e[lab] = read(H, f, X)['pays']
        out[t] = e
    r = joint.one_config(st, tuple(sorted(gi_of(st, a))), tuple(sorted(gi_of(st, b))), False, prep != 'wT',
                         3 if prep == 'wT' else 16)
    return st, r, out


def gi_of(st, p):
    gi = {x: j for j, g in enumerate(st['groups']) for x in g}
    return (gi[p[0]], gi[p[1]])


def main():
    res = {}
    st = joint.setup('S')
    res['class_911'] = part1(st)
    print('part1', round(time.time() - T0), flush=True)
    rows = json.load(gzip.open(OUT / 'joint_S.json.gz', 'rt'))['rows']
    J = [r for r in rows if r['joint']]
    tot = dict(configurations=len(J), readers=0, sets=0, singles=0, all_agree=True)
    for r in J:
        joint.clear_caches()
        c = confirm(st, r)
        for k in ('readers', 'sets', 'singles'):
            tot[k] += c[k]
        tot['all_agree'] &= c['readers_agree'] and c['sets_agree'] and c['singles_agree']
    res['S_joint_paid'] = tot
    print('part2', tot, round(time.time() - T0), flush=True)
    rng = random.Random(11)
    NJ = rng.sample([r for r in rows if not r['joint'] and r['legal_ab']], 40)
    tot2 = dict(configurations=len(NJ), readers=0, all_agree=True)
    for r in NJ:
        joint.clear_caches()
        c = confirm(st, r, singles=False)
        tot2['readers'] += c['readers']
        tot2['all_agree'] &= c['readers_agree']
    res['S_nonjoint_sample_paid'] = tot2
    print('part5', tot2, round(time.time() - T0), flush=True)
    # seven example
    st7, r7, out7 = example('seven', (51, 75), (99, 123), [('U_C', 2), ('P_C', 6), ('Q_C', 10), ('R_C', 14)])
    groups = st7['groups']
    up_out = groups[3][1:] + groups[7][1:]
    qr_out = groups[11][1:] + groups[15][1:]
    S4 = four_states(st7['F'], st7['first'], (51, 75), (99, 123))
    cnt = {}
    for t, (H, f) in S4.items():
        cnt[t] = sum(bool(law.pay(H, x, y, f)) for x in up_out for y in qr_out) if H else None
    res['seven_example'] = dict(lists=r7.get('lists'), group_joint_removal=r7.get('group_joint_removal'),
                                lineage_joint_removal=r7.get('lineage_joint_removal'),
                                readers_C=out7, single_payments_UP_output_with_QR_output_legal=cnt,
                                of=len(up_out) * len(qr_out))
    print('part3', res['seven_example'], round(time.time() - T0), flush=True)
    stw, rw, outw = example('wT', (495, 519), (501, 525), [('U_D', 3), ('P_D', 7), ('Q_D', 11), ('R_D', 15),
                                                           ('Q_B', 9), ('R_B', 13)])
    res['wT_example'] = dict(readers=outw, joint_kinds={k: sum(j[0] == k for j in rw['joint']) for k in ('one', 'tog', 'legal')},
                             joint_readers=[j[1] for j in rw['joint'] if j[0] == 'one'])
    print('part4', res['wT_example'], round(time.time() - T0), flush=True)
    # (6) the seed paid in four doubles, no transfer (pretransfer.py's D4)
    import pretransfer
    d4 = pretransfer.state('D4')
    F, groups, first = d4['F'], d4['groups'], d4['first']
    e6 = {}
    for a, b in (((9, 15), (10, 21)), ((9, 15), (21, 27))):
        S4 = four_states(F, first, a, b)
        rd, sp = {}, {}
        rest = lambda g: [x for x in groups[g] if x not in a and x not in b]   # noqa: E731
        for t, (H, f) in S4.items():
            rd[t] = {('UPQR'[g]): read(H, f, groups[g])['pays'] for g in range(4)
                     if not set(groups[g]) & (set(a) | set(b))}
            pairs = [(x, y) for x in rest(0) + rest(1) for y in rest(2) + rest(3)]
            sp[t] = sum(bool(law.pay(H, x, y, f)) for x, y in pairs)
        e6['%s then %s' % (a, b)] = dict(readers=rd, UP_with_QR_single_payments_legal=sp, of=len(pairs))
    res['D4_paid'] = e6
    print('part6', e6, flush=True)
    res['seconds'] = round(time.time() - T0, 1)
    (OUT / 'replay.json').write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
