"""Growth of the six one-sided rules (and W0) along every history through five payments: each payment's pair legal in its
pre-state and the table nonempty after it."""
import sys, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from eng import wmask, legal, wset
from reach_growth import pay_count

RULES = [[0, 1, 3, 5, 7, 8], [0, 1, 3, 5, 7], [1, 3, 5, 7, 8], [0, 2, 4, 6, 7], [0, 2, 4, 6, 7, 8], [1, 2, 4, 6, 8], [0, 1, 2, 4, 6, 8]]
for Wl in RULES:
    W = wmask(Wl)
    cnt = {3: [0, 0], 4: [0, 0], 5: [0, 0]}

    def visit(T, l, depth, alive):
        if depth >= 3:
            cnt[depth][0] += 1; cnt[depth][1] += alive
        if depth == 5:
            return
        lg = legal(~T, l) if alive else None
        R = len(l)
        for a in range(R):
            for b in range(a, R):
                if l[a] < 1 or l[b] < 1 or (a == b and l[a] < 2):
                    continue
                T2, l2 = pay_count(T, l, a, b, W)
                visit(T2, l2, depth + 1, alive and bool(lg[a, b]) and bool((~T2).any()))
    visit(np.array([bool(W >> t & 1) for t in range(9)]), (8,), 0, True)
    print(Wl, {d: f'{g}/{n}' for d, (n, g) in cnt.items()}, flush=True)
