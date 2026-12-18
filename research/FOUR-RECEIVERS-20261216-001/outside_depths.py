"""Least depth, by a breadth-first walk, at which each six-name seed class first leaves an unpaid
opening name without a partner (minimum.md, section 6, "Which six-name seeds stop").

Run: cd /home/jscul/p-vs-np-contact-first && prlimit --as=8589934592 .venv/bin/python -B \
     research/FOUR-RECEIVERS-20261216-001/outside_depths.py > research/FOUR-RECEIVERS-20261216-001/outside_depths.json

Same seeds, classes, legality and reduction as outside.py (part six): every nonempty set of
weight-two words with their complements, one seed per class under permutations of the six names;
every legal record at four fresh names, issue names of one birth exchanged, opening names kept
distinct. The walk goes level by level, so the depth reported is the least.
"""
from itertools import permutations
from pathlib import Path
import json, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import minimum as M
from outside import menu, from_words, bits


def least_depth(words, max_payments, q=4):
    S0 = from_words(6, words)
    level = [(list(range(1, 7)), S0, {v: 'o' for v in range(1, 7)})]
    for depth in range(max_payments + 1):
        nxt = []
        for names, S, group in level:
            part = menu(names, S)
            unpaid = [v for v in range(1, 7) if v in names]
            if any(not part[v] for v in unpaid):
                return depth
            if depth == max_payments:
                continue
            seen = set()
            for x in names:
                for y in sorted(part[x]):
                    if y <= x:
                        continue
                    kx = group[x] if group[x] != 'o' else ('o', x)
                    ky = group[y] if group[y] != 'o' else ('o', y)
                    k = tuple(sorted((kx, ky), key=str))
                    if k in seen:
                        continue
                    seen.add(k)
                    n2, S2, W = M.pay(names, S, x, y, q)
                    g = dict(group)
                    for w in W:
                        g[w] = depth + 1
                    nxt.append((n2, S2, g))
        level = nxt
    return None


def main(max_payments=4):
    edges = [(i, j) for i in range(6) for j in range(i + 1, 6)]
    eidx = {e: k for k, e in enumerate(edges)}
    pm = np.array([[eidx[tuple(sorted((g[i], g[j])))] for (i, j) in edges] for g in permutations(range(6))],
                  dtype=np.int64)
    masks = np.arange(1, 1 << 15, dtype=np.int64)
    best = masks.copy()
    for row in pm:
        img = np.zeros_like(masks)
        for k in range(15):
            img |= ((masks >> k) & 1) << row[k]
        best = np.minimum(best, img)
    reps = sorted(set(int(b) for b in best))
    depths = {}
    for rmask in reps:
        T = {(1 << edges[k][0]) | (1 << edges[k][1]) for k in range(15) if rmask >> k & 1}
        words = T | {63 ^ w for w in T}
        d = least_depth(words, max_payments)
        depths[str(d)] = depths.get(str(d), 0) + 1
    return dict(classes=len(reps), q=4, max_payments=max_payments, least_depth_counts=depths)


if __name__ == '__main__':
    print(json.dumps(main(), indent=1, sort_keys=True))
