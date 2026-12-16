"""Claim 1: the four-payment odd test and the four-payment copy, by exhaustion over whole
openings, using the vectorized law (rlawnp, cross-checked against rlaw by crosscheck_np.py).

Whole openings: every legal history from the eight-name seed up to DEPTH payments, enumerated
by group-level choices (names inside a group are interchangeable) and deduplicated up to
renaming inside groups and exchanging groups of the same kind.

For every intact issue X (a birth group with all six names living) of every opening:
  * form: at every exterior (weights of the other groups) the X weights present are exactly
    {2,4} or {1,3,5}; b(z) is that parity;
  * direct reading: b(z) = 1 for some exterior z.
Full checks (on every six at depth <= FULLDEPTH, on every six with no odd word, and on a
seeded sample of the rest):
  * odd test (X1,X2)->A, (X3,X4)->B, (X5,A1)->C, trial (X6,B1): the first three are always
    legal and the trial is legal exactly when the direct reading is positive; after a
    completed test the exterior projection is exactly {z : b(z) = 1};
  * copy, cross (X1,X2)->A, (X3,X4)->B, (A1,B1)->C, (X5,X6)->D and within (A1,A2) for C:
    all four legal; the table at every exterior z equals the operation.md table for b(z);
    the exterior projection is unchanged; D odd iff direct (cross) / always (within);
    C (intact) admits odd in every case;
  * interleaving: one legal outside payment inserted at a random point of the test gives
    the verdict of the direct reading on the state with that payment done first.
Usage: python -B claim1.py DEPTH FULLDEPTH SAMPLEFRACTION SEED
"""
import sys, random, json, time
import numpy as np
from itertools import combinations, permutations, product
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
from rlawnp import seed, pay, menu, k2, NState

stats = dict(states=0, sixes=0, pos=0, neg=0, pos_both=0, form_fail=0, full=0,
             test_fail=0, prefix_fail=0, post_fail=0, cross_fail=0, within_fail=0,
             table_fail=0, extproj_fail=0, c_not_odd=0, inter_checked=0, inter_fail=0)
examples = []


def table_cross(b):
    return {(a, bb, c, d) for a in range(1, 5) for bb in range(1, 5) for c in range(1, 6)
            for d in range(1, 6) if (a + bb + c + d) % 2 == b and (b == 1 or d % 2 == 0)}


def table_within(b):
    T = set()
    for a, bb, c, d in product(range(0, 5), range(1, 6), range(1, 6), range(1, 6)):
        if (a + bb + c + d) % 2 != b:
            continue
        if not (1 <= a <= 3 or c % 2 == 0):
            continue
        if not (b == 1 or bb % 2 == 0 or d % 2 == 0):
            continue
        T.add((a, bb, c, d))
    return T


TC = {b: table_cross(b) for b in (0, 1)}
TW = {b: table_within(b) for b in (0, 1)}


def rows(st):
    return [tuple(r) for r in st.W.tolist()]


def ext_map(st, g):
    m = {}
    for w in rows(st):
        m.setdefault(w[:g] + w[g + 1:], set()).add(w[g])
    return m


def proj(st, labs):
    idx = [st.labels.index(l) for l in labs]
    return {tuple(w[i] for i in idx) for w in rows(st)}


def reading(st, g):
    """form check and b(z) per exterior, or None on a form failure."""
    bz = {}
    for z, ws in ext_map(st, g).items():
        if ws == {2, 4}:
            bz[z] = 0
        elif ws == {1, 3, 5}:
            bz[z] = 1
        else:
            return None
    return bz


def full_check(st, g, rng):
    stats['full'] += 1
    X = sorted(st.groups[g])
    lab = st.labels[g]
    ext = [l for l in st.labels if l != lab]
    bz = reading(st, g)
    direct = 1 in bz.values()
    n = st.nxt
    A, B = n, n + 6
    top = max(st.labels)
    s1 = pay(st, X[0], X[1]); s2 = pay(s1, X[2], X[3]); s3 = pay(s2, X[4], A)
    if s1.empty or s2.empty or s3.empty:
        stats['prefix_fail'] += 1
        examples.append(('prefix', st.groups))
        return
    s4 = pay(s3, X[5], B)
    done = not s4.empty
    if done != direct:
        stats['test_fail'] += 1
        examples.append(('test', st.groups, direct, done))
    if done and proj(s4, ext) != {z for z, b in bz.items() if b == 1}:
        stats['post_fail'] += 1
        examples.append(('post', st.groups))
    for variant in ('cross', 'within'):
        c1 = pay(st, X[0], X[1]); c2 = pay(c1, X[2], X[3])
        c3 = pay(c2, A, B) if variant == 'cross' else pay(c2, A, A + 1)
        c4 = pay(c3, X[4], X[5])
        if c1.empty or c2.empty or c3.empty or c4.empty:
            stats[variant + '_fail'] += 1
            examples.append((variant + ' illegal', st.groups))
            continue
        Al, Bl, Cl, Dl = top + 1, top + 2, top + 3, top + 4
        dg, cg = c4.labels.index(Dl), c4.labels.index(Cl)
        dodd = bool((c4.W[:, dg] % 2).any())
        if dodd != (direct if variant == 'cross' else True):
            stats[variant + '_fail'] += 1
            examples.append((variant, st.groups, direct, dodd))
        if not (c4.W[:, cg] % 2).any():
            stats['c_not_odd'] += 1
        if proj(c4, ext) != set(bz):
            stats['extproj_fail'] += 1
        ie = [c4.labels.index(l) for l in ext]
        ii = [c4.labels.index(l) for l in (Al, Bl, Cl, Dl)]
        got = {}
        for w in rows(c4):
            got.setdefault(tuple(w[i] for i in ie), set()).add(tuple(w[i] for i in ii))
        T = TC if variant == 'cross' else TW
        if set(got) != set(bz) or any(got[z] != T[b] for z, b in bz.items()):
            stats['table_fail'] += 1
            examples.append(('table ' + variant, st.groups))
    # interleaving
    deg, N, L, _ = menu(st)
    outside = [x for x in st.names() if x not in X]
    cand = [(i, j) for i, j in combinations(outside, 2) if L[(st.where(i), st.where(j))]]
    if not cand:
        return
    i, j = rng.choice(cand)
    pos = rng.randrange(4)
    first = pay(st, i, j)
    gx = first.where(X[0])
    direct2 = bool((first.W[:, gx] % 2).any())
    cur, births = st, []
    seq = [('X', X[0], X[1]), ('X', X[2], X[3]), ('A', X[4], 0), ('B', X[5], 1)]
    done2 = True
    for k, (kind, p, q) in enumerate(seq):
        if k == pos:
            cur = pay(cur, i, j)
            assert not cur.empty
        if kind == 'X':
            births.append(cur.nxt)
            nxt = pay(cur, p, q)
        else:
            nxt = pay(cur, p, births[q])
        if nxt.empty:
            if k < 3:
                stats['inter_fail'] += 1
                examples.append(('inter prefix', st.groups, (i, j), pos))
                return
            done2 = False
            break
        cur = nxt
    stats['inter_checked'] += 1
    if done2 != direct2:
        stats['inter_fail'] += 1
        examples.append(('inter', st.groups, (i, j), pos, direct2, done2))


def visit(st, depth, fulldepth, frac, rng):
    stats['states'] += 1
    assert k2(st)
    for g, lab in enumerate(st.labels):
        if lab == 0 or len(st.groups[g]) != 6:
            continue
        assert st.groups[g] == tuple(range(9 + 6 * (lab - 1), 15 + 6 * (lab - 1)))
        stats['sixes'] += 1
        bz = reading(st, g)
        if bz is None:
            stats['form_fail'] += 1
            examples.append(('form', st.groups))
            continue
        direct = 1 in bz.values()
        stats['pos' if direct else 'neg'] += 1
        if len(set(bz.values())) == 2:
            stats['pos_both'] += 1
        if depth <= fulldepth or not direct or rng.random() < frac:
            full_check(st, g, rng)


def key(st):
    """Isomorphism-invariant key (equal keys imply the same opening up to renaming)."""
    G = len(st.groups)
    W = st.W
    sig = []
    for g in range(G):
        col = W[:, g]
        cnt = tuple(np.bincount(col, minlength=len(st.groups[g]) + 1).tolist())
        sig.append((st.labels[g] == 0, len(st.groups[g]), cnt))
    order = sorted(range(G), key=lambda g: sig[g])
    # permute only inside classes of equal signature
    classes = []
    for g in order:
        if classes and sig[classes[-1][0]] == sig[g]:
            classes[-1].append(g)
        else:
            classes.append([g])
    best = None
    nperm = 1
    for c in classes:
        for k in range(2, len(c) + 1):
            nperm *= k
    if nperm > 720:
        perms_iter = [order]
    else:
        perms_iter = (sum(p, []) for p in product(*[list(map(list, permutations(c))) for c in classes]))
    for perm in perms_iter:
        R = W[:, perm]
        R = R[np.lexsort(R.T[::-1])]
        b = R.tobytes()
        if best is None or b < best:
            best = b
    return (tuple(sig[g] for g in order), best)


def children(st):
    deg, N, L, _ = menu(st)
    G = len(st.groups)
    for a in range(G):
        for b in range(a, G):
            if L[(a, b)]:
                ga, gb = sorted(st.groups[a]), sorted(st.groups[b])
                yield pay(st, ga[0], ga[1] if a == b else gb[0])


def exhaust(depth, fulldepth, frac, rng):
    level = [seed()]
    per = []
    for d in range(1, depth + 1):
        seen = {}
        raw = 0
        for st in level:
            for ch in children(st):
                assert not ch.empty
                raw += 1
                k = key(ch)
                if k not in seen:
                    seen[k] = ch
        level = list(seen.values())
        for ch in level:
            visit(ch, d, fulldepth, frac, rng)
        per.append(dict(depth=d, histories_expanded=raw, distinct=len(level),
                        max_rows=max(s.W.shape[0] for s in level),
                        sixes_so_far=stats['sixes'], neg_so_far=stats['neg']))
        print(json.dumps(per[-1]), file=sys.stderr, flush=True)
    return per


if __name__ == '__main__':
    depth, fulldepth, frac, sd = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
    t = time.time()
    rng = random.Random(sd)
    per = exhaust(depth, fulldepth, frac, rng)
    out = dict(depth=depth, fulldepth=fulldepth, sample_fraction=frac, seed=sd, per_depth=per,
               stats=stats, examples=[str(e)[:300] for e in examples[:10]],
               seconds=round(time.time() - t, 1))
    print(json.dumps(out, indent=1))
