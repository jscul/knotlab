"""towers.py: steps apart on the recorded towers.  WAYS-ACROSS-20261203-001, Part C.

A stage of height a holds knots with one member in each of three groups (TIE-EVERY's rules.py).  In the product
A (x) B a distinction is a pair (x, y) of one group, and (x, y), (x', y') are co-knotted exactly when x, x' are
co-knotted in A and y, y' in B at the same two groups.  So a row of steps in the product is a row in A and a row in B
along one sequence of groups, and:
  R_L(A): for every two distinctions and every sequence of L + 1 groups from the first's group to the second's, each
  group differing from the one before, A has a row of exactly L steps along that sequence.
R_L(A) and R_L(B) give R_L(A (x) B) (a row along the sequence in each factor gives one in the product), and R_L(A)
bounds A's steps apart by L.  This script checks R_L on P6 at height 1 and S2 at height 2 by enumeration, and reads
the diameter of the recorded stages directly.
"""
import sys, itertools, collections, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
TE_DIR = HERE.parent / 'TIE-EVERY-20261203-001'
sys.path.insert(0, str(TE_DIR))
import rules as RU, tieevery as TE, controls
H, R, tied = TE.H, TE.R, TE.tied


def group_of(x, a):
    return x // 3 ** a


def co_adj(K):
    adj = collections.defaultdict(set)
    for k in K:
        for u in k:
            adj[u] |= set(k) - {u}
    return adj


def diameter(K):
    adj = co_adj(K); D = 0
    for s in adj:
        d = {s: 0}; q = [s]
        for u in q:
            for v in adj[u]:
                if v not in d:
                    d[v] = d[u] + 1; q.append(v)
        assert len(d) == len(adj), 'not one piece'
        D = max(D, max(d.values()))
    return D, len(adj), len(K)


def realizes_all(K, a, L):
    """R_L: every pair, every group sequence of length L + 1 with consecutive groups distinct."""
    adj = co_adj(K); V = sorted(adj)
    fails = 0; total = 0
    for x in V:
        # rows of exactly L steps from x, by group sequence: the set of ends
        ends = {(group_of(x, a),): {x}}
        for _ in range(L):
            nxt = collections.defaultdict(set)
            for seq, S in ends.items():
                for u in S:
                    for v in adj[u]:
                        nxt[seq + (group_of(v, a),)].add(v)
            ends = nxt
        for y in V:
            for seq in itertools.product(range(3), repeat=L - 1):
                full = (group_of(x, a),) + seq + (group_of(y, a),)
                if any(full[i] == full[i + 1] for i in range(L)):
                    continue
                total += 1
                if y not in ends.get(full, ()):
                    fails += 1
    return fails, total


if __name__ == '__main__':
    S2 = R.advisor_stage(); cr2 = {1: tied.plain_crossings(H.T, 2)[1]}
    P6h1, _ = controls.stage(H.T, 1)
    out = {}
    for nm, K, a in (('P6 height 1', P6h1, 1), ('S2 height 2', S2, 2)):
        for L in (3, 4, 5):
            f, tot = realizes_all(K, a, L)
            out[f'{nm}: R_{L} fails / sequences'] = [f, tot]
            print(nm, 'R', L, 'fails', f, 'of', tot, flush=True)
    stages = {'P6 height 1': P6h1, 'S2 height 2 (the 48-knot tied layer)': S2}
    stages['S2 (x) P6, height 3 (the written substitution)'] = RU.product(S2, 2, cr2, P6h1, 1, {})[0]
    stages['P6 (x) S2, height 3 (the paper\'s form)'] = RU.product(P6h1, 1, {}, S2, 2, cr2)[0]
    stages['S2 (x) S2, height 4 (rule B)'] = RU.product(S2, 2, cr2, S2, 2, cr2)[0]
    Pk = P6h1
    for h in (2, 3, 4):
        Pk = RU.product(Pk, h - 1, {}, P6h1, 1, {})[0]
        stages[f'P6^{h}, height {h} (plain substitution)'] = Pk
    for nm, K in stages.items():
        D, nv, nk = diameter(K)
        out[nm] = {'distinctions': nv, 'knots': nk, 'greatest steps apart': D}
        print(nm, nv, 'distinctions', nk, 'knots, greatest steps apart', D, flush=True)
    json.dump(out, open(HERE / 'towers.json', 'w'), indent=1)
