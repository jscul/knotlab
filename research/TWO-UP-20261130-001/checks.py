"""checks.py OUT.json: the advisor's two small hand claims, read exactly.  TWO-UP-20261130-001; README.md.

T3  On the bare chain of six knots, [4 = 5 = 10], [7 = 11 = 12] and [2 = 3 = 8] form a bond that closes through a knot.
T4  On the bare chain of four knots (one copy of the advisor's counterfeit), [1 = 2 = 3], [0 = 6] and [4 = 7 = 8] form a
    bond missing exactly 111.
Each: the words the three agreements take on the allowed states, whether every two are free, whether any is a function of
one knot's values, and which laws are needed for the missing word."""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'RING-BOND-20261127-001'))
import ringbond as RB
import numpy as np


def read(L, carriers):
    S = tuple((2 * i, 2 * i + 1, 2 * i + 2) for i in range(L)); st = RB.Stage(S, 'nae')
    def vals(mask_states):
        out = []
        for C in carriers:
            b = [st.bits(x, mask_states) for x in C]; v = np.ones(len(mask_states), dtype=bool)
            for y in b[1:]: v &= (y == b[0])
            out.append(v)
        return out
    A = st.A; V = vals(A)
    words = sorted(set(zip(*[v.astype(int).tolist() for v in V])))
    missing = sorted(set(itertools.product((0, 1), repeat=3)) - set(words))
    free = all(len(set(zip(V[i].tolist(), V[j].tolist()))) == 4 for i, j in ((0, 1), (0, 2), (1, 2)))
    read_at = [bool(st.read_at(np.isin(st.states, A[v]))) for v in V]
    need = []
    for q in range(L):
        Aq = st.states[st.allowed | (st.broken == q)]; Vq = vals(Aq)
        if set(zip(*[v.astype(int).tolist() for v in Vq])) - set(words): need.append(q)
    return {'knots': L, 'carriers': carriers, 'missing': ['%d%d%d' % m for m in missing], 'pairs free': free,
            'read at a knot': read_at, 'laws needed': need}


if __name__ == '__main__':
    out = {'T3 closing through a knot': read(6, [[4, 5, 10], [7, 11, 12], [2, 3, 8]]),
           'T4 one copy of the counterfeit': read(4, [[1, 2, 3], [0, 6], [4, 7, 8]])}
    json.dump(out, open(sys.argv[1], 'w'), indent=1); print(json.dumps(out, indent=1))
