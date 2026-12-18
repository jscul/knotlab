"""Ticket B of FOUR-RECEIVERS-20261216-001 (B544): the free draw and the price of the record.

Run from the repository root:
    prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/draw.py
Writes draw.json beside this file.  Imports turnover.py (same folder) for the schedules and
the executor, and through it the first test's prepare.py and the exact update.

Two readings of "the first free payment within a whole cut", both registered in entrance.md:
  1. after the transfer, with the output of U read odd by prescription: the next payment is
     drawn among all living names and designates X when both names lie in the output of X
     (X among P, Q, R); the common prescription finishes the four-payment reader on the
     designated output, starting from the drawn pair;
  2. at the collected cut, before any reading: one payment drawn among all 328 names
     designates X when both names lie in X; the prescription, written only in "U" and "the
     target", reads U odd and then finishes the reader on the target.
The weighting is the frozen draw: a uniformly drawn eligible first name, then a uniformly
drawn legal partner, every living name competing.  Every chance is an exact fraction.
"""
from fractions import Fraction as Q
from pathlib import Path
import json
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import turnover as T  # noqa: E402
from turnover import P, law, ISSUES  # noqa: E402

OUT = HERE / 'draw.json'
T0 = time.time()


def all_pairs(h):
    adj, deg, e, offers = law.menu(h)
    pairs = []
    for x in adj:
        for y in law.positions(adj[x]):
            if x < y:
                pairs.append((x, y, (Q(1, deg[x]) + Q(1, deg[y])) / e))
    assert len(pairs) == offers
    assert sum(c for _, _, c in pairs) == 1
    return pairs, deg, e


def classify(pairs, role, rule):
    out = {}
    for x, y, c in pairs:
        k = rule(role(x), role(y))
        z = out.setdefault(k, [0, Q(0)])
        z[0] += 1
        z[1] += c
    assert sum(v[1] for v in out.values()) == 1
    return {k: dict(pairs=v[0], chance=str(v[1])) for k, v in sorted(out.items())}


def reading_after_transfer(history):
    d, r, rec = T.cut(history)
    plan, copies = T.transfer_plan(r.k, rec)
    fam = set(x for X in ISSUES for x in rec[X])
    tr = T.execute(r.h, r.k, plan.steps, fam)
    assert tr['ok']
    outputs = {X: copies[X]['D'] for X in ISSUES}
    desc = set(x for X in ISSUES for g in copies[X]['groups'] for x in g)
    rp, rd = T.reader_plan(tr['k'], outputs, 'U')
    ex = T.execute(tr['h'], tr['k'], rp.steps, desc)
    assert ex['ok']
    hU, kU = ex['h'], ex['k']
    living = set(law.labels(hU))
    rolemap = {}
    for X in ISSUES:
        for x in outputs[X]:
            rolemap[x] = X + '-output'
        for g in copies[X]['comps']:
            for x in g:
                rolemap[x] = X + '-companion'
    for k2 in 'ABCD':
        for x in rd['U'][k2]:
            if x in living:
                rolemap[x] = 'U-reader'
    role = lambda x: rolemap.get(x, 'exterior')  # noqa: E731

    def rule(a, b):
        if a == b and a.endswith('-output'):
            return {'P': 'designates P', 'Q': 'designates Q', 'R': 'failure: the third issue R'}[a[0]]
        if a.endswith('-output') and b.endswith('-output'):
            return 'failure: a payment between two outputs'
        if a == b == 'U-companion':
            return 'failure: inside the descendants of U (its output already spent): its companions'
        if a == b == 'U-reader':
            return "failure: inside the descendants of U (its output already spent): the reader's remainder"
        if {a, b} <= {'U-companion', 'U-reader', 'U-output'}:
            return 'failure: inside the descendants of U, other'
        if a == b == 'exterior':
            return 'failure: outside, the rest of the population'
        if a == b == 'P-companion':
            return "failure: outside the outputs, the companions: P's companions"
        return "failure: outside the outputs, the companions: Q's and R's companions, alone or with an output"
    pairs, deg, e = all_pairs(hU)
    classes = classify(pairs, role, rule)
    named = {X: T.offer(hU, outputs[X][0], outputs[X][1]) for X in 'PQR'}
    # the common prescription after each designation: the reader on the designated output,
    # starting from the drawn pair (canonical pair, and one other pair for the symmetry)
    pres = {}
    for X in 'PQR':
        six = outputs[X]
        res = {}
        for tag, order in (('drawn pair (first, second)', six),
                           ('drawn pair (second, fifth)', [six[1], six[4], six[0], six[2], six[3], six[5]])):
            pl, rr = T.reader_plan(kU, {X: order}, X, label='prescription on the output of')
            ex2 = T.execute(hU, kU, pl.steps, ex['family'])
            res[tag] = dict(pays=ex2['ok'], refused=ex2['refused'], rows=T.brief_rows(ex2['rows']),
                            after_the_draw=T.prices(ex2['rows'][1:]), whole=T.prices(ex2['rows']))
        assert [r['named'] for r in res['drawn pair (first, second)']['rows']] == [
            r['named'] for r in res['drawn pair (second, fifth)']['rows']]
        pres[X] = res
    desig = {X: Q(classes['designates ' + X]['chance']) for X in 'PQ'}
    desig['R'] = Q(classes['failure: the third issue R']['chance'])
    anyd = sum(desig.values())
    refused = sum(desig[X] for X in 'PQR' if not pres[X]['drawn pair (first, second)']['pays'])
    return dict(
        state='after the transfer and the reader on the output of U',
        living=len(living), eligible=e, parts=sorted(len(p) for p in P.menu_parts(hU)),
        classes=classes, named_pair_inside_each_output=named, prescription=pres,
        designation_without_rank_name=str(anyd), refused_share_of_it=str(refused / anyd),
        transfer=T.prices(tr['rows']), reader_of_U=T.prices(ex['rows']),
        reader_of_U_rows=T.brief_rows(ex['rows']),
        degrees_in_outputs={X: sorted({deg[x] for x in outputs[X]}) for X in 'PQR'}), (d, r, tr, ex)


def reading_at_cut(history):
    d, r, rec = T.cut(history)
    h = r.h
    rolemap = {x: X for X in ISSUES for x in rec[X]}
    role = lambda x: rolemap.get(x, 'exterior')  # noqa: E731

    def rule(a, b):
        if a == b:
            return {'P': 'designates P', 'Q': 'designates Q', 'R': 'failure: the third issue R',
                    'U': 'failure: a double of U', 'exterior': 'failure: outside the issues'}[a]
        if 'exterior' in (a, b):
            return 'impossible: across parts'
        return 'failure: a payment between two issues'
    pairs, deg, e = all_pairs(h)
    classes = classify(pairs, role, rule)
    named = {X: T.offer(h, rec[X][0], rec[X][1]) for X in 'UPQR'}
    first_outside = Q(sum(1 for x in law.labels(h) if role(x) == 'exterior'), e)
    pres = {}
    fam = set(x for X in ISSUES for x in rec[X])
    for X in 'PQR':
        res = {}
        for tag, six in (('drawn pair (first, second)', list(rec[X])),
                         ('drawn pair (second, fifth)', [rec[X][i] for i in (1, 4, 0, 2, 3, 5)])):
            pl = P.Plan(next_birth=r.k)
            a = pl.pay(six[0], six[1], 'the drawn pair in ' + X)
            pl.reader(rec['U'], 'read U')
            b = pl.pay(six[2], six[3], 'target: double 2')
            pl.pay(six[4], a[0], 'target: fifth with first')
            pl.pay(six[5], b[0], 'target: sixth with second', trial=True)
            ex = T.execute(h, r.k, pl.steps, fam)
            res[tag] = dict(pays=ex['ok'], refused=ex['refused'], rows=T.brief_rows(ex['rows']),
                            after_the_draw=T.prices(ex['rows'][1:]), whole=T.prices(ex['rows']))
        assert [x['named'] for x in res['drawn pair (first, second)']['rows']] == [
            x['named'] for x in res['drawn pair (second, fifth)']['rows']]
        pres[X] = res
    desig = {X: Q(classes['designates ' + X]['chance']) for X in 'PQ'}
    desig['R'] = Q(classes['failure: the third issue R']['chance'])
    anyd = sum(desig.values())
    refused = sum(desig[X] for X in 'PQR' if not pres[X]['drawn pair (first, second)']['pays'])
    adv = {
        'each designation 15/3772': all(desig[X] == Q(15, 3772) for X in 'PQR'),
        'outside the part 304/328': Q(classes['failure: outside the issues']['chance']) == Q(304, 328),
        'between two issues 216/3772': Q(classes['failure: a payment between two issues']['chance']) == Q(216, 3772),
        'double of U 15/3772': Q(classes['failure: a double of U']['chance']) == Q(15, 3772),
        'refused exactly for P': [X for X in 'PQR' if not pres[X]['drawn pair (first, second)']['pays']] == ['P'],
        'without the rank name 45/3772': anyd == Q(45, 3772),
        'one third of it refused': refused / anyd == Q(1, 3),
        'every name eligible and every pair inside the part of 24 legal': (
            e == len(law.labels(h)) and all(deg[x] == 23 for X in ISSUES for x in rec[X])),
    }
    return dict(state='the collected cut', living=len(law.labels(h)), eligible=e, classes=classes,
                first_name_outside_the_part=str(first_outside), named_pair_inside_each_issue=named,
                prescription=pres, designation_without_rank_name=str(anyd), refused_share_of_it=str(refused / anyd),
                advisor_fractions=adv), r


def record_prices(history, r, tr, exU, after):
    prep = dict(named=Q(P.products(r.rows, 'named')), origins=Q(P.products(r.rows, 'origins')))
    out = dict(preparation_from_the_seed={k: str(v) for k, v in prep.items()})
    tp = T.prices(tr['rows'])
    out['transfer from the cut'] = tp
    out['transfer from the seed (named)'] = str(prep['named'] * Q(tp['named']))
    out['transfer from the seed (origins)'] = str(prep['origins'] * Q(tp['origins']))
    reads = {}
    hT, kT = tr['h'], tr['k']
    # the readings as consecutive schedules after the transfer (fresh copies)
    d, r2, rec = T.cut(history)
    plan, copies = T.transfer_plan(r2.k, rec)
    outputs = {X: copies[X]['D'] for X in ISSUES}
    desc = set(x for X in ISSUES for g in copies[X]['groups'] for x in g)
    for order in ('U', 'P', 'Q', 'R', 'UP', 'UQ', 'UR', 'UQR'):
        rp, rd = T.reader_plan(kT, outputs, order)
        ex = T.execute(hT, kT, rp.steps, desc)
        pr = T.prices(ex['rows'])
        if not ex['ok']:
            pr = {k: '0' for k in pr}
        reads[order] = dict(pays=ex['ok'], from_the_transfer=pr,
                            from_the_cut_named=str(Q(tp['named']) * Q(pr['named'])),
                            from_the_cut_family=str(Q(tp['family_named']) * Q(pr['family_named'])),
                            from_the_seed_named=str(prep['named'] * Q(tp['named']) * Q(pr['named'])))
    out['readings after the transfer'] = reads
    # the draw records: the designated output read after the reading of U (reading 1)
    rec1 = {}
    for X in 'PQR':
        cls = after['classes']
        key = 'designates ' + X if X != 'R' else 'failure: the third issue R'
        draw = Q(cls[key]['chance'])
        one = Q(after['named_pair_inside_each_output'][X]['named'])
        rest = after['prescription'][X]['drawn pair (first, second)']
        rest_named = Q(rest['after_the_draw']['named']) if rest['pays'] else Q(0)
        rec1[X] = dict(
            pays=rest['pays'],
            from_the_cut_with_any_pair_inside=str(Q(tp['named']) * Q(after['reader_of_U']['named']) * draw * rest_named),
            from_the_cut_with_one_named_pair=str(Q(tp['named']) * Q(after['reader_of_U']['named']) * one * rest_named),
            from_the_seed_with_any_pair_inside=str(prep['named'] * Q(tp['named']) * Q(after['reader_of_U']['named']) * draw * rest_named))
    out['reading 1 records (transfer, reader of U, the draw, the prescription)'] = rec1
    return out


def main():
    out = {}
    for history in (1, 2):
        after, (d, r, tr, exU) = reading_after_transfer(history)
        at, rc = reading_at_cut(history)
        rec2 = {}
        prep = Q(P.products(rc.rows, 'named'))
        for X in 'PQR':
            key = 'designates ' + X if X != 'R' else 'failure: the third issue R'
            draw = Q(at['classes'][key]['chance'])
            res = at['prescription'][X]['drawn pair (first, second)']
            rest = Q(res['after_the_draw']['named']) if res['pays'] else Q(0)
            one = Q(at['named_pair_inside_each_issue'][X]['named'])
            rec2[X] = dict(pays=res['pays'], from_the_cut_with_any_pair_inside=str(draw * rest),
                           from_the_cut_with_one_named_pair=str(one * rest),
                           from_the_seed_with_any_pair_inside=str(prep * draw * rest))
        at['records (the draw, the reading of U, the rest of the target reader)'] = rec2
        out['history %d' % history] = {
            'reading 1: after the transfer, the output of U read odd': after,
            'reading 2: at the collected cut': at,
            'prices of the whole record': record_prices(history, r, tr, exU, after)}
        T.tick('draw, history %d' % history)
    a = out['history 1']['reading 1: after the transfer, the output of U read odd']['classes']
    b = out['history 2']['reading 1: after the transfer, the output of U read odd']['classes']
    out['second history reading 1 = first with P and Q exchanged'] = (
        a['designates P'] == b['designates Q'] and a['designates Q'] == b['designates P']
        and a['failure: the third issue R'] == b['failure: the third issue R'])
    a2 = out['history 1']['reading 2: at the collected cut']['classes']
    b2 = out['history 2']['reading 2: at the collected cut']['classes']
    out['second history reading 2 = first'] = a2 == b2
    out['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + '\n')
    T.tick('written %s' % OUT.name)


if __name__ == '__main__':
    main()
