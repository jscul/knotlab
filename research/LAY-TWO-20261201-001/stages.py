"""stages.py: the target stages and the controls for roles.py.  LAY-TWO-20261201-001; README.md.

  L16-abcd   the 16-law two-layer stage: four four-law covers on the four crossing triples (0,2,4) (0,3,5) (1,2,5) (1,3,4)
             of six held blocks {0,1,2} {3,4,5} ... {15,16,17}, which meet pairwise in one block; member 0 of each block is
             shared by the two covers through it, the first cover uses member 1 privately and the second member 2.  Digit
             a, b, c, d is 0 when that cover keeps the law on its three shared members (the advisor's layout, L16-0000) and
             1 when it keeps the law on its three private members.
  C24        the TWO-STACK 24-knot carrier (two_stack.py, variant 'four')
  C27        the TWO-STACK referee's 27-knot carrier (referee-R1/three_argument.md, the table)
  C36        the TWO-STACK 36-knot carrier (two_stack.py, variant 'six')
  grown:FORM:START:ROUNDS:SEED   a stage grown by the engine (pm.py) from census start START, every take drawn
             uniformly with SEED; FORM is FLOOR0 or FLOOR1 (a positive control: the search must find it)."""
import sys, itertools, random
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]

BLOCKS16 = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10, 11), (12, 13, 14), (15, 16, 17)]
TRIPLES16 = [(0, 2, 4), (0, 3, 5), (1, 2, 5), (1, 3, 4)]
UPPER16 = [(0, 1), (2, 3), (4, 5)]          # held blocks of each upper group; each group has one more, unheld, block


def l16(orient):
    use = Counter(); laws = []
    for t, o in zip(TRIPLES16, orient):
        S = [BLOCKS16[b][0] for b in t]; Pv = []
        for b in t:
            use[b] += 1; Pv.append(BLOCKS16[b][use[b]])
        M = [(S[i], Pv[i]) for i in range(3)]
        for a, b, c in itertools.product((0, 1), repeat=3):
            if (a + b + c) % 2 == o:
                laws.append((M[0][a], M[1][b], M[2][c]))
    return laws


def c24():
    UP = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]
    use = [0] * 9; laws = []
    for u, v, w in UP:
        P, Q, R = [[3 * b + j for j in ((0, 1) if use[b] == 0 else (1, 2))] for b in (u, v, w)]
        for b in (u, v, w):
            use[b] += 1
        laws += [(P[0], Q[0], R[0]), (P[0], Q[1], R[1]), (P[1], Q[0], R[1]), (P[1], Q[1], R[0])]
    return laws


def c36():
    UP = [(0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6)]
    laws = []
    for u, v, w in UP:
        U, V, W = [[3 * b + j for j in range(3)] for b in (u, v, w)]
        laws += [(U[0], V[0], W[0]), (U[1], V[1], W[1]), (U[2], V[2], W[2]), (U[0], V[0], W[1]), (U[1], V[1], W[2]), (U[2], V[2], W[0])]
    return laws


def c27():
    A = lambda i, p: 3 * (i % 3) + p
    B = lambda i, q: 3 * (3 + i % 3) + q
    C = lambda i, m: 3 * (6 + i % 3) + m
    table = {(0, 0): (0, 0), (0, 1): (1, 0), (0, 2): (1, 1), (1, 0): (1, 1), (1, 1): (0, 2), (1, 2): (0, 0),
             (2, 0): (0, 2), (2, 1): (1, 1), (2, 2): (1, 2)}
    laws = []
    for i in range(3):
        for (p, q), (di, m) in table.items():
            laws.append((A(i, p), B(i, q), C(i + di, m)))
    return laws


def grown(form, start, rounds, seed):
    sys.path.insert(0, str(ROOT / 'experiments/PARTS-MEET-AGAIN-20261124-001A/PARTS-MEET-AGAIN-20261124-001A-E001_meet_again'))
    sys.path.insert(0, str(ROOT / 'research/FORBID-EDITS-20261126-001'))
    import pm, forbid as F
    law = pm.Law(ration=form, treatment='CANCEL-OFFSHOOT', take='MET', choice='OLDEST')
    rng = random.Random(seed)
    S = pm.from_stars(F.supports_of(F.census()[start]))
    for t in range(rounds):
        r = pm.round_step(S, law, {'chooser': lambda key, c: c[rng.randrange(len(c))]})
        if r['stopped'] or not r['births']:
            break
    ks = S.knots()
    return [tuple(sorted(S.places[u])) for u in ks], [S.made[u] if u >= S.n_start else 0 for u in ks]


def get(name):
    if name.startswith('L16-'):
        return l16(tuple(int(c) for c in name[4:]))
    if name == 'C24':
        return c24()
    if name == 'C27':
        return c27()
    if name == 'C36':
        return c36()
    if name.startswith('grown:'):
        _, form, start, rounds, seed = name.split(':')
        return grown(form, int(start), int(rounds), int(seed))[0]
    raise KeyError(name)


if __name__ == '__main__':
    for nm in ['L16-0000', 'L16-1111', 'C24', 'C27', 'C36']:
        L = get(nm); h = Counter(d for l in L for d in l)
        print(nm, len(L), 'laws', len(h), 'distinctions', 'holders', sorted(Counter(h.values()).items()),
              'excess', sum(max(0, v - 2) for v in h.values()), 'bound', len(L) - 2)
