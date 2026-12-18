"""Second pass, P2, P3, P4 and P10 (first run) (ticket F, entry B543):
the third piece {5,6} of the six-name three-pair seed, independent code.

After (5,6) at four fresh names (issue 15..18), the piece's actual sign is
zero: its part of the table is G0 (grown from {00,11} missing); G1 is grown
from {01,10} missing. Every private record legal on G0 is walked to the
stated number of payments after (5,6). At every state:
  * locked = G1 empty;
  * the W-relative pieces (names descended from the same group of 15..18)
    and their label sets from their own private tables; e1 = even ones with
    both labels, o = odd ones with both labels;
  * criterion: locked exactly when (e1, o) is (1, 0) or (0, 2);
  * when not locked: for every two W-relative pieces with both labels some
    pair joining them is offered in G0; and the sum over offered joining
    pairs of 1/d_u + 1/d_v is at least 2 (so the chance per global draw is
    at least 2/N);
  * inside every W-relative piece, every offered partner of a changeable
    name is changeable (changeable: two good words of that piece differing
    there).
Usage: foundation_sixname.py <out.json> <payments after (5,6)>
"""
import sys, json, hashlib
from fractions import Fraction
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *


def sub_tables(inputs, pays, t):
    k = len(inputs)
    pc = popcount_table(k).astype(np.int64)
    st = State(list(inputs), pc % 2 == t, [], 10 ** 6)
    for (a, b), issue in pays:
        st2 = pay(st, a, b, len(issue))
        st2.names = st2.names[:-len(issue)] + list(issue)
        st = st2
    return st


def w_pieces(hist_after, W):
    root = {n: n for n in W}
    members = {n: [n] for n in W}
    pays = {n: [] for n in W}
    for (a, b), issue in hist_after:
        ra, rb = root[a], root[b]
        if ra != rb:
            members[ra] += members.pop(rb)
            pays[ra] += pays.pop(rb)
            for n, r in list(root.items()):
                if r == rb:
                    root[n] = ra
        pays[ra].append(((a, b), issue))
        for n in issue:
            root[n] = ra
    return root, members, pays


def analyse(g0, g1, W, q):
    hist_after = g0.history[1:]
    root, members, pays = w_pieces(hist_after, W)
    info = dict(locked=bool(g0.T.any() and not g1.T.any()))
    pieces = []
    for r_, inp in members.items():
        lam = []
        tabs = {}
        for t in (0, 1):
            st = sub_tables(sorted(inp), pays[r_], t)
            tabs[t] = st
            if st.T.any():
                lam.append(t)
        pieces.append(dict(root=r_, inputs=sorted(inp), lam=lam, tabs=tabs, living=tabs[0].names))
    e1 = sum(1 for p in pieces if len(p['inputs']) % 2 == 0 and len(p['lam']) == 2)
    o = sum(1 for p in pieces if len(p['inputs']) % 2 == 1 and len(p['lam']) == 2)
    info['e1'], info['o'] = e1, o
    info['criterion_ok'] = info['locked'] == ((e1, o) in ((1, 0), (0, 2)))
    lp = legal_pairs(g0)
    deg = {}
    for i, j in lp:
        deg[i] = deg.get(i, 0) + 1
        deg[j] = deg.get(j, 0) + 1
    rootpos = {g0.pos(n): root[n] for n in g0.names}
    flex = [p['root'] for p in pieces if len(p['lam']) == 2]
    if not info['locked']:
        S = Fraction(0)
        joined = set()
        for i, j in lp:
            if rootpos[i] != rootpos[j]:
                S += Fraction(1, deg[i]) + Fraction(1, deg[j])
                joined.add(frozenset((rootpos[i], rootpos[j])))
        info['merger_sum'] = fr(S)
        info['merger_sum_ge_2'] = S >= 2
        info['every_two_flexible_joined'] = all(frozenset((a, b)) in joined
                                                for a in flex for b in flex if a < b)
    # fact (c) inside every W-relative piece, at that piece's own good words
    ok = True
    for p in pieces:
        G = p['tabs'][0].T | p['tabs'][1].T
        n = p['tabs'][0].N
        idx = np.arange(1 << n, dtype=np.int64)
        ch = [bool(np.any(G & G[idx ^ (1 << i)])) for i in range(n)]
        for x in range(n):
            if ch[x]:
                for y in range(n):
                    if y != x and not ch[y] and np.any(G & G[idx ^ (1 << x) ^ (1 << y)]):
                        ok = False
    info['fact_c_inside'] = ok
    info['living_W_names'] = sum(1 for n in g0.names if n in W)
    return info


def start(q=4):
    s1 = State([5, 6], np.array([False, True, True, False]), [], 15)   # sign one
    s0 = State([5, 6], np.array([True, False, False, True]), [], 15)   # sign zero (actual)
    return pay(s0, 5, 6, q), pay(s1, 5, 6, q)


def replay(tape, q=4):
    g0, g1 = start(q)
    W = list(g0.history[0][1])
    rows = []
    for a, b in tape:
        g0, g1 = pay(g0, a, b, q), pay(g1, a, b, q)
        inf = analyse(g0, g1, W, q)
        rows.append(dict(pair=[a, b], **{k: v for k, v in inf.items()}))
    return rows


def main():
    out, depth = sys.argv[1], int(sys.argv[2])
    q = 4
    g0, g1 = start(q)
    W = list(g0.history[0][1])
    seen = set()
    stats = dict(states=0, locked=0, criterion_fail=0, merger_fail=0, joined_fail=0, factc_fail=0,
                 first_lock_10=0, first_lock_02=0, dW1_not_locked=0)
    examples = {}

    def visit(a0, a1, r, seq, was_locked):
        key = hashlib.sha1(a0.T.tobytes() + a1.T.tobytes()).hexdigest() + str(was_locked)
        if key in seen:
            return
        seen.add(key)
        inf = analyse(a0, a1, W, q)
        stats['states'] += 1
        stats['locked'] += inf['locked']
        stats['criterion_fail'] += not inf['criterion_ok']
        stats['factc_fail'] += not inf['fact_c_inside']
        if not inf['locked']:
            stats['merger_fail'] += not inf['merger_sum_ge_2']
            stats['joined_fail'] += not inf['every_two_flexible_joined']
            if inf['e1'] + inf['o'] == 1:
                stats['dW1_not_locked'] += 1
        if inf['locked'] and not was_locked:
            case = (inf['e1'], inf['o'])
            k = 'first_lock_10' if case == (1, 0) else 'first_lock_02'
            stats[k] += 1
            examples.setdefault(str(case), []).append(dict(seq=seq, living_W=inf['living_W_names']))
        if r == depth:
            return
        lp = legal_pairs(a0)
        tw0, tw1 = twin_classes(a0), twin_classes(a1)
        birth = {n: t + 1 for t, (_, issue) in enumerate(a0.history) for n in issue}
        reps = {}
        for i, j in lp:
            ci = (tw0[i], tw1[i], birth.get(a0.names[i], 0))
            cj = (tw0[j], tw1[j], birth.get(a0.names[j], 0))
            reps.setdefault((min(ci, cj), max(ci, cj), ci == cj), (i, j))
        for i, j in reps.values():
            a, b = a0.names[i], a0.names[j]
            visit(pay(a0, a, b, q), pay(a1, a, b, q), r + 1, seq + [[a, b]], inf['locked'])

    visit(g0, g1, 0, [[5, 6]], False)
    res = dict(depth=depth, stats=stats,
               examples={k: v[:5] for k, v in examples.items()},
               stored_tape=replay([(15, 16), (17, 19)]),
               advisor_tape=replay([(15, 16), (17, 18), (19, 23)]))
    for row in res['stored_tape'] + res['advisor_tape']:
        print({k: v for k, v in row.items()})
    print(stats)
    print({k: v[:3] for k, v in examples.items()})
    json.dump(res, open(out, 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
