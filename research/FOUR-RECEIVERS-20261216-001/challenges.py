"""Ticket A, the challenges added before the freeze (design.md, "Extra challenges").

Run from the repository root:
    prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/challenges.py
Writes challenges.json beside this file.

1. The conversion identity t = x + y + 1 + r1 + r2 + r3 (mod 2) on a separate bed where
   the joint parity t of two mixed sixes A, B is tied to an outside pair, with no odd
   test on the three cross issues, and the same on a bed where A, B are the two doubles
   of one six V (the V-derived pair).
2. One cross sign left free on the V-derived pair of issues, in the full preparation:
   the refusal should be lost.
3. AB collected last on both histories; that newest issue read odd; part sizes of the
   remaining three; and the exact chance, over the next two global draws, that both
   payers of draw two were issued at draw one.
"""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import json
import resource
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare as P  # noqa: E402
from prepare import law  # noqa: E402

OUT = Path(__file__).with_name('challenges.json')


def symmetric_table(groups, allowed):
    """Diagram of the missing words on whole groups (names increasing, groups in
    increasing name order, all names consecutive from 1) that depend only on the group
    weights: allowed(weights) says whether a weight vector is missing."""
    top = sum(len(g) for g in groups)
    assert [x for g in groups for x in g] == list(range(1, top + 1))

    def build(k, prefix):
        # k groups already fixed from the top; build the table on groups[:len-k]
        if k == len(groups):
            return int(allowed(tuple(reversed(prefix))))
        g = groups[len(groups) - 1 - k]
        rows = tuple(build(k + 1, prefix + [w]) for w in range(len(g) + 1))
        return law.place(rows, g[-1])
    return build(0, [])


def table_rows(h, groups):
    rows, rests = P.by_weights(h, groups)
    assert rests <= {1}
    return set(rows)


# ---------------------------------------------------------------------------
# 1. The conversion identity
# ---------------------------------------------------------------------------
def identity_bed():
    Z = [[1], [2]]
    A, B = list(range(3, 9)), list(range(9, 15))

    def allowed(w):
        z1, z2, a, b = w
        return 0 < a < 6 and 0 < b < 6 and (z1 + z2 + a + b) % 2 == 1   # t = pi(A)+pi(B) = 1+z1+z2
    h = symmetric_table(Z + [A, B], allowed)
    plan = P.Plan(next_birth=2)          # names 1..14 are taken; new issues start at 15
    R = [plan.pay(A[j], B[j], 'cross %d' % (j + 1)) for j in range(3)]
    D1 = plan.pay(A[3], A[4], 'double of A')
    D2 = plan.pay(B[3], B[4], 'double of B')
    r = P.Run(h, next_birth=2)
    assert r.run(plan.steps)
    x, y = A[5], B[5]
    groups = [[1], [2], [x], [y]] + [list(g) for g in R] + [list(D1), list(D2)]
    rows = table_rows(r.h, groups)

    def predicted(w):
        z1, z2, xx, yy, r1, r2, r3, d1, d2 = w
        t = (1 + z1 + z2) % 2
        return (all(0 < v < 6 for v in (r1, r2, r3, d1, d2)) and d1 % 2 == 0 and d2 % 2 == 0
                and t == (xx + yy + 1 + r1 + r2 + r3) % 2)
    space = list(product(*(range(len(g) + 1) for g in groups)))
    pred = {w for w in space if predicted(w)}
    return dict(start='mixed A, B with pi(A)+pi(B) = 1 + z1 + z2 on an outside pair (z1, z2)',
                payments=[list(s['pair']) for s in plan.steps],
                missing_weight_vectors=len(rows),
                identity_and_mixing_exact=rows == pred,
                description='missing exactly when the three cross issues and the two doubles are mixed, '
                            'the doubles even, and t = x + y + 1 + r1 + r2 + r3')


def v_bed(tested):
    """V mixed with pi(V) = 1 + z1 + z2; double V twice to make A, B; convert A, B with
    three crosses, an odd test on each cross issue listed in `tested`, and the two
    doubles; then collect U from V's last two and P from the two survivors."""
    Z = [[1], [2]]
    V = list(range(3, 9))
    h = symmetric_table(Z + [V], lambda w: 0 < w[2] < 6 and (w[0] + w[1] + w[2]) % 2 == 1)
    plan = P.Plan(next_birth=1)
    A = plan.pay(V[0], V[1], 'V double 1')
    B = plan.pay(V[2], V[3], 'V double 2')
    R = [plan.pay(A[j], B[j], 'cross %d' % (j + 1)) for j in range(3)]
    for j in tested:
        plan.five(R[j], 'odd test cross %d' % (j + 1))
    plan.pay(A[3], A[4], 'double of A')
    plan.pay(B[3], B[4], 'double of B')
    U = plan.pay(V[4], V[5], 'collect U')
    Pp = plan.pay(A[5], B[5], 'collect P')
    r = P.Run(h, next_birth=1)
    assert r.run(plan.steps)
    free = [list(R[j]) for j in range(3) if j not in tested]
    groups = [[1], [2], list(U), list(Pp)] + free
    proj = P.parity_projection(r.h, groups)
    return dict(tested=[j + 1 for j in tested],
                sign_lists_z1_z2_u_p_free=sorted(''.join(map(str, v)) for v in proj),
                U_and_P_odd_together=any(v[2] == v[3] == 1 for v in proj))


# ---------------------------------------------------------------------------
# 2. One sign left free on the V-derived pair, in the full preparation
# ---------------------------------------------------------------------------
def free_sign(history, mode):
    pair_index = 0 if history == 1 else 1          # AB on the first history, CD on the second
    d = P.preparation(history, free_sign=(mode, pair_index, 0))
    r = P.Run()
    assert r.run(d['plan'].steps)
    rec = dict(zip('UPQR', d['receivers']))
    target = 'P' if history == 1 else 'Q'
    ps = P.menu_parts(r.h)
    rp = next(p for p in ps if rec['U'][0] in p)
    groups = [list(rec[k]) for k in 'UPQR']
    free = [t for t in d['tests'] if t['kind'] != 'five']
    extra = sorted(rp - set(sum(groups, [])))
    proj = P.parity_projection(r.h, groups)
    plan = P.Plan(next_birth=r.k)
    plan.reader(rec['U'], 'read U')
    plan.reader(rec[target], 'read ' + target)
    run = P.Run(r.h, next_birth=r.k)
    ok = run.run(plan.steps)
    return dict(history=history, mode=mode, left_free=free[0]['label'],
                payments_before_collection=d['collect_at'], population_at_collection=len(law.labels(r.h)),
                receiver_part_size=len(rp), other_names_in_receiver_part=len(extra),
                sign_lists=sorted(''.join(map(str, v)) for v in proj),
                read='U then ' + target, reading_pays=ok,
                last=run.rows[-1]['pair'], last_named=run.rows[-1]['named'])


# ---------------------------------------------------------------------------
# 3. AB collected last; the newest issue read odd; two global draws
# ---------------------------------------------------------------------------
def record_chance(h, next_birth, check_all=True):
    """Exact chance, over two global draws from h, that both payers of the second draw
    were issued at the first.  Pairs are grouped by part and by the births of the two
    payers (unspent names of one birth are interchangeable); every class is priced by a
    representative, and with check_all a second representative must agree."""
    adj, deg, e, offers = law.menu(h)
    ps = P.menu_parts(h)
    classes = {}
    count = 0
    for p in ps:
        names = sorted(p)
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                assert adj[x] >> y & 1
                count += 1
                key = (min(p), *sorted((P.birth(x), P.birth(y))))
                classes.setdefault(key, []).append((x, y))
    assert count == offers, 'some legal pair crosses two parts'
    new = P.first_name(next_birth)
    issue = list(range(new, new + 6))
    total = Q(0)
    table = []
    for key, pairs in sorted(classes.items()):
        vals = []
        for x, y in pairs[:2] if check_all else pairs[:1]:
            price = (Q(1, deg[x]) + Q(1, deg[y])) / e
            u = law.pay(h, x, y, new)
            assert u
            adj2, deg2, e2, _ = law.menu(u)
            assert e2 == len(law.labels(u))
            within = Q(0)
            npairs = 0
            for i, a in enumerate(issue):
                for b in issue[i + 1:]:
                    if adj2[a] >> b & 1:
                        within += (Q(1, deg2[a]) + Q(1, deg2[b])) / e2
                        npairs += 1
            part = next(len(q) for q in P.menu_parts(u) if new in q)
            vals.append((price, within, part, npairs, e2))
            for fn in (law.fixes, law.intersect, law.pay, law.menu, law.differs_once, law.common):
                fn.cache_clear()
        assert len(set(vals)) == 1, ('class not symmetric', key)
        price, within, part, npairs, e2 = vals[0]
        total += len(pairs) * price * within
        table.append(dict(part_first=key[0], part_size=len(next(q for q in ps if key[0] in q)), births=list(key[1:]),
                          pairs=len(pairs), named=str(price), new_issue_part=part, pairs_within_new_issue=npairs,
                          eligible_after=e2, second_draw_within=str(within)))
    return total, table, e


def newest_last(history):
    d = P.preparation(history, collect_order=(0, 2, 3, 1))   # U, Q, R, then P (the AB pair) last
    r = P.Run()
    assert r.run(d['plan'].steps)
    rec = dict(zip('UPQR', d['receivers']))
    newest = max(rec, key=lambda k: rec[k][0])
    assert newest == 'P'
    groups = [list(rec[k]) for k in 'UPQR']
    rows, rests = P.by_weights(r.h, groups)
    signs = sorted({P.sign(w) for w in rows})
    plan = P.Plan(next_birth=r.k)
    plan.reader(rec['P'], 'read the newest issue')
    run = P.Run(r.h, next_birth=r.k)
    ok = run.run(plan.steps)
    assert ok
    ps = P.menu_parts(run.h)
    rest = {k: rec[k] for k in 'UQR'}
    blocks = sorted(sorted(k for k in rest if set(rest[k]) <= p) for p in ps if any(set(rest[k]) <= p for k in rest))
    sizes = sorted(len(p) for p in ps if any(set(rest[k]) <= p for k in rest))
    t0 = time.time()
    chance, table, e = record_chance(run.h, run.k)
    return dict(history=history, collection_order='U, Q, R, P', signs_at_collection=signs,
                collection_named=str(P.products(r.rows, 'named')), collection_origins=str(P.products(r.rows, 'origins')),
                reader=[dict(pair=row['pair'], named=row['named'], origins=row['origins']) for row in run.rows],
                reader_named=str(P.products(run.rows, 'named')), reader_origins=str(P.products(run.rows, 'origins')),
                remaining_three_parts=blocks, remaining_three_part_sizes=sizes,
                population_at_cut=e, record_chance=str(chance), record_chance_float=float(chance),
                classes=table, seconds=round(time.time() - t0, 2))


def main():
    t0 = time.time()
    out = {}
    out['conversion identity on a separate bed'] = identity_bed()
    assert out['conversion identity on a separate bed']['identity_and_mixing_exact']
    out['V-derived bed'] = {'all three cross signs tested': v_bed([0, 1, 2]),
                            'first cross sign left free': v_bed([1, 2]),
                            'no cross sign tested': v_bed([])}
    print('beds', round(time.time() - t0, 2), flush=True)
    out['one sign left free in the preparation'] = [free_sign(h, m) for h in (1, 2) for m in ('skip', 'replace')]
    print('free signs', round(time.time() - t0, 2), flush=True)
    a = newest_last(1)
    print('newest 1', round(time.time() - t0, 2), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)
    b = newest_last(2)
    print('newest 2', round(time.time() - t0, 2), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)
    diff = Q(a['record_chance']) - Q(b['record_chance'])
    out['newest issue collected last'] = dict(first=a, second=b, difference_first_minus_second=str(diff))
    out['compute'] = dict(seconds=round(time.time() - t0, 2),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'newest issue collected last'}, indent=1, default=list))
    for x in (a, b):
        print(x['history'], x['signs_at_collection'], x['remaining_three_parts'], x['remaining_three_part_sizes'],
              x['record_chance'], x['record_chance_float'])
    print('difference', diff, float(diff))


if __name__ == '__main__':
    main()
