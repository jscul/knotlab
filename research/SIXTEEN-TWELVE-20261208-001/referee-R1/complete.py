"""Item 2: Part 2's completeness for its form, by two independent methods, with the referee's own code.

For every old write (all three names present before it) and every pair (a, b) of its names, list every set (a, b, c, d)
that has all 16 words on the stage before the write and misses exactly two complementary pairs after it, every three-name
part free.

Method X (exact equivalences, uses the reduction proved in the report): with Q = stage before and a = b = 0, t = 1, find the
names Q forces and the exact classes of names tied by a forced exclusive-or, by refining a partition with models until every
constant and every class member is proved by an UNSAT call. No name is skipped. Each pair in a class is then read by
definition (16 words before, the words after, parts free).

Method D (definition only, no reduction): for each sector of (a, b) on the stage after the write, the exact table of every
pair (c, d) of other present names (c may be the write's third), from models plus an UNSAT call for every pair value no model
shows; a set is kept when its after-table misses exactly two complementary pairs with every part free and its 16 words all
have a state before. Slower; run on a stated subset of writes.

The write is added under a selector literal, so one incremental MiniSat solver serves before and after.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/complete.py STAGE BIRTHS OUT [--method X|D|XD] [--dwrites all|N]
STAGE is a 94 tape (.json), a one-law history (.json.gz) or 'seven' (the advisor's seven-knot stage, base empty).
"""
from itertools import combinations
from pathlib import Path
import argparse
import json
import random
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import ROOT, all_words, parts_free, signed_class, two_pairs, lit, load_tape, load_history   # noqa: E402
from pysat.solvers import Minisat22   # noqa: E402



class Inc:
    def __init__(self, base):
        self.s = Minisat22()
        self.names = set()
        for k in base:
            self.add(k)

    def add(self, k, sel=None):
        cl = [[v + 1 for v in k], [-(v + 1) for v in k]]
        for c in cl:
            self.s.add_clause(c + ([-sel] if sel else []))
        if sel is None:
            self.names |= set(k)

    def solve(self, ass):
        return self.s.solve(assumptions=ass)

    def words(self, S, extra=()):
        from itertools import product
        return {''.join(map(str, bits)) for bits in product((0, 1), repeat=len(S))
                if self.s.solve(assumptions=[lit(v, b) for v, b in zip(S, bits)] + list(extra))}


def bits(model, pool):
    return [1 if model[v] > 0 else 0 for v in pool]


def method_x(st, ass, pool, rng, stats, init=16):
    """Exact forced names and forced-xor classes of Q (the solver under assumptions ass) over pool."""
    models = []
    for _ in range(init):
        st.s.set_phases([lit(v, rng.random() < 0.5) for v in pool])
        assert st.solve(ass)
        models.append(bits(st.s.get_model(), pool))
    forced, proved = {}, set()
    while True:
        X = np.array(models, dtype=np.uint8)
        rel = X ^ X[0]
        changed = False
        groups = {}
        for j, v in enumerate(pool):
            col = rel[:, j]
            if not col.any():
                if v in forced:
                    continue
                stats['sat_calls'] += 1
                if st.solve(ass + [lit(v, 1 - int(X[0, j]))]):
                    models.append(bits(st.s.get_model(), pool)); changed = True
                else:
                    forced[v] = int(X[0, j])
            else:
                groups.setdefault(col.tobytes(), []).append(j)
        classes = []
        for g in groups.values():
            if len(g) < 2:
                continue
            r = g[0]
            members = [(pool[r], 0)]
            for j in g[1:]:
                k = int(X[0, r] ^ X[0, j])
                key = (pool[r], pool[j], k)
                if key not in proved:
                    stats['sat_calls'] += 2
                    if st.solve(ass + [lit(pool[r], 0), lit(pool[j], 1 - k)]) or st.solve(ass + [lit(pool[r], 1), lit(pool[j], k)]):
                        models.append(bits(st.s.get_model(), pool)); changed = True
                        continue
                    proved.add(key)
                members.append((pool[j], k))
            classes.append(members)
        if not changed:
            return forced, classes, len(models)


def method_d_after_tables(st, sel, a, b, pool, rng, stats, init=48):
    """Exact two-name tables of every pair of pool on the stage after the write, in each of the four sectors of (a, b).
    Returns present[(sa, sb)] = bool array [4, n, n] (value index 2*vc + vd)."""
    n = len(pool)
    out = {}
    for sa in (0, 1):
        for sb in (0, 1):
            ass = [sel, lit(a, sa), lit(b, sb)]
            pres = np.zeros((4, n, n), dtype=bool)
            if not st.solve(ass):
                out[(sa, sb)] = pres
                continue
            models = []
            for _ in range(init):
                st.s.set_phases([lit(v, rng.random() < 0.5) for v in pool])
                assert st.solve(ass)
                models.append(bits(st.s.get_model(), pool))

            def cover(m):
                m = np.array(m, dtype=bool)
                for vc in (0, 1):
                    for vd in (0, 1):
                        pres[2 * vc + vd] |= np.outer(m == vc, m == vd)
            for m in models:
                cover(m)
            # forced names, proved
            forced = {}
            for j in range(n):
                seen0, seen1 = pres[0, j, j], pres[3, j, j]
                if seen0 and seen1:
                    continue
                val = 1 if seen1 else 0
                stats['sat_calls'] += 1
                if st.solve(ass + [lit(pool[j], 1 - val)]):
                    cover(bits(st.s.get_model(), pool))
                else:
                    forced[j] = val
            # every uncovered pair value, proved by SAT or UNSAT (forced names settle theirs directly)
            for idx in range(4):
                vc, vd = idx >> 1, idx & 1
                cs, ds = np.nonzero(~pres[idx])
                for c, d in zip(cs.tolist(), ds.tolist()):
                    if c >= d or pres[idx, c, d]:
                        continue
                    if c in forced and forced[c] != vc or d in forced and forced[d] != vd:
                        continue   # absent, proved by the forced value
                    stats['sat_calls'] += 1
                    if st.solve(ass + [lit(pool[c], vc), lit(pool[d], vd)]):
                        cover(bits(st.s.get_model(), pool))
            # symmetrise: table of (d, c) at value (vd, vc)
            for idx in range(4):
                vc, vd = idx >> 1, idx & 1
                up = np.triu(pres[idx], 1)
                pres[idx] = up | np.triu(pres[2 * vd + vc], 1).T
            out[(sa, sb)] = pres
    return out


def census(base, upper, births, method, dwrites, seed=7):
    rng = random.Random(seed)
    st = Inc(base)
    rows_x, rows_d, stats = [], [], {'old_writes': 0, 'sat_calls': 0, 'd_writes': 0, 'max_classes_pairs': 0}
    old_idx = 0
    sel0 = max(v for k in base + upper[:births] for v in k) + 2   # selector variables just above the names
    for i, K in enumerate(upper[:births]):
        sel = sel0 + i
        if set(K) <= st.names:
            stats['old_writes'] += 1
            old_idx += 1
            st.add(K, sel=sel)
            for a, b in combinations(K, 2):
                t = next(v for v in K if v not in (a, b))
                pool = sorted(st.names - set(K))
                if 'X' in method:
                    ass = [-sel, lit(a, 0), lit(b, 0), lit(t, 1)]
                    if st.solve(ass):
                        forced, classes, nm = method_x(st, ass, pool, rng, stats)
                        for members in classes:
                            for (c, kc), (d, kd) in combinations(members, 2):
                                S = sorted((a, b, c, d))
                                before = st.words(S, [-sel])
                                if len(before) != 16:
                                    continue
                                after = st.words(S, [sel])
                                miss = sorted(all_words(4) - after)
                                ok = two_pairs(miss) and parts_free(after)
                                rows_x.append({'birth': i, 'write': list(K), 'set': S, 'missing_after': miss, 'kept': ok,
                                               'xor': kc ^ kd, 'class': list(signed_class(miss)) if ok else None})
                if 'D' in method and (dwrites is None or old_idx <= dwrites):
                    pool_d = sorted(st.names - {a, b})
                    tables = method_d_after_tables(st, sel, a, b, pool_d, rng, stats)
                    n = len(pool_d)
                    # count after-missing words per pair
                    miss_ct = np.zeros((n, n), dtype=int)
                    for sec in tables.values():
                        miss_ct += (~sec).sum(axis=0)
                    cs, ds = np.nonzero(np.triu(miss_ct == 4, 1))
                    for c, d in zip(cs.tolist(), ds.tolist()):
                        S = sorted((a, b, pool_d[c], pool_d[d]))
                        after = set()
                        for (sa, sb), sec in tables.items():
                            for idx in range(4):
                                if sec[idx, c, d]:
                                    w = {a: sa, b: sb, pool_d[c]: idx >> 1, pool_d[d]: idx & 1}
                                    after.add(''.join(str(w[v]) for v in S))
                        miss = sorted(all_words(4) - after)
                        if not (two_pairs(miss) and parts_free(after)):
                            continue
                        before = st.words(S, [-sel])
                        if len(before) == 16:
                            rows_d.append({'birth': i, 'write': list(K), 'set': S, 'missing_after': miss, 'class': list(signed_class(miss))})
            if 'D' in method and (dwrites is None or old_idx <= dwrites):
                stats['d_writes'] += 1
        st.add(K)
    return rows_x, rows_d, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage'); ap.add_argument('births', type=int); ap.add_argument('out')
    ap.add_argument('--method', default='X'); ap.add_argument('--dwrites', default='all')
    a = ap.parse_args()
    if a.stage == 'seven':
        base, upper = [], [(0, 1, 2), (0, 2, 3), (1, 2, 4), (2, 3, 4), (0, 2, 5), (0, 5, 6), (0, 4, 6)]
    elif a.stage.endswith('.json.gz'):
        base, upper = load_history(a.stage)
    else:
        V, base, upper = load_tape(a.stage)
    t0 = time.time()
    rows_x, rows_d, stats = census(base, upper, a.births, a.method, None if a.dwrites == 'all' else int(a.dwrites))
    res = {'stage': a.stage, 'births': a.births, 'method': a.method, 'dwrites': a.dwrites, 'stats': stats,
           'seconds': round(time.time() - t0, 1), 'rows_x': rows_x, 'rows_d': rows_d}
    Path(a.out).write_text(json.dumps(res, indent=1) + '\n')
    kx = [r for r in rows_x if r['kept']]
    print(a.stage, stats, 'X kept', len(kx), 'X not kept', len(rows_x) - len(kx), 'D kept', len(rows_d), res['seconds'], 's')


if __name__ == '__main__':
    main()
