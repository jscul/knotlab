"""Second pass, P7 (ticket F, entry B543), independent code: for every
complement-closed even seed on six names with least weight two (one per
class), every partition of the six opening names into pieces and every
choice of locked even pieces (sign zero only), the least number of ones of a
viable tuple (pieces at sign one) whenever some tuple is viable. Since the
least missing weight after r payments is r plus that number (minimum weight
of a piece's good words of sign t is its number of payments plus t), the
excess is zero at every reachable state exactly when this least number is
two on every configuration with a viable tuple. Also lists, for partitions
with no singleton piece, which shapes admit a viable tuple at all, and
whether the viable set is closed under adding the size parities.
Also, per seed, whether some configuration with a viable tuple has an unpaid
singleton with no partner. A singleton u has a partner exactly when two
viable tuples differ on u and on exactly one other piece with both signs
(product formula; a piece with both signs has a changeable name, fact (b)).
A seed none of whose configurations leaves a singleton partnerless can never
leave an unpaid seed name without a partner, whatever is reachable.
Usage: foundation_config6.py <out.json>
"""
import sys, json, itertools
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_seeds6 import graph_classes, seed_words
from foundation_seedcert import set_partitions


def main():
    reps, sizes = graph_classes()
    parts = list(set_partitions(list(range(6))))
    res = dict(seeds=len(reps), partitions=len(parts), configurations=0, live=0,
               least_not_two=0, shapes_live_all_paid={}, complement_closed_viable=True, examples=[])
    res['config_safe_seeds'] = []
    for g in reps:
        H = seed_words(g)
        safe = True
        allpaid = {}
        for P in parts:
            c = len(P)
            masks = [sum(1 << i for i in C) for C in P]
            groups = {}
            for x in range(64):
                s = 0
                for j, mk in enumerate(masks):
                    s |= (bin(x & mk).count('1') & 1) << j
                groups.setdefault(s, []).append(x)
            viable = [a for a, ws in groups.items() if all(w in H for w in ws)]
            pi = sum(1 << j for j in range(c) if len(P[j]) % 2)
            if set(viable) != {a ^ pi for a in viable}:
                res['complement_closed_viable'] = False
            even = [j for j in range(c) if len(P[j]) % 2 == 0 and len(P[j]) >= 2]
            for rr in range(len(even) + 1):
                for lock in itertools.combinations(even, rr):
                    res['configurations'] += 1
                    lm = sum(1 << j for j in lock)
                    V = [a for a in viable if a & lm == 0]
                    if not V:
                        continue
                    res['live'] += 1
                    flexible = [j for j in range(c) if j not in lock]
                    Vs = set(V)
                    for u in range(c):
                        if len(P[u]) != 1:
                            continue
                        has = any((a ^ (1 << u) ^ (1 << Q)) in Vs for a in V for Q in flexible if Q != u)
                        if not has:
                            safe = False
                    least = min(bin(a).count('1') for a in V)
                    if least != 2:
                        res['least_not_two'] += 1
                        if len(res['examples']) < 10:
                            res['examples'].append(dict(graph=g, partition=P, locked=lock, least=least))
                    if all(len(C) >= 2 for C in P):
                        shape = '+'.join(str(len(C)) for C in sorted(P, key=len, reverse=True))
                        res['shapes_live_all_paid'][shape] = res['shapes_live_all_paid'].get(shape, 0) + 1
                        allpaid.setdefault(f'{shape} locks={len(lock)} viable={len(V)}', 0)
                        allpaid[f'{shape} locks={len(lock)} viable={len(V)}'] += 1
        if safe:
            res['config_safe_seeds'].append(g)
            res.setdefault('config_safe_all_paid', {})[str(g)] = allpaid
    print({k: v for k, v in res.items() if k != 'examples'})
    json.dump(res, open(sys.argv[1], 'w'), indent=1)


if __name__ == '__main__':
    main()
