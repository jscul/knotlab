"""DRAWN-CHOICE-20261218-001: the frozen run (preregistration.md).

Run from the repository root, each case in its own capped process (the global diagram table is
never freed), then the merge:
    for c in $(.venv/bin/python -B research/DRAWN-CHOICE-20261218-001/bench/run.py --list); do
      systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B \
          research/DRAWN-CHOICE-20261218-001/bench/run.py --case $c; done
    systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B \
        research/DRAWN-CHOICE-20261218-001/bench/run.py --merge
Writes bench/out/case_<name>.json and bench/out/run.json.

For each registered case: from the state at the choice S (the cut, then the frozen transfer; or
the same transfer made with the within copy), make the drawn payment(s); check the table right
after them is every mixed word of its parity vectors over the groups (so that a bijection of
groups keeping sizes and parity vectors is a renaming of the table); write the whole spending
schedule (the across copy, or the within copy, of every intact output, then doubles in every
other group of the part, the new sixes last) before any table of it is computed; execute it with
every competitor counted; check that every name of the part alive just after the choice is spent
and that the exterior is untouched; read the totals over each issue's descendants, the lists the
newest outputs allow, the descendant parts and the missing words at one exterior; then, each on a
fresh copy of the spent state, the four-payment reader on each newest output (and the
five-payment test where registered), and the registered reader sequences on one copy.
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
import state as S  # noqa: E402
from check_claims import group_automorphisms  # noqa: E402  (pure function; check_claims writes only in main())

law = S.law
T0 = time.time()
KINDS = ('A5', 'B5', 'C', 'D')   # group order of a copy: first companions, second, third new issue, output
# (after the within copy the first two companion groups have 4 and 6 names; the labels keep the order)


def s(v):
    return ''.join(map(str, v))


def tick(msg):
    print('%7.1f s  %s' % (time.time() - T0, msg), flush=True)


# ---------------------------------------------------------------------------
# The registered cases.  A payer is (issue, group index, position in the group).
# ---------------------------------------------------------------------------
def R(X, g, i=0):
    return (X, g, i)


CASES = {
    'UP': dict(start='transfer', pays=[(R('U', 0), R('P', 0))]),           # branch 1: (490, 514)
    'UQ': dict(start='transfer', pays=[(R('U', 0), R('Q', 0))]),           # branch 2: (490, 538)
    'UR': dict(start='transfer', pays=[(R('U', 0), R('R', 0))]),           # image of UQ under Q<->R: (490, 562)
    'UP-image': dict(start='transfer', pays=[(R('U', 1), R('P', 0))]),     # image of UP under A5<->B5 in U: (496, 514)
    'UP2': dict(start='transfer', pays=[(R('U', 2), R('P', 2))]),          # second pair of branch 1's list class: (501, 525)
    'UQ2': dict(start='transfer', pays=[(R('U', 2), R('Q', 2))]),          # second pair of branch 2's: (501, 549)
    'UP-within': dict(start='transfer', pays=[(R('U', 0), R('P', 0))], copy='within'),
    'UQ-within': dict(start='transfer', pays=[(R('U', 0), R('Q', 0))], copy='within'),
    'UU': dict(start='transfer', pays=[(R('U', 0), R('U', 2))]),           # inside U: (490, 501)
    'QQ': dict(start='transfer', pays=[(R('Q', 0), R('Q', 2))]),           # inside Q: (538, 549)
    'none': dict(start='transfer', pays=[]),
    'UP-reverse': dict(start='transfer', pays=[(R('U', 0), R('P', 0))], order='reverse'),
    'UQ-reverse': dict(start='transfer', pays=[(R('U', 0), R('Q', 0))], order='reverse'),
    'wT-UP': dict(start='within-transfer', pays=[(R('U', 0), R('P', 0))]),
    'wT-UQ': dict(start='within-transfer', pays=[(R('U', 0), R('Q', 0))]),
    'UP-R': dict(start='transfer', pays=[(R('U', 0), R('P', 0)), (R('R', 0), R('R', 3))]),   # then (562, 579)
    'UQ-R': dict(start='transfer', pays=[(R('U', 0), R('Q', 0)), (R('R', 0), R('R', 3))]),
}
FIVE = ('UP', 'UQ')
SEQUENCES = {'UP': ['QR', 'RQ']}
COMPARE = [('UP', 'UQ'), ('UP2', 'UQ2'), ('UP-image', 'UP'), ('UR', 'UQ'), ('UP-within', 'UQ-within'),
           ('UU', 'QQ'), ('UU', 'none'), ('UP-reverse', 'UQ-reverse'), ('wT-UP', 'wT-UQ'), ('UP-R', 'UQ-R')]


# ---------------------------------------------------------------------------
# Starts
# ---------------------------------------------------------------------------
def start(kind, cache={}):
    if kind in cache:
        return cache[kind]
    st = S.state_at_the_choice(1, within=(kind == 'within-transfer'))
    cp = st['copies']
    groups = {(X, KINDS[j]): list(g) for X in S.ISSUES for j, g in enumerate(cp[X]['groups'])}
    outputs = {X: list(cp[X]['D']) for X in S.ISSUES}
    res = dict(h=st['h'], k=st['k'], groups=groups, outputs=outputs)
    cache[kind] = res
    return res


def resolve(st, role):
    X, g, i = role
    return sorted(st['groups'][(X, KINDS[g])])[i]


# ---------------------------------------------------------------------------
# The spending schedule, written before any table
# ---------------------------------------------------------------------------
def spending_plan(k, groups, outputs, sixes, copy_kind, order):
    """groups: (issue, kind) -> names alive just after the drawn payments (payers removed);
    outputs: issue -> its output six;  sixes: [(key, names)] issued by the drawn payments."""
    plan = S.Plan(next_birth=k)
    intact = [X for X in S.ISSUES if all(x in groups[(X, 'D')] for x in outputs[X])]
    others = [(key, sorted(g)) for key, g in sorted(groups.items(), key=lambda kv: (S.ISSUES.index(kv[0][0]), KINDS.index(kv[0][1])))
              if g and not (key[1] == 'D' and key[0] in intact)]
    others += [(key, sorted(z)) for key, z in sixes]
    block_of = {}
    for key, g in groups.items():
        for x in g:
            block_of[x] = key
    for key, z in sixes:
        for x in z:
            block_of[x] = key
    copies = {}

    def do_copies(seq):
        for X in seq:
            copies[X] = plan.copy(sorted(outputs[X]), 'spend: copy of %s output:' % X, within=(copy_kind == 'within'))

    def do_doubles(seq):
        for key, g in seq:
            g = list(g)
            first = None
            while len(g) >= 2:
                n = plan.pay(g[0], g[1], 'spend: double in %s.%s' % key)
                first = first or n
                g = g[2:]
            if g:
                assert first is not None
                plan.pay(g[0], first[0], 'spend: last of %s.%s with first of its first double' % key)

    if order == 'forward':
        do_copies(intact)
        do_doubles(others)
    else:
        do_doubles(list(reversed(others)))
        do_copies(list(reversed(intact)))
    for st in plan.steps:
        x, y = st['pair']
        assert block_of[x] == block_of[y], ('a spending payment across blocks', st)
        for z in st['names']:
            block_of[z] = block_of[x]
    return plan, copies, intact, block_of


def reader_plan(k, six, label, five=False):
    plan = S.Plan(next_birth=k)
    if five:
        plan.five(sorted(six), label)
    else:
        plan.reader(sorted(six), label)
    return plan


# ---------------------------------------------------------------------------
# Readers of a table
# ---------------------------------------------------------------------------
def descendant_parts(h, desc):
    return sorted((len(p) for p in S.parts(h) if p & desc), reverse=True)


def mixed_count(n, parity):
    return sum(comb(n, w) for w in range(1, n) if w % 2 == parity)


def group_form(h, groups, desc):
    """Is the table on the descendants, at one exterior, every mixed word of its parity vectors
    over `groups` and nothing else?  Returns (parity vectors, holds, count)."""
    pv = S.parity_projection(h, groups)
    fr = S.frontier(h, desc)
    if len(fr) != 1:
        return pv, False, None
    ext = S.one_word(next(iter(fr)))
    block = law.fixes(h, S.assign(ext.items()))
    got = S.count_words(block)
    expected = sum(prod(mixed_count(len(g), b) for g, b in zip(groups, v)) for v in pv)
    return pv, got == expected, got


def run_case(name):
    c = CASES[name]
    kind, copy_kind, order = c['start'], c.get('copy', 'across'), c.get('order', 'forward')
    st = start(kind)
    h0, k0 = st['h'], st['k']
    groups = {key: list(g) for key, g in st['groups'].items()}
    outputs = st['outputs']
    issue_of = {x: key[0] for key, g in groups.items() for x in g}
    desc0 = set(issue_of)
    pays = [(resolve(st, a), resolve(st, b)) for a, b in c['pays']]
    out = dict(start=kind, copy=copy_kind, order=order, pays=[list(p) for p in pays])
    lin0 = [[x for key, g in groups.items() if key[0] == X for x in g] for X in S.ISSUES]
    out['lists before'] = [s(v) for v in sorted(S.parity_projection(h0, lin0))]
    ext0 = sorted(S.frontier(h0, desc0))
    # the drawn payment(s)
    h1, k1 = h0, k0
    sixes, zissue = [], {}
    rows = []
    for n, (x, y) in enumerate(pays):
        adj, deg, e, offers = law.menu(h1)
        pl = S.Plan(next_birth=k1)
        Z = list(pl.pay(x, y, 'drawn payment %d' % (n + 1)))
        ex = S.execute(h1, k1, pl.steps)
        assert ex['ok'], ('a drawn payment is refused', name, x, y)
        legal_pairs = sum(len(list(law.positions(adj[i]))) for i in adj) // 2
        rows.append(dict(pair=[x, y], named=ex['rows'][0]['named'], degrees=[deg[x], deg[y]], eligible=e,
                         legal_pairs=legal_pairs, uniform_over_legal_pairs=str(Q(1, legal_pairs))))
        h1, k1 = ex['h'], ex['k']
        for key in groups:
            groups[key] = [z for z in groups[key] if z not in (x, y)]
        key = ('Z%d' % (n + 1), 'Z')
        sixes.append((key, Z))
        zissue[key] = issue_of.get(y) or zissue[block_key(sixes, y)]
        for z in Z:
            issue_of[z] = zissue[key]
    out['drawn payments'] = rows
    alive = set(x for g in groups.values() for x in g) | set(x for _, z in sixes for x in z)
    out['names alive in the part just after the drawn payments'] = len(alive)
    out['descendant parts just after the drawn payments'] = descendant_parts(h1, alive)
    gl = [sorted(g) for key, g in sorted(groups.items(), key=lambda kv: (S.ISSUES.index(kv[0][0]), KINDS.index(kv[0][1]))) if g]
    gl += [sorted(z) for _, z in sixes]
    pv1, form, cnt1 = group_form(h1, gl, alive)
    out['just after: groups'] = gl
    out['just after: parity vectors over the groups'] = sorted(s(v) for v in pv1)
    out['just after: every mixed word of the parity vectors and nothing else'] = form
    out['just after: missing words on the descendants at one exterior'] = cnt1
    outs_intact = [X for X in S.ISSUES if all(z in groups[(X, 'D')] for z in outputs[X])]
    out['output lists just after the drawn payments'] = dict(
        outputs=outs_intact, lists=[s(v) for v in sorted(S.parity_projection(h1, [outputs[X] for X in outs_intact]))])
    # write the spending schedule before any table of it
    plan, copies, intact, block_of = spending_plan(k1, groups, outputs, sixes, copy_kind, order)
    out['spending schedule'] = [dict(pair=list(p['pair']), label=p['label'], first=p['names'][0]) for p in plan.steps]
    nper = {X: 0 for X in S.ISSUES}
    for p in plan.steps:
        b = block_of[p['pair'][0]]
        nper[zissue.get(b, b[0])] += 1
    sp = S.execute(h1, k1, plan.steps)
    out['spending'] = dict(payments=len(plan.steps), payments_per_issue=nper, all_legal=sp['ok'], refused=sp['refused'],
                           named=str(S.product_of(sp['rows'])) if sp['ok'] else '0')
    if not sp['ok']:
        return out
    h2, k2 = sp['h'], sp['k']
    living2 = set(law.labels(h2))
    out['every name alive just after the drawn payments is spent'] = not (alive & living2)
    desc2 = set(z for z in block_of if z in living2)
    out['living after the spending'] = len(living2)
    out['descendant names after the spending'] = len(desc2)
    out['descendant parts after the spending'] = descendant_parts(h2, desc2)
    out['exterior unchanged from the state at the choice'] = sorted(S.frontier(h2, desc2)) == ext0
    # totals over each issue's descendants (a new six counted with its second payer's issue)
    blocks = [sorted(z for z, b in block_of.items() if z in living2 and zissue.get(b, b[0]) == X) for X in S.ISSUES]
    tot = sorted(S.parity_projection(h2, blocks))
    out['totals over each issue descendants'] = [s(v) for v in tot]
    # the shift the bookkeeping predicts: one per payment inside an issue's descendants, one per drawn
    # payment for its second payer's issue (the new six counted there), mod 2
    shift = [0, 0, 0, 0]
    for X, n in nper.items():
        shift[S.ISSUES.index(X)] ^= n & 1
    for (x, y) in pays:
        shift[S.ISSUES.index(issue_of[y])] ^= 1
        if issue_of[x] == issue_of[y]:
            pass
    out['shift predicted from the payments'] = s(shift)
    newest = {X: copies[X]['D'] for X in intact}
    out['newest outputs'] = newest
    out['newest output lists'] = dict(outputs=list(newest),
                                      lists=[s(v) for v in sorted(S.parity_projection(h2, [newest[X] for X in newest]))])
    fr = S.frontier(h2, desc2)
    if len(fr) == 1:
        ext = S.one_word(next(iter(fr)))
        out['missing words on the descendants at one exterior'] = S.count_words(law.fixes(h2, S.assign(ext.items())))
    reads = {}
    for X, six in newest.items():
        ex = S.execute(h2, k2, reader_plan(k2, six, 'read newest output of ' + X).steps)
        reads[X] = dict(pays=ex['ok'], payments_tried=len(ex['rows']), refused=ex['refused'],
                        named=str(S.product_of(ex['rows'])) if ex['ok'] else '0',
                        prices=[r_['named'] for r_ in ex['rows']])
    out['four-payment reader on each newest output'] = reads
    if name in FIVE:
        f = {}
        for X, six in newest.items():
            ex = S.execute(h2, k2, reader_plan(k2, six, 'five-payment test on ' + X, five=True).steps)
            f[X] = dict(pays=ex['ok'], payments_tried=len(ex['rows']), refused=ex['refused'],
                        named=str(S.product_of(ex['rows'])) if ex['ok'] else '0')
        out['five-payment test on each newest output'] = f
    seqs = {}
    for seq in SEQUENCES.get(name, []):
        plan_s = S.Plan(next_birth=k2)
        for X in seq:
            plan_s.reader(sorted(newest[X]), 'read newest output of ' + X)
        ex = S.execute(h2, k2, plan_s.steps)
        seqs[seq] = dict(pays=ex['ok'], payments_tried=len(ex['rows']), refused=ex['refused'],
                         named=str(S.product_of(ex['rows'])) if ex['ok'] else '0')
    out['readers in sequence on one copy'] = seqs
    out['verdicts'] = {X: reads[X]['pays'] for X in reads}
    out['reader prices'] = {X: reads[X]['named'] for X in reads}
    out['_pv1'] = [list(v) for v in pv1]
    out['_sizes1'] = [len(g) for g in gl]
    tick('%s done' % name)
    return out


def block_key(sixes, y):
    for key, z in sixes:
        if y in z:
            return key
    raise KeyError(y)


# ---------------------------------------------------------------------------
# Renamings
# ---------------------------------------------------------------------------
def renamings(kind):
    if kind == 'within-transfer':
        # After the within copy a companion group can be constant (the guard "C even or the four
        # untouched names of A mixed"), so the parity vectors do not determine the table and a
        # search over them does not give renamings.  The exchanges of U's descendants with P's and
        # of Q's with R's, name by name in the order of the copies, are renamings by Lemma 3 of
        # FOUR-RECEIVERS turnover.md (one factor per issue, the same one-issue table for all four)
        # and the invariance of the six lists; a larger group is not computed.
        return dict(note='the exchanges of U with P and of Q with R only, by proof; no search',
                    induced_on_the_four_outputs=['PUQR', 'PURQ', 'UPQR', 'UPRQ']), ['PUQR', 'PURQ', 'UPQR', 'UPRQ']
    st = start(kind)
    keys = [(X, kk) for X in S.ISSUES for kk in KINDS]
    groups16 = [st['groups'][key] for key in keys]
    pv = S.parity_projection(st['h'], groups16)
    autos = group_automorphisms(pv, [len(g) for g in groups16])
    outs = [keys.index((X, 'D')) for X in S.ISSUES]
    induced = sorted({''.join(S.ISSUES[outs.index(phi[g])] for g in outs) for phi in autos})
    gidx = {x: keys.index(key) for key, g in st['groups'].items() for x in g}
    orb = {}
    for nm, c in CASES.items():
        if c['start'] != kind or not c['pays']:
            continue
        a, b = (gidx[resolve(st, r)] for r in c['pays'][0])
        o = sorted({tuple(sorted((phi[a], phi[b]))) for phi in autos})
        size = sum(len(groups16[i]) * len(groups16[j]) if i != j else comb(len(groups16[i]), 2) for i, j in o)
        orb[nm] = dict(group_pairs=['%s.%s~%s.%s' % (keys[i] + keys[j]) for i, j in o], pairs_in_class=size)
    return dict(group_level_renamings=len(autos), induced_on_the_four_outputs=induced, classes_of_the_first_pair=orb), induced


def group_isomorphism(pv1, sizes1, pv2, sizes2):
    """One bijection phi of groups (sizes kept) with {w: w[phi[g]] = v[g]} = pv2, or None."""
    n = len(sizes1)
    if n != len(sizes2) or sorted(sizes1) != sorted(sizes2) or len(pv1) != len(pv2):
        return None
    v1, v2 = list(pv1), set(pv2)

    def proj(vs, gs):
        return {tuple(v[g] for g in gs) for v in vs}
    found = []

    def rec(phi):
        if found:
            return
        m = len(phi)
        if m == n:
            img = set()
            for v in v1:
                w = [0] * n
                for g in range(n):
                    w[phi[g]] = v[g]
                img.add(tuple(w))
            if img == v2:
                found.append(list(phi))
            return
        for t in range(n):
            if t in phi or sizes2[t] != sizes1[m]:
                continue
            if proj(v1, list(range(m + 1))) == proj(v2, phi + [t]):
                rec(phi + [t])
    rec([])
    return found[0] if found else None


def compare(a, b, induced):
    v1, v2 = a['verdicts'], b['verdicts']
    p1, p2 = a['reader prices'], b['reader prices']
    match_v, match_vp = [], []
    for perm in induced:
        m = dict(zip(S.ISSUES, perm))
        if {m[X] for X in v1} != set(v2):
            continue
        if all(v1[X] == v2[m[X]] for X in v1):
            match_v.append(perm)
            if all(p1[X] == p2[m[X]] for X in v1):
                match_vp.append(perm)
    pv1 = [tuple(v) for v in a['_pv1']]
    pv2 = [tuple(v) for v in b['_pv1']]
    iso = group_isomorphism(set(pv1), a['_sizes1'], set(pv2), b['_sizes1']) \
        if a['just after: every mixed word of the parity vectors and nothing else'] and \
        b['just after: every mixed word of the parity vectors and nothing else'] else 'form not shown'
    same_tables = dict(
        parts_after_spending=a['descendant parts after the spending'] == b['descendant parts after the spending'],
        words_after_spending=a.get('missing words on the descendants at one exterior') == b.get('missing words on the descendants at one exterior'),
        parts_just_after=a['descendant parts just after the drawn payments'] == b['descendant parts just after the drawn payments'],
        words_just_after=a['just after: missing words on the descendants at one exterior'] == b['just after: missing words on the descendants at one exterior'],
        group_isomorphism_just_after=(iso is not None) if iso != 'form not shown' else iso)
    if not match_v:
        outcome = 'differs: no renaming the state allows matches the paid verdicts'
    elif match_vp and all(v is True for v in same_tables.values()):
        outcome = 'coincides: verdicts, prices and tables match up to renaming'
    else:
        outcome = 'neither: the paid verdicts match up to renaming, but prices or tables differ'
    return dict(verdicts=[v1, v2], paying=[sum(v1.values()), sum(v2.values())], renamings_matching_verdicts=match_v,
                renamings_matching_verdicts_and_prices=match_vp, same_tables=same_tables, outcome=outcome)


def main():
    args = sys.argv[1:]
    if '--list' in args:
        print(' '.join(CASES))
        return
    if '--case' in args:
        nm = args[args.index('--case') + 1]
        o = run_case(nm)
        o['compute'] = dict(seconds=round(time.time() - T0, 1),
                            peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                            diagram_nodes=len(law.nodes))
        (HERE / 'out' / ('case_%s.json' % nm)).write_text(json.dumps(o, indent=1, sort_keys=True, default=list))
        return
    assert '--merge' in args
    res = {}
    ren = {}
    induced = {}
    for kind in ('transfer', 'within-transfer'):
        ren[kind], induced[kind] = renamings(kind)
        tick('renamings of %s' % kind)
    res['renamings of the state at the choice'] = ren
    cases = {}
    for nm in CASES:
        f = HERE / 'out' / ('case_%s.json' % nm)
        cases[nm] = json.loads(f.read_text()) if f.exists() else None
        res[nm] = cases[nm] if cases[nm] is not None else 'not run'
    cmp_ = {}
    for a, b in COMPARE:
        if cases.get(a) and cases.get(b) and 'verdicts' in cases[a] and 'verdicts' in cases[b]:
            cmp_['%s against %s' % (a, b)] = compare(cases[a], cases[b], induced[CASES[a]['start']])
        else:
            cmp_['%s against %s' % (a, b)] = 'not run or a schedule refused'
    res['comparisons'] = cmp_
    checks = {}
    for nm, o in cases.items():
        if o and 'verdicts' in o and 'U' in o['verdicts'] and 'P' in o['verdicts'] and CASES[nm]['start'] == 'transfer':
            checks[nm] = o['verdicts']['U'] == o['verdicts']['P']
    res["U's and P's newest outputs get the same verdict (the exchange of the two outputs alone)"] = checks
    res['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (HERE / 'out' / 'run.json').write_text(json.dumps(res, indent=1, sort_keys=True, default=list))
    tick('written run.json')


if __name__ == '__main__':
    main()
