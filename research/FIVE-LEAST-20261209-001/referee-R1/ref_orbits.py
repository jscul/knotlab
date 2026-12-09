"""Orbit counts (stages up to renaming: outside names, and the renamings of names 0..4 that keep the class) for the
authors' cells, with the authors' order flags (out/checks) joined by stage index, to restate counts 'under the symmetry
clauses' as counts up to renaming. Canonical form: least image (lexicographic over the three-name sets) under the group.
Usage: ref_orbits.py CELL OUT.json   (CELL e.g. eq_opp_11)
"""
from itertools import combinations
from pathlib import Path
import json
import sys
import time

import numpy as np

from ref_stages import Canon

HERE = Path(__file__).resolve().parent


def forms(canon, stages):
    out = []
    T = len(canon.trip)
    words = (T + 63) // 64
    for kn in stages:
        v = np.zeros(T, dtype=np.uint8)
        for k in kn:
            v[canon.idx[tuple(sorted(k))]] = 1
        imgs = v[canon.Pinv]
        pad = np.zeros((imgs.shape[0], words * 64 - T), dtype=np.uint8)
        b = np.packbits(np.hstack([imgs, pad]), axis=1).reshape(imgs.shape[0], words, 8)
        keys = [b[:, w, :].copy().view('>u8').ravel() for w in range(words)]
        order = np.lexsort(keys[::-1])
        out.append(b[order[0]].tobytes().hex())
    return out


def main():
    cell, outp = sys.argv[1], sys.argv[2]
    c = json.loads((HERE.parent / f'out/cells/{cell}.jsonl').read_text().splitlines()[0])
    cls, n = c['class'], c['n']
    rows = {}
    for p in sorted((HERE.parent / 'out/checks').glob(f'{cell}_p*.json')):
        for r in json.loads(p.read_text()):
            rows[r['stage']] = r
    t0 = time.time()
    canon = Canon(cls, n)
    stages = [s['knots'] for s in c['stages']]
    F = forms(canon, stages)
    orb = {}
    for i, f in enumerate(F):
        o = orb.setdefault(f, {'members': 0, 'knots': len(stages[i]), 'ordered': set(), 'held01': None, 'both01': None})
        o['members'] += 1
        if i in rows:
            o['ordered'].add(rows[i]['pair_rule_order'] is not None)
        ks = {tuple(k) for k in stages[i]}
        o['held01'] = any(0 in k and 1 in k for k in ks)
        o['both01'] = any(tuple(sorted((x, y, 0))) in ks and tuple(sorted((x, y, 1))) in ks for x, y in combinations(range(2, n), 2))
    res = {'cell': cell, 'group': canon.size, 'stages': len(stages), 'orbits': len(orb),
           'orbits_ordered': sum(1 for o in orb.values() if o['ordered'] == {True}),
           'orbits_unordered': sum(1 for o in orb.values() if o['ordered'] == {False}),
           'orbits_mixed_order_flag': sum(1 for o in orb.values() if len(o['ordered']) > 1),
           'orbits_unchecked': sum(1 for o in orb.values() if not o['ordered']),
           'fewest_ordered_knots': min((o['knots'] for o in orb.values() if True in o['ordered']), default=None),
           'orbits_at_fewest_ordered': None,
           'orbits_held01': sum(1 for o in orb.values() if o['held01']),
           'orbits_pair_knotted_with_both_0_1': sum(1 for o in orb.values() if o['both01']),
           'orbit_size_histogram': {}, 'seconds': None}
    f = res['fewest_ordered_knots']
    res['orbits_at_fewest_ordered'] = sum(1 for o in orb.values() if True in o['ordered'] and o['knots'] == f)
    h = {}
    for o in orb.values():
        h[o['members']] = h.get(o['members'], 0) + 1
    res['orbit_size_histogram'] = dict(sorted(h.items()))
    res['seconds'] = round(time.time() - t0, 1)
    Path(outp).write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
