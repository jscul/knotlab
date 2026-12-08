"""Referee R1: independent recount of protected sets on stored histories (written from the definition, not from fringe.py).

A protected set at a stage: a component C of the partner graph with the two names of a held pair (y, z) deleted, C not the
largest such component. Components are found with scipy's connected_components on edges built from the knots (all three
links of each knot, links incident to y or z dropped), not by the author's breadth-first search. Old write: a knot, not
the first knot, whose names were all present before it. The stage "at the birth of name W" is every knot before the
first knot that holds name W (checked to be the knot whose largest name is W, every name born in order, one new name a
knot).

Extra readings recorded for the definition check (claim 2):
  - ties: pairs whose largest component is tied (the author's code drops one of the tied by sort order);
  - start: counted sets holding a name of the founding knot (0, 1, 2);
  - union: per pair, the union of all components but the largest (the theorem protects a union, not only one part);
  - nonheld: components of G minus a pair that shares no knot (computed on request only, quadratic in names).

Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/PROTECTED-SETS-20261208-001/referee-R1/recount.py OUT.json ARM HIST.json.gz ...
"""
from pathlib import Path
import gzip
import json
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

READS = (250, 500)
FOUNDING = {0, 1, 2}


def load(path):
    h = json.loads(gzip.decompress(Path(path).read_bytes()))
    knots = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    assert all(tuple(k) == tuple(sorted(k)) for k in h['accepted']), 'accepted knot not stored sorted'
    return h, knots


def check_births(knots):
    """Every knot after the first holds at most one new name, and new names come in order 3, 4, 5, ..."""
    present = set(knots[0])
    nxt = max(knots[0]) + 1
    birth_index = {x: 0 for x in knots[0]}
    old = [False]
    for i, k in enumerate(knots[1:], 1):
        new = [v for v in k if v not in present]
        assert len(set(k)) == 3
        assert len(new) <= 1, (i, k)
        if new:
            assert new[0] == nxt, (i, k, nxt)
            assert new[0] == max(k)
            birth_index[new[0]] = i
            nxt += 1
            present.add(new[0])
        old.append(not new)
    return birth_index, old


def stage(knots, birth_index, old, W):
    if W not in birth_index:
        return None, None
    i = birth_index[W]
    return knots[:i], old[:i]


def components_without(n, ea, eb, knots_arr, y, z):
    keep = (ea != y) & (ea != z) & (eb != y) & (eb != z)
    a, b = ea[keep], eb[keep]
    g = coo_matrix((np.ones(len(a), dtype=np.int8), (a, b)), shape=(n, n))
    _, lab = connected_components(g, directed=False)
    lab = lab.copy()
    lab[y] = -1
    lab[z] = -1
    groups = {}
    for v, l in enumerate(lab.tolist()):
        if l >= 0:
            groups.setdefault(l, []).append(v)
    return list(groups.values())


def read_stage(knots, old, extra_nonheld=False):
    n = max(max(k) for k in knots) + 1
    assert set(range(n)) == {v for k in knots for v in k}
    karr = np.array(knots, dtype=np.int64)
    ea = np.concatenate([karr[:, 0], karr[:, 0], karr[:, 1]])
    eb = np.concatenate([karr[:, 1], karr[:, 2], karr[:, 2]])
    held = sorted({(k[i], k[j]) for k in knots for i in range(3) for j in range(i + 1, 3)})
    touching = {}
    for idx, k in enumerate(knots):
        for v in k:
            touching.setdefault(v, []).append(idx)
    sets = {}           # frozenset -> list of pairs that cut it off
    ties = 0
    unions = {}
    for (y, z) in held:
        comps = components_without(n, ea, eb, karr, y, z)
        if len(comps) < 2:
            continue
        sizes = sorted((len(c) for c in comps), reverse=True)
        if sizes[0] == sizes[1]:
            ties += 1
        big = max(range(len(comps)), key=lambda i: (len(comps[i]), -min(comps[i])))
        rest = []
        for i, c in enumerate(comps):
            if i == big:
                continue
            sets.setdefault(frozenset(c), []).append((y, z))
            rest.extend(c)
        unions[(y, z)] = len(rest)
    rows = []
    for c, pairs in sets.items():
        y, z = pairs[0]
        inside = c | {y, z}
        tk = {i for v in c for i in touching[v]}
        # the defining property, checked directly
        assert all(set(knots[i]) <= inside for i in tk), 'cut condition fails'
        ow = sum(1 for i in tk if old[i])
        rows.append({'size': len(c), 'pair': [y, z], 'n_pairs': len(pairs), 'old_within': ow,
                     'start': bool(c & FOUNDING), 'min': min(c), 'members': sorted(c)})
    out = {'names': n, 'knots': len(knots), 'old_writes': int(sum(old)), 'held_pairs': len(held), 'ties': ties,
           'rows': rows, 'union_largest': max(unions.values(), default=0)}
    if extra_nonheld:
        heldset = set(held)
        nonheld_sets = 0
        for y in range(n):
            for z in range(y + 1, n):
                if (y, z) in heldset:
                    continue
                comps = components_without(n, ea, eb, karr, y, z)
                if len(comps) >= 2:
                    nonheld_sets += len(comps) - 1
        out['nonheld_sets'] = nonheld_sets
    return out


def main():
    out_path, arm = sys.argv[1], sys.argv[2]
    nonheld = arm.endswith('+nonheld')
    res = []
    for p in sys.argv[3:]:
        h, knots = load(p)
        birth_index, old = check_births(knots)
        rec = {'history': Path(p).name, 'arm': arm, 'seed': h['seed'], 'chance': h['chance'], 'stop': h.get('stop'),
               'law': h.get('law', 'A'), 'stalled_after_births': h['stalled_after_births'],
               'names_total': max(birth_index) + 1, 'offers': h['offers']}
        for W in READS:
            st, ol = stage(knots, birth_index, old, W)
            rec[f'W{W}'] = None if st is None else read_stage(st, ol, nonheld)
        res.append(rec)
        print(rec['history'], {W: rec[f'W{W}'] and (rec[f'W{W}']['knots'], len(rec[f'W{W}']['rows']),
                                                     max((r['size'] for r in rec[f'W{W}']['rows']), default=0))
                               for W in READS}, flush=True)
    Path(out_path).write_text(json.dumps(res) + '\n')


if __name__ == '__main__':
    main()
