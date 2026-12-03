"""towers.py: steps apart on the recorded towers.  WAYS-ACROSS-20261203-001, Part C.

A stage of height a holds knots with one member in each of three groups (TIE-EVERY's rules.py).  In the product
A (x) B a distinction is a pair (x, y) of one group, and (x, y), (x', y') are co-knotted exactly when x, x' are
co-knotted in A and y, y' in B at the same two groups.  So a row of steps in the product is a row in A and a row in B
along one sequence of groups, and:
  C_L(A; g, g'): the sequences of L + 1 groups from g to g' along which EVERY two distinctions of A with groups g, g'
  (equal ones included) are joined by a row of exactly L steps.
A sequence in C_L(A; g, g') and in C_L(B; g, g') lies in C_L(A (x) B; g, g') (a row along it in each factor is one in
the product; pairs equal in one factor are covered since equal pairs are included), so if for every two groups the
factors share a sequence, every product of them, at every height, has every two distinctions within L steps.  The
stronger condition that every sequence serves every pair (R_L) fails (24 of 216 at P6, L = 3) and is not needed.  This
script checks both by enumeration on P6, S2 and the seven-knot cover T7F, and reads the stages' greatest steps apart.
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


def sequence_sets(K, a, L):
    """{(x, y): the group sequences along which x and y are joined by a row of exactly L steps}."""
    adj = co_adj(K); V = sorted(adj)
    out = {}
    for x in V:
        ends = {(group_of(x, a),): {x}}
        for _ in range(L):
            nxt = collections.defaultdict(set)
            for seq, S in ends.items():
                for u in S:
                    for v in adj[u]:
                        nxt[seq + (group_of(v, a),)].add(v)
            ends = nxt
        for y in V:
            out[(x, y)] = {sq for sq, S in ends.items() if y in S}
    return out, V


def common_sequences(K, a, L):
    """For each ordered pair of groups, the sequences that serve every pair of distinctions with those groups."""
    sets, V = sequence_sets(K, a, L)
    res = {}
    for g0, g1 in itertools.product(range(3), repeat=2):
        pairs = [(x, y) for x in V for y in V if group_of(x, a) == g0 and group_of(y, a) == g1]
        res[(g0, g1)] = set.intersection(*[sets[pq] for pq in pairs])
    return res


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
    T7h1 = [(a, 3 + b, 6 + c) for a, b, c in TE.T7F]
    stages['T7F height 1 (the seven-knot cover)'] = T7h1
    Tk = T7h1
    for h in (2, 3):
        Tk = RU.product(Tk, h - 1, {}, T7h1, 1, {})[0]
        stages[f'T7F^{h}, height {h}'] = Tk
    Pk = P6h1
    for h in (2, 3, 4):
        Pk = RU.product(Pk, h - 1, {}, P6h1, 1, {})[0]
        stages[f'P6^{h}, height {h} (plain substitution)'] = Pk
    for nm, K in stages.items():
        D, nv, nk = diameter(K)
        out[nm] = {'distinctions': nv, 'knots': nk, 'greatest steps apart': D}
        print(nm, nv, 'distinctions', nk, 'knots, greatest steps apart', D, flush=True)
    # P11: common sequences, the sufficient condition, for every two groups
    cP3 = common_sequences(P6h1, 1, 3); cP4 = common_sequences(P6h1, 1, 4); cS4 = common_sequences(S2, 2, 4)
    out['P11 P6, L = 3: groups with a common sequence'] = sum(1 for v in cP3.values() if v)
    out['P11 S2, L = 4: groups with a common sequence'] = sum(1 for v in cS4.values() if v)
    out['P11 P6 and S2 together, L = 4: groups with a sequence common to both'] = sum(1 for g in cP4 if cP4[g] & cS4[g])
    cT3 = common_sequences(T7h1, 1, 3); cT4 = common_sequences(T7h1, 1, 4)
    out['T7F, L = 3: groups with a common sequence'] = sum(1 for v in cT3.values() if v)
    out['T7F, L = 4: groups with a common sequence'] = sum(1 for v in cT4.values() if v)
    out['T7F, P6 and S2 together, L = 4: groups with a sequence common to all three'] = sum(1 for g in cP4 if cP4[g] & cS4[g] & cT4[g])
    print({k: v for k, v in out.items() if k.startswith('P11')}, flush=True)
    # P12: holders of each distinction
    for nm, K in stages.items():
        h = collections.Counter(x for k in K for x in k)
        out[nm]['holders of a distinction (least, greatest)'] = [min(h.values()), max(h.values())]
        print(nm, 'holders', min(h.values()), max(h.values()))
    json.dump(out, open(HERE / 'towers.json', 'w'), indent=1)
