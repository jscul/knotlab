"""Referee R1, claim 5 (symbolic) and witness ranks on multigraphs the law never makes (K4, a plain ring)."""
import sympy as sp
from gmodel import K_rank
a12, a13, a14, a23, a24, a34 = sp.symbols('a12 a13 a14 a23 a24 a34')
A = sp.Matrix([[0, a12, a13, a14], [-a12, 0, a23, a24], [-a13, -a23, 0, a34], [-a14, -a24, -a34, 0]])
p, q, r = a12 * a34, a13 * a24, a14 * a23
print('Pf^2 == det:', sp.expand((p - q + r) ** 2 - A.det()) == 0)
blk = lambda R, C: A.extract(R, C).det()
print('det block 12|34 =', sp.factor(blk([0, 1], [2, 3])), ' == q - r:', sp.expand(blk([0, 1], [2, 3]) - (q - r)) == 0)
print('det block 13|24 =', sp.factor(blk([0, 2], [1, 3])), ' == p + r:', sp.expand(blk([0, 2], [1, 3]) - (p + r)) == 0)
print('det block 14|23 =', sp.factor(blk([0, 3], [1, 2])), ' == q - p:', sp.expand(blk([0, 3], [1, 2]) - (q - p)) == 0)
# uniform reading: block across pairing pi has rank one iff Pf equals the signed term of the matching pi
# (12|34 -> +p, 13|24 -> -q, 14|23 -> +r), i.e. iff the other two signed terms cancel
Pf = p - q + r
print('12|34: det = -(Pf - p):', sp.expand(blk([0, 1], [2, 3]) + (Pf - p)) == 0)
print('13|24: det =  (Pf + q):', sp.expand(blk([0, 2], [1, 3]) - (Pf + q)) == 0)
print('14|23: det = -(Pf - r):', sp.expand(blk([0, 3], [1, 2]) + (Pf - r)) == 0)
# all three rank one forces Pf = 0
sol = sp.solve([q - r, p + r, q - p], [p, q, r], dict=True)
print('all three rank-one conditions as linear equations in p,q,r ->', sol)
# synthetic multigraphs: witness ranks at the three pairings via the four-state model
for name, mult in [('K4, single links', {(0, 1): 1, (0, 2): 1, (0, 3): 1, (1, 2): 1, (1, 3): 1, (2, 3): 1}),
                   ('K4, link 01 doubled', {(0, 1): 2, (0, 2): 1, (0, 3): 1, (1, 2): 1, (1, 3): 1, (2, 3): 1}),
                   ('plain ring 0-1-2-3, single links', {(0, 1): 1, (1, 2): 1, (2, 3): 1, (0, 3): 1}),
                   ('ring 0-1-2-3, opposite links 01, 23 doubled', {(0, 1): 2, (1, 2): 1, (2, 3): 2, (0, 3): 1}),
                   ('ring 0-1-2-3 + chord 02, all single', {(0, 1): 1, (1, 2): 1, (2, 3): 1, (0, 3): 1, (0, 2): 1})]:
    print(name, {'01|23': K_rank(4, mult, {0, 1}), '02|13': K_rank(4, mult, {0, 2}), '03|12': K_rank(4, mult, {0, 3})})
