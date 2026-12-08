"""Probe: size of the uncapped closure of original supports (<= 4 originals) on the 47-original lower."""
import sys, time
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage import load_base47
from missed import Book
base = load_base47(); V = 47
t0 = time.time()
sup = defaultdict(set)
for o in range(V):
    for b in (0, 1):
        sup[(o, b)].add((frozenset({(o, b)}), frozenset()))
changed = True; rounds = 0
while changed:
    changed = False; rounds += 1
    for i, k in enumerate(base):
        for t in range(3):
            x = k[t]; y, z = [k[j] for j in range(3) if j != t]
            for s in (0, 1):
                for (Sy, ly) in list(sup[(y, s)]):
                    for (Sz, lz) in list(sup[(z, s)]):
                        S = Book.merge(Sy, Sz, 4)
                        if S is None or (x, 0) in S or (x, 1) in S: continue
                        key = (S, ly | lz | {i})
                        if key not in sup[(x, 1 - s)]:
                            sup[(x, 1 - s)].add(key); changed = True
sizes = sorted(len(v) for v in sup.values())
print('rounds', rounds, 'secs', round(time.time() - t0, 1), 'max', sizes[-1], 'median', sizes[len(sizes)//2], 'total', sum(sizes))
byS = sorted(len({S for S, _ in v}) for v in sup.values())
print('distinct S per literal: max', byS[-1], 'median', byS[len(byS)//2])
