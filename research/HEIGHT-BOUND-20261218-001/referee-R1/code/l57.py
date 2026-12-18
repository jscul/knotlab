"""Referee R1: Lemma 5.7's bound on the allowed share a, on a blind tape (own code).
log2 a <= -r(R) + sum_{v in R} log2(1 + 2^(2 - o_v)), R = {v : o_v >= t}; r(R) = |R| - rank of R's rows of the
knot-by-spent-name incidence over F2.  usage: l57.py TAPE.json.gz OUT.json N1,N2,..."""
import sys, gzip, json, math
tape, out, pts = sys.argv[1], sys.argv[2], sorted(map(int, sys.argv[3].split(',')))
d = json.load(gzip.open(tape, 'rt')); rx, ry = d['rec']['x'], d['rec']['y']
cap = 3; holders = {n: [0] for n in range(1, 9)}; nxt = 9; res = {}
def rank(rows):
    piv = {}; r = 0
    for v in rows:
        while v:
            p = v.bit_length() - 1
            w = piv.get(p)
            if w is None: piv[p] = v; r += 1; break
            v ^= w
    return r
for k in range(1, max(pts) + 1):
    for v in (rx[k-1], ry[k-1]): holders[v].append(k)
    for nm in range(nxt, nxt + 6): holders[nm] = [k]
    nxt += 6
    if k in pts:
        K = k + 1; own = [0] * K; spent = [z for z, h in holders.items() if len(h) >= cap]
        for z, h in holders.items():
            if len(h) == 1: own[h[0]] += 1
        sidx = {z: i for i, z in enumerate(spent)}
        rowbits = [0] * K
        for z in spent:
            for v in holders[z]: rowbits[v] |= 1 << sidx[z]
        best = None
        for t in range(2, 7):
            R = [v for v in range(K) if own[v] >= t]
            r = len(R) - rank([rowbits[v] for v in R])
            lb = -r + sum(math.log2(1 + 2.0 ** (2 - own[v])) for v in R)
            best = lb if best is None else min(best, lb)
            res.setdefault(k, {})[t] = dict(R=len(R), r=r, log2a=round(lb, 2))
        res[k]['best'] = round(best, 2)
        print(k, res[k], flush=True)
json.dump(res, open(out, 'w'))
