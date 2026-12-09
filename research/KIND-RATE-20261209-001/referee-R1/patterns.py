"""Referee: the three signed classes as word sets on five positions, written from the class rules in kind_sat.py's
docstring (not imported). Checks: (1) no word set arises from two different (class, pin) choices; (2) for a set of the
kind, no other (pin, relation) has its 4-name parity constant on the 24 words (so only sampling coincidence can make a
kind set a candidate under a wrong pin); (3) every 3- and 4-name part of each class is free."""
from itertools import combinations, permutations, product

W = list(product((0, 1), repeat=5))


def rule(cls):
    if cls == 'eq_same':
        return lambda a, b, x, y, z: not (a == b and (x ^ y ^ z) != a)
    if cls == 'eq_opp':
        return lambda a, b, x, y, z: not (a == b and (x ^ y ^ z) == a)
    return lambda a, b, x, y, z: not (a != b and (x ^ y ^ z) != a)


def wordset(cls, pa, pb):
    rest = [p for p in range(5) if p not in (pa, pb)]
    f = rule(cls)
    return frozenset(w for w in W if f(w[pa], w[pb], *(w[p] for p in rest)))


pats = {}
for cls in ('eq_same', 'eq_opp', 'neq'):
    for pa, pb in permutations(range(5), 2):
        if cls != 'neq' and pa > pb:
            continue
        ws = wordset(cls, pa, pb)
        assert len(ws) == 24
        pats.setdefault(ws, []).append((cls, pa, pb))
print('distinct patterns', len(pats), 'max labels per pattern', max(len(v) for v in pats.values()))
# eq classes symmetric in a,b?
for cls in ('eq_same', 'eq_opp'):
    assert all(wordset(cls, a, b) == wordset(cls, b, a) for a, b in combinations(range(5), 2))
# wrong-pin constancy on the true 24 words
bad = 0
for ws, labs in pats.items():
    cls, pa, pb = labs[0]
    for c, d in combinations(range(5), 2):
        if {c, d} == {pa, pb}:
            continue
        rest = [p for p in range(5) if p not in (c, d)]
        for rel in (0, 1):
            vals = {w[c] ^ w[rest[0]] ^ w[rest[1]] ^ w[rest[2]] for w in ws if (w[c] ^ w[d]) == rel}
            if len(vals) == 1:
                bad += 1
print('wrong (pin, relation) with a constant parity on the 24 words:', bad)
# parts free
for ws in pats:
    for k in (3, 4):
        for part in combinations(range(5), k):
            assert len({tuple(w[p] for p in part) for w in ws}) == 2 ** k
print('every 3- and 4-name part free: yes')
