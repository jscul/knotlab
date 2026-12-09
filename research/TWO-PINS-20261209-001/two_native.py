"""Part 2: two-pin facts on the stored histories, read exactly. Both this study's relation and B394's are read.

On a history's stage at read 200 (the pinned-parity census's 16 histories), two pins P1: a ^ b = s1 and P2: c ^ d = s2 are
added as clauses. The forced spaces under P1, under P2 and under both are computed exactly (the pinned-parity census's method,
the pins added as clauses); the two-pin facts are the dimensions of the space under both pins above the span of the two
single-pin spaces. The global flip makes every forced relation even, so each is labelled by a least-weight candidate among
- a **tie**: u ^ v constant for two names (pinned names included; a unit "u = 1 - a" is a tie to a pin name with value 1,
  and B394's relation "a = b and c = d force x = y = 1 - a" is two of these under two equal pins, with a carrier knot
  (x, y, t));
- a **four-name parity**: u ^ v ^ w ^ z constant (this study's relation has one pinned name and three free ones);
taken from 400 states sampled under both pins (a forced relation is constant on every state, so none is missed). A candidate
counts when it lies in the two-pin space and raises the rank over the single-pin spaces and the facts already labelled;
dimensions no candidate labels are counted as unlabelled (wider). Each labelled fact's value is kept, and its set (the pins'
names and the fact's names) is read exactly: its allowed words, and whether every part with one name fewer is free (an
implied knot). For a seven-name two-pin parity that is an implied knot, a middle name is searched: a name m making it two
kinds in a row.

The pin pairs read:
- (a) kinds in a row: two native five-name sets on one history whose pinned pairs share a name and the second's other name
  is in the first's triple; the seven names are read directly;
- (b) seeded: P1 the pin of each native five-name set, P2 each pair of its three names, both signs;
- (c) a control sample: 60 pin pairs per history drawn uniformly (seed 1) from pairs of distinct pairs of names 0 to 99,
  signs uniform.
Run from the repository root:
  .venv/bin/python -B research/TWO-PINS-20261209-001/two_native.py HISTORY OUT.json
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import random
import sys

import numpy as np
from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/PINNED-PARITY-20261209-001'))
import pinned as PP   # noqa: E402
FL = ROOT / 'research/FIVE-LEAST-20261209-001'
H = {f'A_s{s}': f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in (0, 2, 6, 8, 9, 10, 15, 16)}
H.update({f'W_s{s}': f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10)})


def stage_at(name, read=200):
    h = json.loads(gzip.decompress((ROOT / H[name]).read_bytes()))
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    return kn[:next(i for i, k in enumerate(kn) if max(k) >= read)]


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def pin_clauses(p, q, s):
    return [[lit(p, 0), lit(q, 1)], [lit(p, 1), lit(q, 0)]] if s == 0 else [[lit(p, 1), lit(q, 1)], [lit(p, 0), lit(q, 0)]]


class Stage:
    def __init__(self, knots):
        self.knots = knots
        self.names = sorted({v for k in knots for v in k}); self.n = max(self.names) + 1

    def solver(self, pins):
        s = Cadical195()
        for k in self.knots:
            s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
        for p in pins:
            for c in pin_clauses(*p):
                s.add_clause(c)
        return s

    def words(self, S):
        s = self.solver([])
        out = [''.join(map(str, w)) for w in product((0, 1), repeat=len(S)) if s.solve(assumptions=[lit(v, b) for v, b in zip(S, w)])]
        s.delete()
        return out


def sample(st, pins, k, rng):
    s = st.solver(pins)
    rows = []
    for _ in range(k * 3):
        extra = [lit(v, rng.random() < 0.5) for v in rng.sample(st.names, min(8, len(st.names)))]
        if s.solve(assumptions=extra):
            m = s.get_model()
            rows.append([1 if m[v] > 0 else 0 for v in range(st.n)])
        if len(rows) >= k:
            break
    s.delete()
    return np.array(rows, dtype=np.uint8)


def space(st, pins, rng):
    """The exact forced space under the pins (the pinned-parity census's method with the pins as clauses)."""
    Q = PP.Pinned(st.knots, rng)
    for p in pins:
        for c in pin_clauses(*p):
            Q.s.add_clause(c)
    V = Q.forced_space([], Counter())
    basis = {}
    for v in V:
        PP.insert(v, basis)
    idx = Q.idx
    Q.close()
    return basis, idx


def facts(st, P1, P2, rng, cache):
    """The two-pin facts under P1 and P2: the rank of the forced space under both pins above the span of the two single-pin
    spaces, each new dimension labelled by a least-weight candidate, with its value, and each labelled fact's set read
    exactly. Candidates are every tie (two names, pinned ones included) and every four-name parity whose two halves have equal
    columns on 400 states sampled under both pins (a forced relation is constant on every state, so none is missed); the global
    flip makes every forced relation even, so these are the two smallest weights."""
    pins = [P1, P2]
    for P in pins:
        if P not in cache:
            cache[P] = space(st, [P], rng)[0]
    V12, idx = space(st, pins, rng)
    base = dict(cache[P1])
    for v in cache[P2].values():
        PP.insert(v, base)
    new_rank = len(V12) - len(base)
    pinned = {P1[0], P1[1], P2[0], P2[1]}
    out = {'new_rank': new_rank, 'facts': [], 'unlabelled': 0}
    if new_rank <= 0:
        return out
    X = sample(st, pins, 400, rng)
    if len(X) < 2:
        out['unlabelled'] = new_rank; out['no_sample'] = True
        return out
    D = X ^ X[0]
    col = {v: int.from_bytes(np.packbits(D[:, v]).tobytes(), 'big') for v in st.names}
    bit = lambda names: sum(1 << idx[v] for v in names)
    by = {}
    for v in st.names:
        by.setdefault(col[v], []).append(v)
    cands = []
    for c, vs in by.items():
        for u, v in combinations(vs, 2):
            cands.append(('tie', [u, v]))
    reps = sorted(vs[0] for vs in by.values())
    pk = {}
    for u, v in combinations(reps, 2):
        pk.setdefault(col[u] ^ col[v], []).append((u, v))
    for k, prs in pk.items():
        if k == 0:
            continue
        for (u, v), (w, z) in combinations(prs, 2):
            if len({u, v, w, z}) == 4:
                cands.append(('parity', sorted([u, v, w, z])))
    cands.sort(key=lambda c: (len(c[1]), -len(set(c[1]) & pinned)))
    for kind, names in cands:
        v = bit(names)
        if PP.reduce(v, V12) != 0:
            continue
        if not PP.insert(v, base):
            continue
        value = int(sum(int(X[0, u]) for u in names) % 2)
        S = sorted(pinned | set(names))
        rec = {'kind': kind, 'names': names, 'value': value, 'pinned_in_fact': sorted(set(names) & pinned), 'set': S}
        if len(S) <= 9:
            w = st.words(S)
            parts = [len(st.words([u for u in S if u != x])) for x in S]
            rec.update(allowed=len(w), of=2 ** len(S), implied_knot=all(p == 2 ** (len(S) - 1) for p in parts))
        out['facts'].append(rec)
        if len(out['facts']) >= new_rank:
            break
    out['unlabelled'] = new_rank - len(out['facts'])
    a = P1[0]
    units = [f for f in out['facts'] if f['kind'] == 'tie' and a in f['names'] and f['value'] == 1
             and not set(f['names']) - {a} <= pinned]
    out['b394_pair'] = (P1[2] == 0 and P2[2] == 0 and len(units) >= 2)
    out['b394_pair_with_carrier'] = out['b394_pair'] and any(
        any(set((f['names'][0] if f['names'][1] == a else f['names'][1], g['names'][0] if g['names'][1] == a else g['names'][1])) <= set(k)
            for k in st.knots) for f, g in combinations(units, 2))
    return out


def middle_name(st, S7):
    """For a seven-name two-pin parity (a, b, x, y; x', y', z'), a name m making it two kinds in a row: (a, b, x, y, m) and
    (a, m, x', y', z') both read 24 words with every four-name part free. Returns the first such m, or None."""
    a, b, x, y = S7[:4]; tri = S7[4:]
    for m in st.names:
        if m in S7:
            continue
        ok = True
        for S5 in ([a, b, x, y, m], [a, m] + tri):
            if len(st.words(S5)) != 24 or any(len(st.words([u for u in S5 if u != v])) != 16 for v in S5):
                ok = False; break
        if ok:
            return m
    return None


def main():
    hist, outp = sys.argv[1], sys.argv[2]
    st = Stage(stage_at(hist))
    nat = [r for r in json.loads((FL / 'out/native.json').read_text()) if r['history'] == hist]
    kinds = []
    for r in nat:
        cls, a, b = r['classes'][0]
        tri = [v for v in r['set'] if v not in (a, b)]
        kinds.append({'set': r['set'], 'class': cls, 'pair': [a, b], 'sign': 0 if cls != 'neq' else 1, 'triple': tri})
    res = {'history': hist, 'knots': len(st.knots), 'kinds': len(kinds), 'in_a_row': [], 'seeded': [], 'control': []}
    seen7 = set()
    for K1, K2 in product(kinds, kinds):
        if K1 is K2:
            continue
        for p in K1['pair']:
            for q in K1['triple']:
                if set(K2['pair']) == {p, q}:
                    S7 = K1['pair'] + [v for v in K1['triple'] if v != q] + K2['triple']
                    if len(set(S7)) < 7:
                        res['in_a_row_overlapping'] = res.get('in_a_row_overlapping', 0) + 1
                        continue
                    if tuple(sorted(S7)) in seen7:
                        continue
                    seen7.add(tuple(sorted(S7)))
                    w = st.words(S7)
                    parts = [len(st.words([u for u in S7 if u != x])) for x in S7]
                    res['in_a_row'].append({'first': K1['set'], 'second': K2['set'], 'middle': q, 'seven': S7, 'allowed': len(w),
                                            'implied_knot': all(x == 64 for x in parts) and len(w) == 112})
    rng = random.Random(1)
    cache = {}
    done = set()
    for K in kinds:
        P1 = (min(K['pair']), max(K['pair']), K['sign'])
        for x, y in combinations(K['triple'], 2):
            for s2 in (0, 1):
                key = (P1, (x, y, s2))
                if key in done:
                    continue
                done.add(key)
                f = facts(st, P1, (x, y, s2), rng, cache)
                res['seeded'].append({'P1': list(P1), 'P2': [x, y, s2], 'facts': f})
    low = [v for v in st.names if v < 100]
    pairs = list(combinations(low, 2))
    crng = random.Random(1)
    for _ in range(60):
        p1, p2 = crng.sample(pairs, 2)
        while set(p1) & set(p2):
            p1, p2 = crng.sample(pairs, 2)
        P1 = (p1[0], p1[1], crng.randint(0, 1)); P2 = (p2[0], p2[1], crng.randint(0, 1))
        res['control'].append({'P1': list(P1), 'P2': list(P2), 'facts': facts(st, P1, P2, rng, cache)})
    tally = Counter()
    for part in ('seeded', 'control'):
        for r in res[part]:
            F = r['facts']
            tally[(part, 'pin pairs')] += 1
            tally[(part, 'with new rank')] += F['new_rank'] > 0
            tally[(part, 'unlabelled')] += F['unlabelled']
            tally[(part, 'b394 pair')] += bool(F.get('b394_pair'))
            tally[(part, 'b394 pair with carrier')] += bool(F.get('b394_pair_with_carrier'))
            for f in F['facts']:
                kind = f['kind'] + (' with a pinned name' if f['pinned_in_fact'] else ' free')
                tally[(part, kind, f.get('implied_knot'))] += 1
                if f['kind'] == 'parity' and f.get('implied_knot') and len(f['set']) == 7:
                    pins_ = sorted(set(f['set']) - set(f['names']) | set(f['pinned_in_fact']))
                    f['middle'] = 'not read'
                    a_ = f['pinned_in_fact'][0] if f['pinned_in_fact'] else None
                    if a_ is not None and len(f['pinned_in_fact']) == 1:
                        P1_, P2_ = r['P1'], r['P2']
                        pa = [P1_[0], P1_[1]] if a_ in P1_[:2] else [P2_[0], P2_[1]]
                        other = [P2_[0], P2_[1]] if pa == [P1_[0], P1_[1]] else [P1_[0], P1_[1]]
                        b_ = [u for u in pa if u != a_][0]
                        tri = [u for u in f['names'] if u != a_]
                        f['middle'] = middle_name(st, [a_, b_] + other + tri)
    for r in res['in_a_row']:
        if r['implied_knot']:
            r['middle_found'] = middle_name(st, r['seven'])
    res['tally'] = {' '.join(map(str, k)): v for k, v in tally.items()}
    Path(outp).write_text(json.dumps(res) + '\n')
    print(hist, len(res['in_a_row']), sum(r['implied_knot'] for r in res['in_a_row']), res['tally'], flush=True)


if __name__ == '__main__':
    main()
