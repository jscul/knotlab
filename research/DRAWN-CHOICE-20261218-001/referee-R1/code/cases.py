"""Referee R1: rerun the branches and controls of DRAWN-CHOICE-20261218-001 with the referee's code.

One case per process (the law's node table is never freed):
    cases.py --case <name>      writes referee-R1/out/case_<name>.json
Cases (pairs written in names, from the preregistration):
    UP (490, 514), UQ (490, 538)                       the two branches
    UP-R, UQ-R: then (562, 579)                         the erasing payment
    UP-within, UQ-within: the spending's copies within  the copy in the spending
    wT-UP (491, 515), wT-UQ (491, 539) after the within transfer
    UP-reverse, UQ-reverse                              the spending in reverse order
    UU (490, 501), QQ (538, 549)                        a pair inside one issue's descendants
    UP2 (501, 525), UQ2 (501, 549)                      a second pair of each class
The spending is written by the referee from the preregistration's text ("The spending schedule"):
the across (or within) copy of every intact output, issues in the order U, P, Q, R, names in
increasing order; then, issue by issue and A5, B5, C (and a non-intact output), then the drawn
payments' sixes, the group's living names paid two by two in increasing order, an odd last name
with the first name issued by the group's first double.
"""
from fractions import Fraction as F
from math import prod
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

law = core.law
OUTD = Path(__file__).resolve().parent.parent / 'out'
T0 = time.time()
KINDS = ('A5', 'B5', 'C', 'D')

CASES = {
    'UP': dict(pays=[(490, 514)]), 'UQ': dict(pays=[(490, 538)]),
    'UP-R': dict(pays=[(490, 514), (562, 579)]), 'UQ-R': dict(pays=[(490, 538), (562, 579)]),
    'UP-within': dict(pays=[(490, 514)], copy='within'), 'UQ-within': dict(pays=[(490, 538)], copy='within'),
    'wT-UP': dict(pays=[(491, 515)], transfer='within'), 'wT-UQ': dict(pays=[(491, 539)], transfer='within'),
    'UP-reverse': dict(pays=[(490, 514)], order='reverse'), 'UQ-reverse': dict(pays=[(490, 538)], order='reverse'),
    'UU': dict(pays=[(490, 501)]), 'QQ': dict(pays=[(538, 549)]),
    'UP2': dict(pays=[(501, 525)]), 'UQ2': dict(pays=[(501, 549)]),
    'UR': dict(pays=[(490, 562)]),
}


def tick(m):
    print('%7.1f s %s' % (time.time() - T0, m), flush=True)


def dparts(h, desc):
    return sorted((len(p) for p in core.parts(h) if p & desc), reverse=True)


def table_form(h, G, desc_low):
    pv = core.parity_vectors(h, G)
    fr = core.frontier(h, desc_low)
    if len(fr) != 1:
        return pv, None, None
    cnt = core.count_to(h, next(iter(fr)))
    exp = sum(prod(core.mixed(len(g), b) for g, b in zip(G, v)) for v in pv)
    return pv, cnt == exp, cnt


def run_case(name):
    c = CASES[name]
    S = core.build_S(within=(c.get('transfer') == 'within'))
    h0 = S['h']
    keys = core.gkeys()
    groups = {k: list(S['groups'][k]) for k in keys}
    outputs = {X: list(S['groups'][(X, 'D')]) for X in core.ISS}
    issue_of = {x: k[0] for k in keys for x in groups[k]}
    desc_low = min(issue_of)
    ext0 = core.frontier(h0, desc_low)
    run = core.Run(h0, S['nxt'])
    out = dict(case=name, pays=c['pays'], transfer=c.get('transfer', 'across'), copy=c.get('copy', 'across'),
               order=c.get('order', 'forward'))
    # the drawn payment(s)
    sixes, drawn = [], []
    for n, (x, y) in enumerate(c['pays']):
        Z, row = run.pay(x, y)
        assert Z is not None, ('drawn payment refused', x, y)
        if n == 0:
            row['uniform_over_legal_pairs'] = str(F(1, law.menu(h0)[3]))
        drawn.append(row)
        for k in groups:
            groups[k] = [z for z in groups[k] if z not in (x, y)]
        key = ('Z%d' % (n + 1), 'Z')
        sixes.append((key, Z))
        for z in Z:
            issue_of[z] = issue_of[y]          # bookkeeping: with the second payer's issue
    h1 = run.h
    out['drawn'] = drawn
    alive = sorted(set(x for g in groups.values() for x in g) | set(z for _, Z in sixes for z in Z))
    out['names alive just after'] = len(alive)
    out['descendant parts just after'] = dparts(h1, set(alive))
    G1 = [sorted(groups[k]) for k in keys if groups[k]] + [Z for _, Z in sixes]
    G1keys = ['%s.%s' % k for k in keys if groups[k]] + [k[0] for k, _ in sixes]
    pv1, form1, cnt1 = table_form(h1, G1, desc_low)
    out['just after: groups'] = G1keys
    out['just after: sizes'] = [len(g) for g in G1]
    out['just after: parity vectors'] = sorted(core.s(v) for v in pv1)
    out['just after: every mixed word of the parity vectors'] = form1
    out['just after: missing words at one exterior'] = cnt1
    intact = [X for X in core.ISS if all(z in groups[(X, 'D')] for z in outputs[X])]
    out['just after: intact outputs'] = intact
    out['just after: output lists'] = sorted(core.s(v) for v in core.parity_vectors(h1, [outputs[X] for X in intact]))
    tick('just after')
    # ---------------------------------------------------------------- write the spending
    within = c.get('copy') == 'within'
    plan = []          # entries: ('pay', x, y, block) or ('copy', X)

    def copy_steps(X):
        x = sorted(outputs[X])
        # pairs given as functions of the issued sixes so far, resolved at execution
        return [('copyA', X, x[0], x[1]), ('copyB', X, x[2], x[3]), ('copyC', X), ('copyD', X, x[4], x[5])]

    others = [(k, sorted(groups[k])) for k in keys if groups[k] and not (k[1] == 'D' and k[0] in intact)]
    others += [(k, list(Z)) for k, Z in sixes]

    def double_steps(k, g):
        st = []
        g = list(g)
        while len(g) >= 2:
            st.append(('dbl', k, g[0], g[1]))
            g = g[2:]
        if g:
            st.append(('odd', k, g[0]))
        return st
    if c.get('order', 'forward') == 'forward':
        for X in intact:
            plan += copy_steps(X)
        for k, g in others:
            plan += double_steps(k, g)
    else:
        for k, g in reversed(others):
            plan += double_steps(k, g)
        for X in reversed(intact):
            plan += copy_steps(X)
    block = {}
    for k in keys:
        for x in groups[k]:
            block[x] = k
    for k, Z in sixes:
        for z in Z:
            block[z] = k
    newest, copyst, firstdbl = {}, {}, {}
    rows = []
    ok = True
    perissue = {X: 0 for X in core.ISS}
    for stp in plan:
        kind = stp[0]
        if kind == 'copyA' or kind == 'copyB' or kind == 'copyD':
            X, x, y = stp[1], stp[2], stp[3]
        elif kind == 'copyC':
            X = stp[1]
            A, B = copyst[X]['A'], copyst[X]['B']
            x, y = (A[0], A[1]) if within else (A[0], B[0])
        elif kind == 'dbl':
            x, y = stp[2], stp[3]
        else:
            x, y = stp[2], firstdbl[stp[1]][0]
        assert block[x] == block[y], ('a spending payment across blocks', stp)
        Z, row = run.pay(x, y)
        row['step'] = kind
        rows.append(row)
        if Z is None:
            ok = False
            break
        b = block[x]
        perissue[issue_of[x]] += 1
        for z in Z:
            block[z] = b
            issue_of[z] = issue_of[x]
        if kind.startswith('copy'):
            copyst.setdefault(stp[1], {})[kind[-1]] = Z
            if kind == 'copyD':
                newest[stp[1]] = Z
        elif kind == 'dbl' and stp[1] not in firstdbl:
            firstdbl[stp[1]] = Z
    out['spending'] = dict(payments=len(rows), all_legal=ok, named=str(core.product_named(rows)) if ok else '0',
                           payments_per_issue=perissue, pairs=[r['pair'] for r in rows])
    if not ok:
        out['spending']['refused'] = rows[-1]
        return out
    h2 = run.h
    tick('spent')
    liv2 = set(core.living(h2))
    out['every name alive just after is spent'] = not (set(alive) & liv2)
    desc2 = {z for z in block if z in liv2}
    out['descendant names after'] = len(desc2)
    out['living after'] = len(liv2)
    out['descendant parts after'] = dparts(h2, desc2)
    out['exterior unchanged'] = core.frontier(h2, desc_low) == ext0
    lin = [sorted(z for z in desc2 if issue_of[z] == X) for X in core.ISS]
    out['totals over each issue descendants'] = sorted(core.s(v) for v in core.parity_vectors(h2, lin))
    NX = [X for X in core.ISS if X in newest]
    out['newest outputs'] = {X: newest[X] for X in NX}
    out['newest output lists'] = dict(outputs=NX, lists=sorted(core.s(v) for v in core.parity_vectors(h2, [newest[X] for X in NX])))
    fr = core.frontier(h2, desc_low)
    out['missing words at one exterior after'] = core.count_to(h2, next(iter(fr))) if len(fr) == 1 else None
    # ---------------------------------------------------------------- readings, each from the spent state
    def reader(r, X):
        x = sorted(newest[X])
        a, rw1 = r.pay(x[0], x[1])
        rws = [rw1]
        if a is None:
            return rws
        b, rw2 = r.pay(x[2], x[3]); rws.append(rw2)
        if b is None:
            return rws
        cc, rw3 = r.pay(x[4], a[0]); rws.append(rw3)
        if cc is None:
            return rws
        d, rw4 = r.pay(x[5], b[0]); rws.append(rw4)
        return rws

    def five(r, X):
        x = sorted(newest[X])
        y, r1 = r.pay(x[0], x[1]); rws = [r1]
        if y is None:
            return rws
        z, r2 = r.pay(x[2], x[3]); rws.append(r2)
        if z is None:
            return rws
        q, r3 = r.pay(y[0], y[1]); rws.append(r3)
        if q is None:
            return rws
        _, r4 = r.pay(x[4], y[2]); rws.append(r4)
        if _ is None:
            return rws
        _, r5 = r.pay(z[0], q[0]); rws.append(r5)
        return rws

    def summ(rws, need):
        pays = len(rws) == need and all(r['legal'] for r in rws)
        ref = next((dict(at=k + 1, pair=r['pair'], degrees=r['degrees']) for k, r in enumerate(rws) if not r['legal']), None)
        return dict(pays=pays, refused=ref, prices=[r['named'] for r in rws],
                    named=str(core.product_named(rws)) if pays else '0')
    reads, fives = {}, {}
    for X in NX:
        reads[X] = summ(reader(core.Run(h2, run.nxt), X), 4)
        if name in ('UP', 'UQ'):
            fives[X] = summ(five(core.Run(h2, run.nxt), X), 5)
    out['reader'] = reads
    out['verdicts'] = {X: reads[X]['pays'] for X in NX}
    out['five-payment test'] = fives
    if name == 'UP':
        seqs = {}
        for seq in ('QR', 'RQ'):
            r = core.Run(h2, run.nxt)
            rws = []
            for X in seq:
                rr = reader(r, X)
                rws += rr
                if not (len(rr) == 4 and all(q['legal'] for q in rr)):
                    break
            seqs[seq] = summ(rws, 8)
        out['sequences on one copy'] = seqs
    tick('read')
    out['_pv1'] = [list(v) for v in pv1]
    out['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          diagram_nodes=len(law.nodes))
    return out


def main():
    nm = sys.argv[sys.argv.index('--case') + 1]
    o = run_case(nm)
    (OUTD / ('case_%s.json' % nm)).write_text(json.dumps(o, indent=1, default=list))
    print(json.dumps({k: v for k, v in o.items() if not k.startswith('_')}, indent=1, default=list)[:6000])


if __name__ == '__main__':
    main()
