"""HEIGHT-BOUND-20261218-001: the charge constant on Eden growth (a control, not the program's objects).

THREE-FLIP's Eden growth on the literature's drawn grid Z^D (grid_control.py, same rule and random calls): pick an
occupied site uniformly and one of its 2D grid steps uniformly; occupy the target if empty.  Charge each new site to the
site it was reached from.  The chance that the next new site is charged to p is e(p)/E, with e(p) the empty grid
neighbours of p and E their sum, so C_n = (n+1) max_p e(p) / E.  A growth with D directions has its births at a front of
about n^{(D-1)/D} sites, so C_n should grow like n^{1/D} and the charge depth like n^{1/D}: the lemma's hypothesis must
fail there, and it is a check of the criterion's sharpness.  R, the depth-weighted constant of Lemma H, is reported too.
usage: python -B eden_charge.py D SEED MAXSITES OUT.json
"""
import sys, json, random, math


def main():
    D, seed, maxb, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    rng = random.Random(seed)
    steps_ = []
    for i in range(D):
        for s in (1, -1):
            v = [0] * D
            v[i] = s
            steps_.append(tuple(v))
    pos = [tuple([0] * D)]
    idx = {pos[0]: 0}
    dep = [0]
    empty = [2 * D]
    E = 2 * D
    sizes = sorted({m * 2 ** j for j in range(12) for m in (100, 150) if m * 2 ** j <= maxb})
    res = []
    n = 0
    hmax = 0
    while n < maxb:
        pi = rng._randbelow(len(pos))
        p = pos[pi]
        st = steps_[rng._randbelow(2 * D)]
        q = tuple(p[i] + st[i] for i in range(D))
        if q in idx:
            continue
        k = len(pos)
        idx[q] = k
        pos.append(q)
        dep.append(dep[pi] + 1)
        hmax = max(hmax, dep[-1])
        e = 0
        for st2 in steps_:
            r = tuple(q[i] + st2[i] for i in range(D))
            j = idx.get(r)
            if j is None:
                e += 1
            else:
                empty[j] -= 1
                E -= 1
        empty.append(e)
        E += e
        n += 1
        if n in sizes:
            # the weighted constant R = (n+1) sum_p (e(p)/E) 2^{h(p)} / sum_p 2^{h(p)}, and with theta = e
            r2n = r2d = ren = red = 0.0
            for i in range(len(pos)):
                w2 = 2.0 ** (dep[i] - hmax)
                we = math.exp(dep[i] - hmax)
                r2n += empty[i] * w2
                r2d += w2
                ren += empty[i] * we
                red += we
            res.append(dict(n=n, E=E, C=round((n + 1) * max(empty) / E, 4), hmax=hmax,
                            R2=round((n + 1) * r2n / (E * r2d), 4), Re=round((n + 1) * ren / (E * red), 4)))
    json.dump(dict(D=D, seed=seed, sizes=res), open(out, 'w'))


if __name__ == '__main__':
    main()
