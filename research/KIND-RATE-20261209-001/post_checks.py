"""Post-run checks (written after the run, on the advisor's close): density bands, where the sets sit, and the reader's cache.

- Share of growing histories holding the kind by knots at each read size, per law (from the stored rows).
- The least name of every stored set-read.
- The reader's cache: the frozen reader caches a candidate set that fails its grade under one pair and never grades it under
  another. Here the first 30 growing histories of each law (frozen seeds) are read again with the failure cached per
  (set, pair), and the sets found are compared read by read with the stored rows.
Run from the repository root (one law per process):
  .venv/bin/python -B research/KIND-RATE-20261209-001/post_checks.py LAW OUT.json
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
import random
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import rate_by_size as R   # noqa: E402


def read_kind_pair_cache(knots, rng, samples=1500):
    """`rate_by_size.read_kind` with failures cached per (set, pair), not per set."""
    names = sorted({v for k in knots for v in k}); n = max(names) + 1
    s = R.Cadical195()
    for k in knots:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    rows = []; tries = 0
    while len(rows) < samples and tries < samples * 4:
        tries += 1
        if s.solve(assumptions=[R.lit(v, rng.random() < 0.5) for v in rng.sample(names, min(8, len(names)))]):
            m = s.get_model(); rows.append([1 if m[v] > 0 else 0 for v in range(n)])
    X = np.array(rows, dtype=np.uint8)[:, names]

    def words(S):
        return sorted(''.join(map(str, w)) for w in product((0, 1), repeat=5)
                      if s.solve(assumptions=[R.lit(v, b) for v, b in zip(S, w)]))
    found = {}; other = set()
    for ia, ib in combinations(range(len(names)), 2):
        for rel in (0, 1):
            Rr = X[(X[:, ia] ^ X[:, ib]) == rel]
            if len(Rr) < 16:
                extra = []
                for t_ in range(64):
                    va = t_ % 2
                    ass = [R.lit(names[ia], va), R.lit(names[ib], va ^ rel)] + \
                          [R.lit(v, rng.random() < 0.5) for v in rng.sample(names, min(6, len(names)))]
                    if s.solve(assumptions=ass):
                        m = s.get_model(); extra.append([1 if m[v] > 0 else 0 for v in names])
                    if len(Rr) + len(extra) >= 16:
                        break
                if extra:
                    Rr = np.vstack([Rr, np.array(extra, dtype=np.uint8)]) if len(Rr) else np.array(extra, dtype=np.uint8)
            if len(Rr) < 2:
                continue
            D = Rr ^ Rr[:, [ia]]
            D = D ^ D[0]
            others = [v for v in range(len(names)) if v not in (ia, ib)]
            col = {v: int.from_bytes(np.packbits(D[:, v]).tobytes(), 'big') for v in others}
            by = {}
            for v in others:
                by.setdefault(col[v], []).append(v)
            for x, y in combinations(others, 2):
                for z in by.get(col[x] ^ col[y], ()):
                    if z <= y:
                        continue
                    key = tuple(sorted((ia, ib, x, y, z)))
                    if key in found or (key, ia, ib) in other:
                        continue
                    a, b = names[ia], names[ib]
                    hit = None
                    for first, second in ((a, b), (b, a)):
                        w = words([first, second, names[x], names[y], names[z]])
                        for cls, cw in R.CLASS_WORDS.items():
                            if w == cw and (cls == 'neq' or first < second):
                                hit = {'set': sorted(names[i] for i in key), 'class': cls, 'pair': [first, second]}
                    if hit:
                        found[key] = hit
                    else:
                        other.add((key, ia, ib))
    s.delete()
    return list(found.values())


def main():
    law, outp = sys.argv[1], sys.argv[2]
    rows = []
    for f in sorted((HERE / 'out').glob(f'rate_{law}_*.json'), key=lambda p: int(p.stem.split('_')[-1])):
        rows.extend(json.loads(f.read_text())['rows'])
    res = {'law': law, 'bands': {}, 'least_name': Counter()}
    for N in ('70', '100', '150'):
        c = Counter()
        for r in rows:
            v = r['reads'].get(N)
            if not v or 'sets' not in v:
                continue
            band = v['knots'] // 50 * 50
            c[(band, bool(v['sets']))] += 1
            for x in v['sets']:
                res['least_name'][min(x['set'])] += 1
        res['bands'][N] = {f'{b}-{b + 49}': [c[(b, True)], c[(b, True)] + c[(b, False)]] for b in sorted({k[0] for k in c})}
    res['least_name'] = dict(sorted(res['least_name'].items()))
    if law == 'walk':
        sys.path.insert(0, str(ROOT / 'research/SELF-LAYER-LAW-20261208-001'))
        import grow_walk
        grow = lambda s: grow_walk.grow(s, 650, 0.9, 0.5)
    else:
        sys.path.insert(0, str(ROOT / 'research/ONE-LAW-CHANCE-20261208-001'))
        import grow_chance
        grow = lambda s: grow_chance.grow(s, 650, 0.9)
    growing = [r for r in rows if not r['stalled']][:30]
    diffs = []; same = 0
    for r in growing:
        h = grow(r['seed'])
        st = [tuple(sorted(k)) for k in h['start']]; acc = [tuple(sorted(k)) for k in h['accepted']]
        rng = random.Random(r['seed'])
        for N in ('40', '70', '100', '150'):
            v = r['reads'][N]
            ks = read_kind_pair_cache(st + acc[:v['births']], rng)
            a = sorted(tuple(x['set']) for x in v['sets']); b = sorted(tuple(x['set']) for x in ks)
            if a == b:
                same += 1
            else:
                diffs.append({'seed': r['seed'], 'read': N, 'stored': a, 'pair_cache': b})
    res['pair_cache_check'] = {'histories': len(growing), 'reads_same': same, 'reads_different': len(diffs), 'diffs': diffs}
    Path(outp).write_text(json.dumps(res, indent=1) + '\n')
    print(res['bands'], res['pair_cache_check']['reads_same'], len(diffs), flush=True)


if __name__ == '__main__':
    main()
