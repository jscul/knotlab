"""Referee R1, added check: along the route of seed doubles, where do two drawn payments first combine?

States: the seed, then the seed paid in one, two, three and four doubles (D1..D4), each reached by
free draws.  At each, every unordered pair {a, b} of disjoint legal name pairs (no groups, no
renamings: name level), with the readings of joint.py on the items common to the four states:
the reader on each intact issued six (the refereed criterion: some missing word has it odd),
readers in turn on each set of them, and every single payment of two common names (the law's menu).
A joint effect: b legal after a, a reading equal at S, S_a, S_b and different after both.
The exact chance, under the frozen weighting, that the first two free draws at the state make a joint
configuration; and the chance that the first k free draws from the seed are k disjoint seed doubles.

    smallstates.py   -> ../out/smallstates.json
"""
from fractions import Fraction as Q
from itertools import combinations
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out'
T0 = time.time()


def price(h, x, y):
    adj, d, e, _ = law.menu(h)
    if not (adj[x] >> y & 1):
        return Q(0)
    return Q(1, e) * (Q(1, d[x]) + Q(1, d[y]))


def readings(H, sixes, names):
    P = core.projection(H, sixes)
    one = tuple(any((v >> i) & 1 for v in P) for i in range(len(sixes)))
    tog = tuple(any((v & m) == m for v in P) for n in range(2, len(sixes) + 1)
                for m in (sum(1 << i for i in T) for T in combinations(range(len(sixes)), n)))
    adj = law.menu(H)[0]
    cm = sum(1 << x for x in names)
    return one, tog, {x: adj[x] & cm for x in names}


def survey(h, first):
    living = sorted(law.labels(h))
    adj = law.menu(h)[0]
    legal = [(x, y) for x, y in combinations(living, 2) if adj[x] >> y & 1]
    cache = {}

    def st(key, H):
        if key not in cache:
            cache[key] = H
        return cache[key]
    njoint, kinds, chance = 0, {'one': 0, 'tog': 0, 'legal': 0}, Q(0)
    example = None
    for i, a in enumerate(legal):
        ha = law.pay(h, a[0], a[1], first)
        for b in legal[i + 1:]:
            if set(a) & set(b):
                continue
            hb = law.pay(h, b[0], b[1], first)
            hab = law.pay(ha, b[0], b[1], first + 6)
            if not hab:
                continue
            paid = set(a) | set(b)
            names = [x for x in living if x not in paid]
            sixes = [core.six(k) for k in range(1, (first - 9) // 6 + 1)
                     if set(core.six(k)) <= set(names)]
            R = [readings(H, sixes, names) for H in (h, ha, hb, hab)]
            j = {'one': any(R[0][0][t] == R[1][0][t] == R[2][0][t] != R[3][0][t] for t in range(len(sixes))),
                 'tog': any(R[0][1][t] == R[1][1][t] == R[2][1][t] != R[3][1][t] for t in range(len(R[0][1]))),
                 'legal': any((R[0][2][x] ^ R[3][2][x]) & ~(R[0][2][x] ^ R[1][2][x]) & ~(R[0][2][x] ^ R[2][2][x])
                              & sum(1 << y for y in names) for x in names)}
            if any(j.values()):
                njoint += 1
                for k in kinds:
                    kinds[k] += j[k]
                chance += price(h, *a) * price(ha, *b) + price(h, *b) * price(hb, *a)
                if example is None:
                    example = dict(a=a, b=b, kinds=j)
    return dict(living=len(living), legal_pairs=len(legal), joint_configurations=njoint, kinds=kinds,
                chance_first_two_draws_joint=str(chance), chance_float=float(chance), example=example)


def main():
    h = law.seed()
    out = {}
    seeds = list(range(1, 9))
    f = 9
    p_route = Q(1)
    for k in range(5):
        tag = 'seed' if k == 0 else 'D%d' % k
        r = survey(h, f)
        r['chance_first_%d_draws_are_seed_doubles' % k] = str(p_route)
        out[tag] = r
        print(tag, json.dumps(r), round(time.time() - T0), flush=True)
        if k == 4:
            break
        p_route *= sum(price(h, x, y) for x, y in combinations(seeds, 2))
        h = law.pay(h, seeds[0], seeds[1], f)
        seeds = seeds[2:]
        f += 6
        for fn in (law.intersect, law.fixes, law.pay, law.common, law.differs_once, law.menu):
            fn.cache_clear()
    out['seconds'] = round(time.time() - T0, 1)
    (OUT / 'smallstates.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
