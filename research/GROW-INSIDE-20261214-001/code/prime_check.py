"""Is the condition of the oldest-order run really one relation? Exhaustive product test
(every split of its variables) on each step's condition up to a variable cap."""
import sys, time
import numpy as np
from inside import Run, joint, choose, width
import random
cap = int(sys.argv[1])
r = Run(); rng = random.Random(0)
for t in range(1, 31):
    b = joint(r.w)[2]
    x, y = choose("oldest", b, rng)
    r.pay(x, y)
    b = joint(r.w)[2]
    nv = len(b.vars)
    if nv > cap:
        print(t, "vars", nv, "above cap"); break
    W = np.fromiter(b.words, dtype=np.int64); full = (1 << nv) - 1
    t0 = time.time(); found = None
    for m in range(0, 1 << (nv - 1)):
        mask = (m << 1) | 1
        if mask == full:
            continue
        if np.unique(W & mask).size * np.unique(W & (full ^ mask)).size == W.size:
            found = mask; break
    print(t, "width", width(b), "vars", nv, "words", W.size, "product split" if found else "prime", f"{time.time()-t0:.1f}s", flush=True)
