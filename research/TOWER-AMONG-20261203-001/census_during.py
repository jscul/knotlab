"""census_during.py: every single outside knot (x, y, o) arriving during the growth of the next layer.
TOWER-AMONG-20261203-001.

The tower P6 grows to P6^2 from the copy under (0, 3, 6) along the breadth-first order (a refused birth is skipped and
retried until nothing moves).  For every pair (x, y) of P6^2's 27 distinctions, the knot (x, y, o), o new, is proposed
at the first moment both x and y are held, through the gate; growth then continues.  Recorded: kept or refused, and the
tower laws left unborn.  The advisor's rule (Lemma T, `docs/ADVISOR_HIVEMIND.md`, 3 December 2026): with x, y the C
distinctions q, q', the knot is kept exactly when no pair (A[r], B[r]) with q, q' in its cube already has both laws
(A[r], B[r], C[q]), (A[r], B[r], C[q']) born, and then each of the 2^e such r loses its later law (e = equal letters of
q and q'); a pair not both C is kept and harmless.
Usage: census_during.py OUT"""
import sys, json, itertools
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import among as am
import run_a


def cube(p):
    return set(itertools.product(*[(d, (d + 1) % 3) for d in p]))


def main(outname):
    h = 1
    laws, n, cps = am.copies(h)
    side = n // 3
    order = run_a.bfs_rank(laws, cps[0], [i for i in range(len(laws)) if i not in set(cps[0])])
    word = lambda x: (x // side, (x % side // 3, x % 3))
    o = n
    with open(HERE / outname, 'w') as f:
        for x, y in itertools.combinations(range(n), 2):
            knots = [laws[i] for i in cps[0]]; placed = set(cps[0]); left = list(order)
            inserted = None; kept = None
            def held():
                return {z for t in knots for z in t}
            def try_insert():
                nonlocal inserted, kept
                if inserted is None and x in held() and y in held():
                    inserted = len(placed)
                    born = set(placed)
                    kept = am.faithful(knots + [(x, y, o)])
                    if kept:
                        knots.append((x, y, o))
                    return born
                return None
            born_at = try_insert()
            while left:
                moved = False
                for j in run_a.bfs_rank(laws, sorted(placed), left):
                    if held() & set(laws[j]) and am.faithful(knots + [laws[j]]):
                        knots.append(laws[j]); placed.add(j); left.remove(j); moved = True; break
                if not moved:
                    break
                b = try_insert()
                if b is not None:
                    born_at = b
            gx, qx = word(x); gy, qy = word(y)
            d = {'pair': [x, y], 'words': [[gx, qx], [gy, qy]], 'proposed after laws born': inserted,
                 'kept': kept, 'tower laws left unborn': len(left)}
            if gx == 2 and gy == 2:
                rs = [r for r in itertools.product(range(3), repeat=2) if {qx, qy} <= cube(r)]
                e = sum(a == b for a, b in zip(qx, qy))
                lawidx = {tuple(l): i for i, l in enumerate(laws)}
                def law(r, q):
                    return (r[0] * 3 + r[1], side + r[0] * 3 + r[1], 2 * side + q[0] * 3 + q[1])
                both = [r for r in rs if lawidx[law(r, qx)] in born_at and lawidx[law(r, qy)] in born_at]
                d.update({'equal letters e': e, 'common cubes': len(rs), 'common cubes with both laws born': len(both),
                          'rule: kept': not both, 'rule: left unborn': len(rs) if not both else 0})
            f.write(json.dumps(d) + '\n')


if __name__ == '__main__':
    main(sys.argv[1])
