"""Seed certificate check (ticket F, entry B543), independent code.

For every orbit representative L on m = 4, 6, 8 names, every partition of the
names into groups (the records' cells) and every tuple of group sums alpha:
the whole product (all words with those group sums) lies in E \\ L exactly when
  (i)  the sums add to zero (total parity), and
  (ii) some union T of groups has its indicator orthogonal to every word of L
       and odd alpha-sum on T.
Also checks that every viable tuple has at least two groups of sum one and
at least two groups whose sum differs from the parity of their size.
Usage: foundation_seedcert.py <out.json>
"""
import sys, json, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from foundation_subspaces import all_subspaces, orbits, from_mask, generated


def set_partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for p in set_partitions(rest):
        for k in range(len(p)):
            yield p[:k] + [[first] + p[k]] + p[k + 1:]
        yield [[first]] + p


def main():
    out = sys.argv[1]
    res = []
    for m in (4, 6, 8):
        subs = all_subspaces(m)
        orb = orbits(m, subs)
        parts = list(set_partitions(list(range(m))))
        xs = np.arange(1 << m)
        pc = np.array([bin(x).count('1') for x in range(1 << m)])
        for k, o in enumerate(orb):
            Lmask = min(o)
            L = from_mask(Lmask)
            Lset = set(L)
            perp = {c for c in range(1 << m) if all(bin(c & l).count('1') % 2 == 0 for l in L)}
            missing = np.array([(pc[x] % 2 == 0) and (x not in Lset) for x in range(1 << m)])
            agree = disagree = viable_n = minbad = 0
            for P in parts:
                masks = [sum(1 << i for i in C) for C in P]
                sig = np.zeros(1 << m, dtype=np.int64)
                for j, mk in enumerate(masks):
                    sig |= ((pc[xs & mk] % 2) << j)
                tot = np.bincount(sig, minlength=1 << len(P))
                good = np.bincount(sig, weights=missing.astype(float), minlength=1 << len(P))
                unions = []
                for T in range(1, 1 << len(P)):
                    chi = 0
                    for j in range(len(P)):
                        if (T >> j) & 1:
                            chi |= masks[j]
                    if chi in perp:
                        unions.append(T)
                for alpha in range(1 << len(P)):
                    viable = good[alpha] == tot[alpha]
                    cert = bin(alpha).count('1') % 2 == 0 and any(bin(alpha & T).count('1') % 2 == 1 for T in unions)
                    if viable == cert:
                        agree += 1
                    else:
                        disagree += 1
                    if viable:
                        viable_n += 1
                        ones = bin(alpha).count('1')
                        zeros = sum(1 for j, C in enumerate(P) if ((alpha >> j) & 1) != len(C) % 2)
                        if ones < 2 or zeros < 2:
                            minbad += 1
            row = dict(m=m, rep=k, orbit_size=len(o), dimL=len(L).bit_length() - 1,
                       generated=generated(Lmask, m), partitions=len(parts),
                       tuples_checked=agree + disagree, certificate_agrees=agree,
                       certificate_disagrees=disagree, viable=viable_n, viable_with_fewer_than_two=minbad)
            print(row, flush=True)
            res.append(row)
    json.dump(res, open(out, 'w'), indent=1)


if __name__ == '__main__':
    t = time.time()
    main()
    print('seconds', round(time.time() - t, 1))
