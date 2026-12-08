"""Referee R1's own helpers (written independently; nothing imported from the authors' scripts).

A stage is a list of not-all-equal knots (a, b, c): the clauses (a or b or c) and (not a or not b or not c).
The stage at READ is every knot listed before the first knot holding a name >= READ.
Words on a set S = (s0, s1, ..., s_{k-1}) are written with s0 as the leftmost letter.
"""
import gzip
import json
from itertools import combinations, product
from pathlib import Path

from pysat.solvers import Glucose4

ROOT = Path(__file__).resolve().parents[3]


def load_knots(path):
    h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
    return [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]


def stage(path, read, check_birth_order=True):
    kn = load_knots(path)
    cut = None
    for i, k in enumerate(kn):
        if max(k) >= read:
            cut = i
            break
    assert cut is not None, 'no name reaches the read'
    if check_birth_order:
        # names are born in rising order: the first knot holding a name >= read holds exactly read as its new name
        seen = set()
        for k in kn[:cut + 1]:
            for v in sorted(k):
                if v not in seen:
                    assert v == len(seen), (k, v, len(seen))
                    seen.add(v)
        assert max(kn[cut]) == read, (kn[cut], read)
    return kn[:cut]


class Stage:
    def __init__(self, knots, solver=Glucose4):
        self.knots = knots
        self.names = sorted({v for k in knots for v in k})
        self.s = solver()
        for a, b, c in knots:
            self.s.add_clause([a + 1, b + 1, c + 1])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        self.calls = 0

    def sat(self, assign):
        """assign: dict name -> 0/1; True when some state of the stage agrees."""
        self.calls += 1
        return self.s.solve(assumptions=[(v + 1) if b else -(v + 1) for v, b in assign.items()])

    def model(self):
        m = self.s.get_model()
        return {v: (1 if m[v] > 0 else 0) for v in range(len(m))}

    def missed(self, S):
        out = []
        for w in product((0, 1), repeat=len(S)):
            if not self.sat(dict(zip(S, w))):
                out.append(''.join(map(str, w)))
        return out

    def parts_free(self, S):
        return all(not self.missed([v for v in S if v != u]) for u in S)

    def close(self):
        self.s.delete()


def flip(w):
    return ''.join('1' if c == '0' else '0' for c in w)


def klass(missed):
    reps = sorted({min(w, flip(w)) for w in missed})
    return [min(w.count('1'), len(w) - w.count('1')) for w in reps]


def lots_missed(missed):
    """For a four-name word list, the (pairing, lot) pairs whose four words are all missed.
    Pairings: 0 = s0s1|s2s3, 1 = s0s2|s1s3, 2 = s0s3|s1s2. Lot = (first pair equal?, second pair equal?)."""
    M = set(missed)
    pairings = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]
    out = []
    for pi, (p, q) in enumerate(pairings):
        for e1 in (True, False):
            for e2 in (True, False):
                words = [w for w in (''.join(x) for x in product('01', repeat=4))
                         if (w[p[0]] == w[p[1]]) == e1 and (w[q[0]] == w[q[1]]) == e2]
                if all(w in M for w in words):
                    out.append((pi, e1, e2))
    return out
