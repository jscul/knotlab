"""Ticket A, the reordering check raised by the advisor after the first results.

Run from the repository root (after collect.py):
    prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/reorder.py
Writes reorder.json beside this file.

Claim under test: the second history is the first with commuting payments (on disjoint
names) taken in another order and then renamed by birth rank, so that its whole table is
the first history's under that renaming.  Checks:
1. the schedules: renaming the reordered first schedule gives the second exactly;
2. one table: the first history collected in the order U, CD, AB, EF ends at the same
   diagram node as the second history collected as registered (and the reverse; and
   with the newest-issue collection orders);
3. the parity vectors after the six earlier payments agree with A,B exchanged for C,D;
4. where the guard becomes a parity condition (entries removed at the first cross): the
   parity relation before and after the first cross of
   the V-derived pair;
5. two schedules outside the design that test which receiver is excluded with U.
"""
from pathlib import Path
import json
import resource
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare as P  # noqa: E402
from prepare import law  # noqa: E402

OUT = Path(__file__).with_name('reorder.json')


def final(history, order=(0, 1, 2, 3)):
    d = P.preparation(history, collect_order=order)
    r = P.Run()
    assert r.run(d['plan'].steps)
    return d, r


def schedule_identity():
    d1, d2 = P.preparation(1), P.preparation(2)
    s1, s2 = d1['plan'].steps, d2['plan'].steps
    # positions (1-based) of the first schedule, in the second schedule's order
    order = [*range(1, 11), 13, 14, 11, 12, 15, 16, *range(37, 57), *range(17, 37), *range(57, 78), 79, 78, 80]
    assert sorted(order) == list(range(1, 81))
    rank = {old: new for new, old in enumerate(order, 1)}

    def ren(n):
        return n if n <= 8 else P.first_name(rank[P.birth(n)]) + (n - P.first_name(P.birth(n)))
    renamed = [tuple(map(ren, s1[k - 1]['pair'])) for k in order]
    ok = renamed == [s['pair'] for s in s2]
    # every exchanged block acts on names the other block neither spends nor issues
    return dict(order_of_first_history_payments=order, renamed_first_equals_second=ok)


def one_table():
    out = {}
    pairs = [((1, (0, 2, 1, 3)), (2, (0, 1, 2, 3))),
             ((1, (0, 1, 2, 3)), (2, (0, 2, 1, 3))),
             ((1, (0, 1, 3, 2)), (2, (0, 2, 3, 1))),
             ((1, (0, 2, 3, 1)), (2, (0, 1, 3, 2)))]
    for (h1, o1), (h2, o2) in pairs:
        a, ra = final(h1, o1)
        b, rb = final(h2, o2)
        same = ra.h == rb.h
        # read the newest issue on both, as in the newest-issue control
        def newest(d, r):
            rec = dict(zip('UPQR', d['receivers']))
            k = max(rec, key=lambda x: rec[x][0])
            plan = P.Plan(next_birth=r.k)
            plan.reader(rec[k], 'read newest')
            run = P.Run(r.h, next_birth=r.k)
            ok = run.run(plan.steps)
            return k, ok, run.h
        ka, oka, ha = newest(a, ra)
        kb, okb, hb = newest(b, rb)
        out['history %d collected %s vs history %d collected %s' % (h1, ''.join('UPQR'[i] for i in o1), h2, ''.join('UPQR'[i] for i in o2))] = dict(
            same_final_table=same,
            newest_issue=[ka, kb], newest_read_pays=[oka, okb], same_table_after_reading_the_newest=ha == hb)
    return out


def parity_vectors():
    c = json.loads((P.HERE / 'collect.json').read_text())
    v1 = set(c['history 1']['checks']['after the six earlier payments']['parity_vectors'])
    v2 = c['history 2']['checks']['after the six earlier payments']['parity_vectors']
    # groups: 25, 26, A, B, C, D, E, F, 31, 32, 37, 38 -> exchange A,B with C,D
    sw = {v[:2] + v[4:6] + v[2:4] + v[6:] for v in v2}
    return dict(vectors=len(v1), second_with_AB_and_CD_exchanged_equals_first=sw == v1)


def guard_location():
    out = {}
    for history, start in ((1, 16), (2, 36)):
        d, r = final(history)
        V, S, T = (d['opening'][k] for k in 'VST')
        B = d['births']
        i = 0 if history == 1 else 1
        a, b = B[2 * i], B[2 * i + 1]
        others = [list(B[k]) for k in range(6) if k not in (2 * i, 2 * i + 1) and k > 2 * i + 1]
        done = [[x] for k in range(i) for x in d['payers'][k + 1]]
        rest = [[V[4]], [V[5]]] + others + done + [[S[4]], [S[5]], [T[4]], [T[5]]]
        res = {}
        for j in (start, start + 1):
            h = r.states[j]
            living = set(law.labels(h))
            ga, gb = [x for x in a if x in living], [x for x in b if x in living]
            groups = rest + [ga, gb]
            if j == start + 1:
                groups = groups + [list(d['plan'].steps[start]['names'])]
            proj = P.parity_projection(h, groups)
            # joint parity t of A and B, counting the paid letters through the new issue:
            # after the cross, pi(A)+pi(B) = remnant parities + 1 + r1
            if j == start:
                joint = {v[:len(rest)] + ((v[-2] + v[-1]) % 2,) for v in proj}
            else:
                joint = {v[:len(rest)] + ((v[-3] + v[-2] + 1 + v[-1]) % 2,) for v in proj}
            res[j] = joint
        removed = sorted(''.join(map(str, v[:2])) + ':' + str(v[-1]) for v in res[start] - res[start + 1])
        added = sorted(res[start + 1] - res[start])
        out['history %d, payments %d to %d' % (history, start, start + 1)] = dict(
            first_cross=list(d['plan'].steps[start]['pair']),
            removed_entries_V_pair_values_and_joint=sorted(set(removed)), added=len(added))
    return out


def split_doubles():
    """V's two doubles split between the first two pairs (EARLIER[4], not registered)."""
    d = P.preparation(4)
    r = P.Run()
    ok = r.run(d['plan'].steps)
    out = dict(order='births A=V double 1, B=ST cross 1, C=V double 2, D=ST cross 2, E, F as registered',
               preparation_pays=ok, payments=len(r.rows))
    if not ok:
        out['refused'] = r.rows[-1]['label']
        return out
    rec = dict(zip('UPQR', d['receivers']))
    ps = P.menu_parts(r.h)
    out['parts_holding_receivers'] = sorted(sorted(k for k in rec if set(rec[k]) <= p) for p in ps
                                           if any(set(rec[k]) <= p for k in rec))
    out['sizes'] = sorted(len(p) for p in ps if any(set(rec[k]) <= p for k in rec))
    out['sign_lists'] = sorted(''.join(map(str, v)) for v in P.parity_projection(r.h, [list(rec[k]) for k in 'UPQR']))
    plan = P.Plan(next_birth=r.k)
    plan.reader(rec['U'], 'read U')
    run = P.Run(r.h, next_birth=r.k)
    out['U_reader_pays'] = run.run(plan.steps)
    out['U_reader_payments_tried'] = len(run.rows)
    return out


def two_from_v():
    """The advisor's schedule: two receivers from the V-doubled lineage, P from CD."""
    plan = P.Plan()
    o = P.opening(plan)
    V, S, T = o['V'], o['S'], o['T']
    six = [(V[0], V[1]), (V[2], V[3])] + [(S[i], T[i]) for i in range(4)]
    B = [plan.pay(x, y, 'birth %s' % 'ABCDEF'[j]) for j, (x, y) in enumerate(six)]
    a, b = B[0], B[1]
    kids = [plan.pay(a[j], b[j], 'AB cross %d' % (j + 1)) for j in range(2)]
    for j, z in enumerate(kids):
        plan.five(z, 'odd test AB cross %d' % (j + 1))
    plan.pay(a[3], a[4], 'double in A')
    plan.pay(b[3], b[4], 'double in B')
    surv = []
    for i in (1, 2):
        x, y = B[2 * i], B[2 * i + 1]
        ks = [plan.pay(x[j], y[j], 'cross') for j in range(3)]
        for z in ks:
            plan.five(z, 'odd test')
        plan.pay(x[3], x[4], 'double')
        plan.pay(y[3], y[4], 'double')
        surv.append((x[5], y[5]))
    e = plan.pay(*surv[1], 'pay the EF survivors')
    plan.five(e, 'odd test of that issue')
    U = plan.pay(V[4], V[5], 'collect U')
    Pp = plan.pay(*surv[0], 'collect P from CD')
    Qq = plan.pay(a[2], b[2], 'collect Q from A, B')
    R = plan.pay(a[5], b[5], 'collect R from A, B')
    r = P.Run()
    ok = r.run(plan.steps)
    out = dict(payments=len(plan.steps), pays=ok, living=len(law.labels(r.h)) if ok else None)
    if ok:
        groups = [list(U), list(Pp), list(Qq), list(R)]
        rows, rests = P.by_weights(r.h, groups)
        ps = P.menu_parts(r.h)
        out.update(receiver_part_is_the_24=frozenset(sum(groups, [])) in ps, separate=len(rests) == 1,
                   signs=sorted({P.sign(w) for w in rows}),
                   all_mixed=all(0 < x < 6 for w in rows for x in w))
    else:
        out['refused'] = r.rows[-1]['label']
    return out


def four_doubles_of_the_seed():
    """A different kind of four-issue part: the seed paid in four doubles."""
    plan = P.Plan()
    issues = [plan.pay(2 * i + 1, 2 * i + 2, 'seed double %d' % (i + 1)) for i in range(4)]
    r = P.Run()
    ok = r.run(plan.steps)
    groups = [list(g) for g in issues]
    rows, rests = P.by_weights(r.h, groups)
    return dict(pays=ok, separate=len(rests) == 1, one_part=frozenset(sum(groups, [])) in P.menu_parts(r.h),
                all_mixed=all(0 < x < 6 for w in rows for x in w), signs=sorted({P.sign(w) for w in rows}))


def main():
    t0 = time.time()
    out = {}
    out['schedules'] = schedule_identity()
    print(out['schedules']['renamed_first_equals_second'], flush=True)
    out['one table'] = one_table()
    print(json.dumps(out['one table'], indent=1), flush=True)
    out['parity vectors after the six earlier payments'] = parity_vectors()
    out['where the guard becomes a parity condition (entries removed at the first cross)'] = guard_location()
    out['V doubles split between two pairs (not registered)'] = split_doubles()
    out['two receivers from the V-doubled lineage (not registered)'] = two_from_v()
    out['the seed paid in four doubles'] = four_doubles_of_the_seed()
    out['compute'] = dict(seconds=round(time.time() - t0, 2),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k not in ('schedules', 'one table')}, indent=1, default=list))


if __name__ == '__main__':
    main()
