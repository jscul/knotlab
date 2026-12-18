"""DRAWN-COMBINE-20261218-001: the issue-level model (a hand derivation written as code).

Not the law's engine.  It states, before any evidence run, what the derivation in
preregistration.md ("The issue-level model") predicts for every pair of drawn classes, so that
the engine search (search.py) can be scored against it.

The model.  Just after the across transfer each issue X in U, P, Q, R has four groups: the
untouched five of A (A5), the untouched five of B (B5), the third issue C and the output D.
Write kappa_X for the total parity of X's three companion groups and d_X for D's parity.  At S
the missing words on the 88 descendants are every mixed word whose (kappa, d) vector lies in

    Omega_S = { (kappa_X, d_X)_X : (kappa_X, d_X) != (1, 1), sigma = kappa + d in L },

L the six collected lists (Theorem 5 of FOUR-RECEIVERS turnover.md with Lemma 4).  A payment of
x in group g and y in group h, g != h, keeps Omega -> Omega & (Omega + f), f = e(g) + e(h), where
e(g) is the kappa coordinate of g's issue for a companion group and the d coordinate for an
output; a payment inside one group (or of two companion groups of one issue) has f = 0 and keeps
Omega (Lemma 3).  The issued six's parity is free and is absorbed (it is tied to either payer's
coordinate modulo f).  A reader on an intact six reads odd exactly when some vector of Omega has
that six odd: an output D_X when some omega has d_X = 1; a third issue C_X whenever Omega is
nonempty (its companion partners can always balance it).  A single payment of two living names is
legal exactly when Omega & (Omega + f) is nonempty.
"""
from itertools import product, combinations

ISSUES = 'UPQR'
KINDS = ('A5', 'B5', 'C', 'D')
EVEN = [v for v in product((0, 1), repeat=4) if sum(v) % 2 == 0]
LISTS = {
    'six': frozenset(v for v in EVEN if v not in ((1, 1, 0, 0), (1, 1, 1, 1))),
    'seven': frozenset(v for v in EVEN if v != (1, 1, 1, 1)),
    'odd': frozenset(v for v in product((0, 1), repeat=4) if sum(v) % 2 == 1),
}


def coord(group_index):
    """Group index 4*i + j (issue i, kind j) -> model coordinate (2*i for kappa, 2*i+1 for d)."""
    i, j = divmod(group_index, 4)
    return 2 * i + (1 if j == 3 else 0)


def omega(lists):
    out = set()
    for bits in product((0, 1), repeat=8):
        sig = tuple(bits[2 * i] ^ bits[2 * i + 1] for i in range(4))
        if all(not (bits[2 * i] and bits[2 * i + 1]) for i in range(4)) and sig in lists:
            out.add(bits)
    return frozenset(out)


def flip(w, f):
    return tuple(a ^ b for a, b in zip(w, f))


def fvec(g, h):
    f = [0] * 8
    f[coord(g)] ^= 1
    f[coord(h)] ^= 1
    return tuple(f)


def pay(O, g, h):
    f = fvec(g, h)
    return frozenset(w for w in O if flip(w, f) in O)


def lineage(O):
    return frozenset(tuple(w[2 * i] ^ w[2 * i + 1] for i in range(4)) for w in O)


def readings(O, sixes, names_groups):
    """sixes: group indices of the intact sixes read; names_groups: group index of every common
    name, for the menu (pairs of groups).  Returns {reading: bool}."""
    r = {}
    for s in sixes:
        if s % 4 == 3:
            r['six %d' % s] = any(w[coord(s)] for w in O)
        else:
            r['six %d' % s] = bool(O)
    # odd together: every output in the set odd at one vector; a third issue C can always be
    # balanced by its untouched fives, so it adds no condition beyond Omega nonempty
    for n in range(2, len(sixes) + 1):
        for T in combinations(sorted(sixes), n):
            outs = [s for s in T if s % 4 == 3]
            r['together ' + '+'.join(map(str, T))] = any(all(w[coord(s)] for s in outs) for w in O)
    for gs in names_groups:
        g, h = gs
        r['pair %d-%d' % (g, h)] = bool(pay(O, g, h)) if g != h else bool(O)
    return r


def predict(lists, Ga, Gb, sixes, group_pairs):
    """Predicted readings at S, S_a, S_b, S_ab for drawn payments in group pairs Ga, Gb."""
    O = omega(lists)
    Oa, Ob = pay(O, *Ga), pay(O, *Gb)
    Oab = pay(Oa, *Gb)
    return dict(S=readings(O, sixes, group_pairs), a=readings(Oa, sixes, group_pairs),
                b=readings(Ob, sixes, group_pairs), ab=readings(Oab, sixes, group_pairs),
                legal_ab=bool(Oab), lists=dict(S=sorted(lineage(O)), a=sorted(lineage(Oa)),
                                               b=sorted(lineage(Ob)), ab=sorted(lineage(Oab))))


def joint(pred):
    if not pred['legal_ab']:
        return []
    return sorted(k for k in pred['ab'] if pred['a'][k] and pred['b'][k] and not pred['ab'][k])


if __name__ == '__main__':
    groups = range(16)
    gp = [(g, h) for g in groups for h in groups if g <= h]
    for name, lists in LISTS.items():
        n = sum(1 for i, A in enumerate(gp) for B in gp[i:]
                if joint(predict(lists, A, B, [3, 7, 11, 15, 2, 6, 10, 14], [(g, h) for g, h in gp if g != h])))
        print(name, 'unordered pairs of group pairs with a predicted joint effect:', n)
