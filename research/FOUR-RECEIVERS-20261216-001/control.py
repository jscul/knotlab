"""Ticket A, controls: simpler explanations of the difference between the two histories.

Run from the repository root:
    prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/control.py
Writes control.json beside this file.

1. The ordinary rule with links (ISSUE-SIZE-20261216-001/release.py, update), from the
   seed along each whole schedule, with and without links, and given its best chance:
   the actual roster and parts of the logical rule before collection and at collection.
2. The parity-only explanation: can parity equations, total parities or counts produce
   the two sign lists?
3. No choice depends on the answer: the two schedules, and the readings, are written
   before any table is computed; list exactly where they differ.
4. Other simpler explanations: a common exterior, an exchange of whole unmarked issues,
   and whether a preexisting independent part was moved into a named role.
"""
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import json
import resource
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare as P  # noqa: E402
from prepare import law, ordinary_update  # noqa: E402

OUT = Path(__file__).with_name('control.json')


def schedules(history):
    d = P.preparation(history)
    rec = dict(zip('UPQR', d['receivers']))
    reads = {}
    for order in ('UP', 'UQ', 'UR'):
        plan = P.Plan(next_birth=d['plan'].k)
        for k in order:
            plan.reader(rec[k], 'read ' + k)
        reads[order] = plan.steps
    return d, reads


def logical(steps, h=None, k=1):
    r = P.Run(h, next_birth=k)
    r.run(steps)
    return r


def ordinary(start_parts, steps, links=True):
    gs = [frozenset(p) for p in start_parts]
    lk = {}
    rows = []
    out_parts = [sorted(len(p) for p in gs)]
    for s in steps:
        gs2, lk2, row = ordinary_update(gs, lk, tuple(s['pair']), s['names'][0], links)
        rows.append(dict(pair=list(s['pair']), label=s['label'], named=row['named'], sizes=sorted(len(p) for p in gs)))
        if Q(row['named']) == 0:
            break
        gs, lk = gs2, lk2
        out_parts.append(sorted(len(p) for p in gs))
    return rows, gs, out_parts


def compare(steps, r, start_parts, start_index, links=True):
    """Run the ordinary rule beside the logical one; first divergence and first refusal."""
    rows, gs, op = ordinary(start_parts, steps, links)
    diverge = None
    for j in range(len(rows)):
        lp = sorted(len(p) for p in P.menu_parts(r.states[start_index + j]))
        if rows[j]['sizes'] != lp and diverge is None:
            diverge = dict(before_payment=start_index + j + 1, label=rows[j]['label'], ordinary=rows[j]['sizes'], logical=lp)
    refusal = next((dict(payment=start_index + j + 1, label=x['label'], pair=x['pair'])
                    for j, x in enumerate(rows) if Q(x['named']) == 0), None)
    logical_refusal = next((dict(payment=start_index + j + 1, label=row['label'], pair=row['pair'])
                            for j, row in enumerate(r.rows[start_index:]) if not row['paid']), None)
    named = Q(1)
    for x in rows:
        named *= Q(x['named'])
    return dict(first_divergence_of_parts=diverge, ordinary_first_refusal=refusal,
                logical_first_refusal=logical_refusal, ordinary_named=str(named),
                payments_followed=len(rows))


def is_affine(signs):
    vs = [tuple(map(int, s)) for s in signs]
    if len(vs) & (len(vs) - 1):
        return False
    base = vs[0]
    diffs = {tuple(a ^ b for a, b in zip(v, base)) for v in vs}
    return all(tuple(a ^ b for a, b in zip(u, w)) in diffs for u in diffs for w in diffs)


def affine_hull(signs):
    vs = [tuple(map(int, s)) for s in signs]
    base = vs[0]
    span = {tuple(0 for _ in base)}
    for v in vs:
        dv = tuple(a ^ b for a, b in zip(v, base))
        span |= {tuple(a ^ b for a, b in zip(u, dv)) for u in span}
    return sorted(''.join(str(a ^ b) for a, b in zip(u, base)) for u in span)


def main():
    t0 = time.time()
    out = {}
    sch = {h: schedules(h) for h in (1, 2)}

    # 3. No choice depends on the answer.
    s1, s2 = sch[1][0]['plan'].steps, sch[2][0]['plan'].steps
    differ = [dict(payment=j + 1, first=dict(label=a['label'], pair=list(a['pair'])),
                   second=dict(label=b['label'], pair=list(b['pair'])))
              for j, (a, b) in enumerate(zip(s1, s2)) if a['pair'] != b['pair']]
    same_names = all(a['names'] == b['names'] and a['trial'] == b['trial'] for a, b in zip(s1, s2))
    reads_same = all([x['pair'] for x in sch[1][1][o]] == [x['pair'] for x in sch[2][1][o]] for o in sch[1][1])
    out['no choice depends on the answer'] = dict(
        schedules_written_before_any_table=True,
        payments=len(s1), payments_that_differ=differ,
        issued_names_and_trials_identical=same_names, readings_identical_on_both=reads_same,
        the_four_differing_payments_are_the_registered_exchange=[x['payment'] for x in differ] == [11, 12, 13, 14])
    assert len(s1) == len(s2) and same_names and reads_same

    # Logical runs (preparation then each reading on a copy).
    runs = {}
    for h in (1, 2):
        d, reads = sch[h]
        r = logical(d['plan'].steps)
        runs[h] = (d, r)

    # 1. The ordinary rule with links.
    ordc = {}
    for h in (1, 2):
        d, r = runs[h]
        reads = sch[h][1]
        entry = {}
        for links in (True, False):
            tag = 'with links' if links else 'without links'
            entry['from the seed, preparation, ' + tag] = compare(d['plan'].steps, r, [range(1, 9)], 0, links)
        cut = d['collect_at']
        before = P.menu_parts(r.states[cut])
        at = P.menu_parts(r.h)
        for order, steps in reads.items():
            rr = logical(steps, r.h, r.k)
            entry['given the actual parts at collection, read ' + order] = compare(steps, rr, at, 0)
            whole = d['plan'].steps[cut:] + steps
            rw = logical(whole, r.states[cut], d['plan'].steps[cut]['birth'])
            entry['given the actual parts before collection, collect then read ' + order] = compare(whole, rw, before, 0)
            # Its best chance at the first menu difference: the actual parts just after
            # the U reader, then the second reader.
            mid = P.menu_parts(rr.states[4])
            entry['given the actual parts after the U reader, read ' + order[1]] = compare(steps[4:], rr, mid, 4)
        ordc['history %d' % h] = entry
    # Its predictions on the two histories from the supplied parts are identical.
    ident = all(ordc['history 1'][k]['ordinary_first_refusal'] == ordc['history 2'][k]['ordinary_first_refusal']
                and ordc['history 1'][k]['ordinary_named'] == ordc['history 2'][k]['ordinary_named']
                for k in ordc['history 1'] if k.startswith('given the actual parts at') or k.startswith('given the actual parts before'))
    out['ordinary rule'] = dict(cases=ordc, identical_predictions_on_both_histories_when_given_the_actual_parts=ident,
                                supplied_parts_identical=all(sorted(map(sorted, P.menu_parts(runs[1][1].states[j])))
                                                             == sorted(map(sorted, P.menu_parts(runs[2][1].states[j])))
                                                             for j in (runs[1][0]['collect_at'], len(runs[1][1].states) - 1)))

    # 2. Parity only.
    c = json.loads((P.HERE / 'collect.json').read_text())
    sig = {h: c['history %d' % h]['checks']['after collection']['signs'] for h in (1, 2)}
    tot = {h: c['history %d' % h]['checks']['one common setting']['part_total_parities'] for h in (1, 2)}
    out['parity only'] = dict(
        signs=sig,
        first_list_is_an_affine_set=is_affine(sig[1]), second_list_is_an_affine_set=is_affine(sig[2]),
        sizes=[len(sig[1]), len(sig[2])],
        part_total_parities_identical=tot[1] == tot[2],
        counts_identical=dict(
            living=[len(law.labels(runs[h][1].h)) for h in (1, 2)],
            payments=[len(runs[h][1].rows) for h in (1, 2)],
            named_prices_identical_at_every_step=[r['named'] for r in runs[1][1].rows] == [r['named'] for r in runs[2][1].rows],
            part_sizes_identical_at_every_step=[r['sizes'] for r in runs[1][1].rows] == [r['sizes'] for r in runs[2][1].rows],
            origin_products=[str(P.products(runs[h][1].rows, 'origins')) for h in (1, 2)]),
        least_affine_set_containing_each_list=[affine_hull(sig[h]) for h in (1, 2)])

    # 4. Other explanations.
    d1, r1 = runs[1]
    d2, r2 = runs[2]
    U, Pp, Qq, R = d1['receivers']
    swap = {}
    for a, b in zip(Pp, Qq):
        swap[a], swap[b] = b, a
    rows1, rests1 = P.by_weights(r1.h, [list(U), list(Pp), list(Qq), list(R)])
    rows2, rests2 = P.by_weights(r2.h, [list(U), list(Pp), list(Qq), list(R)])
    assert rests1 == rests2 and len(rests1) == 1
    swapped = {(w[0], w[2], w[1], w[3]) for w in rows1}
    # Which part held the eight final payers' living ancestors at each step?
    track = []
    for h in (1, 2):
        d, r = runs[h]
        V = d['opening']['V']
        seq = []
        for j in range(10, d['collect_at'] + 1):
            ps = P.menu_parts(r.states[j])
            p25 = next(p for p in ps if V[4] in p)
            births = {P.birth(x) for x in p25}
            seq.append(dict(after=j, size=len(p25), parts_holding_V_A_to_F=len({id(next(p for p in ps if x in p))
                        for x in law.labels(r.states[j]) if P.birth(x) in {3, 11, 12, 13, 14, 15, 16}})))
        track.append(seq)
    out['other explanations'] = dict(
        exterior_identical_before_and_at_collection=c['comparison']['origins']['exterior_equal_at_collection']
        and c['comparison']['origins']['exterior_equal_before_collection'],
        exchanging_whole_issues_P_and_Q_maps_the_first_table_onto_the_second=swapped == set(rows2),
        the_two_tables_differ_without_the_exchange=set(rows1) != set(rows2),
        one_part_holds_all_living_names_of_V_and_births_A_to_F_at_every_step=[all(x['parts_holding_V_A_to_F'] == 1 for x in t) for t in track],
        part_size_holding_V_remnant=[[x['size'] for x in t] for t in track])
    # A third order of the six earlier payments, not registered: V's doubles last (EF).
    d3 = P.preparation(3)
    r3 = logical(d3['plan'].steps)
    assert len(r3.rows) == 80 and all(row['paid'] for row in r3.rows)
    rows3, rests3 = P.by_weights(r3.h, [list(g) for g in d3['receivers']])
    signs3 = sorted({P.sign(w) for w in rows3})
    out['a third order, not registered'] = dict(
        order='S,T crosses 1-4 as births A-D, V doubles as E,F',
        receivers_and_payers_as_on_the_registered_histories=d3['receivers'] == d1['receivers'] and d3['payers'] == d1['payers'],
        exterior_identical=rests3 == rests1,
        signs=signs3,
        U_and_R_never_odd_together=all(not (x[0] == x[3] == '1') for x in signs3))
    out['compute'] = dict(seconds=round(time.time() - t0, 2),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + '\n')
    print(json.dumps(out, indent=1, default=list)[:12000])


if __name__ == '__main__':
    main()
