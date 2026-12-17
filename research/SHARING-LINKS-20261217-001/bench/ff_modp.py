"""Direction B at large size: the glued skew matrix over GF(p), tested on sampled words of a long history.

Same construction as fflib.glued_matrix (one matrix per local table, twisted by the base filling; one Schur complement
per incidence), over GF(p).  A word is predicted missing exactly when the principal minor of the glued matrix on the
word twisted by the base word is nonzero (a Pfaffian is nonzero exactly when its determinant is).
"""
import sys, random, time, json
import numpy as np
sys.path.insert(0, '.')
from fflib import Tree, law, P


def pf_mod(A, idx, p):
    if not idx:
        return 1
    if len(idx) % 2:
        return 0
    i, rest = idx[0], idx[1:]
    total = 0
    for k, j in enumerate(rest):
        if A[i][j]:
            sub = rest[:k] + rest[k + 1:]
            term = A[i][j] * pf_mod(A, sub, p)
            total += term if k % 2 == 0 else -term
    return total % p


def pf_all_mod(A, n, p):
    pf = [0] * (1 << n)
    pf[0] = 1
    for mask in range(1, 1 << n):
        if bin(mask).count('1') & 1:
            continue
        low = mask & -mask
        i = low.bit_length() - 1
        rest = mask ^ low
        total, k, m = 0, 0, rest
        while m:
            jb = m & -m
            j = jb.bit_length() - 1
            total += A[i][j] * pf[rest ^ jb] if k % 2 == 0 else -A[i][j] * pf[rest ^ jb]
            m ^= jb
            k += 1
        pf[mask] = total % p
    return pf


def node_matrix(pl, zeros, rng, p, tries=500):
    zeros = sorted(set(zeros), key=lambda z: bin(z).count('1'))
    for _ in range(tries):
        A = [[0] * pl for _ in range(pl)]
        for i in range(pl):
            for j in range(i + 1, pl):
                v = rng.randrange(1, p)
                A[i][j], A[j][i] = v, (-v) % p
        fixed, good = set(), True
        for zi, z in enumerate(zeros):
            el = [k for k in range(pl) if z >> k & 1]
            cand = [(i, j) for a, i in enumerate(el) for j in el[a + 1:]
                    if (i, j) not in fixed and all(not (o >> i & 1 and o >> j & 1) for o in zeros[:zi])]
            if not cand:
                good = False; break
            i, j = rng.choice(cand)
            A[i][j] = A[j][i] = 0
            if len(el) > 2:
                c0 = pf_mod(A, el, p)
                A[i][j], A[j][i] = 1, p - 1
                c1 = (pf_mod(A, el, p) - c0) % p
                if c1 == 0 or c0 == 0:
                    good = False; break
                a = (-c0 * pow(c1, p - 2, p)) % p
                A[i][j], A[j][i] = a, (-a) % p
            fixed.add((i, j))
        if not good:
            continue
        pf = pf_all_mod(A, pl, p)
        if all((pf[m] == 0) == (m in zeros) for m in range(1 << pl) if bin(m).count('1') % 2 == 0):
            return A
    raise RuntimeError('no node matrix')


def glue_modp(T, word, rng, p):
    y0 = T.filling(word)
    places, node_places = [], {}
    for v in range(T.R):
        ps = [('x', x) for x in T.exposed[v]] + [('y', k) for k in T.inc_of_rule[v]]
        node_places[('r', v)] = list(range(len(places), len(places) + len(ps))); places += ps
    for bi in range(len(T.blocks)):
        ps = [('y', k) for k in T.inc_of_block[bi]]
        node_places[('b', bi)] = list(range(len(places), len(places) + len(ps))); places += ps
    N = len(places)
    M = np.zeros((N, N), dtype=np.int64)
    for (kind, nid), pl in node_places.items():
        base_row = 0
        for a, gi in enumerate(pl):
            what = places[gi]
            base_row |= (word[what[1]] if what[0] == 'x' else y0[what[1]]) << a
        if kind == 'r':
            mask = 0
            for a, gi in enumerate(pl):
                what = places[gi]
                mask |= (1 if what[0] == 'x' else T.inc[what[1]][2] % 2) << a
            assert bin(base_row).count('1') % 2 == 0 and base_row not in (0, mask)
            zeros = {base_row, base_row ^ mask}
        else:
            assert bin(base_row).count('1') % 2 == (len(T.blocks[nid]['rules']) - 1) % 2
            zeros = set()
        A = node_matrix(len(pl), zeros, rng, p)
        for a in range(len(pl)):
            for b in range(len(pl)):
                M[pl[a], pl[b]] = A[a][b]
    pos = {}
    for (kind, nid), pl in node_places.items():
        for gi in pl:
            if places[gi][0] == 'y':
                pos[(kind, places[gi][1])] = gi
    alive = np.ones(N, dtype=bool)
    for k in range(len(T.inc)):
        u, w = pos[('r', k)], pos[('b', k)]
        assert M[u, w] == 0
        M[u, w], M[w, u] = 1, p - 1
        cu, cw = M[:, u].copy(), M[:, w].copy()
        ru, rw = M[u, :].copy(), M[w, :].copy()
        # C = -M[:,u] M[w,:] + M[:,w] M[u,:]
        C = (np.outer(cw, ru) % p - np.outer(cu, rw) % p) % p
        M = (M - C) % p
        alive[u] = alive[w] = False
        M[u, :] = 0; M[:, u] = 0; M[w, :] = 0; M[:, w] = 0
    ext = {places[g][1]: g for g in range(N) if alive[g]}
    assert sorted(ext) == T.names
    order = [ext[x] for x in T.names]
    return M[np.ix_(order, order)] % p


def det_nonzero(A, p):
    A = A.copy() % p
    n = A.shape[0]
    for c in range(n):
        piv = np.nonzero(A[c:, c])[0]
        if len(piv) == 0:
            return False
        r = c + piv[0]
        if r != c:
            A[[c, r]] = A[[r, c]]
        inv = pow(int(A[c, c]), p - 2, p)
        f = (A[c + 1:, c] * inv) % p
        A[c + 1:, :] = (A[c + 1:, :] - np.outer(f, A[c, :]) % p) % p
    return True


def member(h, word):
    while h > 1:
        i, a, b = law.nodes[h]
        h = b if word[i] else a
    return h == 1


def sample_missing(h, rng):
    word = {}
    while h > 1:
        i, a, b = law.nodes[h]
        if a and b:
            word[i], h = (0, a) if rng.random() < 0.5 else (1, b)
        elif a:
            word[i], h = 0, a
        else:
            word[i], h = 1, b
    return word


if __name__ == '__main__':
    p = int(sys.argv[1]) if len(sys.argv) > 1 else 2147483629
    nsamp = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    rng = random.Random(20261217)
    prep = P.preparation(1)
    steps = list(prep['plan'].steps)
    h = law.seed()
    pairs = []
    for k, s in enumerate(steps, 1):
        assert s['names'][0] == P.first_name(k)
        h = law.pay(h, s['pair'][0], s['pair'][1], s['names'][0])
        assert h
        pairs.append(tuple(s['pair']))
    t0 = time.time()
    T = Tree(pairs, h)
    print('history: %d payments, %d living names, %d rules, %d blocks (sizes %s), %d incidences | %.0f s' % (
        len(pairs), T.n, T.R, len(T.blocks), sorted((len(B['rules']) for B in T.blocks), reverse=True)[:8],
        len(T.inc), time.time() - t0), flush=True)
    base = sample_missing(h, rng)
    for x in T.names:
        base.setdefault(x, 0)
    A = glue_modp(T, base, rng, p)
    print('glued matrix %dx%d over GF(%d) | %.0f s' % (A.shape[0], A.shape[0], p, time.time() - t0), flush=True)
    idx = {x: k for k, x in enumerate(T.names)}

    def predicted(word):
        S = [idx[x] for x in T.names if word[x] != base[x]]
        if len(S) % 2:
            return False
        return det_nonzero(A[np.ix_(S, S)], p) if S else True

    tally = dict(pos=0, pos_ok=0, rand=0, rand_ok=0, rand_missing=0, near=0, near_ok=0, near_missing=0,
                 edge=0, edge_ok=0, edge_missing=0)
    for _ in range(nsamp):
        w = sample_missing(h, rng)
        for x in T.names:
            w.setdefault(x, rng.randrange(2))
        assert member(h, w)
        tally['pos'] += 1; tally['pos_ok'] += predicted(w)
        r = {x: rng.randrange(2) for x in T.names}
        m = member(h, r)
        tally['rand'] += 1; tally['rand_missing'] += m; tally['rand_ok'] += (predicted(r) == m)
        v = dict(w)
        for x in rng.sample(T.names, 2):
            v[x] ^= 1
        m = member(h, v)
        tally['near'] += 1; tally['near_missing'] += m; tally['near_ok'] += (predicted(v) == m)
        i = rng.choice(T.names)
        for j in T.names:
            if j == i:
                continue
            v = dict(w); v[i] ^= 1; v[j] ^= 1
            m = member(h, v)
            tally['edge'] += 1; tally['edge_missing'] += m; tally['edge_ok'] += (predicted(v) == m)
        print(json.dumps(tally), flush=True)
    tally['seconds'] = round(time.time() - t0)
    print(json.dumps(tally), flush=True)
