"""How many faithful stages are three-part for one fixed split of the names (every knot holds one name of each part)?

The counting-once ladder confined to the triples of X x Y x Z for a fixed balanced split: the set of single-write
faithful stages using every name whose knots are all such triples is closed under removals and under adds of such
triples, so the acceptance-ratio identity holds inside it with T = |X||Y||Z| in place of C(n,3):
    N(m+1)/N(m) = (T - m) a(m) / ((m+1) r(m+1)),
a(m) the share of unwritten split triples that can be added, r(m) the share of knots that can be removed. The base is
exact: with n/3 knots every name is used only by disjoint split triples, ((n/3)!)^2 of them (n a multiple of 3).
Summed over the C(n; n/3, n/3, n/3)/3! balanced splits it bounds the balanced three-part stages from above (a stage that
is three-part for several splits is counted for each).
For unequal parts a <= b <= c the base is at c knots: each name of the largest part in one knot, the other parts covered,
sum_{i,j} (-1)^(i+j) C(a,i) C(b,j) ((a-i)(b-j))^c of them (it gives ((n/3)!)^2 for equal parts); the splits with those
sizes number n!/(a! b! c!) divided by the symmetries of equal sizes.
Usage: python ladder_tri.py N BURN SAMPLES EVERY ADDTESTS SEED OUT.json [A,B,C]
"""
from collections import Counter
from math import comb, factorial, lgamma, log, log2
from pathlib import Path
import json
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'research/COUNT-ONCE-20261210-001'))
sys.path.insert(0, str(ROOT / 'research/ORDER-FREE-20261210-001'))
import sampler as S   # noqa: E402
import ladder as L    # noqa: E402

STOP = 15.0


class Confined(S.Window):
    def __init__(self, knots, n, seed, lo, hi, parts):
        super().__init__(knots, n, seed, lo, hi)
        self.parts = parts

    def triple(self):
        return tuple(sorted(self.rng.choice(p) for p in self.parts))

    def swap(self):
        rng, m = self.rng, len(self.K)
        i = rng.randrange(m); k = self.K[i]
        t = self.triple()
        if t in self.have:
            return False
        for v in k:
            if self.deg[v] == 1 and v not in t:
                return False
        Kp = self.K[:i] + self.K[i + 1:] + [t]
        if not self._gate(Kp, m - 1):
            return False
        self.K = Kp; self.have.discard(k); self.have.add(t)
        for v in k:
            self.deg[v] -= 1
        for v in t:
            self.deg[v] += 1
        return True

    def add_one(self, tries=200000):
        m = len(self.K)
        for _ in range(tries):
            t = self.triple()
            if t in self.have:
                continue
            Kp = self.K + [t]
            if self._gate(Kp, m):
                self.K = Kp; self.have.add(t)
                for v in t:
                    self.deg[v] += 1
                return True
        return False


def add_share(ch, tests):
    ok = tried = 0
    m = len(ch.K)
    while tried < tests:
        t = ch.triple()
        if t in ch.have:
            continue
        tried += 1
        good, _ = ch.bank.check(ch.K + [t], ch.n, Counter())
        ok += good
    ch.bank.prefix = m
    return ok / tried


def main():
    n, burn, samples, every, tests, seed, out = sys.argv[1:8]
    n, burn, samples, every, tests, seed = int(n), int(burn), int(samples), int(every), int(tests), int(seed)
    if len(sys.argv) > 8:
        sa, sb, sc = sorted(int(x) for x in sys.argv[8].split(','))
    else:
        assert n % 3 == 0
        sa = sb = sc = n // 3
    assert sa + sb + sc == n
    k = sa
    parts = [list(range(0, sa)), list(range(sa, sa + sb)), list(range(sa + sb, n))]
    T = sa * sb * sc
    rng = random.Random(seed)
    # base stage: each name of the largest part in one knot, the other parts covered (cycle through them)
    K = []
    pa, pb = list(parts[0]), list(parts[1]); rng.shuffle(pa); rng.shuffle(pb)
    for i, z in enumerate(parts[2]):
        K.append(tuple(sorted((pa[i % sa], pb[i % sb], z))))
    m = sc
    base = sum((-1) ** (i + j) * comb(sa, i) * comb(sb, j) * ((sa - i) * (sb - j)) ** sc
               for i in range(sa + 1) for j in range(sb + 1))
    logN = {m: log2(base)}
    k = m
    a, r, shapes = {}, {}, {}
    best = logN[m]
    while True:
        ch = Confined(K, n, seed + m, m, m, parts)
        for _ in range(burn):
            ch.swap()
        av, rv = [], []
        removable_seen = 0
        while len(av) < samples or (m > k and removable_seen < 40 and len(rv) < 1500):
            for _ in range(every):
                ch.swap()
            if len(av) < samples:
                av.append(add_share(ch, tests))
            share = L.removable_share(ch.K, n)
            rv.append(share); removable_seen += round(share * m)
        a[m] = sum(av) / len(av); r[m] = sum(rv) / len(rv)
        if m - 1 in a and m - 1 in logN and r[m] > 0 and a[m - 1] > 0:
            logN[m] = logN[m - 1] + log2((T - (m - 1)) * a[m - 1]) - log2(m * r[m])
            best = max(best, logN[m])
        print(n, m, round(a[m], 4), round(r[m], 4), round(logN.get(m, float('nan')), 1), flush=True)
        if (m in logN and logN[m] < best - STOP) or a[m] == 0:
            break
        if not ch.add_one():
            break
        K = ch.K
        m += 1
    peak = max(logN.values())
    per_split = peak + log2(sum(2 ** (v - peak) for v in logN.values()))
    sym = 6 if sa == sb == sc else (2 if (sa == sb or sb == sc) else 1)
    splits = (lgamma(n + 1) - lgamma(sa + 1) - lgamma(sb + 1) - lgamma(sc + 1)) / log(2) - log2(sym)
    res = {'n': n, 'seed': seed, 'part_sizes': [sa, sb, sc], 'logN_one_split': {str(x): v for x, v in sorted(logN.items())}, 'a': {str(x): v for x, v in a.items()},
           'r': {str(x): v for x, v in r.items()}, 'log2_one_split': per_split, 'log2_balanced_splits': splits,
           'log2_three_part_upper': per_split + splits, 'peak_m': max(logN, key=logN.get)}
    Path(out).write_text(json.dumps(res, indent=1) + '\n')
    print('one split', round(per_split, 1), 'splits', round(splits, 1), 'three-part (upper)', round(per_split + splits, 1),
          'peak m', res['peak_m'])


if __name__ == '__main__':
    main()
