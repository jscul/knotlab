"""Full local replay by word weights, with global candidate menus replayed from the seed."""

import argparse
import json
import resource
import sys
import time
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb, prod
from pathlib import Path


def pay(rows, groups, a, b):
    """Each row denotes *all* actual words with its exact counts in the surviving holders."""
    g = list(groups)
    g[a] -= 1
    g[b] -= 1
    result = set()
    for kept in product(*(range(k + 1) for k in g)):
        counts = list(kept)
        for p in (0, 1):
            ok = True
            for x in (0, 1):
                y = 1 ^ x ^ p
                counts[a] += x
                counts[b] += y
                ok = ok and tuple(counts) in rows
                counts[a] -= x
                counts[b] -= y
            if ok:
                result.update(kept + (w,) for w in range(1, 6) if w % 2 == p)
    return result, tuple(g) + (6,)


def menu_parts(rows, sizes):
    links = {a: {a} for a in range(len(sizes))}
    for a, b in combinations(range(len(sizes)), 2):
        for r in rows:
            comp = list(r)
            ok = False
            for x, y in product((-1, 1), repeat=2):
                comp[a] += x
                comp[b] += y
                ok = ok or tuple(comp) in rows
                comp[a] -= x
                comp[b] -= y
            if ok:
                links[a].add(b)
                links[b].add(a)
                break
    assert all(links[a] == links[b] for a in links for b in links[a])
    assert all(n == 1 or any(0 < r[a] < n for r in rows) for a, n in enumerate(sizes))
    return sorted(sum(sizes[i] for i in part) for a, part in links.items() if min(part) == a)


def verify_local(cross, sign, all_draws):
    rows = {(k,) for k in range(1, 6) if k % 2 == sign}
    sizes = (6,)
    pairs = [(0, 0), (0, 1)] + ([(1, 2), (1, 2)] if cross else [(1, 1), (2, 2)])
    for a, b in pairs:
        rows, sizes = pay(rows, sizes, a, b)
    assert sizes == (3, 3, 4, 6, 6)
    target = {(r, x, u, y, z) for r, x, u, y, z in product(*(range(n+1) for n in sizes))
              if sum((r, x, u, y, z)) % 2 == sign and (sign or 0 < r < 3)
              and 0 < y < 6 and 0 < z < 6 and (0 < x < 3 or (not cross and y % 2 == 0))
              and (0 < u < 4 or (not cross and z % 2 == 0))}
    assert target == rows and menu_parts(rows, sizes) == [22]
    rec = {'count': sum(prod(comb(n, k) for n, k in zip(sizes, row)) for row in rows)}
    if all_draws and sign == 0:
        profiles = {}
        for i, j in combinations_with_replacement(range(5), 2):
            new, g = pay(rows, sizes, i, j)
            key = str(menu_parts(new, g))
            n = comb(sizes[i], 2) if i == j else sizes[i]*sizes[j]
            profiles[key] = profiles.get(key, 0)+n
        rec['unordered_pair_counts'] = profiles
    return rec


def verify_world(start_inside, all_candidates):
    # This terminal word law uses the two old cofactors of each physical payer
    # at every birth. The physical spelling below is independent of the producer.
    base = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(base/'DRAWN-COMBINE-20261218-001'/'bench'))
    import words
    born = 9
    h = words.seed()
    prices = []
    def take(a, b):
        nonlocal h, born
        adj, deg, n, _ = words.menu(h)
        assert (adj[a] >> b) & 1
        prices.append(str((Fraction(1, deg[a]) + Fraction(1, deg[b]))/n))
        h = words.pay(h, a, b, born)
        born += 6
    for a, b in ((1, 2), (3, 9), (4, 10), (5, 11)):
        take(a, b)
    for a, b in ([(6, 7), (8, 15)] if start_inside else [(6, 15), (8, 7)]):
        take(a, b)
    triples = [12]
    for r, cross in ((33, True), (39, False)):
        x = born
        take(r, r+1)
        u = born
        take(r+2, x)
        triples.extend((r+3, x+3))
        for a, b in ([(x+1, u), (u+1, x+2)] if cross else [(x+1, x+2), (u+1, u)]):
            take(a, b)
    adj, deg, n, _ = words.menu(h)
    assert n == 64 and sorted(deg.values()) == [21]*22 + [41]*42
    found = []
    candidates = []
    for a, b in combinations(triples, 2):
        if (adj[a] >> b) & 1:
            candidates.append((a, b))
    for a, b in candidates if all_candidates else candidates[:1]:
        z = words.pay(h, a, b, born)
        q, _, _, _ = words.menu(z)
        profile = sorted(len(s) for s in {frozenset({i, *words.positions(m)}) for i, m in q.items()})
        if profile == [2, 2, 22, 42]:
            # Each chosen triple contains three genuinely interchangeable living names.
            prob = Fraction(9*2, n*deg[a])
            found.append(dict(part_size=deg[a]+1, triple_names=[a, b], drawn=str(prob)))
    return dict(named_route_prices=prices, candidate_types=len(candidates), target=found,
                whole_profile_probability=str(sum((Fraction(row['drawn']) for row in found), Fraction())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = time.monotonic()
    result = {}
    for cross, sign in ([(True, 0)] if args.pilot else product((True, False), (0, 1))):
        result[str((cross, sign))] = verify_local(cross, sign, not args.pilot)
    for inside in ([True] if args.pilot else (True, False)):
        result['whole_inside_first_'+str(inside)] = verify_world(inside, not args.pilot)
    result['wall_seconds'] = round(time.monotonic()-start, 4)
    result['peak_KiB'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps(result, indent=2, sort_keys=True))
