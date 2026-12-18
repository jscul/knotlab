"""MEMORY-LIFETIME-20261218-001, step 2: fixed states at the group level.

A PURE part is a part whose missing words are exactly the words with every class of two or more
names mixed (single names free) and a fixed total parity c.  Up to renaming it is fixed by its
class sizes and c.  Every part of every settled state found in step 1 is pure (step1.json).

From the law's update ((s, z) missing after iff z mixed and (s, p) missing before for both fillings
p of the payers with parity 1 + parity(z)), a draw in a pure part (S, c) leaves:
  * across classes of sizes a, b (each 1 or at least 3): the classes a-1, b-1 and a new six,
    total c+1; a class left with 0 names goes, one left with 2 names is a separate part of two
    (its one word class has parity 1), which takes one from the total; sizes 2 never pay across;
  * inside a class of 3 names when other free classes exist: that class becomes one free name and
    the new six is fixed even (a separate part of six, mixed even), total c+1 on the rest;
  * inside a part that is one class of n names: the classes n-2 and 6, total c+1, when neither
    constant word on the n-2 names has parity c+1 (otherwise a guard: not pure);
  * inside a part of two names (c = 1): one part of six, mixed even;
  * inside a class of 4 or more names beside another free class: a guard (the n-2 names may be
    constant when the new six is even): not pure.
These rules are checked against the law, by names, on every distinct pure move from the settled
states of step 1 (`validate`).  Then `search` looks for draws, inside the descendants, that carry a
fixed state of branch 1 and a fixed state of branch 2 to renamings of each other: breadth first over
pure moves only, by layers of equal draw count (a renaming needs equal numbers of names).

Run from the repository root:
    systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B \
        research/MEMORY-LIFETIME-20261218-001/bench/pure.py [--validate] [--search DEPTH]
Writes bench/out/pure_validate.json and bench/out/pure_search.json.
"""
from fractions import Fraction as F
from pathlib import Path
import json
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
T0 = time.time()


def tick(m):
    print('%7.1f s  %s' % (time.time() - T0, m), flush=True)


def free(n):
    return n == 1 or n >= 3


def norm_part(sizes, c):
    """Split off classes of two (separate parts of two, parity one); return a list of parts."""
    out = []
    keep = []
    for n in sizes:
        if n == 2 and len(sizes) > 1:
            out.append(((2,), 1))
            c ^= 1
        elif n > 0:
            keep.append(n)
    if keep:
        if all(n == 1 for n in keep) and len(keep) % 2 == 0 and c == 1:
            keep = [len(keep)]   # every odd word on an even number of free names: the same table as one mixed odd class
        out.append((tuple(sorted(keep)), c))
    return out


def moves(part):
    """Every distinct pure move in one pure part: list of (label, resulting parts)."""
    S, c = part
    res = []
    k = len(S)
    if k == 1:
        n = S[0]
        if n == 2:
            if c == 1:
                res.append(('inside 2', [((6,), 0)]))
            return res
        m = n - 2
        if m >= 2:
            consts = {0, m & 1}
            if (c ^ 1) not in consts:
                res.append(('inside %d alone' % n, [(tuple(sorted((m, 6))), c ^ 1)]))
        return res
    seen = set()
    for i in range(k):
        for j in range(i + 1, k):
            a, b = S[i], S[j]
            if (a, b) in seen or not (free(a) and free(b)):
                continue
            seen.add((a, b))
            rest = list(S[:i] + S[i + 1:j] + S[j + 1:])
            res.append(('cross %d,%d' % (a, b), norm_part(rest + [a - 1, b - 1, 6], c ^ 1)))
    others_free = lambda i: any(free(S[j]) for j in range(k) if j != i)
    done = set()
    for i in range(k):
        if S[i] == 3 and others_free(i) and 3 not in done:
            done.add(3)
            rest = list(S[:i] + S[i + 1:])
            res.append(('inside 3', norm_part(rest + [1], c ^ 1) + [((6,), 0)]))
    return res


def state_moves(state):
    out = []
    for idx, p in enumerate(state):
        if idx and state[idx - 1] == p:
            continue
        for lab, new in moves(p):
            nxt = list(state[:idx]) + list(state[idx + 1:]) + new
            out.append((lab, p, tuple(sorted(nxt))))
    return out


# ----------------------------------------------------------------------------- validation by names
def validate():
    import core as C
    w0, s = C.world_S()
    res = []
    for b, pair, fix in (('1', (490, 514), (538, 562)), ('2', (490, 538), (496, 562))):
        wb = w0.pay(*pair)
        wf = wb.pay(*fix)
        desc = lambda w: set(z for z, X in w.lineage.items() if X in C.ISS)

        def pure_state(w):
            D = desc(w)
            ps = [C.Part(f) for f in w.factors]
            out = []
            for p in ps:
                if not (p.names & D):
                    continue
                c = C.pure_parity(p)
                if c is None:
                    return None, ps
                out.append((tuple(sorted(p.sizes)), c))
            return tuple(sorted(out)), ps
        st, ps = pure_state(wf)
        assert st is not None
        tick('branch %s fixed by %s: %s' % (b, fix, st))
        # every distinct move by names: one representative pair per class pair / class
        D = desc(wf)
        n_ok = n_guard = 0
        for fi, f in enumerate(wf.factors):
            P = C.Part(f)
            if not (P.names & D):
                continue
            pp = (tuple(sorted(P.sizes)), C.pure_parity(P))
            predicted = {}
            for lab, new in moves(pp):
                rest = list(st)
                rest.remove(pp)
                predicted[lab] = tuple(sorted(rest + new))
            tried = set()
            adj = wf.menus()[fi][0]
            for a in range(len(P.cls)):
                for bb in range(a, len(P.cls)):
                    ga, gb = P.cls[a], P.cls[bb]
                    if a == bb and len(ga) < 2:
                        continue
                    if a != bb:
                        lab = 'cross %d,%d' % tuple(sorted((len(ga), len(gb))))
                    elif len(P.cls) == 1:
                        lab = 'inside 2' if len(ga) == 2 else 'inside %d alone' % len(ga)
                    else:
                        lab = 'inside %d' % len(ga)
                    if (pp, lab) in tried:
                        continue
                    tried.add((pp, lab))
                    x, y = (ga[0], ga[1]) if a == bb else (ga[0], gb[0])
                    legal = bool(adj[x] >> y & 1)
                    o = wf.pay(x, y) if legal else None
                    got = (pure_state(o)[0] or 'not pure') if o else 'refused'
                    want = predicted.get(lab, 'not pure' if legal else 'refused')
                    if lab not in predicted and not legal:
                        want = 'refused'
                    res.append(dict(branch=b, part=[list(pp[0]), pp[1]], move=lab, legal=legal, law=str(got),
                                    rule=str(want), agree=(got == want)))
        tick('branch %s: %d moves checked' % (b, len(res)))
    (HERE / 'out' / 'pure_validate.json').write_text(json.dumps(dict(
        checks=res, agree=sum(1 for r in res if r['agree']), disagree=sum(1 for r in res if r['agree'] is False),
        undecided=sum(1 for r in res if r['agree'] is None),
        compute=dict(seconds=round(time.time() - T0, 1),
                     peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)), indent=1))
    for r in res:
        print(r)


# ----------------------------------------------------------------------------- the search
FIXED = {
    # step1.json, settled and not erasing, descendant parts only
    '1': {
        'QA5-RA5': (((4, 4, 5, 5, 6, 6, 6), 0), ((4, 4, 5, 5, 6, 6, 6), 0)) + (((6,), 0),) * 4,
        'QA5-RC': (((4, 4, 5, 5, 6, 6, 6), 0), ((4, 5, 5, 5, 5, 6, 6), 0)) + (((6,), 0),) * 4,
        'QC-RC': (((4, 4, 5, 5, 6, 6, 6), 0), ((5, 5, 5, 5, 5, 5, 6), 0)) + (((6,), 0),) * 4,
        'QD-RD': (((4, 4, 5, 5, 6, 6, 6), 0), ((5, 5, 6), 0), ((5, 5, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 2,
    },
    '2': {
        'UA5-RA5': (((3, 4, 4, 5, 5, 5, 6, 6, 6, 6, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 4,
        'UA5-RC': (((3, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 4,
        'UA5-RD': (((3, 4, 5, 5, 5, 6, 6, 6, 6), 0), ((5, 5, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 3,
        'UB5-RA5': (((4, 4, 4, 4, 5, 5, 6, 6, 6, 6, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 4,
        'UB5-RC': (((4, 4, 4, 5, 5, 5, 5, 6, 6, 6, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 4,
        'UB5-RD': (((4, 4, 4, 5, 5, 6, 6, 6, 6), 0), ((5, 5, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 3,
        'UC-RC': (((4, 4, 5, 5, 5, 5, 5, 5, 6, 6, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 4,
        'UC-RD': (((4, 4, 5, 5, 5, 5, 6, 6, 6), 0), ((5, 5, 6), 0), ((5, 5, 6), 0)) + (((6,), 0),) * 3,
    },
}


def layers(start, depth, cap, flag=None):
    """Rounds of states reachable by exactly d pure moves; a round over the cap is kept, cut, and
    ends the search (flag['cut'] = depth of the cut round)."""
    L = [{tuple(sorted(start)): None}]
    for d in range(depth):
        nxt = {}
        for st in L[-1]:
            for lab, p, n in state_moves(st):
                if n not in nxt:
                    nxt[n] = (st, lab, p)
            if len(nxt) > cap:
                break
        L.append(nxt)
        tick('  depth %d: %d states%s' % (d + 1, len(nxt), ' (cap reached: cut)' if len(nxt) > cap else ''))
        if len(nxt) > cap:
            if flag is not None:
                flag['cut'] = d + 1
            break
    return L


def path(L, d, st):
    out = []
    while d > 0:
        prev, lab, p = L[d][st]
        out.append(dict(part=[list(p[0]), p[1]], move=lab))
        st = prev
        d -= 1
    return out[::-1]


def search(depth, cap=3_000_000):
    res = {}
    LS = {}
    for b in ('1', '2'):
        for name, st in FIXED[b].items():
            tick('layers from branch %s %s' % (b, name))
            LS[(b, name)] = layers(st, depth, cap)
    for n1 in FIXED['1']:
        for n2 in FIXED['2']:
            L1, L2 = LS[('1', n1)], LS[('2', n2)]
            hit = None
            for d in range(min(len(L1), len(L2))):
                common = set(L1[d]) & set(L2[d])
                if common:
                    st = min(common)
                    hit = dict(draws_each=d, state=[[list(p[0]), p[1]] for p in st],
                               branch1_moves=path(L1, d, st), branch2_moves=path(L2, d, st))
                    break
            res['%s against %s' % (n1, n2)] = hit or dict(none_within=min(len(L1), len(L2)) - 1,
                                                          layer_sizes=[len(x) for x in L1], other=[len(x) for x in L2])
            tick('%s against %s: %s' % (n1, n2, 'joined at %d draws each' % hit['draws_each'] if hit else 'none'))
    (HERE / 'out' / 'pure_search.json').write_text(json.dumps(dict(
        depth=depth, cap=cap, results=res,
        compute=dict(seconds=round(time.time() - T0, 1),
                     peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)), indent=1))


if __name__ == '__main__':
    if '--validate' in sys.argv:
        validate()
    if '--search' in sys.argv:
        search(int(sys.argv[sys.argv.index('--search') + 1]))


# ----------------------------------------------------------------------------- replay by names
FIXPAIR = {
    '1': {'QA5-RA5': ('Q.A5', 'R.A5'), 'QA5-RC': ('Q.A5', 'R.C'), 'QC-RC': ('Q.C', 'R.C'), 'QD-RD': ('Q.D', 'R.D')},
    '2': {'UA5-RA5': ('U.A5', 'R.A5'), 'UA5-RC': ('U.A5', 'R.C'), 'UA5-RD': ('U.A5', 'R.D'),
          'UB5-RA5': ('U.B5', 'R.A5'), 'UB5-RC': ('U.B5', 'R.C'), 'UB5-RD': ('U.B5', 'R.D'),
          'UC-RC': ('U.C', 'R.C'), 'UC-RD': ('U.C', 'R.D')},
}


def replay():
    """Replay every joining of pure_search.json by names with the law, from the fixed state each
    starts at, and test the two final tables (descendants and the untouched exterior) for renaming
    with core.renamings.  Also the chance of each route under the frozen weighting: the product
    over its draws of the chance that the draw lands in a pair of classes of the stated sizes in a
    part of the stated form."""
    import core as C
    from math import comb
    sr = json.loads((HERE / 'out' / 'pure_search.json').read_text())['results']
    w0, s = C.world_S()
    first = {(X, k): sorted(g)[0] for (X, k), g in s['groups'].items()}
    B = {'1': w0.pay(490, 514), '2': w0.pay(490, 538)}
    cache = {}

    def P(f):
        if f not in cache:
            cache[f] = C.Part(f)
        return cache[f]

    def desc(w):
        return set(z for z, X in w.lineage.items() if X in C.ISS)

    def fixed(b, name):
        (X1, k1), (X2, k2) = [t.split('.') for t in FIXPAIR[b][name]]
        live = set(B[b].lineage)
        a = min(x for x in s['groups'][(X1, k1)] if x in live)
        c = min(x for x in s['groups'][(X2, k2)] if x in live)
        return B[b].pay(a, c)

    def apply(w, move):
        sizes, c = tuple(move['part'][0]), move['part'][1]
        D = desc(w)
        lab = move['move']
        for fi, f in enumerate(w.factors):
            p = P(f)
            if not (p.names & D) or tuple(sorted(p.sizes)) != sizes or C.pure_parity(p) != c:
                continue
            cls = p.cls
            if lab.startswith('cross'):
                a, b = map(int, lab.split()[1].split(','))
                ga = next(g for g in cls if len(g) == a)
                gb = next(g for g in cls if len(g) == b and g is not ga)
                x, y = ga[0], gb[0]
                ga_all = [g for g in cls if len(g) == a]
                gb_all = [g for g in cls if len(g) == b]
                npairs = sum(len(g1) * len(g2) for g1 in ga_all for g2 in gb_all if g1 is not g2)
                if a == b:
                    npairs //= 2
            else:
                n = int(lab.split()[1])
                g = next(g for g in cls if len(g) == n)
                x, y = g[0], g[1]
                npairs = sum(comb(len(h), 2) for h in cls if len(h) == n)
            adj, deg, e, _ = w.menus()[fi]
            ch = npairs * (F(1, deg[x]) + F(1, deg[y])) / w.eligible()
            nw = w.pay(x, y)
            assert nw is not None, ('refused', move)
            return nw, ch
        raise AssertionError(('no part of that form', move))

    out = {}
    for key, r in sr.items():
        if 'draws_each' not in r:
            out[key] = 'no joining to replay'
            continue
        n1, n2 = key.split(' against ')
        w1, w2 = fixed('1', n1), fixed('2', n2)
        p1 = p2 = F(1)
        for m in r['branch1_moves']:
            w1, ch = apply(w1, m)
            p1 *= ch
        for m in r['branch2_moves']:
            w2, ch = apply(w2, m)
            p2 *= ch
        ps1 = [P(f) for f in w1.factors]
        ps2 = [P(f) for f in w2.factors]
        same = C.renamings(ps1, ps2)
        from cont import shape
        out[key] = dict(draws_each=r['draws_each'], renamings_by_names=same,
                        lists_shapes_at_the_ends=[shape(C.lineage_lists(w1)), shape(C.lineage_lists(w2))],
                        living=[w1.living(), w2.living()],
                        route_chance_branch1=str(p1), route_chance_branch2=str(p2),
                        route_chance_floats=[float(p1), float(p2)])
        tick('%s: renamings by names = %s, routes %.3g and %.3g' % (key, same, float(p1), float(p2)))
    (HERE / 'out' / 'pure_replay.json').write_text(json.dumps(dict(
        results=out, all_renamings=all(v.get('renamings_by_names') for v in out.values() if isinstance(v, dict)),
        compute=dict(seconds=round(time.time() - T0, 1),
                     peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)), indent=1))


if __name__ == '__main__' and '--replay' in sys.argv:
    replay()
