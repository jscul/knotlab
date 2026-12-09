"""Part 1: two kinds in a row, built. Does "two pins force a parity" hold on seven names, every six-name part free?

A first stage F holds the five-name kind on (a, b; x, y, z) = names (0, 1; 2, 3, 4): a sign of (a, b) forces x ^ y ^ z.
A second stage G (a least stage of the kind) is laid through its own pinned pair (0, 1) onto a held pair (p, q) of F with
p in {a, b} and q in F's triple (the middle name), in its stored attachable order (every write through the archived gate on
the whole stage, at most one fresh name, paying a held pair; the order's old thirds are routed inside G, so it is a legal
walk-law write sequence as well as a law-A one). The seven names are F's pair, F's triple without q, and G's triple.
Recorded per build: admitted write by write (or the failing write), the seven names' allowed words, whether every six-name
part is free, the sign pattern (s1, s2, c) when the missed words are exactly a ^ b = s1, x ^ y = s2, x' ^ y' ^ z' ^ a = c,
the seven names' words with F's knots deleted and with G's knots deleted, and whether the whole built stage is attachable on
some held pair (first pairs in order, capped).
Scaffolds varied: which F (the three classes' fewest-knot ordered least stages, by orbit), which G (the eq_same least stages,
three eq_opp and two neq 11-name stages attachable through their pinned pair), which pair (p, q) and its orientation, and the
laying: pin-triple (p in F's pair, q in its triple, q the middle name) or triple-triple (p, q both in F's triple; the seven
names are then F's five without q and G's triple). Also recorded: whether the words on the names of both kinds equal the join
of the two kinds' own words agreeing on the shared pair, and G's order. A refusal control lays an eq_same least stage on every
held pair of F that fails the incidence test.
Run from the repository root:
  .venv/bin/python -B research/TWO-PINS-20261209-001/build.py OUT.json
"""
from itertools import combinations, product
from pathlib import Path
import json
import signal
import sys

ROOT = Path(__file__).resolve().parents[2]
FL = ROOT / 'research/FIVE-LEAST-20261209-001'
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
sys.path.insert(0, str(ROOT / 'research/PARITY-ATTACH-20261209-001'))
import growth   # noqa: E402
import attach   # noqa: E402
from pysat.solvers import Cadical195   # noqa: E402


def allowed(knots, S):
    s = Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    out = [''.join(map(str, w)) for w in product((0, 1), repeat=len(S))
           if s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in zip(S, w)])]
    s.delete()
    return out


def pattern(words):
    """(s1, s2, c) when the missed words on (a, b, x, y, x', y', z') are exactly a^b = s1, x^y = s2, x'^y'^z'^a = c."""
    miss = {w for w in (''.join(map(str, t)) for t in product((0, 1), repeat=7))} - set(words)
    for s1, s2, c in product((0, 1), repeat=3):
        want = {w for w in (''.join(map(str, t)) for t in product((0, 1), repeat=7))
                if int(w[0]) ^ int(w[1]) == s1 and int(w[2]) ^ int(w[3]) == s2
                and int(w[4]) ^ int(w[5]) ^ int(w[6]) ^ int(w[0]) == c}
        if miss == want:
            return [s1, s2, c]
    return None


class Timeout(Exception):
    pass


def capped(sec, f, *a):
    def h(_s, _f):
        raise Timeout
    signal.signal(signal.SIGALRM, h); signal.alarm(sec)
    try:
        return f(*a)
    except Timeout:
        return 'cut'
    finally:
        signal.alarm(0)


def stages():
    def knots_of(cell, idx):
        rows = [r for p in sorted((FL / 'out/checks').glob(f'{cell}_p*.json')) for r in json.loads(p.read_text())]
        return {r['stage']: [tuple(k) for k in r['stage_knots']] for r in rows if r['stage'] in idx}
    F, G = {}, {}
    es = knots_of('eq_same_10', {6, 9, 20})                    # one per orbit of the six fewest-knot ordered stages
    eo = knots_of('eq_opp_11', {1241, 1467, 2262, 162})          # fewest-knot ordered (by orbit, three) and one through (0, 1)
    nq = knots_of('neq_11', {4468, 7131})
    for k, v in es.items():
        F[f'eq_same_10#{k}'] = ('eq_same', v); G[f'eq_same_10#{k}'] = ('eq_same', v)
    for k, v in eo.items():
        if k != 162:
            F[f'eq_opp_11#{k}'] = ('eq_opp', v)
    for k, v in nq.items():
        F[f'neq_11#{k}'] = ('neq', v)
    for k in (162, 171, 237):
        G[f'eq_opp_11#{k}'] = ('eq_opp', knots_of('eq_opp_11', {k})[k])
    for k in (3642, 6409):                                     # the neq 11-name stages holding (0, 1) that attach through it
        G[f'neq_11#{k}'] = ('neq', knots_of('neq_11', {k})[k])
    return F, G


def lay(base, g_knots, onto, order=None):
    order = order or attach.orders(g_knots, 0, 1, limit=1)
    if not order:
        return None, 'G has no attachable order through (0, 1)', None
    stage = list(base)
    m = {0: onto[0], 1: onto[1]}
    nxt = max(v for k in stage for v in k) + 1
    for j, k in enumerate(order[0]):
        for v in k:
            if v not in m:
                m[v] = nxt; nxt += 1
        t = tuple(sorted(m[v] for v in k))
        stage.append(t)
        if not growth.faithful(sorted(stage)):
            return None, f'refused at write {j}', m
    return stage, None, m


def main():
    F, G = stages()
    gorder = {gn: attach.orders(gk, 0, 1, limit=1) for gn, (gc, gk) in G.items()}
    out = []
    for fn, (fc, fk) in F.items():
        held = {frozenset(p) for k in fk for p in combinations(k, 2)}
        fwords = allowed(fk, [0, 1, 2, 3, 4])
        layings = [('pin-triple', (p, q)) for p, q in product((0, 1), (2, 3, 4))] + \
                  [('triple-triple', (p, q)) for p, q in combinations((2, 3, 4), 2)]
        for gn, (gc, gk) in G.items():
            gwords = allowed(gk, [0, 1, 2, 3, 4])
            for lay_kind, (p, q) in layings:
                for onto in ((p, q), (q, p)):
                    rec = {'F': fn, 'F_class': fc, 'G': gn, 'G_class': gc, 'laying': lay_kind, 'onto': list(onto),
                           'held': frozenset((p, q)) in held}
                    if not rec['held']:
                        rec['result'] = 'pair not held'; out.append(rec); continue
                    rec['incidence_ok'] = attach.incidence_ok(fk, p, q)
                    stage, why, m = lay(fk, gk, onto, gorder[gn])
                    if stage is None:
                        rec['result'] = why; out.append(rec); continue
                    S7 = ([0, 1] + [v for v in (2, 3, 4) if v != q]) if lay_kind == 'pin-triple' else [v for v in (0, 1, 2, 3, 4) if v != onto[1]]
                    S7 = S7 + [m[2], m[3], m[4]]
                    w = allowed(stage, S7)
                    # the join on the names of both kinds: F's words on (0..4) and G's on its images, agreeing on the shared pair
                    S8 = sorted(set([0, 1, 2, 3, 4] + [m[v] for v in (0, 1, 2, 3, 4)]))
                    w8 = set(allowed(stage, S8))
                    pos = {v: i for i, v in enumerate(S8)}
                    join = set()
                    for wf in fwords:
                        for wg in gwords:
                            word = [None] * len(S8); ok = True
                            for v, ch in zip((0, 1, 2, 3, 4), wf):
                                word[pos[v]] = ch
                            for v, ch in zip((0, 1, 2, 3, 4), wg):
                                i = pos[m[v]]
                                if word[i] is not None and word[i] != ch:
                                    ok = False; break
                                word[i] = ch
                            if ok:
                                join.add(''.join(word))
                    gpart = [k for k in stage[len(fk):]]
                    rec.update(result='built', knots=len(stage), names=len({v for k in stage for v in k}), seven=S7,
                               allowed=len(w), pattern=pattern(w) if lay_kind == 'pin-triple' else None,
                               six_parts_allowed=[len(allowed(stage, [v for v in S7 if v != u])) for u in S7],
                               without_F=len(allowed(gpart, S7)), without_G=len(allowed(list(fk), S7)),
                               join_equals_stage=(w8 == join), G_order=[list(k) for k in gorder[gn][0]])
                    att = None
                    for y, z in sorted({tuple(sorted(pp)) for k in stage for pp in combinations(k, 2)})[:6]:
                        r = capped(60, attach.orders, stage, y, z, 1)
                        if r == 'cut':
                            att = att or 'cut'
                        elif r:
                            att = [y, z]; break
                    rec['whole_attachable_on'] = att
                    out.append(rec)
                    print({k: rec[k] for k in ('F', 'G', 'laying', 'onto', 'result', 'allowed', 'pattern', 'join_equals_stage')},
                          min(rec['six_parts_allowed']), att, flush=True)
        # refusal control: an eq_same least stage laid on every held pair of F that fails the incidence test
        for pr in sorted(tuple(sorted(x)) for x in held):
            if attach.incidence_ok(fk, pr[0], pr[1]):
                continue
            stage, why, m = lay(fk, G['eq_same_10#6'][1], pr, gorder['eq_same_10#6'])
            out.append({'F': fn, 'F_class': fc, 'G': 'eq_same_10#6', 'laying': 'refusal control', 'onto': list(pr),
                        'incidence_ok': False, 'result': why or 'built'})
            print(fn, 'refusal control', pr, why, flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
