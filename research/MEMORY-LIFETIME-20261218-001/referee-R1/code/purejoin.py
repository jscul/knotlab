"""Referee R1: moves on parity parts, written from the finding's proof, checked by names with the
law, and a deeper search for joinings of the five cut pairs.

A parity part is held as (mixed class sizes, number of free names, total parity c), the canonical
form rcore.parity_form gives (all-free parts of an even number of names with odd total are one
mixed odd class).  Moves (finding, step 2):
  cross    two units (a mixed class of 3 or more names, or a free name): sizes a-1, b-1, a new
           mixed six, total c+1; a class left with two names splits off as a part of two (total
           one), which flips the rest's total; a class left with none goes;
  inside 3 beside other units: one free name, the new six split off as a mixed even six, total
           c+1 on the rest;
  inside a lone class of n >= 4: classes n-2 and 6 at total c+1 when neither constant word on n-2
           names has parity c+1 (else a guard: not a parity part);
  inside a part of two: a mixed even six.
Left out (not parity outcomes, or a name left with no partner): inside a class of 4 or more beside
other units; inside a lone class of 3.

    --validate   every distinct move from every settled state given, by names with the law
    --join B1 S1 B2 S2 D1 [D2]  search the two runs' first-settled states (rebuilt from their seeds)
                 for a joining with equal descendant draws: rounds to depth D1 on the side with
                 fewer descendant draws, D2 on the other; the last round is streamed (not stored)
                 and tested against the other side's stored rounds; a hit is replayed by names.
"""
from collections import Counter
from pathlib import Path
import argparse
import json
import random
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
T0 = time.time()


def tick(m):
    print('%8.1f s  %s' % (time.time() - T0, m), flush=True)


_intern = {}


def canon(M, f, c):
    M = tuple(sorted(M))
    if not M and f > 0 and f % 2 == 0 and c == 1:
        key = ((f,), 0, 1)
    else:
        key = (M, f, c)
    return _intern.setdefault(key, key)


def finish(M, f, c, extra):
    """Split classes of two off a part; return the list of resulting parts."""
    out = list(extra)
    keep = []
    for n in M:
        if n == 2 and (len(M) > 1 or f > 0):
            out.append(canon((2,), 0, 1))
            c ^= 1
        else:
            keep.append(n)
    if keep or f:
        out.append(canon(keep, f, c))
    return out


def part_moves(p):
    """Distinct moves of one parity part: list of (label, resulting parts, chooser), where chooser
    describes the payers: ('cross', a, b) or ('inside', n)."""
    M, f, c = p
    res = []
    units = list(M) + [1] * f
    if len(units) == 1 and f == 0:
        n = M[0]
        if n == 2:
            if c == 1:
                res.append(('inside 2', [canon((6,), 0, 0)], ('inside', 2)))
        elif n >= 4:
            if (c ^ 1) not in {0, n & 1}:
                res.append(('inside %d alone' % n, finish([n - 2, 6], 0, c ^ 1, []), ('inside', n)))
        return res
    sizes = sorted(set(units))
    cnt = Counter(units)
    for i, a in enumerate(sizes):
        for b in sizes[i:]:
            if a == b and cnt[a] < 2:
                continue
            if a == 2 or b == 2:
                continue
            m = list(M)
            ff = f
            for s in (a, b):
                if s == 1:
                    ff -= 1
                else:
                    m.remove(s)
                    m.append(s - 1)
            m.append(6)
            res.append(('cross %d,%d' % (a, b), finish(m, ff, c ^ 1, []), ('cross', a, b)))
    if 3 in M and len(units) > 1:
        m = list(M)
        m.remove(3)
        res.append(('inside 3', finish(m, f + 1, c ^ 1, [canon((6,), 0, 0)]), ('inside', 3)))
    return res


_moves = {}


def moves_of(p):
    if p not in _moves:
        _moves[p] = part_moves(p)
    return _moves[p]


def state_moves(st):
    seen = set()
    for idx, p in enumerate(st):
        if p in seen:
            continue
        seen.add(p)
        rest = st[:idx] + st[idx + 1:]
        for lab, new, ch in moves_of(p):
            yield lab, p, ch, tuple(sorted(rest + tuple(new)))


def names_of_state(st):
    return sum(sum(M) + f for M, f, c in st)


# ---------------------------------------------------------------------------- the rounds
def rounds(start, depth, keep_last=True):
    """Rounds by exact draw count; each stored round maps state -> (parent, label, part)."""
    L = [{start: None}]
    for d in range(depth):
        if d == depth - 1 and not keep_last:
            break
        nxt = {}
        for st in L[-1]:
            for lab, p, ch, n in state_moves(st):
                if n not in nxt:
                    nxt[n] = (st, lab, p)
        L.append(nxt)
        tick('  round %d: %d states (peak %d MB)' % (d + 1, len(nxt),
                                                       resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024))
    return L


def path(L, d, st):
    out = []
    while d > 0:
        prev, lab, p = L[d][st]
        out.append(dict(part=[list(p[0]), p[1], p[2]], move=lab))
        st = prev
        d -= 1
    return out[::-1]


# ---------------------------------------------------------------------------- by names
def settled_state_of_run(branch, seed, t):
    import rcore as R
    import regrow  # noqa: F401  (shape, lists)
    w0, s = R.world_S()
    w = w0.pay(*((490, 514) if branch == 1 else (490, 538)))
    rng = random.Random(seed)
    for _ in range(t):
        cand = []
        for i in range(len(w.parts)):
            adj, deg, _, _ = w.menu(i)
            for x in adj:
                if deg[x]:
                    cand.append((i, x))
        i, x = cand[rng.randrange(len(cand))]
        partners = list(R.law.positions(w.menu(i)[0][x]))
        y = partners[rng.randrange(len(partners))]
        w = w.pay(x, y)
    return w


def form_state(w, reg):
    out = []
    for i in w.desc_parts():
        p = reg.part(w.parts[i]).parity
        if p is None:
            return None
        out.append(p)
    return tuple(sorted(out))


def apply_by_names(w, reg, move):
    """Make one move by names in a descendant part of the stated form; returns the new world."""
    import rcore as R
    want = (tuple(move['part'][0]), move['part'][1], move['part'][2])
    lab = move['move'].split()
    for i in w.desc_parts():
        P = reg.part(w.parts[i])
        if P.parity != want:
            continue
        free = [c for g, c in enumerate(P.cls) if len(c) == 1 or any(v[g] < 2 for v in P.T)]
        fnames = [x for c in free for x in c]
        mixed = [c for c in P.cls if c not in free]
        if lab[0] == 'cross':
            a, b = map(int, lab[1].split(','))
            units = [[x] for x in fnames] + mixed
            ua = next(u for u in units if len(u) == a)
            ub = next(u for u in units if len(u) == b and u is not ua)
            x, y = ua[0], ub[0]
        else:
            n = int(lab[1])
            if n == 2 and want == ((2,), 0, 1):
                x, y = sorted(P.names)
            else:
                g = next(cl for cl in mixed if len(cl) == n)
                x, y = g[0], g[1]
        nw = w.pay(x, y)
        assert nw is not None, ('refused', move)
        return nw
    raise AssertionError(('no part of that form', move))


def validate(states):
    """Every distinct move of every descendant part, made by names; the law's outcome compared with
    the rule (or found not to be a parity outcome where the rule leaves the move out)."""
    import rcore as R
    reg = R.Registry()
    rows = []
    for label, w in states:
        st = form_state(w, reg)
        assert st is not None, label
        for i in w.desc_parts():
            P = reg.part(w.parts[i])
            p = P.parity
            rest = list(st)
            rest.remove(p)
            predicted = {lab: tuple(sorted(rest + new)) for lab, new, ch in moves_of(p)}
            free = [c for g, c in enumerate(P.cls) if len(c) == 1 or any(v[g] < 2 for v in P.T)]
            units = [[x] for c in free for x in c] + [c for c in P.cls if c not in free]
            tried = set()
            adj = w.menu(i)[0]
            for a in range(len(units)):
                for b in range(a, len(units)):
                    ua, ub = units[a], units[b]
                    if a == b:
                        if len(ua) < 2:
                            continue
                        lab = ('inside %d alone' % len(ua) if len(units) == 1 and len(ua) > 2
                               else 'inside %d' % len(ua))
                        x, y = ua[0], ua[1]
                    else:
                        lab = 'cross %d,%d' % tuple(sorted((len(ua), len(ub))))
                        x, y = ua[0], ub[0]
                    if (p, lab) in tried:
                        continue
                    tried.add((p, lab))
                    legal = bool(adj[x] >> y & 1)
                    if not legal:
                        got = 'refused'
                    else:
                        o = w.pay(x, y)
                        got = form_state(o, reg) or 'not a parity outcome'
                    want = predicted.get(lab, 'left out')
                    ok = (got == want) if lab in predicted else None
                    rows.append(dict(state=label, part=[list(p[0]), p[1], p[2]], move=lab, legal=legal,
                                     law=str(got), rule=str(want), agree=ok))
        tick('validated %s: %d moves so far' % (label, len(rows)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--validate', action='store_true')
    ap.add_argument('--join', nargs='+', type=int)
    a = ap.parse_args()
    out = HERE.parent / 'out'
    if a.validate:
        import rcore as R
        states = []
        w0, s = R.world_S()
        groups = {'%s.%s' % k: g for k, g in s['groups'].items()}
        for b, pair, fix in (('1', (490, 514), ('Q.A5', 'R.A5')), ('1', (490, 514), ('Q.D', 'R.D')),
                             ('2', (490, 538), ('U.A5', 'R.A5')), ('2', (490, 538), ('U.C', 'R.D'))):
            wb = w0.pay(*pair)
            x = min(v for v in groups[fix[0]] if v in wb.lin)
            y = min(v for v in groups[fix[1]] if v in wb.lin)
            states.append(('branch %s fixed by %s' % (b, '-'.join(fix)), wb.pay(x, y)))
        for b, sd, t in ((2, 6, 29), (1, 1, 7), (1, 12, 17), (2, 7, 31), (1, 2, 96)):
            states.append(('run b%d s%d at its first settled draw %d' % (b, sd, t), settled_state_of_run(b, sd, t)))
        rows = validate(states)
        left = Counter((r['move'].split()[0] + (' alone' if 'alone' in r['move'] else ''),
                        'refused' if r['law'] == 'refused' else
                        ('not a parity outcome' if r['law'] == 'not a parity outcome' else 'parity outcome'))
                       for r in rows if r['agree'] is None)
        res = dict(moves=len(rows), predicted=sum(r['agree'] is not None for r in rows),
                   agree=sum(r['agree'] is True for r in rows),
                   disagree=[r for r in rows if r['agree'] is False],
                   left_out=[dict(kind=k[0], law=k[1], count=v) for k, v in left.items()],
                   left_out_rows=[r for r in rows if r['agree'] is None and r['law'] not in ('refused', 'not a parity outcome')],
                   rows=rows,
                   compute=dict(seconds=round(time.time() - T0, 1),
                                peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
        (out / 'pure_validate_r.json').write_text(json.dumps(res, indent=1))
        tick('validation: %d moves, %d predicted, %d agree, left out %s' % (res['moves'], res['predicted'], res['agree'], res['left_out']))
    if a.join:
        b1, s1, b2, s2, D1 = a.join[:5]
        D2 = a.join[5] if len(a.join) > 5 else None
        study = HERE.parents[1] / 'bench' / 'out'
        fs = {}
        for b, sd in ((b1, s1), (b2, s2)):
            d = json.loads((study / ('cont_b%d_s%d.json' % (b, sd))).read_text())['first_settled']
            st = tuple(sorted(canon([n for n in p[0] if n > 1], sum(1 for n in p[0] if n == 1), p[1])
                              for p in d['parts']))
            fs[(b, sd)] = (st, d['nD'], d['t'])
        (A, nA, tA), (B, nB, tB) = fs[(b1, s1)], fs[(b2, s2)]
        assert names_of_state(A) - 4 * nA == names_of_state(B) - 4 * nB == 92
        # side X has fewer descendant draws and must make gap more draws
        if nA > nB:
            (A, nA, tA, b1, s1), (B, nB, tB, b2, s2) = (B, nB, tB, b2, s2), (A, nA, tA, b1, s1)
        gap = nB - nA
        D2 = D2 if D2 is not None else D1 - gap
        tick('joining b%d s%d (nD %d) with b%d s%d (nD %d): gap %d, depth %d and %d' % (b1, s1, nA, b2, s2, nB, gap, D1, D2))
        LB = rounds(B, D2)
        hb = [set(x) for x in LB]
        LA = rounds(A, D1 - 1)
        hit = None
        for d1 in range(len(LA)):
            d2 = d1 - gap
            if 0 <= d2 < len(LB):
                com = set(LA[d1]) & hb[d2]
                if com:
                    st = min(com)
                    hit = dict(d1=d1, d2=d2, state=st, movesA=path(LA, d1, st), movesB=path(LB, d2, st))
                    break
        streamed = 0
        if hit is None and D1 - gap < len(LB):
            target = hb[D1 - gap]
            for st in LA[-1]:
                for lab, p, ch, n in state_moves(st):
                    streamed += 1
                    if n in target:
                        mv = path(LA, len(LA) - 1, st) + [dict(part=[list(p[0]), p[1], p[2]], move=lab)]
                        hit = dict(d1=D1, d2=D1 - gap, state=n, movesA=mv, movesB=path(LB, D1 - gap, n))
                        break
                if hit:
                    break
            tick('streamed round %d: %d successors' % (D1, streamed))
        res = dict(pair=[[b1, s1, nA], [b2, s2, nB]], depths=[D1, D2], rounds_A=[len(x) for x in LA],
                   rounds_B=[len(x) for x in LB], streamed_last=streamed,
                   joined=bool(hit), hit=None)
        if hit:
            res['hit'] = dict(d1=hit['d1'], d2=hit['d2'], state=[[list(p[0]), p[1], p[2]] for p in hit['state']],
                              movesA=hit['movesA'], movesB=hit['movesB'])
            tick('joined at %d and %d draws' % (hit['d1'], hit['d2']))
            # replay by names
            import rcore as R
            reg = R.Registry()
            wA = settled_state_of_run(b1, s1, tA)
            wB = settled_state_of_run(b2, s2, tB)
            assert form_state(wA, reg) == A and form_state(wB, reg) == B
            steps_ok = True
            for side, start, mv in (('A', A, hit['movesA']), ('B', B, hit['movesB'])):
                w = wA if side == 'A' else wB
                st = start
                for m in mv:
                    p = (tuple(m['part'][0]), m['part'][1], m['part'][2])
                    nxt = next(n for lab, q, ch, n in state_moves(st) if q == p and lab == m['move'])
                    w = apply_by_names(w, reg, m)
                    got = form_state(w, reg)
                    steps_ok &= (got == nxt)
                    st = nxt
                if side == 'A':
                    wA = w
                else:
                    wB = w
            # descendants compared (the exterior is the declared coupled factor; it differs between runs)
            kA = Counter(reg.cid(wA.parts[i]) for i in wA.desc_parts())
            kB = Counter(reg.cid(wB.parts[i]) for i in wB.desc_parts())
            res['replay_every_step_as_ruled'] = steps_ok
            res['replay_descendants_renamings'] = kA == kB
            res['descendant_names'] = [sum(len(wA.menu(i)[0]) for i in wA.desc_parts()),
                                       sum(len(wB.menu(i)[0]) for i in wB.desc_parts())]
            tick('replayed by names: every step as ruled %s; descendant tables renamings %s; names %s' % (
                steps_ok, kA == kB, res['descendant_names']))
        res['compute'] = dict(seconds=round(time.time() - T0, 1),
                              peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        (out / ('join_b%d_s%d_b%d_s%d.json' % (b1, s1, b2, s2))).write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
