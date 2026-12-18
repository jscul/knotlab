"""HEIGHT-BOUND-20261218-001: the paper's Lemma 5.7 bound on the allowed share a, along stored tapes.

usage: python -B lemma57.py TAPE.json.gz OUT.json [sizes]

Lemma 5.7 (OBSTRUCTION-PAPER-20261218-001, what_growth_reads.tex): for a set R of knots each with o_v >= 2 own names and
each allowing only odd rows and the two constant rows (W_0 or O), a <= 2^{-r(R)} prod_{v in R} (1 + 2^{2 - o_v}), with r(R)
the number of independent checks made only of knots in R (|R| minus the rank of R's incidence with the spent names).
Here R = {v : o_v >= t}, t = 2..6, and the least bound is reported as log2.  Where it is below -1, a < 1/2, every pair
may meet (Proposition 5.6) and missing-word count weights lie within rho = (1 - a)/(1 - 2a) of each other.
Births are replayed by counting holders only (the table is never built).
"""
import sys, gzip, json, math


def rank_sparse(vectors):
    piv = {}
    r = 0
    for v in vectors:
        while v:
            p = v.bit_length() - 1
            w = piv.get(p)
            if w is None:
                piv[p] = v
                r += 1
                break
            v ^= w
    return r


def main():
    tape, out = sys.argv[1], sys.argv[2]
    sizes = [int(s) for s in sys.argv[3].split(',')] if len(sys.argv) > 3 else [100, 400, 1600, 6400]
    d = json.load(gzip.open(tape, 'rt'))
    cap = d['cap']
    holders = {n: [0] for n in range(1, 9)}
    knot_names = [list(range(1, 9))]
    nxt = 9
    res = []
    rx, ry = d['rec']['x'], d['rec']['y']
    for k in range(1, max(sizes) + 1):
        x, y = rx[k - 1], ry[k - 1]
        holders[x].append(k)
        holders[y].append(k)
        fresh = list(range(nxt, nxt + 6))
        nxt += 6
        for f in fresh:
            holders[f] = [k]
        knot_names.append([x, y] + fresh)
        if k in sizes:
            K = k + 1
            own = [0] * K
            for nm, h in holders.items():
                if len(h) == 1:
                    own[h[0]] += 1
            spent = [h for h in holders.values() if len(h) >= cap]
            best = None
            rows = []
            for t in range(2, 7):
                R = [v for v in range(K) if own[v] >= t]
                idx = {v: i for i, v in enumerate(R)}
                vecs = []
                for h in spent:
                    m = 0
                    for v in h:
                        i = idx.get(v)
                        if i is not None:
                            m ^= 1 << i
                    if m:
                        vecs.append(m)
                rk = rank_sparse(vecs)
                rR = len(R) - rk
                prod = sum(math.log2(1 + 2.0 ** (2 - own[v])) for v in R)
                lb = -rR + prod
                rows.append(dict(t=t, R=len(R), rank=rk, r=rR, log2_prod=round(prod, 2), log2_bound=round(lb, 2)))
                best = lb if best is None else min(best, lb)
            res.append(dict(n=k, spent=len(spent), rows=rows, log2_bound=round(best, 2)))
            print(k, len(spent), round(best, 2), flush=True)
    json.dump(dict(tape=tape.split('/')[-1], cap=cap, sizes=res), open(out, 'w'))


if __name__ == '__main__':
    main()
