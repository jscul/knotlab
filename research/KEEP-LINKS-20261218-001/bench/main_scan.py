"""The scan: every rule W (allowed counts of ones on eight places) on every history the law makes through four payments.

For each state (prefix of a law history) the missing table is computed for all 512 sets W at once: a count vector c is
allowed under W when, for some on-link vector d in D, the set {c_v + d_v} lies inside W (a superset closure over 9 bits).
Per W the scan records:
  (ii)  along each history, whether each payment's pair is legal under W (two missing words differ exactly at it) and
        the table stays nonempty after it;
  (iii) among histories whose tables under the law's own rule W0 agree up to a renaming of knots, whether W gives tables
        that differ (invariants first: missing-word count and per-knot profiles; exact canonical form when they agree);
  (iv)  for each state, whether a linked and an unlinked pair of knots with the same living counts get different legality
        or chance under W.
Output: one JSON line per rule.
"""
import sys, os, json, itertools
from math import comb
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'SHARING-LINKS-20261217-001', 'bench'))
from scan import State, is_knot_rule, law_state
from histories import histories, DRAWS

NW = 512
WSETS = [frozenset(k for k in range(9) if m >> k & 1) for m in range(NW)]
VALID = [m for m in range(1, 511)]          # not empty, not all


def missing_all(st):
    """Boolean array (box, 512): True where count vector c is missing under W = mask."""
    nb = len(st.box)
    T = np.zeros((nb, NW), dtype=bool)
    for d in st.D:
        s = st.C + np.array(d, dtype=np.int64)
        over = (s > 8).any(axis=1)
        sc = np.minimum(s, 8)
        mask = np.zeros(nb, dtype=np.int64)
        for v in range(st.R):
            mask |= (1 << sc[:, v])
        ok = ~over
        T[np.nonzero(ok)[0], mask[ok]] = True
    # superset closure: allowed[c, W] = OR over f subset of W of T[c, f]
    A = T
    for bit in range(9):
        step = 1 << bit
        idx = np.arange(NW)
        has = (idx & step) != 0
        A[:, idx[has]] |= A[:, idx[has] ^ step]
    return ~A


def nd(st, M):
    return M.reshape(tuple(l + 1 for l in st.living) + (NW,))


def legal_pairs(st, M):
    """dict (a, b) -> bool array over W."""
    X = nd(st, M)
    R = st.R
    out = {}
    for a in range(R):
        for b in range(a, R):
            res = np.zeros(NW, dtype=bool)
            if a == b:
                la = st.living[a]
                if la >= 2:
                    sl = [slice(None)] * R + [slice(None)]
                    sl[a] = slice(1, la)
                    res |= X[tuple(sl)].reshape(-1, NW).any(axis=0)
                    s1 = [slice(None)] * R + [slice(None)]; s2 = list(s1)
                    s1[a] = slice(0, la - 1); s2[a] = slice(2, la + 1)
                    res |= (X[tuple(s1)] & X[tuple(s2)]).reshape(-1, NW).any(axis=0)
            else:
                la, lb = st.living[a], st.living[b]
                if la >= 1 and lb >= 1:
                    for sa in (1, -1):
                        for sb in (1, -1):
                            s1 = [slice(None)] * R + [slice(None)]; s2 = list(s1)
                            s1[a] = slice(0, la) if sa == 1 else slice(1, la + 1)
                            s2[a] = slice(1, la + 1) if sa == 1 else slice(0, la)
                            s1[b] = slice(0, lb) if sb == 1 else slice(1, lb + 1)
                            s2[b] = slice(1, lb + 1) if sb == 1 else slice(0, lb)
                            res |= (X[tuple(s1)] & X[tuple(s2)]).reshape(-1, NW).any(axis=0)
            out[(a, b)] = res
    return out


def word_weights(st):
    return np.array([float(np.prod([comb(l, c) for l, c in zip(st.living, cv)])) for cv in st.box])


def profiles(st, M, wts):
    """Missing-word count, and for each knot the counts of missing words by its number of ones, sorted over knots."""
    words = wts @ M
    prof = []
    for v in range(st.R):
        rows = []
        for k in range(st.living[v] + 1):
            sel = (st.C[:, v] == k)
            rows.append(wts[sel] @ M[sel])
        prof.append((st.living[v], np.array(rows)))
    return words, prof


def canon(st, M, w):
    col = M[:, w]
    Ms = [cv for cv, m in zip(st.box, col) if m]
    best = None
    for perm in itertools.permutations(range(st.R)):
        if any(st.living[perm[i]] > st.living[perm[i + 1]] for i in range(st.R - 1)):
            continue
        key = tuple(sorted(tuple(cv[perm[i]] for i in range(st.R)) for cv in Ms))
        if best is None or key < best:
            best = key
    return (tuple(sorted(st.living)), best)


def profile_at(inf, w):
    return sorted((l, tuple(int(round(r[w])) for r in rows)) for l, rows in inf['prof'])


def graph_canon(st):
    best = None
    for perm in itertools.permutations(range(st.R)):
        inv = {perm[i]: i for i in range(st.R)}
        key = (tuple(st.living[perm[i]] for i in range(st.R)),
               tuple(sorted(tuple(sorted((inv[a], inv[b]))) for a, b in st.links)))
        if best is None or key < best:
            best = key
    return best


def main():
    hs = [h for h in histories(4) if not (h and h[-1] == 'refused')]
    issue = lambda x: 0 if x <= 8 else (x - 9) // 6 + 1
    states, info = {}, {}
    for h in hs:
        for k in range(len(h) + 1):
            key = tuple(map(tuple, h[:k]))
            if key not in states:
                states[key] = law_state(list(key))
    for dr in DRAWS:
        for k in range(len(dr) + 1):
            key = tuple(map(tuple, dr[:k]))
            if key not in states:
                states[key] = law_state(list(key))
    print('states', len(states), file=sys.stderr, flush=True)
    W0 = sum(1 << k for k in (0, 1, 3, 5, 7, 8))
    for i, (key, st) in enumerate(states.items()):
        M = missing_all(st)
        wts = word_weights(st)
        words, prof = profiles(st, M, wts)
        lg = legal_pairs(st, M)
        linked = {tuple(sorted(l)) for l in st.links}
        # (iv): linked vs unlinked knot pairs with the same living counts
        iv = np.zeros(NW, dtype=bool)
        deg = {a: sum(lg[tuple(sorted((a, b)))].astype(np.int64) * (st.living[b] - (1 if b == a else 0)) for b in range(st.R)) for a in range(st.R)}
        pairs = [(a, b) for a in range(st.R) for b in range(a + 1, st.R)]
        for (a, b), (c, d) in itertools.combinations(pairs, 2):
            if sorted((st.living[a], st.living[b])) != sorted((st.living[c], st.living[d])):
                continue
            if ((a, b) in linked) == ((c, d) in linked):
                continue
            iv |= lg[(a, b)] != lg[(c, d)]
        info[key] = dict(st=st, M=M, words=words, prof=prof, legal=lg, nonempty=M.any(axis=0), iv=iv,
                         gcanon=graph_canon(st))
        if i % 20 == 0:
            print('state', i, key, file=sys.stderr, flush=True)
    # (ii) per history and W
    full = [tuple(map(tuple, h)) for h in hs if len(h) in (3, 4)] + [tuple(map(tuple, d)) for d in DRAWS]
    passes = {}
    for h in full:
        ok = np.ones(NW, dtype=bool)
        for k, (x, y) in enumerate(h):
            pre = info[h[:k]]
            a, b = issue(x), issue(y)
            ok &= pre['legal'][tuple(sorted((a, b)))]
            ok &= info[h[:k + 1]]['nonempty']
        passes[h] = ok
    # (iii) classes by the W0 table, among histories of 3 and of 4 payments separately
    classes = {}
    for h in full:
        st = info[h]['st']
        c0 = canon(st, info[h]['M'], W0)
        classes.setdefault((len(h), c0), []).append(h)
    multi = {k: v for k, v in classes.items() if len({info[h]['gcanon'] for h in v}) > 1}
    print('W0 classes with more than one wiring:', len(multi), [(k[0], len(v)) for k, v in multi.items()], file=sys.stderr, flush=True)
    for w in VALID:
        W = WSETS[w]
        sep3 = sep4 = 0
        sep_examples = []
        for (n, _), members in multi.items():
            reps = {}
            for h in members:
                reps.setdefault(info[h]['gcanon'], h)
            hs_ = list(reps.values())
            separated = False
            for h1, h2 in itertools.combinations(hs_, 2):
                i1, i2 = info[h1], info[h2]
                if round(i1['words'][w]) != round(i2['words'][w]) or profile_at(i1, w) != profile_at(i2, w):
                    separated = True
                elif canon(i1['st'], i1['M'], w) != canon(i2['st'], i2['M'], w):
                    separated = True
                if separated:
                    sep_examples.append([list(map(list, h1)), list(map(list, h2))])
                    break
            if separated:
                if n == 3: sep3 += 1
                else: sep4 += 1
        p3 = sum(1 for h in full if len(h) == 3 and passes[h][w])
        p4 = sum(1 for h in full if len(h) == 4 and passes[h][w])
        seed_legal = bool(info[()]['legal'][(0, 0)][w])
        one_nonempty = bool(info[((1, 2),)]['nonempty'][w])
        iv_states = sum(1 for key, inf in info.items() if inf['iv'][w])
        print(json.dumps(dict(W=sorted(W), knot_rule=is_knot_rule(W), seed_legal_pair=seed_legal,
                              nonempty_after_one=one_nonempty, histories3_pass=p3, histories4_pass=p4,
                              classes3_separated=sep3, classes4_separated=sep4,
                              classes3_total=sum(1 for k in multi if k[0] == 3), classes4_total=sum(1 for k in multi if k[0] == 4),
                              states_linked_vs_unlinked_differ=iv_states, example=sep_examples[:1])), flush=True)


if __name__ == '__main__':
    main()
