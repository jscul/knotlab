"""Ticket B of FOUR-RECEIVERS-20261216-001 (B544): the turnover test.

Run from the repository root:
    prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/turnover.py
Writes turnover.json beside this file.  Add --no-record to skip the two-draw record of the
last-birth control (the only slow part).

From the collected cut of the first test (prepare.preparation, 80 payments, 328 names) on
each history, the frozen transfer: in the order U, P, Q, R double the issue on its first two
names and on its next two, pay the first name of each new issue together, then pay the
issue's last two names; the fourth birth is the output.  Then, all from the factored table of
the whole state: the parity vectors of the sixteen groups, the sign lists the outputs allow,
the companions' totals, the totals over each issue's 22 descendants, the lists by companions'
totals, the weights on the outputs, one supporting exterior for each old sign of each issue;
the readings on fresh copies; the registered controls; the within choice of prediction 6;
the ordinary rule with links given the actual parts; the surviving companions; the second
replacement; the second history as a check of the code; the last-birth control.

Functions of the first test relied on (prepare.py): Plan (schedules written before any
table), preparation (the two histories to the cut), Run (only to build the cut), menu_parts,
part_of, parity_projection, by_weights, one_word, first_name, birth; and through it the exact
update words.pay / words.step / words.menu of COMBINE-AGAIN-20261215-001.  Each is checked
where it is used: the cut against collect.json, every payment's legality three ways (menu,
non-empty result, two missing words differing on exactly the pair at one exterior), the
parity projection against an exact count of missing words, and the local tables against the
copy's one-issue tables recomputed from the law in entrance_check.json.
"""
from fractions import Fraction as Q
from itertools import product
from math import comb, prod
from pathlib import Path
import json
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prepare as P  # noqa: E402
from prepare import law  # noqa: E402

OUT = HERE / 'turnover.json'
ISSUES = 'UPQR'
KINDS = ('A-rest', 'B-rest', 'C')
T0 = time.time()


def s(v):
    return ''.join(map(str, v))


def tick(msg):
    print('%7.1f s  %s' % (time.time() - T0, msg), flush=True)


# ---------------------------------------------------------------------------
# The cut and the schedules (written before any table of the transfer is computed)
# ---------------------------------------------------------------------------
def cut(history, collect_order=(0, 1, 2, 3)):
    d = P.preparation(history, collect_order=collect_order)
    r = P.Run()
    assert r.run(d['plan'].steps)
    return d, r, dict(zip(ISSUES, d['receivers']))


def plan_copy(plan, X, label, within=False):
    """The four-payment copy of the copy record on the six names X."""
    A = plan.pay(X[0], X[1], label + ' double 1')
    B = plan.pay(X[2], X[3], label + ' double 2')
    C = plan.pay(A[0], A[1] if within else B[0], label + (' within' if within else ' cross'))
    D = plan.pay(X[4], X[5], label + ' output')
    comps = [list(A[2:]), list(B), list(C)] if within else [list(A[1:]), list(B[1:]), list(C)]
    return dict(A=list(A), B=list(B), C=list(C), D=list(D), comps=comps, groups=comps + [list(D)],
                within=within)


def transfer_plan(k, sources, order=ISSUES, within=()):
    plan = P.Plan(next_birth=k)
    copies = {X: plan_copy(plan, sources[X], 'copy of %s:' % X, X in within) for X in order}
    return plan, copies


def reader_plan(k, sixes, order, label='read output of'):
    plan = P.Plan(next_birth=k)
    rd = {X: plan.reader(sixes[X], '%s %s' % (label, X)) for X in order}
    return plan, rd


# ---------------------------------------------------------------------------
# Execution with every competitor; a refusal ends the schedule and is recorded
# ---------------------------------------------------------------------------
def legal_by_words(h, x, y):
    """Third test of legality: two missing words differ on exactly {x, y} (law.witness)."""
    return law.witness(h, x, y) is not None


def execute(h, k, steps, family=None):
    rows, states = [], [h]
    fam = set(family) if family is not None else None
    for st in steps:
        x, y = st['pair']
        first = P.first_name(k)
        assert st['names'][0] == first and st['birth'] == k
        adj, deg, e, offers = law.menu(h)
        living = law.labels(h)
        assert e == len(living), 'some living name has no partner'
        ps = P.menu_parts(h)
        px, py = P.part_of(ps, x), P.part_of(ps, y)
        nxt, row = law.step(h, (x, y), first)
        offered = bool(adj[x] >> y & 1)
        assert offered == bool(nxt) == legal_by_words(h, x, y)
        row = dict(row)
        row.update(label=st['label'], living=len(living), sizes=sorted(len(p) for p in ps),
                   part=len(px), same_part=px == py, payer_births=[P.birth(x), P.birth(y)],
                   paid=bool(nxt), complete_menu=all(deg[i] == len(P.part_of(ps, i)) - 1 for i in living))
        if fam is not None:
            assert {x, y} <= fam
            row['family'] = len(fam)
            row['family_named'] = str((Q(1, deg[x]) + Q(1, deg[y])) / len(fam)) if nxt else '0'
        rows.append(row)
        if not nxt:
            return dict(ok=False, rows=rows, states=states, h=h, k=k, family=fam,
                        refused=dict(at=len(rows), pair=[x, y], degrees=[deg[x], deg[y]],
                                     parts=[len(px), len(py)], same_part=px == py))
        h = nxt
        k += 1
        states.append(h)
        if fam is not None:
            fam = (fam - {x, y}) | set(st['names'])
    return dict(ok=True, rows=rows, states=states, h=h, k=k, family=fam, refused=None)


def prices(rows, keys=('named', 'origins', 'family_named')):
    out = {}
    for key in keys:
        if all(key in r for r in rows):
            v = Q(1)
            for r in rows:
                v *= Q(r[key])
            out[key] = str(v)
    return out


def brief_rows(rows):
    keep = ('label', 'pair', 'paid', 'living', 'eligible', 'part', 'same_part', 'degrees', 'named', 'slots',
            'origins', 'family', 'family_named', 'payer_births', 'complete_menu')
    return [{k: r[k] for k in keep if k in r} for r in rows]


# ---------------------------------------------------------------------------
# Readers of the table
# ---------------------------------------------------------------------------
def mixed_count(n, parity):
    return sum(comb(n, w) for w in range(1, n) if w % 2 == parity)


def frontier(h, top):
    """Nodes first reached below the names in `top` (all of which lie above every other
    living name).  One non-zero node means the names in `top` are a separate factor."""
    seen, out, stack = set(), set(), [h]
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        if n > 1 and law.nodes[n][0] in top:
            stack.extend(law.nodes[n][1:])
        else:
            out.add(n)
    return out - {0}


def count_words(h):
    memo = {0: 0, 1: 1}
    order, stack = [], [h]
    while stack:
        n = stack.pop()
        if n in memo or n in order:
            continue
        order.append(n)
        stack.extend(law.nodes[n][1:])
    for n in sorted(set(order), key=lambda m: law.nodes[m][0]):
        _, a, b = law.nodes[n]
        memo[n] = memo[a] + memo[b]
    return memo[h]


def assign(names_bits):
    return tuple(sorted(names_bits, reverse=True))


def canonical_word(groups, vector):
    """Weight 1 for an odd group and 2 for an even one: mixed for every group of three or more."""
    out = []
    for g, p in zip(groups, vector):
        w = 1 if p else 2
        out += [(x, int(j < w)) for j, x in enumerate(sorted(g))]
    return out


def labelled_parts(h, labels):
    """Parts of h, each described by the labelled groups it contains (and leftovers)."""
    ps = P.menu_parts(h)
    out = []
    for p in ps:
        inside = [name for name, g in labels.items() if g and set(g) <= p]
        rest = len(p) - sum(len(labels[n]) for n in inside)
        if not inside:
            continue
        out.append(dict(size=len(p), holds=inside, other_names=rest))
    return sorted(out, key=lambda z: (-z['size'], z['holds']))


def composition(lists, kd_pairs):
    """All (kappa list, output list) after the copy of every issue, from the one-issue
    pairs (companions' total, output sign) at each source sign."""
    res = set()
    for sg in lists:
        for combo in product(*(sorted(kd_pairs[X][b]) for X, b in zip(ISSUES, sg))):
            res.add((tuple(a for a, _ in combo), tuple(b for _, b in combo)))
    return res


def below(a, b):
    return all(x <= y for x, y in zip(a, b))


def analyse(h, copies, collected, extended=True):
    """The table after a transfer, from the factored table of the whole state."""
    out = {}
    groups16 = [g for X in ISSUES for g in copies[X]['groups']]
    names88 = set(x for g in groups16 for x in g)
    living = set(law.labels(h))
    assert names88 <= living
    out['living'] = len(living)
    ps = P.menu_parts(h)
    holder = [p for p in ps if p & names88]
    out['parts'] = sorted(len(p) for p in ps)
    out['parts holding the descendants'] = [dict(size=len(p), descendants=len(p & names88)) for p in holder]
    fr = frontier(h, names88)
    out['descendants are a separate factor'] = len(fr) == 1 and len(holder) == 1 and holder[0] == names88
    pv = P.parity_projection(h, groups16)
    out['parity vectors of the sixteen groups'] = len(pv)
    # the composition of entrance_check.json's one-issue vector lists with the collected lists
    _, tables = one_issue_tables()
    kinds = ['within' if copies[X]['within'] else 'across' for X in ISSUES]
    predicted = set()
    for sg in collected:
        for combo in product(*(tables[k, b]['vectors'] for k, b in zip(kinds, sg))):
            predicted.add(tuple(int(c) for v in combo for c in v))
    out['parity vectors equal the composition of the one-issue tables with the collected lists'] = pv == predicted
    # exactness: count the missing words on the descendants at one exterior
    if extended and len(fr) == 1:
        ext = P.one_word(next(iter(fr)))
        block = law.fixes(h, assign(ext.items()))
        assert set(law.labels(block)) == names88
        expected = sum(prod(mixed_count(len(g), b) for g, b in zip(groups16, v)) for v in pv)
        got = count_words(block)
        mixed = all(not law.fixes(block, assign([(x, c) for x in g])) for g in groups16 for c in (0, 1))
        out['missing words on the descendants at one exterior'] = got
        out['every mixed word of the listed parity vectors, and nothing else'] = (got == expected and mixed)
        out['every group mixed in every missing word'] = mixed
    kd = lambda v, i: (sum(v[4 * i:4 * i + 3]) % 2, v[4 * i + 3])  # noqa: E731
    pairs = {(tuple(kd(v, i)[0] for i in range(4)), tuple(kd(v, i)[1] for i in range(4))) for v in pv}
    outs = sorted({d for _, d in pairs})
    kap = sorted({k for k, _ in pairs})
    tot = sorted({tuple((a + b) % 2 for a, b in zip(k, d)) for k, d in pairs})
    by_k, by_d = {}, {}
    for k, d in pairs:
        by_k.setdefault(k, set()).add(d)
        by_d.setdefault(d, set()).add(k)
    closure = sorted(d for d in product((0, 1), repeat=4) if any(below(d, c) for c in collected))
    excluded = [d for d in product((0, 1), repeat=4) if d not in outs]
    minimal = [d for d in excluded if not any(e != d and below(e, d) for e in excluded)]
    out['pairs (companions totals, output signs)'] = len(pairs)
    out['output sign lists (allowed)'] = [s(d) for d in outs]
    out['output lists are exactly the lists below a collected list'] = outs == closure
    out['companions totals lists'] = [s(k) for k in kap]
    out['companions totals equal the output lists as a set'] = kap == outs
    out['totals over each issue 22 descendants'] = [s(t) for t in tot]
    out['totals are the collected lists'] = tot == sorted(collected)
    out['output lists at each list of companions totals'] = {s(k): sorted(s(d) for d in v) for k, v in sorted(by_k.items())}
    out['most output lists at one list of companions totals'] = max(len(v) for v in by_k.values())
    out['one total parity of the outputs at each list of companions totals'] = all(
        len({sum(d) % 2 for d in v}) == 1 for v in by_k.values())
    out['outputs at all-even companions are the collected lists'] = sorted(by_k.get((0, 0, 0, 0), ())) == sorted(collected)
    out['outputs at companions totals k are the lists s+k for collected s odd wherever k is'] = all(
        sorted(by_k[k]) == sorted(tuple((a + b) % 2 for a, b in zip(c, k)) for c in collected if below(k, c))
        for k in by_k)
    out['companions totals sets left by an output list'] = {s(d): sorted(s(k) for k in v) for d, v in sorted(by_d.items())}
    out['distinct sets of companions totals left by an output list'] = len({frozenset(v) for v in by_d.values()})
    out['minimal sets of outputs never odd together'] = [''.join(X for X, x in zip(ISSUES, d) if x) for d in minimal]
    out['sets of outputs some allowed list makes all odd'] = [
        ''.join(X for X, x in zip(ISSUES, d) if x) or 'none' for d in product((0, 1), repeat=4) if any(below(d, o) for o in outs)]
    out['_pv'] = pv
    out['_pairs'] = pairs
    if extended:
        rows, rests = P.by_weights(h, [copies[X]['D'] for X in ISSUES], symmetry_samples=40, seed=7)
        out['weight vectors on the four outputs'] = len(rows)
        out['distinct remainders left by a weight vector on the outputs'] = len(rests)
        out['weight vectors are exactly the mixed vectors of the output lists'] = set(rows) == {
            w for w in product(range(7), repeat=4)
            if all(0 < x < 6 for x in w) and tuple(x % 2 for x in w) in set(outs)}
    return out


def one_issue_tables():
    """The copy's one-issue tables as entrance_check.json records them (recomputed there from the law)."""
    ec = json.loads((HERE / 'entrance_check.json').read_text())
    t = {}
    for key, v in ec['one-issue tables'].items():
        kind, b = key.split(', source sign ')
        t[kind, int(b)] = dict(missing=v['missing'], vectors=sorted(v['parity vectors, groups in the order listed']),
                               pairs={tuple(p) for p in v["(companions' total, output sign)"]})
    return ec, t


def supporting_exteriors(h, copies, pv):
    """For each issue and each old sign it can carry: one missing word of the whole table,
    and the table on that issue's 22 descendants at the exterior the word gives."""
    _, tables = one_issue_tables()
    groups16 = [g for X in ISSUES for g in copies[X]['groups']]
    names88 = set(x for g in groups16 for x in g)
    fr = frontier(h, names88)
    ext = P.one_word(next(iter(fr)))
    out = {}
    for i, X in enumerate(ISSUES):
        for b in (0, 1):
            v = next((v for v in sorted(pv) if sum(v[4 * i:4 * i + 4]) % 2 == b), None)
            if v is None:
                out['%s sign %d' % (X, b)] = 'not carried'
                continue
            word = dict(ext)
            word.update(canonical_word(groups16, v))
            assert law.fixes(h, assign(word.items())) == 1, 'the constructed word is not missing'
            mine = set(x for g in copies[X]['groups'] for x in g)
            local = law.fixes(h, assign((x, c) for x, c in word.items() if x not in mine))
            assert set(law.labels(local)) == mine
            lv = P.parity_projection(local, copies[X]['groups'])
            kind = 'within' if copies[X]['within'] else 'across'
            ref = tables[kind, b]
            n = count_words(local)
            out['%s sign %d' % (X, b)] = dict(
                parity_vector_of_the_word=s(v), sign_list_of_the_word=s(sum(v[4 * j:4 * j + 4]) % 2 for j in range(4)),
                missing_on_the_22_at_this_exterior=n, vectors=sorted(s(w) for w in lv),
                agrees_with_the_one_issue_table=(n == ref['missing'] and sorted(s(w) for w in lv) == ref['vectors']))
    return out


# ---------------------------------------------------------------------------
# Small helpers on menus
# ---------------------------------------------------------------------------
def offer(h, x, y):
    adj, deg, e, _ = law.menu(h)
    ok = bool(adj[x] >> y & 1)
    return dict(pair=[x, y], offered=ok, degrees=[deg[x], deg[y]],
                named=str((Q(1, deg[x]) + Q(1, deg[y])) / e) if ok else '0', eligible=e)


def exchange_symmetric(h, mapping):
    adj, deg, e, _ = law.menu(h)
    f = lambda x: mapping.get(x, x)  # noqa: E731
    for x in adj:
        nb = {f(j) for j in law.positions(adj[x])}
        if nb != set(law.positions(adj[f(x)])):
            return False
    return True


def block_map(copies, X, Y):
    m = {}
    for gx, gy in zip(copies[X]['groups'], copies[Y]['groups']):
        for a, b in zip(sorted(gx), sorted(gy)):
            m[a], m[b] = b, a
    return m


# ---------------------------------------------------------------------------
# One history
# ---------------------------------------------------------------------------
def history_run(history, record=True):
    res = {}
    d, r, rec = cut(history)
    cj = json.loads((HERE / 'collect.json').read_text())['history %d' % history]
    res['cut'] = dict(living=len(law.labels(r.h)), next_birth=r.k, parts=sorted(len(p) for p in P.menu_parts(r.h)),
                      preparation_named=str(P.products(r.rows, 'named')),
                      preparation_origins=str(P.products(r.rows, 'origins')),
                      agrees_with_collect_json=(str(P.products(r.rows, 'named')) == cj['named']
                                                and str(P.products(r.rows, 'origins')) == cj['origins']))
    rows, rests = P.by_weights(r.h, [list(rec[X]) for X in ISSUES])
    collected = sorted({tuple(x % 2 for x in w) for w in rows})
    res['cut']['collected lists'] = [s(c) for c in collected]
    res['cut']['receiving part separate'] = len(rests) == 1
    tick('history %d: cut' % history)

    # The frozen transfer
    plan, copies = transfer_plan(r.k, rec)
    family = set(x for X in ISSUES for x in rec[X])
    tr = execute(r.h, r.k, plan.steps, family)
    assert tr['ok'], tr['refused']
    hT, kT = tr['h'], tr['k']
    spent = family - set(law.labels(hT))
    res['transfer'] = dict(
        schedule=[dict(label=st['label'], pair=list(st['pair']), names=[st['names'][0], st['names'][-1]]) for st in plan.steps],
        rows=brief_rows(tr['rows']), all_sixteen_legal=all(rw['paid'] for rw in tr['rows']),
        prices_from_the_cut=prices(tr['rows']),
        receiving_names_spent=len(spent), every_receiving_name_spent=spent == family,
        living_after=len(law.labels(hT)), parts_after=sorted(len(p) for p in P.menu_parts(hT)),
        groups={X: dict(A_rest=copies[X]['comps'][0], B_rest=copies[X]['comps'][1], C=copies[X]['C'],
                        output=copies[X]['D']) for X in ISSUES})
    tick('history %d: transfer' % history)
    an = analyse(hT, copies, collected)
    pv, pairs = an.pop('_pv'), an.pop('_pairs')
    res['table after the transfer'] = an
    res['supporting exteriors'] = supporting_exteriors(hT, copies, pv)
    tick('history %d: table' % history)

    outputs = {X: copies[X]['D'] for X in ISSUES}
    desc = set().union(*[set(x for g in copies[X]['groups'] for x in g) for X in ISSUES])
    labels = {}
    for X in ISSUES:
        labels['output of ' + X] = copies[X]['D']
        labels['companions of ' + X] = [x for g in copies[X]['comps'] for x in g]

    # Registered order of work: the parity vectors (above), then the payment between
    # companions with no output and no reader, then the rest.
    cross = {}
    for Y in ('P', 'Q', 'R'):
        cases = {}
        for ku, gu in zip(KINDS, copies['U']['comps']):
            for ky, gy in zip(KINDS, copies[Y]['comps']):
                pl = P.Plan(next_birth=kT)
                new = pl.pay(gu[0], gy[0], 'companion of U with companion of ' + Y)
                ex = execute(hT, kT, pl.steps, desc)
                lab = dict(labels)
                lab['new issue'] = list(new)
                case = dict(pair=[gu[0], gy[0]], paid=ex['ok'], named=ex['rows'][0]['named'])
                if ex['ok']:
                    case['parts'] = sorted(len(p) for p in P.menu_parts(ex['h']))
                    case['labelled'] = labelled_parts(ex['h'], lab)
                    case['output lists'] = sorted(s(v) for v in P.parity_projection(ex['h'], [outputs[X] for X in ISSUES]))
                cases['%s of U with %s of %s' % (ku, ky, Y)] = case
        cross['U with ' + Y] = dict(cases=cases, independent_of_the_companions_taken=len(
            {tuple(c.get('parts', ())) for c in cases.values()}) == 1)
    tick('history %d: payment between companions' % history)

    # Readings on fresh copies of the cut after the sixteen payments
    readings = {}
    runs = {}
    for order in ('U', 'P', 'Q', 'R', 'UP', 'UQ', 'UR', 'UQR', 'UPR'):
        rp, rd = reader_plan(kT, outputs, order)
        ex = execute(hT, kT, rp.steps, desc)
        runs[order] = (rp, rd, ex)
        lab = dict(labels)
        for X in order:
            lab['reader of %s: remainder' % X] = [x for k2 in 'ABCD' for x in rd[X][k2] if x in set(law.labels(ex['h']))]
        readings[order] = dict(pays=ex['ok'], payments_tried=len(ex['rows']), refused=ex['refused'],
                               rows=brief_rows(ex['rows']), prices_from_the_transfer=prices(ex['rows']),
                               parts_after=labelled_parts(ex['h'], lab) if ex['ok'] else None)
    res['readings'] = readings
    # where the permissions first differ: menus invariant under exchanging the descendants of two issues
    sym = {}
    rp, rd, ex = runs['UP']
    for X, Y in (('P', 'Q'), ('P', 'R'), ('Q', 'R')):
        m = block_map(copies, X, Y)
        sym['%s with %s' % (X, Y)] = [exchange_symmetric(ex['states'][j], m) for j in range(5)]
    res['menus invariant under exchanging two issues descendants, after 0..4 payments of the U reader'] = sym
    tick('history %d: readings' % history)

    # Controls registered in the revision
    ctl = {}
    ctl['one payment between companions, no output, no reader'] = cross
    ctl['part holding the outputs after the transfer'] = an['parts holding the descendants']
    hU = runs['U'][2]['h']
    rdU = runs['U'][1]['U']
    livU = set(law.labels(hU))
    labU = dict(labels)
    labU['reader of U: remainder'] = [x for k2 in 'ABCD' for x in rdU[k2] if x in livU]
    del labU['output of U']
    ctl['after the output of U is read odd'] = dict(
        living=len(livU), parts=sorted(len(p) for p in P.menu_parts(hU)), labelled=labelled_parts(hU, labU),
        P_output_with_R_output=offer(hU, outputs['P'][0], outputs['R'][0]),
        Q_output_with_R_output=offer(hU, outputs['Q'][0], outputs['R'][0]),
        P_output_with_Q_output=offer(hU, outputs['P'][0], outputs['Q'][0]),
        named_pair_inside_P_output=offer(hU, outputs['P'][0], outputs['P'][1]),
        named_pair_inside_Q_output=offer(hU, outputs['Q'][0], outputs['Q'][1]),
        named_pair_inside_R_output=offer(hU, outputs['R'][0], outputs['R'][1]))
    res['controls'] = ctl
    tick('history %d: controls' % history)

    # Prediction 6: the within choice in one copy at a time
    p6 = {}
    for X in ISSUES:
        plw, cw = transfer_plan(r.k, rec, within=(X,))
        tw = execute(r.h, r.k, plw.steps, family)
        entry = dict(all_sixteen_legal=tw['ok'], prices_from_the_cut=prices(tw['rows']))
        if tw['ok']:
            aw = analyse(tw['h'], cw, collected, extended=False)
            pvw = aw.pop('_pv')
            aw.pop('_pairs')
            outs = [tuple(map(int, o)) for o in aw['output sign lists (allowed)']]
            rpw, rdw = reader_plan(tw['k'], {Y: cw[Y]['D'] for Y in ISSUES}, 'UP')
            descw = set(x for Y in ISSUES for g in cw[Y]['groups'] for x in g)
            exw = execute(tw['h'], tw['k'], rpw.steps, descw)
            entry.update(parity_vectors=len(pvw), output_lists=len(outs), output_sign_lists=aw['output sign lists (allowed)'],
                         parity_vectors_equal_the_composition=aw['parity vectors equal the composition of the one-issue tables with the collected lists'],
                         descendants_separate=aw['descendants are a separate factor'],
                         outputs_of_U_and_P_odd_together=any(o[0] and o[1] for o in outs),
                         three_outputs_odd_together=any(sum(o) >= 3 for o in outs),
                         totals=aw['totals over each issue 22 descendants'],
                         totals_are_the_collected_lists=aw['totals are the collected lists'],
                         reading_U_then_P=dict(pays=exw['ok'], refused=exw['refused'], prices=prices(exw['rows'])))
        p6['within choice in the copy of ' + X] = entry
    res['prediction 6 controls'] = p6
    tick('history %d: prediction 6' % history)

    # The ordinary rule with links, given the actual roster and parts
    res['ordinary rule'] = ordinary_comparisons(r, plan, tr, hT, kT, runs)
    tick('history %d: ordinary rule' % history)

    # The surviving companions
    res['surviving companions'] = companions(hT, kT, copies, outputs, desc, an)
    tick('history %d: companions' % history)

    # The one run beyond the frozen stop: a second replacement of the four outputs
    pl2, c2 = transfer_plan(kT, outputs)
    t2 = execute(hT, kT, pl2.steps, desc)
    sec = dict(all_sixteen_legal=t2['ok'], prices_from_the_transfer=prices(t2['rows']), rows=brief_rows(t2['rows']))
    if t2['ok']:
        groups12 = ([[x for g in copies[X]['comps'] for x in g] for X in ISSUES]
                    + [[x for g in c2[X]['comps'] for x in g] for X in ISSUES] + [c2[X]['D'] for X in ISSUES])
        tv = P.parity_projection(t2['h'], groups12)
        triples = {(v[0:4], v[4:8], v[8:12]) for v in tv}
        sec.update(triples=len(triples), second_output_lists=sorted({s(t[2]) for t in triples}),
                   second_outputs_are_the_ten=sorted({t[2] for t in triples}) == [tuple(map(int, o)) for o in an['output sign lists (allowed)']],
                   totals_over_second_descendants=sorted({s(tuple((a + b) % 2 for a, b in zip(t[1], t[2]))) for t in triples}),
                   first_outputs_spent=not (set(x for X in ISSUES for x in outputs[X]) & set(law.labels(t2['h']))),
                   living_after=len(law.labels(t2['h'])),
                   parts_after=sorted(len(p) for p in P.menu_parts(t2['h'])))
    res['second replacement'] = sec
    tick('history %d: second replacement' % history)
    return res, dict(d=d, r=r, rec=rec, hT=hT, kT=kT, copies=copies, runs=runs, collected=collected, pv=pv)


def ordinary_comparisons(r, plan, tr, hT, kT, runs):
    def follow(start_parts, steps, law_states, law_rows):
        gs = [frozenset(p) for p in start_parts]
        links = {}
        out = []
        first_div = None
        for j, st in enumerate(steps):
            lawp = sorted(sorted(p) for p in P.menu_parts(law_states[j]))
            mine = sorted(sorted(p) for p in gs)
            same = lawp == mine
            if not same and first_div is None:
                first_div = dict(before_payment=j + 1, label=st['label'], ordinary=sorted(len(p) for p in gs),
                                 law=sorted(len(p) for p in lawp))
            try:
                gs2, links2, row = P.ordinary_update(gs, links, tuple(st['pair']), st['names'][0], True)
            except AssertionError as err:
                out.append(dict(label=st['label'], pair=list(st['pair']), same_parts_before=same,
                                error='the rule is undefined here: ' + repr(err)))
                return out, first_div
            out.append(dict(label=st['label'], pair=list(st['pair']), same_parts_before=same, named=row['named'],
                            law_named=law_rows[j]['named'] if j < len(law_rows) else None))
            if Q(row['named']) == 0:
                break
            gs, links = gs2, links2
            if j + 1 >= len(law_states):
                break
        return out, first_div

    res = {}
    start = P.menu_parts(r.h)
    rows, div = follow(start, plan.steps, tr['states'], tr['rows'])
    res['given the actual parts at the cut, the transfer'] = dict(rows=rows, first_divergence=div,
                                                                    ordinary_refusal=next((x for x in rows if x.get('named') == '0' or 'error' in x), None))
    startT = P.menu_parts(hT)
    for order, (rp, rd, ex) in runs.items():
        rows, div = follow(startT, rp.steps, ex['states'], ex['rows'])
        law_ref = ex['refused']
        res['given the actual parts after the transfer, read ' + order] = dict(
            rows=rows, first_divergence=div, law_refusal=law_ref,
            ordinary_refusal=next((x for x in rows if x.get('named') == '0' or 'error' in x), None))
    # its best chance at the first menu difference: the actual parts just after the U reader
    for order in ('UP', 'UQ', 'UR'):
        rp, rd, ex = runs[order]
        mid = P.menu_parts(ex['states'][4])
        steps = rp.steps[4:]
        st_states = ex['states'][4:]
        rows, div = follow(mid, steps, st_states, ex['rows'][4:])
        res['given the actual parts after the U reader, read ' + order[1]] = dict(
            rows=rows, first_divergence=div, law_refusal=ex['refused'],
            ordinary_refusal=next((x for x in rows if x.get('named') == '0' or 'error' in x), None))
    return res


def companions(hT, kT, copies, outputs, desc, an):
    res = {}
    res['companions totals lists (the projection onto the 64 companions, by issue)'] = an['companions totals lists']
    # one companion spent first, then the outputs of U and then P
    variants = {
        'double inside the C of U': (copies['U']['C'][0], copies['U']['C'][1]),
        'double inside the C of P': (copies['P']['C'][0], copies['P']['C'][1]),
        'double inside the A-rest of U': tuple(copies['U']['comps'][0][:2]),
        'double inside the A-rest of P': tuple(copies['P']['comps'][0][:2]),
        'A-rest of U with A-rest of P': (copies['U']['comps'][0][0], copies['P']['comps'][0][0]),
        'A-rest of U with A-rest of Q': (copies['U']['comps'][0][0], copies['Q']['comps'][0][0]),
    }
    for name, pair in variants.items():
        pl = P.Plan(next_birth=kT)
        pl.pay(pair[0], pair[1], name)
        for X in 'UP':
            pl.reader(outputs[X], 'read output of ' + X)
        ex = execute(hT, kT, pl.steps, desc)
        res['%s, then read the outputs of U and P' % name] = dict(
            first_payment=dict(pair=list(pair), paid=ex['rows'][0]['paid'], named=ex['rows'][0]['named']),
            reading_pays=ex['ok'], refused=ex['refused'], payments=len(ex['rows']))
    # a reading confined to the companions: the reader on the intact companion issue C of U, then of P
    pl = P.Plan(next_birth=kT)
    for X in 'UP':
        pl.reader(copies[X]['C'], 'read the C of ' + X)
    ex = execute(hT, kT, pl.steps, desc)
    res['the reader on the C of U, then on the C of P (companions only)'] = dict(
        pays=ex['ok'], refused=ex['refused'], prices=prices(ex['rows']))
    for X in ISSUES:
        pl = P.Plan(next_birth=kT)
        pl.reader(copies[X]['C'], 'read the C of ' + X)
        ex = execute(hT, kT, pl.steps, desc)
        res['the reader on the C of %s alone' % X] = ex['ok']
    return res


# ---------------------------------------------------------------------------
# Comparison of the two histories (second history = check of the code)
# ---------------------------------------------------------------------------
SWAP = {'P': 'Q', 'Q': 'P', 'U': 'U', 'R': 'R'}


def swap_list(v):
    """Exchange the P and Q positions of a list written in the order U, P, Q, R."""
    return v[0] + v[2] + v[1] + v[3]


def compare_histories(a, b):
    out = {}
    ta, tb = a['table after the transfer'], b['table after the transfer']
    for key in ('output sign lists (allowed)', 'companions totals lists', 'totals over each issue 22 descendants'):
        out[key] = sorted(swap_list(x) for x in ta[key]) == sorted(tb[key])
    for key in ('parity vectors of the sixteen groups', 'pairs (companions totals, output signs)',
                'missing words on the descendants at one exterior', 'weight vectors on the four outputs',
                'distinct remainders left by a weight vector on the outputs',
                'distinct sets of companions totals left by an output list', 'most output lists at one list of companions totals'):
        out[key] = ta.get(key) == tb.get(key)
    out['transfer prices, step by step'] = [x['named'] for x in a['transfer']['rows']] == [x['named'] for x in b['transfer']['rows']]
    out['transfer family prices, step by step'] = [x['family_named'] for x in a['transfer']['rows']] == [x['family_named'] for x in b['transfer']['rows']]
    rd = {}
    for order in a['readings']:
        other = ''.join(SWAP[c] for c in order)
        if other not in b['readings']:
            continue
        ra, rb = a['readings'][order], b['readings'][other]
        rd['%s on the first = %s on the second' % (order, other)] = (
            ra['pays'] == rb['pays'] and [x['named'] for x in ra['rows']] == [x['named'] for x in rb['rows']]
            and [x['family_named'] for x in ra['rows']] == [x['family_named'] for x in rb['rows']])
    out['readings'] = rd
    ca, cb = a['controls'], b['controls']
    au, bu = ca['after the output of U is read odd'], cb['after the output of U is read odd']
    out['after U read odd: parts'] = au['parts'] == bu['parts']
    out['after U read odd: P-R offer on the first = Q-R offer on the second, and Q-R = P-R'] = (
        (au['P_output_with_R_output']['offered'], au['P_output_with_R_output']['named'])
        == (bu['Q_output_with_R_output']['offered'], bu['Q_output_with_R_output']['named'])
        and (au['Q_output_with_R_output']['offered'], au['Q_output_with_R_output']['named'])
        == (bu['P_output_with_R_output']['offered'], bu['P_output_with_R_output']['named']))
    out['after U read odd: pair inside P on the first = inside Q on the second'] = (
        au['named_pair_inside_P_output']['named'] == bu['named_pair_inside_Q_output']['named']
        and au['named_pair_inside_Q_output']['named'] == bu['named_pair_inside_P_output']['named'])
    xa, xb = ca['one payment between companions, no output, no reader'], cb['one payment between companions, no output, no reader']
    out['companion payment U with P on the first = U with Q on the second (parts)'] = (
        [c.get('parts') for c in xa['U with P']['cases'].values()] == [c.get('parts') for c in xb['U with Q']['cases'].values()])
    out['companion payment U with Q on the first = U with P on the second (parts)'] = (
        [c.get('parts') for c in xa['U with Q']['cases'].values()] == [c.get('parts') for c in xb['U with P']['cases'].values()])
    pa, pb = a['prediction 6 controls'], b['prediction 6 controls']
    out['prediction 6 output list counts, X on the first = swap(X) on the second'] = all(
        pa['within choice in the copy of ' + X]['output_lists'] == pb['within choice in the copy of ' + SWAP[X]]['output_lists']
        for X in ISSUES)
    out['prediction 6 output list counts, first'] = {X: pa['within choice in the copy of ' + X]['output_lists'] for X in ISSUES}
    out['prediction 6 output list counts, second'] = {X: pb['within choice in the copy of ' + X]['output_lists'] for X in ISSUES}
    out['second replacement triples'] = a['second replacement'].get('triples') == b['second replacement'].get('triples')
    return out


def node_identities(ctx1, ctx2):
    """The second history's states as nodes of the first history's states, by commutation."""
    out = {}
    d3, r3, rec3 = cut(1, collect_order=(0, 2, 1, 3))
    out['first history collected U, Q-pair, P-pair, R is the second cut (same node)'] = r3.h == ctx2['r'].h
    # the second history's frozen transfer (U, P, Q, R by name) is the first history's U, Q, P, R
    r1 = ctx1['r']
    pl, cp = transfer_plan(r1.k, ctx1['rec'], order='UQPR')
    ex = execute(r1.h, r1.k, pl.steps)
    out['second history after the transfer is the first after U, Q, P, R (same node)'] = ex['h'] == ctx2['hT']
    # and the first history's U, Q, P, R table is its U, P, Q, R table with the descendants of P and Q
    # exchanged: same exterior node, same parity vectors after the exchange, both exact
    names = lambda c: set(x for X in ISSUES for g in c[X]['groups'] for x in g)  # noqa: E731
    fa = frontier(ctx1['hT'], names(ctx1['copies']))
    fb = frontier(ex['h'], names(cp))
    pva = P.parity_projection(ctx1['hT'], [g for X in ISSUES for g in ctx1['copies'][X]['groups']])
    pvb = P.parity_projection(ex['h'], [g for X in 'UQPR' for g in cp[X]['groups']])
    out['U, Q, P, R on the first: same exterior factor as U, P, Q, R'] = fa == fb
    # pvb lists the issues in the order U, Q, P, R; under the renaming of the two blocks it must
    # equal pva with its P and Q blocks exchanged
    swapped = {v[0:4] + v[8:12] + v[4:8] + v[12:16] for v in pva}
    out['U, Q, P, R on the first: parity vectors equal U, P, Q, R with the blocks of P and Q exchanged'] = pvb == swapped
    out['... and differ without the exchange'] = pvb != pva
    return out


def last_birth(record=True):
    """The last-birth control: the copies in the order U, Q, R, P, so that the output of P
    is the newest birth; read that newest output, then the two-draw record of the first test."""
    import challenges as CH
    out = {}
    nodes = {}
    for history in (1, 2):
        d, r, rec = cut(history)
        pl, cp = transfer_plan(r.k, rec, order='UQRP')
        ex = execute(r.h, r.k, pl.steps)
        assert ex['ok']
        newest = cp['P']['D']
        assert max(x for X in ISSUES for x in cp[X]['D']) == newest[-1]
        rp, rd = reader_plan(ex['k'], {'P': newest}, 'P', label='read the newest output')
        ex2 = execute(ex['h'], ex['k'], rp.steps)
        lab = {('output of ' + X): cp[X]['D'] for X in 'UQR'}
        for X in 'UQR':
            lab['companions of ' + X] = [x for g in cp[X]['comps'] for x in g]
        lab['companions of P'] = [x for g in cp['P']['comps'] for x in g]
        entry = dict(transfer_order='U, Q, R, P', transfer_named=prices(ex['rows'])['named'],
                     reader=brief_rows(ex2['rows']), reader_pays=ex2['ok'],
                     parts_after=sorted(len(p) for p in P.menu_parts(ex2['h'])),
                     labelled=labelled_parts(ex2['h'], lab))
        if record:
            t1 = time.time()
            chance, table, e = CH.record_chance(ex2['h'], ex2['k'])
            entry.update(record_chance=str(chance), record_chance_float=float(chance), population=e,
                         classes=len(table), seconds=round(time.time() - t1, 1))
        out['history %d' % history] = entry
        nodes[history] = ex2['h']
        tick('last birth, history %d' % history)
    # the second history's newest-output state is the first history's with Q's output newest
    d, r, rec = cut(1)
    pl, cp = transfer_plan(r.k, rec, order='UPRQ')
    ex = execute(r.h, r.k, pl.steps)
    rp, rd = reader_plan(ex['k'], {'Q': cp['Q']['D']}, 'Q', label='read the newest output')
    ex2 = execute(ex['h'], ex['k'], rp.steps)
    out['second history (P newest) is the first history with Q newest (same node)'] = ex2['h'] == nodes[2]
    if record:
        out['difference first minus second'] = str(Q(out['history 1']['record_chance']) - Q(out['history 2']['record_chance']))
    return out


def kappa_counterexample():
    """The smallest case against the sentence of prediction 8 on one setting of the
    companions, as the revision writes it: one intact issue (the first double of the seed),
    its copy, an exterior with source sign 1, and a companions' setting with totals 0 in which
    one companion group is constant."""
    plan = P.Plan(next_birth=1)
    X = plan.pay(1, 2, 'seed double')
    c = plan_copy(plan, list(X), 'copy of the issue:')
    ex = execute(law.seed(), 1, plan.steps)
    assert ex['ok']
    h = ex['h']
    x = [(3, 1), (4, 1), (5, 0), (6, 0), (7, 0), (8, 0)]          # weight 2: source sign 1
    at_x = law.fixes(h, assign(x))
    src = execute(law.seed(), 1, plan.steps[:1])['h']
    sigma = sorted({sum(w[9 + j] for j in range(6)) % 2 for w in [dict(zip(sorted(law.labels(src)), b))
                    for b in product((0, 1), repeat=12)] if law.fixes(src, assign(w.items())) == 1
                    and all(w[k] == v for k, v in x)})
    A, B, C = c['comps']
    def setting(a, b, cc):
        return [(n, v) for g, w in ((A, a), (B, b), (C, cc)) for n, v in zip(sorted(g), w)]
    bad = setting((0, 0, 0, 0, 0), (1, 1, 0, 0, 0), (1, 1, 0, 0, 0, 0))     # A-rest constant, totals 0
    good = setting((1, 1, 0, 0, 0), (1, 1, 0, 0, 0), (1, 1, 0, 0, 0, 0))    # every group mixed, totals 0
    out_bad = law.fixes(at_x, assign(bad))
    out_good = law.fixes(at_x, assign(good))
    return dict(schedule=[list(st['pair']) for st in plan.steps], exterior=dict(x), sigma_at_x=sigma,
                companions_totals=[0],
                missing_words_on_the_output_when_the_A_rest_is_constant=count_words(out_bad) if out_bad else 0,
                outputs_with_every_group_mixed=sorted({s((sum(b) % 2,)) for b in product((0, 1), repeat=6)
                                                      if law.fixes(out_good, assign(zip(c['D'], b))) == 1}) if out_good else [])


def main():
    record = '--no-record' not in sys.argv
    out = {}
    res1, ctx1 = history_run(1)
    out['first history'] = res1
    res2, ctx2 = history_run(2)
    out['second history'] = res2
    out['second history against the first with P and Q exchanged'] = compare_histories(res1, res2)
    out['node identities'] = node_identities(ctx1, ctx2)
    tick('comparison')
    ec = json.loads((HERE / 'entrance_check.json').read_text())
    out['entrance_check.json, as read'] = dict(
        parity_vectors=ec['composition with the six collected lists (first history)']['parity vectors of the 16 groups'],
        pairs=ec['composition with the six collected lists (first history)']["pairs (companions' totals, output signs)"],
        weights=ec['composition with the six collected lists (first history)']['weight vectors on the four outputs (each weight 1 to 5)'],
        remainders=ec['composition with the six collected lists (first history)']['distinct sets of companions\' totals left by an output list'],
        second_triples=ec['second replacement, by composition']['triples (first companions\' totals, second companions\' totals, second outputs)'])
    out['the sentence on one setting of the companions: smallest counterexample'] = kappa_counterexample()
    out['last-birth control'] = last_birth(record)
    out['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          diagram_nodes=len(law.nodes))
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True, default=list) + '\n')
    tick('written %s' % OUT.name)


if __name__ == '__main__':
    main()
