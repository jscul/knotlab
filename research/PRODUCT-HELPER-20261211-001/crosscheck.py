"""Build the actual dependencies of a return directly, then check minimal supports.

From the repository root:
  prlimit --as=805306368 -- .venv/bin/python -B research/PRODUCT-HELPER-20261211-001/crosscheck.py
The finite reader is only an independent check of legality. Its choices are
never used to decide which ancestors to visit or which assignments to test.
"""
import argparse
import json
from itertools import product


def construct(m, core):
    triples = [(1, 2, u) for u in range(3, 3+core)]
    equations = []
    h, v, arrival, *guides = range(3, 8)
    helpers = {k: 8 if core == 6 else (k-2) % 5 + 3 for k in range(3, 8)}
    positions = [1, 2]
    claimed = set()

    def write(c, u, partner=None):
        d = len(triples)+3
        assert c != u and max(c, u) < d
        pair = tuple(sorted((c, u)))
        assert pair not in claimed
        claimed.add(pair)
        triples.extend(((c,u,d), (d,1,d+1)))
        equations.append((c,u,d+1))
        helpers[d+1] = c if partner is None else partner
        return d+1

    def advance(c, steps):
        for _ in range(steps):
            c = write(c, helpers[c])
        return c

    h = h1 = advance(h, 1)
    guards, uses, excess = [], [], []
    repair = []
    for n in range(m+1):
        i, e = 2**n, n%2
        while positions[e] < i:
            guides[e] = advance(guides[e], 1)
            positions[e] += 3
        assert positions[e] == i
        g = guides[e]
        high = advance(v, (5+2*e)*i)
        x = write(high, arrival, arrival)
        uses.append((h, x))
        after = write(h, x)
        if n == m:
            return triples, equations, [h1, *guards, h, x, after], uses, excess, repair
        p = write(g, high, g)
        q = write(x, p, p)
        r = write(q, g, q)
        guards.append(x)
        h = after
        for j in range(1,i+1):
            r = advance(r, 1)
            if j != i:
                if j <= 2:
                    guards.append(r)
                else:
                    excess.append(r)
                h = write(h, r)
        v = write(r, h, h)
        repair.append((x, q, r, after, h, v))
        arrival = advance(x, i)
    raise AssertionError


def supports(eq, obs, removed=None):
    # Minimal sets of measured true inputs that force each signal at fixed a.
    minimal = {u: {1 << i} for i, u in enumerate(obs)}
    for x, y, z in eq:
        if (x, y) == removed or z == removed:
            continue
        families = minimal.get(z, set()) | {
            f | g for f in minimal.get(x, ()) for g in minimal.get(y, ())}
        minimal[z] = {f for f in families if not any(
            g != f and g & f == g for g in families)}
    return {i: sorted(k for k in minimal[x] if k != 1 << i) for i, x in enumerate(obs)
            if len(minimal[x]) > 1}


def restores(eq, core, repair):
    seeds = set(range(3, core+3))
    def closure(removed=None, extra=()):
        yes = seeds.union(extra)
        for x, y, z in eq:
            if z != removed and x in yes and y in yes:
                yes.add(z)
        return yes
    intact = closure()
    assert len(intact) == core + len(eq)
    for j, (x,q,r,h1,h,v) in enumerate(repair):
        assert closure(x,[x]) == intact
        assert closure(h1,[h1]) == intact
        assert {r,q,x} <= closure(h1) and h not in closure(h1)
        for restore in ([], [q], [r], [h], [h,r], [v]):
            made = closure(x, restore)
            assert x not in made
            assert (h in made) == (h in restore)
            assert (r in made) == (r in restore or q in restore)
            assert (v in made) == (v in restore or (h in restore and r in restore))
            assert not any(row[-1] in made for row in repair[j+1:])


def run(m, core, read):
    trace, eq, obs, uses, excess, repair = construct(m, core)
    assert len(set(obs)) == len(obs) == (5 if m == 1 else 3*m+1)
    t = len(obs)-3
    earlier = (1 << t)-1
    # The transitive consequence for the last signal is essential to this check.
    expected = {t:[earlier], t+2:sorted([3 << t, earlier | (2 << t)])}
    assert supports(eq, obs) == expected
    for i, pair in enumerate(uses):
        assert supports(eq, obs, pair) == ({t:[earlier]} if i == m else {t+2:[3 << t]})
        # Its source has a different job. Once measured, it can be taken as input.
        assert supports(eq, obs, pair[1]) == expected
    for extra in excess:
        assert len(supports(eq, [*obs, extra])) >= 3
    if core == 6:
        # Change only the H advances. E is unobserved and may equal a.
        h_outputs = {obs[0]}
        for c,_,z in eq:
            if c in h_outputs:
                # V's two-step advance never has an H as the first input.
                h_outputs.add(z)
        assert len(h_outputs) == 2**m+1
        same_e = [(c, 8 if c in h_outputs else u, z) for c,u,z in eq]
        assert supports(same_e, obs) == {}
    restores(eq, core, repair)
    result = dict(seed_count=core, T=2**m, knots=len(trace), width=len(obs),
                  measured=obs, supports=expected, unnecessary_interior=len(excess),
                  separate_uses=len(uses), return_controls=len(repair))
    if read:
        from finite.reader import read_knots
        for j in range(1, len(trace)):
            pairs = read_knots(trace[:j],seed_count=core).pairs
            assert frozenset(trace[j][:2]) in pairs, (j,trace[j],pairs)
        final = read_knots(trace, seed_count=core)
        assert len(final.assignments) == 1
        interpretation = final.assignments[0]
        assert interpretation.a == 1 and interpretation.b == 2
        for x, y, z in eq:
            assert set(interpretation.producers[z].inputs) == {x,y}
        result['prefix_checks'] = len(trace)-1
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--through', type=int, default=5)
    p.add_argument('--read-through', type=int, default=5)
    args = p.parse_args()
    assert 1 <= args.through <= 8
    print(json.dumps([run(m, k, m <= args.read_through)
                      for m, k in product(range(1, args.through+1), (5,6))],indent=2))
