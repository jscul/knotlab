"""outside_take.py FORM OUT.jsonl [--sample K --seed S] [--chunk I/C] [--rounds R] [--seconds T]: the tower's first layer,
and two, under a growth law whose births may take a shared distinction outside their parents.
OUTSIDE-TAKE-20261201-001; README.md.

The law is the recorded meeting rule MET of PARTS-MEET-AGAIN-20261124-001, run by its own engine (pm.py), unchanged:
an offshoot also takes one distinction held two or more times at the start of the round, held by a knot its parent
meets and not by its parent; a join also takes one held by a common knot of its parents and by no parent.
FORM:
  MO  MET, the oldest eligible distinction; ration FLOOR0 (fresh distinctions only as the arity needs); a short member's
      groups are cancelled and it makes offshoots (CANCEL-OFFSHOOT); release; closing IMPLIED
  MN  the same with the newest eligible distinction (the second form)
  M1  MO with a fresh distinction at every birth (FLOOR1; a control on the ration)
  N1  MN with FLOOR1 (the advisor's: the twin of the form that makes most hits)
  MC  MO with the choice BY-COUNT (the parent's number of places modulo the number eligible; a choice that does not use
      the start's numbering)
Every stage is read by the rule Q referee's exact strict reader (HOLDER-LAW-20261201-001/referee-R1/strict_recount.py):
three disjoint blocks of three, no block holding two places of one knot, majorities taking exactly the six
not-all-equal words, none read at a single knot; for each such triple its needed laws.  Two layers are screened from the
triples found (two_layer_screen) and checked exactly on any stage that passes (two_layer_check)."""
import sys, json, random, time, signal, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
sys.path.insert(0, str(ROOT / 'research/HOLDER-LAW-20261201-001/referee-R1'))
sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
import pm
import strict_recount as SR
import forbid as F

FORMS = {
    'MO': dict(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='OLDEST'),
    'MN': dict(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='NEWEST'),
    'M1': dict(ration='FLOOR1', treatment='CANCEL-OFFSHOOT', take='MET', choice='OLDEST'),
    'N1': dict(ration='FLOOR1', treatment='CANCEL-OFFSHOOT', take='MET', choice='NEWEST'),
    'MC': dict(ration='FLOOR0', treatment='CANCEL-OFFSHOOT', take='MET', choice='BY-COUNT'),
}
TOP = lambda s: tuple(int(sum(s[3 * b:3 * b + 3]) >= 2) for b in range(3))
NAE6 = {w for w in itertools.product((0, 1), repeat=3) if 0 < sum(w) < 3}
_STATES = list(itertools.product((0, 1), repeat=9)); FULL = (1 << 512) - 1
LAWMASK = {(i, j, k): sum(1 << n for n, x in enumerate(_STATES) if 0 < x[i] + x[3 + j] + x[6 + k] < 3)
           for i, j, k in itertools.product(range(3), repeat=3)}
TOPMASK = {w: sum(1 << n for n, x in enumerate(_STATES) if TOP(x) == w) for w in itertools.product((0, 1), repeat=3)}


def binds_free(laws):
    """laws: crossing triples of slots (A index, B index, C index), each 0..2.  With the nine readings free apart from
    these not-all-equal laws, do the three upper majorities take exactly the six not-all-equal words?"""
    words = {TOP(s) for s in itertools.product((0, 1), repeat=9)
             if all(0 < s[i] + s[3 + j] + s[6 + k] < 3 for i, j, k in laws)}
    return words == NAE6


def two_layer_screen(hits, budget=200000, cap=20):
    """Two classes of candidate, both binding the top with the nine readings otherwise free:
      covering  U holds all nine readings (at least five triples; 378 sets of five);
      Pasch     four triples on six readings, two of each upper block, in the pattern (000) (011) (101) (110) (the 54
                four-law sets that bind); each upper block's third block is then any disjoint strict block."""
    return _screen(hits, budget, cap)


def _screen(hits, budget, cap):
    """A two-layer hit (crossing reading, A334) needs nine disjoint blocks in three upper blocks and a set U of crossing
    triples, each a strict bound triple of the stage, holding every one of the nine readings (as a stage's knots hold
    its distinctions), that binds the top when the readings are otherwise free.  Such a U has at least five triples
    (scratch count in README).  Backtracking over the triples found: a triple either uses blocks already placed, in three
    different upper blocks, or new blocks, disjoint from all placed; adding a law only removes top words, so a branch
    that loses a not-all-equal word is cut.  Returns the binding (grouping, U) found, at most `cap`, and whether the
    search finished within `budget` nodes."""
    T = list(dict.fromkeys(tuple(sorted((frozenset(b) for b in h['blocks']), key=sorted)) for h in hits))
    found, pasch, nodes = [], [], [0]
    # the advisor's cheap sign: blocks lying in two triples whose other four blocks are pairwise disjoint
    sign = set()
    for t, u in itertools.combinations(T, 2):
        common = set(t) & set(u)
        if len(common) == 1:
            rest = [b for b in t + u if b not in common]
            if not any(a & b for a, b in itertools.combinations(rest, 2)):
                sign |= common
    if len(T) < 4:
        return {'candidates': [], 'pasch': [], 'finished': True, 'triples': len(T), 'sign': len(sign)}

    def words(laws):
        m = FULL
        for law in laws: m &= LAWMASK[law]
        return {w for w, tm in TOPMASK.items() if m & tm}

    def grow(start, placed, laws, U):
        # placed: {block: (upper block, slot)}
        nodes[0] += 1
        if nodes[0] > budget or len(found) >= cap:
            return
        if len(placed) == 9 and len(U) >= 5:
            if words(laws) == NAE6:
                key = frozenset(U)
                if all(key != f[0] for f in found):
                    found.append((key, dict(placed)))
        if len(placed) == 6 and len(U) == 4 and words(laws) == NAE6:
            key = frozenset(U)
            if all(key != f[0] for f in pasch):
                pasch.append((key, dict(placed)))
        for n in range(start, len(T)):
            t = T[n]
            new = [b for b in t if b not in placed]
            old = [placed[b][0] for b in t if b in placed]
            if len(set(old)) < len(old):
                continue
            used = frozenset().union(*placed) if placed else frozenset()
            if any(b & used for b in new) or any(a & b for a, b in itertools.combinations(new, 2)):
                continue
            free = [c for c in range(3) if c not in old]
            for perm in itertools.permutations(free):
                if len(placed) == 0 and perm != (0, 1, 2):
                    continue                                    # the first triple names the upper blocks
                P = dict(placed); ok = True
                for b, c in zip(new, perm):
                    k = sum(1 for v in P.values() if v[0] == c)
                    if k >= 3: ok = False; break
                    P[b] = (c, k)
                if not ok:
                    continue
                law = [None] * 3
                for b in t: law[P[b][0]] = P[b][1]
                L = laws + [tuple(law)]
                if not NAE6 <= words(L):
                    continue
                grow(n + 1, P, L, U + [t])
    grow(0, {}, [], [])
    out = []
    for U, placed in found:
        ub = [[sorted(b) for b, v in sorted(placed.items(), key=lambda kv: kv[1]) if v[0] == c] for c in range(3)]
        out.append({'upper blocks': ub, 'upper relations': [[sorted(b) for b in t] for t in U]})
    pa = [{'upper blocks': [[sorted(b) for b, v in sorted(placed.items(), key=lambda kv: kv[1]) if v[0] == c]
                            for c in range(3)], 'upper relations': [[sorted(b) for b in t] for t in U]}
          for U, placed in pasch]
    return {'candidates': out, 'pasch': pa, 'finished': nodes[0] <= budget and len(found) < cap, 'triples': len(T),
            'nodes': nodes[0], 'sign': len(sign)}


def two_layer_check(stage, n_start, grouping):
    """Exact check of a screened candidate: the top's words, every law needed for the top, no top reading read at a
    single knot."""
    from pysat.solvers import Solver
    names = sorted({x for k in stage for x in k}); ix = {x: i + 1 for i, x in enumerate(names)}; n = len(names)
    clauses = [[s * ix[x] for x in k] for k in stage for s in (1, -1)]
    nxt = [n]

    def maj(lits):
        nxt[0] += 1; m = nxt[0]; a, b, c = lits
        return m, [[-m, a, b], [-m, a, c], [-m, b, c], [m, -a, -b], [m, -a, -c], [m, -b, -c]]
    aux, tops = [], []
    for ub in grouping['upper blocks']:
        ms = []
        for blk in ub:
            m, cl = maj([ix[x] for x in blk]); aux += cl; ms.append(m)
        if len(ms) != 3:
            return {'complete': False}
        M, cl = maj(ms); aux += cl; tops.append(M)
    words = []
    for w in itertools.product((0, 1), repeat=3):
        with Solver(bootstrap_with=clauses + aux + [[t if v else -t] for t, v in zip(tops, w)]) as s:
            if s.solve(): words.append(''.join(map(str, w)))
    needed = []
    for j in range(len(stage)):
        with Solver(bootstrap_with=clauses[:2 * j] + clauses[2 * j + 2:] + aux + [[-t] for t in tops]) as s:
            if s.solve(): needed.append(j)
    off = nxt[0]
    shift = lambda cl: [[(abs(l) + off) * (1 if l > 0 else -1) for l in c] for c in cl]
    local = []
    for i, t in enumerate(tops):
        for j, k in enumerate(stage):
            eq = [c for x in k for c in ([-ix[x], ix[x] + off], [ix[x], -ix[x] - off])]
            with Solver(bootstrap_with=clauses + aux + shift(clauses + aux) + eq + [[t], [-(t + off)]]) as s:
                if not s.solve(): local.append((i, j))
    return {'complete': True, 'top words': words, 'needed laws': needed,
            'every law needed': len(needed) == len(stage), 'a birth needed': any(j >= n_start for j in needed),
            'local': local, 'hit': set(words) == {''.join(map(str, w)) for w in NAE6} and not local}


def carrier(stage, blocks, needed):
    """The advisor's standard: do the needed laws N alone forbid 000 on the three blocks?  (Then the triple is
    strict-bound with every law needed on the stage N; by complement, 111 too.)"""
    from pysat.solvers import Solver
    names = sorted({x for k in stage for x in k}); ix = {x: i + 1 for i, x in enumerate(names)}
    cl = [[sg * ix[x] for x in stage[j]] for j in needed for sg in (1, -1)]
    zero = [[-ix[x], -ix[y]] for b in blocks for x, y in itertools.combinations(b, 2)]
    # majority 0 on a block: at least two of its three are 0, i.e. no two are 1
    with Solver(bootstrap_with=cl + zero) as sv:
        return not sv.solve()


def faithful(stage, laws):
    """The knot test of the record at every round: each listed law keeps exactly its own not-all-equal relation on its
    places (every one of its 2^k - 2 words occurs in an allowed state)."""
    from pysat.solvers import Solver
    names = sorted({x for k in stage for x in k}); ix = {x: i + 1 for i, x in enumerate(names)}
    cl = [[sg * ix[x] for x in k] for k in stage for sg in (1, -1)]
    bad = []
    with Solver(bootstrap_with=cl) as sv:
        for j in laws:
            k = stage[j]
            for w in itertools.product((0, 1), repeat=len(k)):
                if 0 < sum(w) < len(k) and not sv.solve(assumptions=[ix[x] if v else -ix[x] for x, v in zip(k, w)]):
                    bad.append(j); break
    return bad


def read(stage, n_start, births=None, secs=60):
    """births: for each knot index of the stage, (kind, inputs, fresh) of its birth; None for start knots."""
    signal.alarm(secs)
    try:
        r = SR.inspect_stage(stage, n_start)
    except TimeoutError:
        return {'not read': 'time'}
    finally:
        signal.alarm(0)
    hits = r['hits']
    out = {'eligible': r['eligible'], 'strict bound triples': len(hits),
           'with a birth needed': sum(h['a_birth_needed'] for h in hits),
           'with every law needed': sum(h['every_law_needed'] for h in hits),
           'fewest laws needed': min((len(h['needed_laws']) for h in hits), default=None)}
    carriers = {}
    for h in hits:
        N = tuple(h['needed_laws'])
        if N not in carriers:
            read_names = {x for b in h['blocks'] for x in b}
            held = {x for j in N for x in stage[j]}
            carriers[N] = {'needed laws': list(N), 'a birth in N': any(j >= n_start for j in N),
                           'bound by N alone': carrier(stage, h['blocks'], N),
                           'full': read_names <= held, 'born': all(j >= n_start for j in N),
                           'births in N': [births[j] for j in N if births and births[j]],
                           'example blocks': h['blocks'], 'triples': 0}
        carriers[N]['triples'] += 1
    C = list(carriers.values())
    out.update({'carriers': len(C), 'carriers bound alone, a birth in N': sum(c['bound by N alone'] and c['a birth in N'] for c in C),
                'full carriers': sum(c['bound by N alone'] and c['a birth in N'] and c['full'] for c in C),
                'born carriers': sum(c['bound by N alone'] and c['born'] for c in C),
                'carrier list': C[:20]})
    if hits:
        out['laws failing the knot test'] = faithful(stage, sorted({j for c in C for j in c['needed laws']}))
    signal.alarm(secs)
    try:
        sc = two_layer_screen(hits)
        out['two-layer screen'] = {k: sc[k] for k in ('finished', 'triples', 'sign')} | {
            'covering candidates': len(sc['candidates']), 'Pasch candidates': len(sc['pasch'])}
        out['two-layer checks'] = [dict(c, check=two_layer_check(stage, n_start, c)) for c in sc['candidates']]
        out['Pasch candidates'] = sc['pasch'][:5]
    except TimeoutError:
        out['two-layer screen'] = 'time'
    finally:
        signal.alarm(0)
    return out


def _timeout(*a): raise TimeoutError


signal.signal(signal.SIGALRM, _timeout)

if __name__ == '__main__':
    form, out = sys.argv[1], sys.argv[2]; args = sys.argv[3:]
    get = lambda k, d: type(d)(args[args.index(k) + 1]) if k in args else d
    K, seed, R, secs = get('--sample', 1000), get('--seed', 20261202), get('--rounds', 6), get('--seconds', 60)
    law = pm.Law(**FORMS[form])
    starts = F.census(); order = sorted(random.Random(seed).sample(range(len(starts)), K))
    if '--chunk' in args:
        ci, cn = map(int, args[args.index('--chunk') + 1].split('/')); order = order[ci::cn]
    with open(out, 'w') as f:
        for i in order:
            t0 = time.time(); S = pm.from_stars(F.supports_of(starts[i])); rec = {'start': i, 'rounds': []}
            takes = 0
            for t in range(1, R + 1):
                try:
                    r = pm.round_step(S, law)
                except pm.GuardStop as g:
                    rec['outcome'] = 'guard'; break
                takes += sum(len(b['rule_takes']) for b in r['births'])
                ks = S.knots(); stage = tuple(tuple(S.places[u]) for u in ks)
                births = [None if S.kind[u] == 'start' else
                          (S.kind[u], sum(1 for d in S.places[u] if S.holders[d][0] != u),
                           sum(1 for d in S.places[u] if S.holders[d][0] == u)) for u in ks]
                row = {'round': t, 'births': len(r['births']), 'knots': len(stage), 'distinctions': S.n_distinctions,
                       'most holders': max(len(h) for h in S.holders), 'outside takes so far': takes,
                       'residual stall': r['residual_stall'], 'stopped': r['stopped']}
                row.update(read(stage, S.n_start, births, secs))
                rec['rounds'].append(row)
                if r['stopped'] or r['residual_stall'] or not r['births']:
                    rec['outcome'] = 'stopped' if r['stopped'] else ('residual stall' if r['residual_stall'] else 'no birth')
                    break
            rec['seconds'] = round(time.time() - t0, 1); f.write(json.dumps(rec, default=list) + '\n'); f.flush()
