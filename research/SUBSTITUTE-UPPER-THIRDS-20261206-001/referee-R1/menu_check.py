"""Claim 1 input check: recompute the legal old-third menu at the ten births with the referee's own
exact gate (no commit), and compare with research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json."""
import json
from math import comb

import nae
from nae import stage
from sim import Gate, TRI, tindex

base47, tape47, base139, tape139 = nae.lowers()
menu = nae.read(nae.ROOT / 'research/RANDOM-UPPER-JOIN-20261206-001/prices/alternative_menu.json')['rows']
out = []


def check_old(g, t):
    a, b, c = t
    g.act += 1
    act = g.act
    g.s.add_clause([a + 1, b + 1, c + 1, -act])
    g.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -act])
    eq = ~(g.B[a] ^ g.B[b]) & ~(g.B[a] ^ g.B[c])
    tri = TRI[:comb(g.n, 3)]
    reqw = g.wmask[:comb(g.n, 3)].copy()
    reqw[tindex(t)] = True
    miss = g.uncovered(tri, reqw, g.valid & ~eq)
    ok, models, wit = g.resolve(tri, miss, [act])
    g.s.add_clause([-act])
    for m in models:
        g.add_model(m)
    g.cap_pool()
    return ok, wit


for row in menu:
    n, age = row['lower_names'], row['age']
    base, tape = (base47, tape47) if n == 47 else (base139, tape139)
    knots = stage(base, tape[:age - 1])
    g = Gate(knots, age)
    (x, h), y, fresh = tape[age - 1]
    assert (x, h) == tuple(row['designated_payer']) and y == row['intended_old_third']
    legal, refused = [], {}
    for z in range(g.n):
        if z in (x, h):
            continue
        t = tuple(sorted((x, h, z)))
        if t in g.written:
            continue
        ok, wit = check_old(g, t)
        if ok:
            legal.append(z)
        else:
            refused[z] = wit
    theirs = sorted(row['other_legal_old_thirds'] + [y])
    res = {'n': n, 'age': age, 'names': g.n, 'legal_incl_intended': len(legal), 'matches_menu': sorted(legal) == theirs,
           'refused': {str(k): v for k, v in refused.items()},
           'author_refused': sorted(map(int, row['gate_refused_old_thirds']))}
    res['refused_set_matches'] = sorted(refused) == res['author_refused']
    out.append(res)
    print(n, age, res['legal_incl_intended'], res['matches_menu'], res['refused_set_matches'], flush=True)
(nae.HERE / 'menu_check.json').write_text(json.dumps(out, indent=1, default=str) + '\n')
