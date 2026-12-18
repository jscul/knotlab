"""Lemma 5.7's bound at the end of THIRD-KNOT's sixteen cap-three samples, from the pairs recorded by THIRD-KNOT's
referee (referee-R1/out/grow_ref_cap3_pairs.json, its own engine), with the referee R1's own rank code here."""
import json
import math

from eng import rank2

P = '/home/jscul/p-vs-np-contact-first/research/THIRD-KNOT-20261218-001/referee-R1/out/grow_ref_cap3_pairs.json'
d = json.load(open(P))
worst = -1e9
rows = []
for s in range(1, 17):
    pairs = d[f'{s}_menu']
    assert len(pairs) == 100
    hold = {n: [0] for n in range(1, 9)}
    knots = [list(range(1, 9))]
    nxt = 9
    for x, y in pairs:
        k = len(knots)
        assert len(hold[x]) < 3 and len(hold[y]) < 3 and x != y
        hold[x].append(k)
        hold[y].append(k)
        knots.append([x, y] + list(range(nxt, nxt + 6)))
        for f in range(nxt, nxt + 6):
            hold[f] = [k]
        nxt += 6
    K = len(knots)
    spent = [n for n in hold if len(hold[n]) >= 3]
    T = sum(1 for n in hold if len(hold[n]) == 2)
    own = [0] * K
    for n in hold:
        if len(hold[n]) == 1:
            own[hold[n][0]] += 1
    full = sum(1 for k in knots if all(len(hold[n]) < 3 for n in k))
    c = K - rank2([sum(1 << v for v in hold[n]) for n in spent])
    best = 0.0
    for t in range(2, 9):
        R = [v for v in range(K) if own[v] >= t]
        m = sum(1 << v for v in R)
        r = len(R) - rank2([sum(1 << v for v in hold[n]) & m for n in spent])
        val = -r + sum(math.log2(1 + 2.0 ** (2 - own[v])) for v in R)
        best = min(best, val)
    worst = max(worst, best)
    rows.append((s, len(spent), full, c, round(best, 3)))
print('seed, spent, full knots, c, log2 bound:', rows)
print(f"spent {min(r[1] for r in rows)}-{max(r[1] for r in rows)}, full {min(r[2] for r in rows)}-"
      f"{max(r[2] for r in rows)}, c min {min(r[3] for r in rows)}; worst log2 bound {worst:.4f}; "
      f"factor 1 + {2 ** worst / (1 - 2 * 2 ** worst):.4e}")
