"""Independent referee: recount of the numbers in the Checks paragraph of
decision.md (claim 6) that are not prices: the 4,426 pair decisions and the
148,208 lock settings of controls.md, from the authors' result file
counts.json and from a literal run written here from controls.md's text.

Starts: m = 4, 6, 8 names and 1 <= k <= m/2, missing exactly the words of
parity k with between k and m-k ones.  Two orders of issue sizes (4 then 6,
6 then 4).  First payment: two original names.  Second payment: two old
names, one old and one new, two new.  A pair decision is one unordered pair
of living names in one inspected state (start, first, and each paying second
state).  A lock setting is a subset of the even-sized blocks of one partition
of the living names, over every inspected state of at most eight names.

Usage: python -B counts6.py
"""
import sys, json
from itertools import combinations
from math import comb
from collections import Counter

ROOT = __file__.rsplit('/research/', 1)[0]


def seed(m, k):
    return {w for w in range(1 << m) if k <= bin(w).count('1') <= m - k
            and (bin(w).count('1') - k) % 2 == 0}


def pay(H, n, p, q):
    """Literal: (s, y) missing iff for every payer filling a of p, (s, a) is
    missing or (a, y) is not allowed by the rule (odd or constant on 2+q).
    Old names keep their order; fresh names are appended."""
    keep = [i for i in range(n) if i not in p]
    out = set()
    for s in range(1 << (n - 2)):
        base = 0
        for t, i in enumerate(keep):
            if (s >> t) & 1:
                base |= 1 << i
        for y in range(1 << q):
            missing = True
            for a in range(4):
                w = base | (((a >> 0) & 1) << p[0]) | (((a >> 1) & 1) << p[1])
                tot = bin(a).count('1') + bin(y).count('1')
                ruled = (tot % 2 == 1) or tot == 0 or tot == q + 2
                if w not in H and ruled:
                    missing = False
                    break
            if missing:
                out.add(s | (y << (n - 2)))
    return out


def partitions(n):
    def rec(i, blocks):
        if i == n:
            yield [list(b) for b in blocks]
            return
        for b in blocks:
            b.append(i)
            yield from rec(i + 1, blocks)
            b.pop()
        blocks.append([i])
        yield from rec(i + 1, blocks)
        blocks.pop()
    yield from rec(0, [])


def locks(n):
    tot = 0
    parts = 0
    for P in partitions(n):
        parts += 1
        tot += 2 ** sum(1 for b in P if len(b) % 2 == 0)
    return parts, tot


def agree_pairs(H, n):
    """Pairs where 'two missing words differ exactly there' agrees with the
    same test on the missing words of least weight."""
    h = min(bin(v).count('1') for v in H)
    low = {v for v in H if bin(v).count('1') == h}
    good = 0
    offers = 0
    for i, j in combinations(range(n), 2):
        t = (1 << i) | (1 << j)
        a = any(v ^ t in H for v in H)
        b = any(v ^ t in low for v in low)
        good += (a == b)
        offers += a
    return good, offers


def main():
    agreed = 0
    states = []
    refusals = 0
    proposals = 0
    for m in (4, 6, 8):
        for k in range(1, m // 2 + 1):
            H = seed(m, k)
            states.append(m)
            agreed += agree_pairs(H, m)[0]
            for q, r in ((4, 6), (6, 4)):
                mid = pay(H, m, (0, 1), q)
                assert mid
                l = m + q - 2
                states.append(l)
                agreed += agree_pairs(mid, l)[0]
                for ij in ((0, 1), (0, m - 2), (m - 2, m - 1)):
                    proposals += 1
                    K = pay(mid, l, ij, r)
                    if K:
                        states.append(l + r - 2)
                        agreed += agree_pairs(K, l + r - 2)[0]
                    else:
                        refusals += 1
    pairs = sum(comb(n, 2) for n in states)
    small = [n for n in states if n <= 8]
    L = {n: locks(n) for n in set(small)}
    lock_total = sum(L[n][1] for n in small)
    part_total = sum(L[n][0] for n in small)
    # the authors' result file
    d = json.load(open(ROOT + '/research/WHOLE-CHOICES-20261216-001/counts.json'))
    fp = 0
    fstates = 0
    flocks = 0
    fparts = 0
    for key, base in d.items():
        fp += base['before']['pairs']
        fstates += 1
        flocks += base['test'].get('lock_tables', 0)
        fparts += base['test'].get('partitions', 0)
        for q, ch in base['changes'].items():
            fp += ch['first']['pairs']
            fstates += 1
            if 'test' in ch['first']:
                flocks += ch['first']['test'].get('lock_tables', 0)
                fparts += ch['first']['test'].get('partitions', 0)
            for s in ch['second']:
                if s != 'refusal':
                    fp += s['pairs']
                    fstates += 1
    return dict(ours=dict(states=len(states), pairs_where_minimum_test_agrees=agreed, proposals_second=proposals, refusals=refusals,
                          pair_decisions=pairs, states_up_to_8=len(small),
                          partitions=part_total, lock_settings=lock_total,
                          per_size={n: L[n] for n in sorted(L)}),
                authors_file=dict(states=fstates, pair_decisions=fp, lock_settings=flocks,
                                  partitions=fparts),
                claimed=dict(states=75, refusals=6, pair_decisions=4426, partitions=38305,
                             lock_settings=148208))


if __name__ == '__main__':
    print(json.dumps(main(), indent=1, sort_keys=True))
