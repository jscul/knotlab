"""Ticket A, readings: the paid readings of design.md on copies of the collected cut.

Run from the repository root:
    prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/read.py
Writes read.json beside this file.

Every reading starts from a fresh copy of the collected table of its history.  The reader
is the four-payment odd test (prepare.Plan.reader).  Prices use the frozen draw: uniform
eligible first name, then uniform legal partner, over the WHOLE population (every
competitor), and separately inside the receiving family (the 24 receiving names and all
their descendants, so that outside draws may interleave).
"""
from fractions import Fraction as Q
from pathlib import Path
import json
import resource
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare as P  # noqa: E402
from prepare import law  # noqa: E402

OUT = Path(__file__).with_name('read.json')
ORDERS = ['U', 'P', 'Q', 'R', 'UP', 'UQ', 'UR']


def collected(history):
    d = P.preparation(history)
    r = P.Run()
    assert r.run(d['plan'].steps)
    return d, r


def reading(d, r, order):
    rec = {k: g for k, g in zip('UPQR', d['receivers'])}
    plan = P.Plan(next_birth=r.k)
    for k in order:
        plan.reader(rec[k], 'read ' + k)
    run = P.Run(r.h, next_birth=r.k, family=set(sum(map(list, d['receivers']), [])))
    ok = run.run(plan.steps)
    return plan, run, ok


def summarise(rows):
    out = {}
    for kind in ('named', 'origins', 'local_named', 'local_origins'):
        out[kind] = str(P.products(rows, kind))
    return out


def offers_between(h, groups):
    """Legality of one representative pair for every two groups, and its named price."""
    adj, deg, e, _ = law.menu(h)
    out = {}
    names = sorted(groups)
    for i, a in enumerate(names):
        for b in names[i:]:
            x = groups[a][0]
            y = groups[b][1] if a == b else groups[b][0]
            ok = bool(adj[x] >> y & 1)
            out[a + '-' + b] = str((Q(1, deg[x]) + Q(1, deg[y])) / e) if ok else '0'
    return out


def main():
    t0 = time.time()
    out = {}
    base = {}
    for history in (1, 2):
        d, r = collected(history)
        base[history] = (d, r)
        out['history %d' % history] = dict(
            preparation=dict(named=str(P.products(r.rows, 'named')), origins=str(P.products(r.rows, 'origins'))),
            readings={})
    runs = {}
    for order in ORDERS:
        for history in (1, 2):
            d, r = base[history]
            plan, run, ok = reading(d, r, order)
            runs[history, order] = (plan, run, ok)
            prep = out['history %d' % history]['preparation']
            entry = dict(
                pays=ok, payments_tried=len(run.rows), refused=None if ok else run.rows[-1]['pair'],
                last_pair=list(plan.steps[-1]['pair']),
                last_pair_alive=set(plan.steps[-1]['pair']) <= set(law.labels(run.h if not ok else run.states[-2])),
                steps=[{k: row[k] for k in ('label', 'pair', 'eligible', 'living', 'sizes', 'part', 'degrees', 'slots', 'named',
                                            'origins', 'family', 'local_named', 'local_origins', 'paid', 'payer_births')}
                       for row in run.rows],
                prices_from_the_cut=summarise(run.rows),
                parts_after=sorted(len(p) for p in P.menu_parts(run.h)))
            entry['consecutive_from_the_seed_named'] = str(Q(prep['named']) * Q(entry['prices_from_the_cut']['named']))
            entry['consecutive_from_the_seed_origins'] = str(Q(prep['origins']) * Q(entry['prices_from_the_cut']['origins']))
            out['history %d' % history]['readings'][order] = entry
        print(order, [runs[h, order][2] for h in (1, 2)], round(time.time() - t0, 2), flush=True)

    # The frozen readings.
    v = {k: [runs[h, k][2] for h in (1, 2)] for k in ORDERS}
    out['verdicts'] = {
        'each individual reader works on its own copy on both histories': all(all(v[k]) for k in 'UPQR'),
        'U then P: refused on the first history, pays on the second': v['UP'] == [False, True],
        'U then Q: pays on the first history, refused on the second (reversed)': v['UQ'] == [True, False],
        'U then R: pays on both (control)': v['UR'] == [True, True],
    }
    for order in ('UP', 'UQ'):
        a, b = runs[1, order][1], runs[2, order][1]
        out['verdicts']['%s: the same last pair is tried alive on both histories' % order] = (
            a.rows[-1]['pair'] == b.rows[-1]['pair'] and a.rows[-1]['eligible'] == b.rows[-1]['eligible'])
    assert all(out['verdicts'].values()), out['verdicts']

    # Where the two histories first differ in permission on each reading.
    first = {}
    for order in ORDERS:
        a, b = runs[1, order][1], runs[2, order][1]
        j = next((j for j in range(min(len(a.states), len(b.states)))
                  if law.menu(a.states[j])[0] != law.menu(b.states[j])[0]), None)
        pj = next((j for j in range(min(len(a.rows), len(b.rows)))
                   if a.rows[j]['named'] != b.rows[j]['named']), None)
        first[order] = dict(first_menu_difference_after_payments=j, first_named_price_difference_at_payment=None if pj is None else pj + 1)
    out['first differences'] = first

    # The permissions just after the U reader, between the receiving issues and the
    # reader's remaining names.
    after_u = {}
    for history in (1, 2):
        d, r = base[history]
        plan, run, ok = runs[history, 'U']
        h = run.h
        living = set(law.labels(h))
        groups = {k: [x for x in g if x in living] for k, g in zip('UPQR', d['receivers']) if k != 'U'}
        rd = [s['names'] for s in plan.steps]
        groups['reader-A'] = [x for x in rd[0] if x in living]
        groups['reader-B'] = [x for x in rd[1] if x in living]
        groups['reader-C'] = [x for x in rd[2] if x in living]
        groups['reader-D'] = [x for x in rd[3] if x in living]
        rows, rests = P.by_weights(h, [groups[k] for k in 'PQR'], symmetry_samples=100, seed=history)
        after_u['history %d' % history] = dict(
            parts=sorted(len(p) for p in P.menu_parts(h)),
            receiver_parts=sorted(sorted(k for k in groups if set(groups[k]) <= p) for p in P.menu_parts(h)
                                  if any(set(groups[k]) <= p for k in groups)),
            PQR_signs=sorted({P.sign(w) for w in rows}),
            PQR_separate_from_everything_else=len(rests) == 1,
            offers=offers_between(h, groups))
    out['after the U reader'] = after_u
    diffs = {k: (after_u['history 1']['offers'][k], after_u['history 2']['offers'][k])
             for k in after_u['history 1']['offers']
             if after_u['history 1']['offers'][k] != after_u['history 2']['offers'][k]}
    out['offers that differ just after the U reader'] = diffs

    out['compute'] = dict(seconds=round(time.time() - t0, 2),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          diagram_nodes=len(law.nodes))
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + '\n')
    print(json.dumps(out['verdicts'], indent=1))
    print(json.dumps(first, indent=1))
    print(json.dumps(after_u, indent=1))
    print(json.dumps(diffs, indent=1))
    for order in ORDERS:
        for history in (1, 2):
            e = out['history %d' % history]['readings'][order]
            print(order, history, e['pays'], e['prices_from_the_cut'])
    print(out['compute'])


if __name__ == '__main__':
    main()
