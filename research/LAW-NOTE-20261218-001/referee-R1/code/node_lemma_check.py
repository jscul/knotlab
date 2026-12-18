# Referee R1: independent check of Lemma 3's combinatorial steps (choice of X and {i,j}, z', witnesses) and a
# numeric construction at p = 9, 10 with code written here (not replay.py's node_matrix).
import random, sys
from itertools import combinations
def bits(m): return [t for t in range(m.bit_length()) if m >> t & 1]
def matchings(S):
    if not S: yield []; return
    a = S[0]
    for k in range(1, len(S)):
        b = S[k]
        for rest in matchings(S[1:k] + S[k+1:]): yield [(a, b)] + rest
def choose(p, z1, z2):
    if z2 is None:
        i, j = bits(z1)[:2]; zp = None
    else:
        D = z1 ^ z2; dl = bits(D)
        if len(dl) >= 4: i, j = dl[0], dl[1]
        else: i = dl[0]; j = next(t for t in range(p) if not D >> t & 1)
        zp = D ^ (1 << i) ^ (1 << j)
    X = z1 ^ (1 << i) ^ (1 << j)
    return i, j, zp, X
def comb_check(pmax):
    n = 0
    for p in range(2, pmax+1):
        ev = [m for m in range(1, 1 << p) if bin(m).count('1') % 2 == 0]
        Zs = [(z, None) for z in ev] + [(a, b) for a, b in combinations(ev, 2)] + [(b, a) for a, b in combinations(ev, 2)]
        for z1, z2 in Zs:
            i, j, zp, X = choose(p, z1, z2)
            Zset = {z1} | ({z2} if z2 is not None else set())
            assert bin(X).count('1') % 2 == 0 and X not in Zset          # X in F
            pair = (1 << i) | (1 << j)
            excl = {z ^ X for z in Zset}
            assert pair in excl and (zp is None or excl == {pair, zp})
            if zp is not None:
                assert zp and zp != pair and (zp & pair) != pair
            for S in ev:
                if S in excl: continue
                ok = False
                for m in matchings(bits(S)):
                    if (min(i, j), max(i, j)) in m: continue
                    if zp is not None:
                        # Pf M[z'] != 0 iff z' is a union of matched pairs
                        union = all(((zp >> a & 1) == (zp >> b & 1)) for a, b in m) and (zp & ~S) == 0
                        if union: continue
                    ok = True; break
                assert ok, (p, z1, z2, S)
            n += 1
    return n
print('combinatorial steps hold for all ordered (z1, z2) on p <=', 7, ':', comb_check(7), 'cases', flush=True)

P = (1 << 61) - 1
def pf_all(A, p):
    pf = [0] * (1 << p); pf[0] = 1
    for m in range(1, 1 << p):
        if bin(m).count('1') % 2: continue
        i = (m & -m).bit_length() - 1; rest = m ^ (1 << i); s = 0; k = 0
        for j in bits(rest):
            if A[i][j]: s = (s + (-1) ** k * A[i][j] * pf[rest ^ (1 << j)]) % P
            k += 1
        pf[m] = s
    return pf
def inv(a): return pow(a, P - 2, P)
def pivot(A, X, p):
    # principal pivot transform modulo P: [[Axx^-1, -Axx^-1 Axy],[Ayx Axx^-1, Ayy - Ayx Axx^-1 Axy]]
    Xl = bits(X); Yl = [t for t in range(p) if t not in Xl]; k = len(Xl)
    aug = [[A[a][b] for b in Xl] + [int(a == c) for c in Xl] for a in Xl]
    for c in range(k):
        r = next(r for r in range(c, k) if aug[r][c]); aug[c], aug[r] = aug[r], aug[c]
        iv = inv(aug[c][c]); aug[c] = [v * iv % P for v in aug[c]]
        for r in range(k):
            if r != c and aug[r][c]:
                f = aug[r][c]; aug[r] = [(x - f * y) % P for x, y in zip(aug[r], aug[c])]
    Ainv = [row[k:] for row in aug]
    out = [[0] * p for _ in range(p)]
    for r, a in enumerate(Xl):
        for c, b in enumerate(Xl): out[a][b] = Ainv[r][c]
        for b in Yl: out[a][b] = (-sum(Ainv[r][t] * A[Xl[t]][b] for t in range(k))) % P
    for a in Yl:
        for c, b in enumerate(Xl): out[a][b] = sum(A[a][Xl[t]] * Ainv[t][c] for t in range(k)) % P
        for b in Yl: out[a][b] = (A[a][b] - sum(A[a][Xl[t]] * sum(Ainv[t][u] * A[Xl[u]][b] for u in range(k)) for t in range(k))) % P
    return out
rng = random.Random(4242)
def build(p, z1, z2):
    i, j, zp, X = choose(p, z1, z2)
    target = {m for m in range(1 << p) if bin(m).count('1') % 2 == 0} - {z1} - ({z2} if z2 is not None else set())
    for _ in range(50):
        A = [[0] * p for _ in range(p)]
        for a, b in combinations(range(p), 2):
            v = rng.randrange(1, P); A[a][b] = v; A[b][a] = (-v) % P
        A[i][j] = A[j][i] = 0
        if zp is not None:
            zl = bits(zp); k, l = next((k, l) for k, l in combinations(zl, 2) if {k, l} != {i, j})
            A[k][l] = A[l][k] = 0; r0 = pf_all(A, p)[zp]
            A[k][l], A[l][k] = 1, P - 1; c = (pf_all(A, p)[zp] - r0) % P
            if c == 0: continue
            v = (-r0) * inv(c) % P; A[k][l], A[l][k] = v, (-v) % P
        pfa = pf_all(A, p)
        if X and pfa[X] == 0: continue
        B = pivot(A, X, p) if X else A
        supp = {m for m, v in enumerate(pf_all(B, p)) if v}
        if supp == target: return True
    return False
cnt = 0
for p in (9, 10):
    ev = [m for m in range(1, 1 << p) if bin(m).count('1') % 2 == 0]
    for _ in range(12):
        z1 = rng.choice(ev); z2 = rng.choice(ev + [None])
        if z2 == z1: z2 = None
        assert build(p, z1, z2), (p, z1, z2); cnt += 1
    for z1, z2 in [((1 << p) - 1 if p % 2 == 0 else (1 << (p - 1)) - 1, 0b11), (0b1111, 0b110000), (0b11, 0b110)]:
        assert build(p, z1, z2), (p, z1, z2); cnt += 1
print('numeric node lemma (mod 2^61-1) built and checked for', cnt, 'tables at p = 9, 10')
