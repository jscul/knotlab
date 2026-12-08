"""After the referee: does any stage of these histories force the exclusive-or of any set of names? The forced
exclusive-ors are the vectors orthogonal to every difference of two allowed states (the literature's affine hull), so the
stage forces none exactly when the differences of its states span every name. States are drawn with a few random
assumptions each (the solver ignores phases without assumptions); the rank is taken by elimination over two values. If the
rank falls short, each vector orthogonal to the span is checked by SAT (a state giving its exclusive-or the other value is
added) until the span is full or a forced exclusive-or is proved. A prefix of a history allows every
state the whole history allows, so a full rank at the last knot covers every earlier stage too.
Run from the repository root:
  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/wholestage.py
"""
from pathlib import Path
import gzip
import json
import random

from pysat.solvers import Cadical195

ROOT = Path(__file__).resolve().parents[2]
H = [f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz' for s in (0, 2, 6, 8, 9, 10, 15, 16)]
H += [f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz' for s in (1, 3, 4, 6, 7, 8, 9, 10, 11, 14, 16, 17, 21, 24, 31, 33)]


def rank_of_differences(kn, rng, extra=64):
    names = sorted({v for k in kn for v in k}); idx = {v: i for i, v in enumerate(names)}
    s = Cadical195()
    for k in kn:
        s.add_clause([v + 1 for v in k]); s.add_clause([-(v + 1) for v in k])
    basis = {}   # pivot bit -> vector
    first = None; tries = 0; added = 0
    while added < len(names) + extra and tries < 50 * len(names):
        tries += 1
        ass = [(v + 1) if rng.random() < 0.5 else -(v + 1) for v in rng.sample(names, min(6, len(names)))]
        if not s.solve(assumptions=ass):
            continue
        m = s.get_model()
        x = 0
        for v in names:
            if m[v] > 0:
                x |= 1 << idx[v]
        if first is None:
            first = x; continue
        d = x ^ first; added += 1
        while d:
            p = d.bit_length() - 1
            if p in basis:
                d ^= basis[p]
            else:
                basis[p] = d; break
        if len(basis) == len(names):
            break
    forced = []
    while len(basis) < len(names):
        v = complement(basis, len(names))[0]
        T = [names[i] for i in range(len(names)) if v >> i & 1]
        c = bin(v & first).count('1') % 2
        w = witness(kn, T, 1 - c)
        if w is None:
            forced.append(T); break
        x = 0
        for u in names:
            if w[u] > 0:
                x |= 1 << idx[u]
        d = x ^ first
        while d:
            p = d.bit_length() - 1
            if p in basis:
                d ^= basis[p]
            else:
                basis[p] = d; break
    s.delete()
    return len(names), len(basis), forced


def complement(basis, n):
    piv = {}
    for r in basis.values():
        for p, b in piv.items():
            if r >> p & 1:
                r ^= b
        if r:
            p = r.bit_length() - 1
            for q in list(piv):
                if piv[q] >> p & 1:
                    piv[q] ^= r
            piv[p] = r
    out = []
    for f in (i for i in range(n) if i not in piv):
        v = 1 << f
        for p, r in piv.items():
            if r >> f & 1:
                v |= 1 << p
        out.append(v)
    return out


def witness(kn, T, value):
    """A state whose exclusive-or over T is value, or None."""
    top = max(v for k in kn for v in k) + 2
    cl = [[v + 1 for v in k] for k in kn] + [[-(v + 1) for v in k] for k in kn]
    prev = T[0] + 1
    for u in T[1:]:
        z = top; top += 1
        cl += [[-z, prev, u + 1], [-z, -prev, -(u + 1)], [z, -prev, u + 1], [z, prev, -(u + 1)]]
        prev = z
    cl.append([prev] if value else [-prev])
    s = Cadical195(bootstrap_with=cl)
    ok = s.solve(); m = s.get_model() if ok else None; s.delete()
    return m


def main():
    rng = random.Random(11)
    out = []
    for p in H:
        h = json.loads(gzip.decompress((ROOT / p).read_bytes()))
        kn = [tuple(sorted(k)) for k in h['start']] + [tuple(k) for k in h['accepted']]
        n, r, forced = rank_of_differences(kn, rng)
        out.append({'history': p, 'knots': len(kn), 'names': n, 'rank': r, 'forced_xor': forced})
        print(Path(p).name, len(kn), n, r, len(forced))
    (Path(__file__).resolve().parent / 'wholestage.json').write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
