"""Referee R1, point 1: the link and meeting inclusions by enumeration."""
from itertools import product
nae = lambda a, b, c: not (a == b == c)
# link X -> Y
bad = 0; flipped = True
for x0, x1, x2, y0, y1, y2 in product((0, 1), repeat=6):
    if not (nae(x0, y1, y2) and nae(x1, y0, y2) and nae(x2, y0, y1)): continue
    if y0 == y1 == y2:
        if not (x0 == x1 == x2 == 1 - y0): bad += 1
print('link: states where Y one-colour v but X not one-colour not-v:', bad)
# meeting
bad = 0; xonly = yonly = both = 0; zmono_xmono_only_possible = False
for p, q, r, q2, r2, p2 in product((0, 1), repeat=6):
    if not (nae(p2, q, r2) and nae(p2, q2, r)): continue
    if p2 == q2 == r2:
        v = p2; xm = p == q == r == 1 - v; ym = p == q2 == r2 == v
        if not (xm or ym): bad += 1
        xonly += xm and not ym; yonly += ym and not xm; both += xm and ym
        # colours: x one-colour only in not-v, y only in v
        if (p == q == r == v) or (p == q2 == r2 == 1 - v): bad += 1
print('meeting: z one-colour v without (x one-colour not-v or y one-colour v):', bad, '| z mono with x only', xonly, 'y only', yonly, 'both', both)
# neither alone: states with z mono and x not mono (so forbidding x alone does not forbid z), and likewise for y
print('z mono, x not mono exists:', yonly > 0, '| z mono, y not mono exists:', xonly > 0)
