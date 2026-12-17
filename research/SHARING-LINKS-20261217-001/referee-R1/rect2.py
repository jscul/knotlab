"""For every rank-two division beyond single names (one per type of counts per issuing rule; table symmetry checked),
is the missing table two rectangles with disjoint row supports and disjoint column supports (ARITY-TEST's
'permitted split')?  All classes at 12, 16, 20 and 24 names.  A random 48x48 submatrix of exact rank >= 3 (Bareiss)
certifies rank >= 3 and skips the type."""
import itertools, json
import numpy as np
from rlib import replay, living, bitmap, groups_of, swap_ok
from divs import full_table, bareiss_rank
from divs_sym import fast_dedupe
from states import classes
rng = np.random.default_rng(5)
tot = ok = 0
for d in (1, 2, 3, 4):
    hs, refused, cl = classes(d)
    for m in cl.values():
        pairs = m[0]
        h = replay(pairs); names = living(h); n = len(names); bm = bitmap(h, names)
        full = (1 << n) - 1
        gl = [ks for _, ks in sorted(groups_of(names).items())]
        assert all(swap_ok(bm, n, ks[0], k) for ks in gl for k in ks[1:])
        seen = set()
        for cnt in itertools.product(*[range(len(ks) + 1) for ks in gl]):
            s = sum(cnt)
            comp = tuple(len(ks) - c for ks, c in zip(gl, cnt))
            if s < 2 or s > n - 2 or comp in seen:
                continue
            seen.add(cnt)
            D = sum(1 << k for ks, c in zip(gl, cnt) for k in ks[:c])
            r = rng.integers(0, 1 << n, size=48, dtype=np.int64) & D
            c = rng.integers(0, 1 << n, size=48, dtype=np.int64) & (full ^ D)
            sub = bm[r[:, None] | c[None, :]]
            if bareiss_rank(np.unique(np.unique(sub, axis=0), axis=1), 3) >= 3:
                continue
            Md = fast_dedupe(full_table(bm, n, D))
            if bareiss_rank(Md, 3) > 2:
                continue
            nzr = Md.any(axis=1)
            Z = Md[nzr][:, Md[nzr].any(axis=0)]
            tot += 1
            good = Z.shape == (2, 2) and ((Z == np.eye(2)).all() or (Z == np.eye(2)[::-1]).all())
            ok += good
            if not good:
                print('NOT two disjoint rectangles:', pairs, cnt, Z.tolist(), flush=True)
        print('done', pairs, tot, ok, flush=True)
print(json.dumps(dict(rank_two_types_checked=int(tot), two_disjoint_rectangles=int(ok))))
