"""Referee R1: every exclusive-or of names that a whole stage forces, exactly, by linear algebra over two values plus SAT.

A four-name full parity class on S means the exclusive-or of S takes one value in every state of the stage. Such forced
exclusive-ors form a linear space: those u with u . (x + x0) = 0 for every state x (x0 one fixed state). Gather states,
take the span of their differences, and test each vector of the span's orthogonal complement by SAT (is there a state on
which that exclusive-or takes the other value?). A state found enlarges the span; when every basis vector of the complement
is refused, the complement is exactly the space of forced exclusive-ors of the stage. Then list its vectors of weight 2,
3 and 4 (weight 4 with every three-name part free is a full class). No window and no pinning: the whole stage is read.

  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/referee-R1/global_parity.py OUT.json HISTORY:READ [HISTORY:READ ...]
"""
import json
import random
import sys
import time
from itertools import combinations
from pathlib import Path

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mysat import stage  # noqa: E402


def rref_insert(basis, v):
    """basis: dict pivot -> vector (ints as bit sets), kept reduced at pivots. Returns True when v was independent."""
    for p, b in basis.items():
        if v >> p & 1:
            v ^= b
    if not v:
        return False
    p = v.bit_length() - 1
    for q in list(basis):
        if basis[q] >> p & 1:
            basis[q] ^= v
    basis[p] = v
    return True


def complement(basis, n):
    """Basis of {u : u . b = 0 for every b in the span}, from a fully reduced basis with pivots."""
    piv = set(basis)
    out = []
    for f in range(n):
        if f in piv:
            continue
        u = 1 << f
        for p, b in basis.items():
            if b >> f & 1:
                u |= 1 << p
        out.append(u)
    return out


def read_stage(hist, read, rng):
    kn = stage(hist, read, check_birth_order='control' not in hist)
    names = sorted({v for k in kn for v in k})
    n = len(names)
    ix = {v: i for i, v in enumerate(names)}
    s = Glucose4()
    for k in kn:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    top = max(names) + 1
    calls = 0

    def state(assumptions=()):
        nonlocal calls
        calls += 1
        if not s.solve(assumptions=list(assumptions)):
            return None
        m = s.get_model()
        return sum(1 << ix[v] for v in names if m[v] > 0)

    s.set_phases([(v + 1) if rng.random() < 0.5 else -(v + 1) for v in names])
    x0 = state()
    basis = {}
    for r in range(4 * n):
        s.set_phases([(v + 1) if rng.random() < 0.5 else -(v + 1) for v in names])
        rref_insert(basis, state() ^ x0)
    sampled_rank = len(basis)
    refused = 0
    while True:
        comp = complement(basis, n)
        grew = False
        for u in comp:
            members = [names[i] for i in range(n) if u >> i & 1]
            c0 = bin(u & x0).count('1') & 1
            # Tseitin chain for the exclusive-or of the members (definitions only), then ask for the other value
            t_prev = members[0] + 1
            for v in members[1:]:
                top += 1; t = top
                a, b = t_prev, v + 1
                s.add_clause([-t, a, b]); s.add_clause([-t, -a, -b]); s.add_clause([t, -a, b]); s.add_clause([t, a, -b])
                t_prev = t
            x = state([t_prev if c0 == 0 else -t_prev])
            if x is None:
                refused += 1
                continue
            rref_insert(basis, x ^ x0)
            grew = True
            break
        if not grew:
            break
    comp = complement(basis, n)
    # every vector of the forced space of weight 2, 3 or 4
    low = []
    d = len(comp)
    if d <= 22:
        for mask in range(1, 1 << d):
            u = 0
            for j in range(d):
                if mask >> j & 1:
                    u ^= comp[j]
            w = bin(u).count('1')
            if w <= 4:
                low.append(sorted(names[i] for i in range(n) if u >> i & 1))
    s.delete()
    return {'history': hist, 'read': read, 'knots': len(kn), 'names': n, 'sampled_rank': sampled_rank,
            'final_rank': len(basis), 'forced_xor_dimension': d, 'refusals': refused, 'sat_calls': calls,
            'forced_xors_of_weight_4_or_less': low if d <= 22 else 'dimension too large to enumerate',
            'forced_space_basis_weights': sorted(bin(u).count('1') for u in comp)}


def main():
    out = Path(sys.argv[1])
    rng = random.Random(3)
    res = []
    for arg in sys.argv[2:]:
        hist, read = arg.rsplit(':', 1)
        t0 = time.time()
        r = read_stage(hist, int(read), rng)
        r['seconds'] = round(time.time() - t0, 1)
        res.append(r)
        print({k: v for k, v in r.items() if k != 'forced_space_basis_weights'}, flush=True)
        out.write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
