"""Referee R1: the local completion table, recomputed from proof.md's definitions (no authors' code imported).
Status of a block with sign colour c: M = (c,c,c); N(k) = place k has not-c, the other two c.
Link X -> Y: knots (x0,y1,y2), (x1,y0,y2), (x2,y0,y1); colours: sigma(X) = sigma(Y)+1.
Meeting: inner names p,q,r,q2,r2,p2; x=(p,q,r), y=(p,q2,r2), z=(p2,q2,r2); medium knots (p2,q,r2), (p2,q2,r);
links IN1->x, IN2->y, z->OUT; colours sigma(x)=sigma(z)+1, sigma(y)=sigma(z), so sigma(IN1)=sigma(z),
sigma(IN2)=sigma(z)+1, sigma(OUT)=sigma(z)+1."""
from itertools import product
import json

ST = ['M', 'N0', 'N1', 'N2']
def vals(s, c):
    if s == 'M': return (c, c, c)
    k = int(s[1]); return tuple(1 - c if i == k else c for i in range(3))
def nae(a, b, c): return not (a == b == c)
def link_ok(X, Y): return nae(X[0], Y[1], Y[2]) and nae(X[1], Y[0], Y[2]) and nae(X[2], Y[0], Y[1])

out = {}
# links
bad_link = []
for c in (0, 1):
    for sx, sy in product(ST, ST):
        ok = link_ok(vals(sx, c), vals(sy, 1 - c))
        rule = (sy != 'M' or sx == 'M') and not (sx != 'M' and sy != 'M' and sx == sy)
        if ok != rule: bad_link.append((c, sx, sy, ok))
out['link_cases'] = 32; out['link_mismatch'] = bad_link

# meetings: for each status triple, the set of inner completions
def completions(s1, s2, so, cz):
    IN1, IN2, OUT = vals(s1, cz), vals(s2, 1 - cz), vals(so, 1 - cz)
    res = []
    for p, q, r, q2, r2, p2 in product((0, 1), repeat=6):
        if not (nae(p2, q, r2) and nae(p2, q2, r)): continue
        if link_ok(IN1, (p, q, r)) and link_ok(IN2, (p, q2, r2)) and link_ok((p2, q2, r2), OUT):
            res.append((p, q, r, q2, r2, p2))
    return res
fails = []; table = {}
for cz in (0, 1):
    for s1, s2, so in product(ST, ST, ST):
        comp = completions(s1, s2, so, cz)
        table[(cz, s1, s2, so)] = comp
        rule = not (so == 'M' and s1 != 'M' and s2 != 'M')
        if bool(comp) != rule: fails.append((cz, s1, s2, so, bool(comp)))
out['meeting_cases'] = len(table)
out['meeting_mismatch_all'] = fails
out['meeting_mismatch_without_N0_input'] = [f for f in fails if f[1] != 'N0' and f[2] != 'N0']
# the wrong-colour variant (y flips too) to show the colour lemma matters
fails_wrong = 0
for cz in (0, 1):
    for s1, s2, so in product(['M', 'N1', 'N2'], ['M', 'N1', 'N2'], ST):
        IN1, IN2, OUT = vals(s1, cz), vals(s2, cz), vals(so, 1 - cz)
        ok = any(nae(p2, q, r2) and nae(p2, q2, r) and link_ok(IN1, (p, q, r)) and link_ok(IN2, (p, q2, r2)) and link_ok((p2, q2, r2), OUT)
                 for p, q, r, q2, r2, p2 in product((0, 1), repeat=6))
        rule = not (so == 'M' and s1 != 'M' and s2 != 'M')
        fails_wrong += ok != rule
out['wrong_colour_y_mismatches'] = fails_wrong
# inner blocks: when can x, y, z be one-colour (inputs in M/N1/N2, OUT anything)?
inner = {'x': [], 'y': [], 'z': []}
for cz in (0, 1):
    for s1, s2, so in product(['M', 'N1', 'N2'], ['M', 'N1', 'N2'], ST):
        comp = table[(cz, s1, s2, so)]
        if not comp: continue
        cx = any(c[0] == c[1] == c[2] for c in comp); cy = any(c[0] == c[3] == c[4] for c in comp); czz = any(c[5] == c[3] == c[4] for c in comp)
        # closure rule for inner blocks: x forbidden iff IN1 forbidden (N); y iff IN2 N; z iff both N
        rx = s1 == 'M'; ry = s2 == 'M'; rz = s1 == 'M' or s2 == 'M'
        if cx != rx: inner['x'].append((cz, s1, s2, so, cx))
        if cy != ry: inner['y'].append((cz, s1, s2, so, cy))
        if czz != rz: inner['z'].append((cz, s1, s2, so, czz))
out['inner_rule_mismatch'] = inner
# why N0 fails: show a witness case analysis for (N0, N0, N1)
out['example_N0N0N1_completions'] = len(table[(0, 'N0', 'N0', 'N1')])
print(json.dumps(out, indent=1, default=str))
