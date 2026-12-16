"""Claim 1 at larger depth with the factored law (rfact; exact product factors, cross-checked
by crosscheck_fact.py).  Same checks as claim1.py, run on the factor that contains the
intact issue X: the test and the copy touch only that factor, every other factor is left
unchanged and stays a product factor, so the reading, the test verdict, the post-selection
of the exterior and the per-exterior copy table are decided inside X's factor.

Every opening up to DEPTH payments (group-level choices, deduplicated up to renaming inside
groups and exchanging groups of the same kind, factor by factor); FULL checks on every six.
Usage: python -B claim1f.py DEPTH SEED [SAMPLEFRACTION]
"""
import sys, random, json, time
import numpy as np
from itertools import combinations, permutations, product
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
import rlawnp
from rlawnp import NState
import rfact
from claim1 import TC, TW

stats = dict(states=0, sixes=0, pos=0, neg=0, pos_both=0, form_fail=0, tied_other_groups=0,
             test_fail=0, prefix_fail=0, post_fail=0, cross_fail=0, within_fail=0,
             table_fail=0, extproj_fail=0, c_not_odd=0, b_not_odd_within=0)
examples = []


def rows(f):
    return [tuple(r) for r in f.W.tolist()]


MODE = dict(frac=1.0, rng=random.Random(0))


def full(f, g):
    """f: the factor (NState) holding X at group g. Returns nothing; updates stats.
    With MODE['frac'] < 1 the test and copies run on every six with no odd word and on a
    seeded sample of the others; the form check and the reading run on every six."""
    X = sorted(f.groups[g])
    lab = f.labels[g]
    ext = [l for l in f.labels if l != lab]
    if ext:
        stats['tied_other_groups'] += 1
    bz = {}
    for w in rows(f):
        z = w[:g] + w[g + 1:]
        bz.setdefault(z, set()).add(w[g])
    for z, ws in list(bz.items()):
        if ws == {2, 4}:
            bz[z] = 0
        elif ws == {1, 3, 5}:
            bz[z] = 1
        else:
            stats['form_fail'] += 1
            examples.append(('form', f.groups))
            return
    stats['sixes'] += 1
    direct = 1 in bz.values()
    stats['pos' if direct else 'neg'] += 1
    if len(set(bz.values())) == 2:
        stats['pos_both'] += 1
    if direct and MODE['frac'] < 1 and MODE['rng'].random() >= MODE['frac']:
        return
    stats['full'] = stats.get('full', 0) + 1
    top = max(f.labels)
    n = f.nxt
    A, B = n, n + 6

    def P(st, i, j):
        r = rlawnp.pay(st, i, j)
        return r

    def proj(st, labs):
        idx = [st.labels.index(l) for l in labs]
        return {tuple(w[i] for i in idx) for w in rows(st)}

    s1 = P(f, X[0], X[1]); s2 = P(s1, X[2], X[3]); s3 = P(s2, X[4], A)
    if s1.empty or s2.empty or s3.empty:
        stats['prefix_fail'] += 1
        examples.append(('prefix', f.groups))
        return
    s4 = P(s3, X[5], B)
    done = not s4.empty
    if done != direct:
        stats['test_fail'] += 1
        examples.append(('test', f.groups, direct, done))
    if done and proj(s4, ext) != {z for z, b in bz.items() if b == 1}:
        stats['post_fail'] += 1
    for variant in ('cross', 'within'):
        c1 = P(f, X[0], X[1]); c2 = P(c1, X[2], X[3])
        c3 = P(c2, A, B) if variant == 'cross' else P(c2, A, A + 1)
        c4 = P(c3, X[4], X[5])
        if c1.empty or c2.empty or c3.empty or c4.empty:
            stats[variant + '_fail'] += 1
            continue
        Al, Bl, Cl, Dl = top + 1, top + 2, top + 3, top + 4
        dg, cg = c4.labels.index(Dl), c4.labels.index(Cl)
        if bool((c4.W[:, dg] % 2).any()) != (direct if variant == 'cross' else True):
            stats[variant + '_fail'] += 1
            examples.append((variant, f.groups, direct))
        if not (c4.W[:, cg] % 2).any():
            stats['c_not_odd'] += 1
        if variant == 'within':
            bg = c4.labels.index(Bl)
            if not (c4.W[:, bg] % 2).any():
                stats['b_not_odd_within'] += 1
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
            examples.append(('table ' + variant, f.groups))


def fkey(f):
    G = len(f.groups)
    W = f.W
    sig = []
    for g in range(G):
        cnt = tuple(np.bincount(W[:, g], minlength=len(f.groups[g]) + 1).tolist())
        sig.append((f.labels[g] == 0, len(f.groups[g]), cnt))
    order = sorted(range(G), key=lambda g: sig[g])
    classes = []
    for g in order:
        if classes and sig[classes[-1][0]] == sig[g]:
            classes[-1].append(g)
        else:
            classes.append([g])
    nperm = 1
    for c in classes:
        for k in range(2, len(c) + 1):
            nperm *= k
    it = [order] if nperm > 720 else (sum(p, []) for p in product(*[list(map(list, permutations(c))) for c in classes]))
    best = None
    for perm in it:
        R = W[:, perm]
        R = R[np.lexsort(R.T[::-1])]
        b = R.tobytes()
        if best is None or b < best:
            best = b
    return (tuple(sig[g] for g in order), best)


def key(st):
    return tuple(sorted(fkey(f) for f in st.factors))


def children(st):
    m = rfact.menu(st)
    for k, f in enumerate(st.factors):
        G = len(f.groups)
        for a in range(G):
            for b in range(a, G):
                if m[2][(k, a, k, b)]:
                    ga, gb = sorted(f.groups[a]), sorted(f.groups[b])
                    yield rfact.pay(st, ga[0], ga[1] if a == b else gb[0])


def visit(st):
    stats['states'] += 1
    for f in st.factors:
        assert rlawnp.k2(f)
        for g, lab in enumerate(f.labels):
            if lab != 0 and len(f.groups[g]) == 6:
                full(NState(f.groups, f.labels, f.W, st.nxt), g)


if __name__ == '__main__':
    depth = int(sys.argv[1])
    if len(sys.argv) > 3:
        MODE['frac'] = float(sys.argv[3])
    MODE['rng'] = random.Random(int(sys.argv[2]))
    t = time.time()
    level = [rfact.seed()]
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
            visit(ch)
        per.append(dict(depth=d, histories_expanded=raw, distinct=len(level),
                        max_factor_rows=max(f.W.shape[0] for s in level for f in s.factors),
                        sixes_so_far=stats['sixes'], neg_so_far=stats['neg'],
                        seconds=round(time.time() - t, 1)))
        print(json.dumps(per[-1]), file=sys.stderr, flush=True)
    print(json.dumps(dict(depth=depth, per_depth=per, stats=stats,
                          examples=[str(e)[:300] for e in examples[:10]],
                          seconds=round(time.time() - t, 1)), indent=1))
