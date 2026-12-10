"""Referee R1: my own exact held-pin reader, to check the forced-pinned-parity counts (the bound's denominator) and the
kind events (the count) pin by pin against the stored reads. Independent design: Minisat22; per-pin sampling under the
pin (a = 0, b = rel; the global flip keeps every v ^ a); columns as Python ints normalised to sample 0; every apparent
forced name, tie and forced class triple verified by SAT; triples found by pair-xor lookup; a kind is a five-name set whose
missing words are exactly {pin relation holds and x^y^z = g(a)} for one g, 8 words, all else present.
Usage: ref_pins.py HISTORY.json.gz READ_BIG.json N OUT.json"""
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
import gzip, json, random, sys, time

from pysat.solvers import Minisat22


def stage(start, acc, N):
    names = set()
    for k in start:
        names.update(k)
    for i, k in enumerate(acc):
        nn = names.union(k)
        if len(nn) > N:
            return [tuple(x) for x in start] + [tuple(x) for x in acc[:i]]
        names = nn


def L(v, b):
    return v + 1 if b else -(v + 1)


def main():
    hp, rp, N, outp = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    h = json.loads(gzip.open(hp).read())
    kn = stage(h['start'], h['accepted'], int(N))
    n = max(max(k) for k in kn) + 1
    s = Minisat22()
    for k in kn:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    adj = defaultdict(set)
    for k in kn:
        for u, v in combinations(k, 2):
            adj[u].add(v); adj[v].add(u)
    held = sorted({(u, v) for u in adj for v in adj[u] if u < v})
    rng = random.Random(11)
    allnames = list(range(n))
    t0 = time.time()
    res = {}
    tot = dict(reads=0, not_allowed=0, events=0, kind_events=0, forced_names=0)
    for a, b in held:
        others = [v for v in allnames if v != a and v != b]
        for rel in (0, 1):
            pin = [L(a, 0), L(b, rel)]
            tot['reads'] += 1
            if not s.solve(assumptions=pin):
                tot['not_allowed'] += 1
                continue
            rows = [s.get_model()]
            for _ in range(160):
                ass = pin + [L(v, rng.random() < 0.5) for v in rng.sample(others, 10)]
                if s.solve(assumptions=ass):
                    rows.append(s.get_model())

            def cols():
                c = {}
                for v in others:
                    x = 0
                    for i, m in enumerate(rows):
                        if m[v] > 0:
                            x |= 1 << i
                    if x & 1:
                        x ^= (1 << len(rows)) - 1
                    c[v] = x
                return c
            while True:
                c = cols()
                grp = defaultdict(list)
                for v in others:
                    grp[c[v]].append(v)
                new = None
                for key, vs in grp.items():
                    r0 = rows[0]
                    if key == 0:
                        for v in vs:   # forced: v takes its sample-0 value on every pinned state?
                            val = r0[v] > 0
                            if s.solve(assumptions=pin + [L(v, not val)]):
                                new = s.get_model(); break
                    else:
                        u = vs[0]
                        for v in vs[1:]:   # tied: u ^ v as in sample 0 on every pinned state?
                            same = (r0[u] > 0) == (r0[v] > 0)
                            for bu in (0, 1):
                                bv = bu if not same else 1 - bu
                                if s.solve(assumptions=pin + [L(u, bu), L(v, bv)]):
                                    new = s.get_model(); break
                            if new: break
                    if new: break
                if new is None:
                    break
                rows.append(new)
            forced = grp.get(0, [])
            classes = [vs for key, vs in grp.items() if key != 0]
            reps = sorted(classes, key=lambda vs: vs[0])
            col = {i: c[vs[0]] for i, vs in enumerate(reps)}
            where = {col[i]: i for i in col}
            assert len(where) == len(col)
            events, kevents, kinds = 0, 0, []
            for i, j in combinations(range(len(reps)), 2):
                k = where.get(col[i] ^ col[j])
                if k is None or k <= j:
                    continue
                x, y, z = reps[i][0], reps[j][0], reps[k][0]
                r0 = rows[0]
                par = (r0[x] > 0) ^ (r0[y] > 0) ^ (r0[z] > 0)
                ok = True
                for bx, by in product((0, 1), repeat=2):
                    bz = (1 - par) ^ bx ^ by
                    if s.solve(assumptions=pin + [L(x, bx), L(y, by), L(z, bz)]):
                        ok = False; break
                if not ok:
                    continue
                events += 1
                kind_here = False
                for xx, yy, zz in product(reps[i], reps[j], reps[k]):
                    S = [a, b, xx, yy, zz]
                    words = {w for w in product((0, 1), repeat=5) if s.solve(assumptions=[L(v, q) for v, q in zip(S, w)])}
                    miss = set(product((0, 1), repeat=5)) - words
                    good = False
                    for g0, g1 in product((0, 1), repeat=2):
                        want = {w for w in product((0, 1), repeat=5)
                                if (w[0] ^ w[1]) == rel and (w[2] ^ w[3] ^ w[4]) == (g1 if w[0] else g0)}
                        if miss == want:
                            good = True
                    if good:
                        kind_here = True
                        kinds.append(sorted(S))
                events_k = kind_here
                kevents += events_k
                if kind_here:
                    pass
            tot['events'] += events; tot['kind_events'] += kevents; tot['forced_names'] += len(forced)
            if events or kinds:
                res[f'{a} {b} {rel}'] = {'forced': len(forced), 'tied': sum(len(v) * (len(v) - 1) // 2 for v in classes),
                                         'events': events, 'kind_events': kevents, 'kind_sets': sorted(map(tuple, kinds))}
    s.delete()
    # compare with the stored read
    d = json.loads(Path(rp).read_text())['reads'][N]
    st = {f'{p[1]} {p[2]} {p[3]}': p for p in d['pins'] if p[0] == 'held'}
    tally = defaultdict(int)
    for key, t in d['tally'].items():
        if key.startswith('held'):
            tally['reads'] += t[0]; tally['not_allowed'] += t[1]; tally['events'] += t[3]; tally['kind_events'] += t[5]
            tally['forced_names'] += t[6]
    mism = []
    for key in set(st) | set(res):
        p, q = st.get(key), res.get(key)
        sv = (p[4], p[5], p[6], p[7]) if p else None
        mv = (q['forced'], q['tied'], q['events'], q['kind_events']) if q else None
        if p and not q:
            if p[6] or p[7]: mism.append((key, sv, mv))
        elif q and not p:
            mism.append((key, sv, mv))
        elif sv != mv:
            mism.append((key, sv, mv))
    stored_sets = {tuple(sorted(k['set'])) for k in d['kinds'] if k['family'] == 'held'}
    my_sets = {tuple(x) for q in res.values() for x in q['kind_sets']}
    out = {'history': hp, 'N': N, 'mine': tot, 'stored_tally': dict(tally), 'pin_mismatches': mism[:50],
           'pin_mismatch_count': len(mism), 'kind_sets_mine': len(my_sets), 'kind_sets_stored': len(stored_sets),
           'kind_sets_equal': my_sets == stored_sets, 'seconds': round(time.time() - t0, 1)}
    Path(outp).write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'pin_mismatches'}), flush=True)


if __name__ == '__main__':
    main()
