"""Part 2b (written after the run, on the advisor's close check): the native census with a mended reader.

The frozen census (`two_native.py`) labelled each two-pin fact with the least name of each class of names tied under both
pins, so a fact through a pinned name's class was read on a set holding a tie, which cannot be an implied knot. Here:
- each tie class is represented by a pinned name when it holds one (P1's names first), else by its least name, so a fact is
  read on the narrowest set the pins allow;
- every labelled four-name parity is also read with each of its names replaced, in turn, by every member of its tie class
  (up to 6 alternatives each), and the narrowest implied knot found is kept;
- second pins sharing a name with the first are added: P2 = (p, q) with p in the native kind's pinned pair and q in its
  triple, both signs (the native reading of the built layings);
- the rows of kinds in a row dropped by the frozen census because the two sets share a further name are read on the union
  of their names without the middle name;
- for each two-pin parity that is an implied knot, its shape is recorded: how many of its four names are pinned names, and
  whether it is two kinds in a row through some middle name (a name m with (P1's pair, the other pin, m) and (a, m, rest)
  both kinds; searched only for the seven-name shape).
Run from the repository root:
  .venv/bin/python -B research/TWO-PINS-20261209-001/two_native2.py HISTORY OUT.json
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import two_native as T   # noqa: E402

FL = T.FL
PP = T.PP


def implied(st, S):
    if len(S) > 9:
        return None, None
    w = st.words(S)
    parts = [len(st.words([u for u in S if u != x])) for x in S]
    return len(w), all(p == 2 ** (len(S) - 1) for p in parts)


def facts2(st, P1, P2, rng, cache):
    pins = [P1, P2]
    for P in pins:
        if P not in cache:
            cache[P] = T.space(st, [P], rng)[0]
    V12, idx = T.space(st, pins, rng)
    base = dict(cache[P1])
    for v in cache[P2].values():
        PP.insert(v, base)
    new_rank = len(V12) - len(base)
    order_pref = [P1[0], P1[1], P2[0], P2[1]]
    pinned = set(order_pref)
    out = {'new_rank': new_rank, 'parities': [], 'ties': 0, 'unlabelled': 0}
    if new_rank <= 0:
        return out
    X = T.sample(st, pins, 400, rng)
    if len(X) < 2:
        out['unlabelled'] = new_rank
        return out
    D = X ^ X[0]
    col = {v: int.from_bytes(np.packbits(D[:, v]).tobytes(), 'big') for v in st.names}
    bit = lambda names: sum(1 << idx[v] for v in names)
    by = {}
    for v in st.names:
        by.setdefault(col[v], []).append(v)
    rep = {}
    for c, vs in by.items():
        pins_in = [p for p in order_pref if p in vs]
        rep[c] = pins_in[0] if pins_in else min(vs)
    cands = []
    for c, vs in by.items():
        r = rep[c]
        for u in vs:
            if u != r:
                cands.append(('tie', sorted([r, u])))
    reps = sorted(rep.values())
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
    labelled = 0
    for kind, names in cands:
        v = bit(names)
        if PP.reduce(v, V12) != 0 or not PP.insert(v, base):
            continue
        labelled += 1
        if kind == 'tie':
            out['ties'] += 1
        else:
            S = sorted(pinned | set(names))
            allowed, ik = implied(st, S)
            best = (len(S), S, allowed, ik) if ik else None
            if not ik:
                for i, u in enumerate(names):
                    mates = [m for m in by[col[u]] if m != u][:6]
                    for m in mates:
                        alt = sorted(set(names) - {u} | {m})
                        S2 = sorted(pinned | set(alt))
                        a2, ik2 = implied(st, S2)
                        if ik2 and (best is None or len(S2) < best[0]):
                            best = (len(S2), S2, a2, ik2)
            rec = {'names': names, 'set': S, 'allowed': allowed, 'implied_knot': bool(ik)}
            if best:
                rec.update(best_set=best[1], best_allowed=best[2], implied_knot_by_class_mate=not ik)
                bnames = set(best[1])
                rec['pinned_names_in_set'] = len(bnames & pinned)
                rec['set_size'] = len(best[1])
            out['parities'].append(rec)
        if labelled >= new_rank:
            break
    out['unlabelled'] = new_rank - labelled
    return out


def main():
    hist, outp = sys.argv[1], sys.argv[2]
    st = T.Stage(T.stage_at(hist))
    nat = [r for r in json.loads((FL / 'out/native.json').read_text()) if r['history'] == hist]
    kinds = []
    for r in nat:
        cls, a, b = r['classes'][0]
        kinds.append({'set': r['set'], 'class': cls, 'pair': [a, b], 'sign': 0 if cls != 'neq' else 1,
                      'triple': [v for v in r['set'] if v not in (a, b)]})
    res = {'history': hist, 'kinds': len(kinds), 'overlapping_rows': [], 'pin_pairs': []}
    for K1, K2 in product(kinds, kinds):
        if K1 is K2:
            continue
        for p in K1['pair']:
            for q in K1['triple']:
                if set(K2['pair']) == {p, q}:
                    S = sorted((set(K1['set']) | set(K2['set'])) - {q})
                    if len(S) < 7:
                        allowed, ik = implied(st, S)
                        res['overlapping_rows'].append({'first': K1['set'], 'second': K2['set'], 'middle': q, 'set': S,
                                                        'allowed': allowed, 'implied_knot': ik})
    rng = random.Random(2)
    cache = {}
    done = set()
    for K in kinds:
        P1 = (min(K['pair']), max(K['pair']), K['sign'])
        seconds = [tuple(sorted(xy)) for xy in combinations(K['triple'], 2)] + [tuple(sorted((p, q))) for p in K['pair'] for q in K['triple']]
        for x, y in seconds:
            for s2 in (0, 1):
                if (P1, (x, y, s2)) in done:
                    continue
                done.add((P1, (x, y, s2)))
                f = facts2(st, P1, (x, y, s2), rng, cache)
                res['pin_pairs'].append({'P1': list(P1), 'P2': [x, y, s2], 'shares_a_name': bool({x, y} & set(P1[:2])), 'facts': f})
    t = Counter()
    for r in res['pin_pairs']:
        f = r['facts']; tag = 'shared' if r['shares_a_name'] else 'triple'
        t[f'{tag} pin pairs'] += 1; t[f'{tag} unlabelled'] += f['unlabelled']
        for p in f['parities']:
            t[f'{tag} parities'] += 1
            if p.get('best_set'):
                t[f'{tag} parity implied knots, {p["set_size"]} names, {p["pinned_names_in_set"]} pinned'] += 1
    t['overlapping rows'] = len(res['overlapping_rows'])
    t['overlapping rows implied'] = sum(bool(r['implied_knot']) for r in res['overlapping_rows'])
    res['tally'] = dict(t)
    Path(outp).write_text(json.dumps(res) + '\n')
    print(hist, res['tally'], flush=True)


if __name__ == '__main__':
    main()
