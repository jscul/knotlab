"""Rung 3 checks by closure (exact by the theorem when the sign holds; SAT on a window separately):
(a) Z starts at (2^n, 1+3k) exactly when n >= 1 and k < 2^n, for every (n, k) whose rival firing (n + 2) lies in the window;
(b) per E stream (height 1 + 3k): its Z children within W = 128 ... 2048, growing by one per doubling once 2^n > k;
(c) P's E children: one at every height 1 + 3k;
(d) the control (the counter replaced by a gun): E streams with at least 4 Z children stay at 4."""
import json, sys
from gridclose import close, starts
from ladder import DESIGNS

def zcheck(W):
    d = DESIGNS['source_of_sources']; F = close(d['dirs'], d['meets'], d['seeds'], W); s = starts(F, d['dirs'])
    Z = set(s['Z']); bad = []
    n = 0
    while 2 ** (n + 2) < W:
        for k in range(0, (W - 1) // 3):
            j = 1 + 3 * k
            if j >= W or 2 ** n + j >= W: continue
            want = (n >= 1 and k < 2 ** n)
            if ((2 ** n, j) in Z) != want: bad.append((n, k))
        n += 1
    per = {}
    for (i, j) in Z: per[(j - 1) // 3] = per.get((j - 1) // 3, 0) + 1
    E = s['E']
    return {'W': W, 'z_claim_failures': bad[:10], 'n_failures': len(bad), 'z_children_of_E_k': {k: per.get(k, 0) for k in (0, 1, 2, 3, 5, 10, 20)},
            'E_starts': len(E), 'E_start_heights_ok': all(i == 2 and (j - 1) % 3 == 0 for i, j in E)}

def control(W):
    d = DESIGNS['control_gun_not_counter']; F = close(d['dirs'], d['meets'], d['seeds'], W); s = starts(F, d['dirs'])
    per = {}
    for (i, j) in s['Z']: per[j] = per.get(j, 0) + 1
    return {'W': W, 'E_with_ge4_Z': sum(1 for v in per.values() if v >= 4), 'max_children_E_above_k20': max([v for j, v in per.items() if j > 61] or [0])}

if __name__ == '__main__':
    out = {'counter': [zcheck(W) for W in (128, 256, 512, 1024, 2048)], 'control': [control(W) for W in (128, 256, 512, 1024, 2048)]}
    json.dump(out, open('runs/rung3_check.json', 'w'), indent=1)
    for r in out['counter']: print(json.dumps(r))
    for r in out['control']: print(json.dumps(r))
