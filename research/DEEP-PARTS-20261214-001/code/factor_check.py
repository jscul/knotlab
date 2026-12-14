"""Referee-style check: are the wide joint conditions really indecomposable?

law3.refine searches exhaustively only up to 8 variables. Regrow one history and, at its last
checkpoint, test every joint block with more than 8 variables (up to a cap) for a product split
along every subset of its variables, with numpy.
"""
import random, sys
import numpy as np
from engine import World
from deep import is_joint, width

seed, n, cap = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed)
w = World(); live = list(range(1, 9)); pos = {m: i for i, m in enumerate(live)}; nxt = 9
for k in range(1, n + 1):
    x = live[rng.randrange(len(live))]
    part = w.parts[w.where[x]]
    while True:
        y = part.names[rng.randrange(len(part.names))]
        if y != x:
            break
    U = tuple(range(nxt, nxt + 6)); nxt += 6
    w.pay(x, y, U)
    for z in (x, y):
        i = pos.pop(z); last = live.pop()
        if last != z:
            live[i] = last; pos[last] = i
    for u in U:
        pos[u] = len(live); live.append(u)
checked = split = skipped = 0
for q in w.parts.values():
    for b in q.blocks:
        if not is_joint(b) or len(b.vars) <= 8:
            continue
        nv = len(b.vars)
        if nv > cap:
            skipped += 1
            continue
        W = np.fromiter(b.words, dtype=np.int64)
        full = (1 << nv) - 1
        found = None
        for m in range(1, 1 << (nv - 1)):
            mask = (m << 1) | 1
            if mask == full:
                continue
            a = np.unique(W & mask).size
            c = np.unique(W & (full ^ mask)).size
            if a * c == W.size:
                found = mask
                break
        checked += 1
        if found:
            split += 1
            print("product split found", width(b), nv, bin(found))
print("seed", seed, "joint blocks above 8 variables checked", checked, "with a product split", split, "skipped above cap", skipped)
