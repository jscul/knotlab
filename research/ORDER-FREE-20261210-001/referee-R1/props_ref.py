"""Referee R1, own code: exact checks of Proposition 5, Proposition 6, Lemma 3's blocked-for-ever example and the
6-name stage plus a knot with a new name, by enumerating all 2^n states (n <= 9)."""
from itertools import combinations, product
import json

out = {}


def states(n):
    return list(product((0, 1), repeat=n))


def sol(K, n):
    return [s for s in states(n) if all(not (s[a] == s[b] == s[c]) for a, b, c in K)]


def cls(s, t):
    a, b, c = (s[v] for v in t)
    if a == b == c:
        return 0
    if a == b:
        return 1
    if a == c:
        return 2
    return 3


def faithful(K, n):
    S = sol(K, n)
    if not S:
        return False, 'no state'
    Ks = {tuple(sorted(k)) for k in K}
    for t in combinations(range(n), 3):
        present = {cls(s, t) for s in S}
        if not {1, 2, 3} <= present:
            return False, f'mixed class missing on {t}'
        if t not in Ks and 0 not in present:
            return False, f'one colour missing on unwritten {t}'
    for a, b in combinations(range(n), 2):
        if len({s[a] ^ s[b] for s in S}) < 2:
            return False, f'tie {a},{b}'
    return True, ''


def implied(K, k, n):
    return all(not (s[k[0]] == s[k[1]] == s[k[2]]) for s in sol(K, n))


# The 6-name stage: one name from each of {0,5}, {1,4}, {2,3}
O = sorted(tuple(sorted(t)) for t in product((0, 5), (1, 4), (2, 3)))
out['O'] = O
out['O_states'] = len(sol(O, 6))
out['O_faithful'] = faithful(O, 6)
out['O_each_implied_by_other_seven'] = all(implied([x for x in O if x != k], k, 6) for k in O)
# four-name sets of two fixed pairs
fours = {}
S = sol(O, 6)
for P, Q in combinations(((0, 5), (1, 4), (2, 3)), 2):
    W = P + Q
    words = {tuple(s[v] for v in W) for s in S}
    free_parts = all(len({tuple(s[v] for v in part) for s in S}) == 8 for part in combinations(W, 3))
    fours[str(W)] = {'words': len(words), 'every_three_part_free': free_parts,
                     'every_pair_free': all(len({(s[a], s[b]) for s in S}) == 4 for a, b in combinations(W, 2))}
out['O_four_name_sets'] = fours
# Pasch halves
P1 = [(0, 1, 2), (0, 3, 4), (1, 3, 5), (2, 4, 5)]
P2 = [k for k in O if k not in P1]
out['pasch_halves_in_O'] = all(k in O for k in P1)
out['pasch_half_states'] = [len(sol(P1, 6)), len(sol(P2, 6))]
out['pasch_half_implies_other'] = [all(implied(P1, k, 6) for k in P2), all(implied(P2, k, 6) for k in P1)]
# Lemma 3's example: S = O less (0,1,2) and (3,4,5)
S_ = [k for k in O if k not in ((0, 1, 2), (3, 4, 5))]
out['L3_S_faithful'] = faithful(S_, 6)
out['L3_S_plus_012'] = faithful(S_ + [(0, 1, 2)], 6)
out['L3_S_plus_012_plus_345'] = faithful(S_ + [(0, 1, 2), (3, 4, 5)], 6)
# every faithful stage on 6 or 7 names containing S + (0,1,2) holds O: check on 7 names by search over added triples
# (supersets on 6 names: all subsets of the other 12 triples)
others6 = [t for t in combinations(range(6), 3) if t not in S_ + [(0, 1, 2)]]
bad = []
for r in range(len(others6) + 1):
    for extra in combinations(others6, r):
        K = S_ + [(0, 1, 2)] + list(extra)
        if faithful(K, 6)[0] and not set(O) <= set(K):
            bad.append(extra)
out['L3_faithful_6name_supersets_without_O'] = len(bad)
# O plus a knot with a new name
for extra in ([(0, 1, 6)], [(0, 5, 6)]):
    out[f'O_plus_{extra}'] = faithful(O + extra, 7)
# Proposition 5: the four knots of four names; every knot sharing a pair with it and a new name n is structural
F = list(combinations(range(4), 3))
out['F_faithful'] = faithful(F, 4)
p5 = {}
for p, q in combinations(range(4), 2):
    K = F + [(p, q, 4)]
    p5[f'{p}{q}4'] = faithful(K, 5)
out['P5_extensions'] = p5
print(json.dumps(out, indent=1, default=str))
