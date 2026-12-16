"""Claim 4, exhaustive on four marked names: every nonempty supplied missing set with full
one-letter erasures (742 tables), q = 4 and q = 6.
(1) The criterion as stated in four.md (partitions with a nonsingleton block, locks on even
    blocks, D_S, tests 1 and 2 with the q-dependent sizes, stop rules).
(2) Exact finite record laws to depth n (marked old names, later births by issue), using
    the weight-table engine, with symmetry: record laws are invariant under complementing
    a table and equivariant under renaming the four old names.
(3) Comparison: a positive verdict must leave a shared positive-probability prefix at every
    depth; we report what depth n shows.
usage: claim4.py q n"""
import sys
import time
import itertools
from fractions import Fraction as Q
import numpy as np
import wt

m = 4
WORDS = range(1 << m)


def popc(w):
    return bin(w).count('1')


def tables():
    out = []
    for mask in range(1, 1 << 16):
        S = [w for w in WORDS if mask >> w & 1]
        if all(popc(a ^ b) != 1 for a, b in itertools.combinations(S, 2)):
            out.append(frozenset(S))
    return out


def stopped(S):
    return not any(popc(a ^ b) == 2 for a, b in itertools.combinations(S, 2))


def set_partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for p in set_partitions(rest):
        for i in range(len(p)):
            yield p[:i] + [[first] + p[i]] + p[i + 1:]
        yield [[first]] + p


def D_of(S, blocks, locks):
    out = []
    for alpha in itertools.product((0, 1), repeat=len(blocks)):
        if any(alpha[i] for i in locks):
            continue
        ok = True
        # the whole product of block classes of sums alpha_i must lie in S
        for w in WORDS:
            if all(sum(w >> k & 1 for k in bl) % 2 == alpha[i] for i, bl in enumerate(blocks)):
                if w not in S:
                    ok = False
                    break
        if ok:
            out.append(alpha)
    return out


def passes(D, blocks, locks, q):
    for a, b in itertools.combinations(D, 2):
        if sum(x != y for x, y in zip(a, b)) == 2:
            return False
    for i, bl in enumerate(blocks):
        if i in locks or len(bl) % 2:
            continue
        if q == 4 or len(bl) == 2:
            if any(a[i] != 1 for a in D):
                return False
    return True


PARTS = [p for p in set_partitions(list(range(m))) if any(len(b) > 1 for b in p)]


def criterion(H, J, q):
    sH, sJ = stopped(H), stopped(J)
    if sH and sJ:
        return True, True, True
    if sH or sJ:
        return False, False, False
    dHJ = dJH = ov = False
    for blocks in PARTS:
        even = [i for i, b in enumerate(blocks) if len(b) % 2 == 0]
        for r in range(len(even) + 1):
            for locks in itertools.combinations(even, r):
                DH, DJ = D_of(H, blocks, locks), D_of(J, blocks, locks)
                if not DH or not DJ:
                    continue
                pH, pJ = passes(DH, blocks, locks, q), passes(DJ, blocks, locks, q)
                dHJ |= pH
                dJH |= pJ
                ov |= pH and pJ
    return dHJ, dJH, ov


# ---------- symmetry ----------
PERMS = list(itertools.permutations(range(m)))


def apply(perm, w):
    return sum((w >> k & 1) << perm[k] for k in range(m))


def canon(S):
    best = None
    for perm in PERMS:
        for comp in (0, (1 << m) - 1):
            T = frozenset(apply(perm, w) ^ comp for w in S)
            key = tuple(sorted(T))
            if best is None or key < best[0]:
                best = (key, perm, comp)
    return best


# ---------- record laws ----------
def tree(S, q, n):
    """dict record -> exact probability; record = tuple of sorted source pairs, old name k
    as -(k+1), issue j as j; a stop is recorded as ('stop',)"""
    T = wt.from_words(m, S)
    out = {}

    def rec(T, sizes, labels, hist, p, d):
        L, deg, e = wt.menu(T, sizes)
        if e == 0:
            out[hist + (('stop',),)] = out.get(hist + (('stop',),), 0) + p
            return
        if d == n:
            out[hist] = out.get(hist, 0) + p
            return
        g = len(sizes)
        for a in range(g):
            for b in range(a, g):
                if not L[a, b]:
                    continue
                pr = wt.class_prob(L, deg, e, sizes, a, b)
                nT, ns, drop = wt.pay(T, sizes, a, b, q)
                nl = [x for k, x in enumerate(labels) if k not in drop] + [d + 1]
                step = tuple(sorted((labels[a], labels[b])))
                rec(nT, ns, nl, hist + (step,), p * pr, d + 1)
    rec(T, [1] * m, [-(k + 1) for k in range(m)], (), Q(1), 0)
    return out


def relabel(rec, perm):
    def f(x):
        return -(perm[-x - 1] + 1) if isinstance(x, int) and x < 0 else x
    return tuple(tuple(sorted(f(x) for x in st)) if st != ('stop',) else st for st in rec)


if __name__ == '__main__':
    q, n = int(sys.argv[1]), int(sys.argv[2])
    t0 = time.time()
    TAB = tables()
    print(f'{len(TAB)} nonempty tables with full one-letter erasures on four names; '
          f'{sum(stopped(S) for S in TAB)} are stopped starts')
    # orbit representatives
    reps = {}
    info = []
    for S in TAB:
        key, perm, comp = canon(S)
        reps.setdefault(key, None)
        info.append((key, perm))
    print(f'{len(reps)} classes under renaming and complement; t={time.time() - t0:.1f}s')
    trees = {}
    for key in reps:
        trees[key] = tree(frozenset(key), q, n)
    print(f'record laws to depth {n} computed; t={time.time() - t0:.1f}s; records per class up to',
          max(len(t) for t in trees.values()))
    # each table's law: S = perm^{-1}... we have canon(S) = perm(S) (^comp), so S = perm^{-1}(rep)
    idx = {}
    rows_p, rows_s = [], []
    for (key, perm) in info:
        inv = [0] * m
        for k in range(m):
            inv[perm[k]] = k
        law = {}
        for r, p in trees[key].items():
            law[relabel(r, inv)] = p
        rows_p.append(law)
    # sanity: relabelled law equals the directly computed law on a few tables
    for i in (5, 50, 500):
        direct = tree(TAB[i], q, n)
        assert direct == rows_p[i], 'symmetry relabel mismatch'
    print('symmetry relabelling verified on 3 tables against direct computation')
    from scipy.sparse import csr_matrix
    allrec = {}
    data, ri, ci = [], [], []
    for i, law in enumerate(rows_p):
        for r, p in law.items():
            j = allrec.setdefault(r, len(allrec))
            ri.append(i); ci.append(j); data.append(float(p))
    P = csr_matrix((data, (ri, ci)), shape=(len(TAB), len(allrec)))
    Sm = (P > 0).astype(np.float64)
    Dn = (P @ Sm.T).toarray()          # D[H,J] = P_H(prefix of length n possible under J)
    share = (Sm @ Sm.T).toarray() > 0  # some record positive under both
    print(f'matrices built; t={time.time() - t0:.1f}s')
    # criterion, vectorized: per (partition, locks) combo, per table: D nonempty, passes
    combos = []
    for blocks in PARTS:
        even = [i for i, b in enumerate(blocks) if len(b) % 2 == 0]
        for rr in range(len(even) + 1):
            for locks in itertools.combinations(even, rr):
                combos.append((blocks, locks))
    NE = np.zeros((len(combos), len(TAB)), bool)
    PA = np.zeros((len(combos), len(TAB)), bool)
    for ci_, (blocks, locks) in enumerate(combos):
        for i, S in enumerate(TAB):
            D = D_of(S, blocks, locks)
            NE[ci_, i] = bool(D)
            PA[ci_, i] = bool(D) and passes(D, blocks, locks, q)
    dirM = np.zeros((len(TAB), len(TAB)), bool)
    ovM = np.zeros((len(TAB), len(TAB)), bool)
    for ci_ in range(len(combos)):
        dirM |= np.outer(PA[ci_], NE[ci_])
        ovM |= np.outer(PA[ci_], PA[ci_])
    st_ = np.array([stopped(S) for S in TAB])
    both = np.outer(st_, st_)
    dirM = (dirM & ~st_[:, None] & ~st_[None, :]) | both
    ovM = (ovM & ~st_[:, None] & ~st_[None, :]) | both
    import random as _r
    rg = _r.Random(1)
    for _ in range(300):
        i, j = rg.randrange(len(TAB)), rg.randrange(len(TAB))
        a, b_, c_ = criterion(TAB[i], TAB[j], q)
        assert (a, c_) == (bool(dirM[i, j]), bool(ovM[i, j])) and b_ == bool(dirM[j, i])
    print(f'criterion computed ({len(combos)} partition/lock choices); t={time.time() - t0:.1f}s')
    np.save(f'out/claim4_q{q}_dir.npy', dirM)
    np.save(f'out/claim4_q{q}_ov.npy', ovM)
    np.save(f'out/claim4_q{q}_n{n}_D.npy', Dn)
    stats = dict(pairs=int(dirM.size), dir_yes=int(dirM.sum()), ov_yes=int(ovM.sum()))
    stats['dir_yes_viol'] = int((dirM & (Dn <= 1e-15)).sum())
    stats['ov_yes_viol'] = int((ovM & ~share).sum())
    stats['dir_no'] = int((~dirM).sum())
    stats['dir_no_already_separated'] = int((~dirM & (Dn <= 1e-15)).sum())
    stats['ov_no'] = int((~ovM).sum())
    stats['ov_no_already_separated'] = int((~ovM & ~share).sum())
    yes_vals = Dn[dirM]
    no_vals = Dn[~dirM]
    worst_yes = float(yes_vals.min()) if yes_vals.size else None
    viol = np.argwhere((dirM & (Dn <= 1e-15)) | (ovM & ~share))
    examples_viol = [(sorted(TAB[i]), sorted(TAB[j])) for i, j in viol[:5]]
    print(f'q={q} depth={n}:', stats)
    print(f'  directional yes: min P_H(J-possible prefix) = {worst_yes}; mean {np.mean(yes_vals):.4g}')
    print(f'  directional no : mean {np.mean(no_vals):.4g}; fraction with value 1: {np.mean(np.array(no_vals) >= 1 - 1e-12):.4f};'
          f' fraction in (0,1): {np.mean((np.array(no_vals) > 1e-15) & (np.array(no_vals) < 1 - 1e-12)):.4f}')
    print('  violations (first 5):', examples_viol[:5])
    print(f't={time.time() - t0:.1f}s')
