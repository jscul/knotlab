"""Local completion check for the exactness lemma (proof.md, "Exactness").
A block's status is M (one-colour, in the colour sigma gives it) or N(k) (not one-colour: the name in place k has the
opposite of the block's sigma-colour, the other two have it). For a meeting with input blocks IN1 (colour c0) and IN2 (colour not-c0; in a meeting y keeps z's colour and x flips it),
inner blocks x = (p,q,r), y = (p,q',r'), z = (p',q',r'), medium knots (p',q,r'), (p',q',r), and links IN1 -> x,
IN2 -> y, z -> OUT (OUT has colour not-c0), list for every status of IN1, IN2, OUT whether some values of the six inner
names satisfy every knot of the meeting and its three links. The lemma needs: possible exactly when OUT is not M, or
IN1 or IN2 is M.  Also checks a plain link X -> Y: possible exactly when Y is not M or X is M, and, when both are N, when
their odd places differ."""
from itertools import product

def block_vals(status, colour):
    if status == 'M': return (colour,) * 3
    k = int(status[1]); return tuple((1 - colour) if i == k else colour for i in range(3))

def link_ok(X, Y):
    """knots (x0,y1,y2), (x1,y0,y2), (x2,y0,y1) not all equal"""
    return all(not (X[k] == Y[i] == Y[j]) for k, (i, j) in ((0, (1, 2)), (1, (0, 2)), (2, (0, 1))))

S = ['M', 'N0', 'N1', 'N2']
bad = []
for c0 in (0, 1):
    for s1, s2, so in product(S, S, S):
        IN1, IN2, OUT = block_vals(s1, c0), block_vals(s2, 1 - c0), block_vals(so, 1 - c0)
        ok = False
        for p, q, r, q2, r2, p2 in product((0, 1), repeat=6):
            if p2 == q == r2 or p2 == q2 == r: continue
            if link_ok(IN1, (p, q, r)) and link_ok(IN2, (p, q2, r2)) and link_ok((p2, q2, r2), OUT):
                ok = True; break
        want = not (so == 'M' and s1 != 'M' and s2 != 'M')
        if ok != want: bad.append((c0, s1, s2, so, ok))
print('meeting: combinations where completion differs from the rule:', bad if bad else 'none (128 checked)')
badl = []
for c in (0, 1):
    for sx, sy in product(S, S):
        X, Y = block_vals(sx, c), block_vals(sy, 1 - c)
        ok = link_ok(X, Y)
        want = (sy != 'M' or sx == 'M') and not (sx != 'M' and sy != 'M' and sx == sy)
        if ok != want: badl.append((c, sx, sy, ok))
print('link: combinations differing from the rule:', badl if badl else 'none (32 checked)')
assert bad, 'expected failures with an input of odd place 0'
assert all(b[1] == 'N0' or b[2] == 'N0' for b in bad), 'a failure without an N0 input'
print('every failing meeting case has an input with odd place 0:', len(bad), 'cases')
