"""Exact inequalities for the two bounds on wider returns. No history cutoff."""
from fractions import Fraction as F
from prices import values

q, a, c = F(99,100), F(9693,12500), F(513,25000)
v = values(1 + F(19,200), F(1,8) + F(19,200))
base = (2*v[5] + 5*(v[6]+c) + 9*a/4, v[4] + 2*(v[6]+c) + 3*a/4)
assert base == (F(135767,50000), F(53931,50000))
assert F(1293,1000) < 3*a
alpha = [None,None,1,F(3,7),F(3,14)]
b = [None,None,0,F(94,100),F(95,100)]

for r in (3,4):
    assert alpha[r]*(r+4) == alpha[r-1]*r
    # Slack times c-1 is increasing in m. At m=c check both affine endpoints.
    slope = alpha[r]*(r+5)*(r+2) + 2*r*b[r-1] - 2*(r+6)*b[r]
    bias = -2*r*(r+6)*b[r-1] + (r+6)*(r+7)*b[r]
    assert slope > 0 and slope*(r+6) + bias > 0
    print('affine slack',r,slope,bias)

def check(price, extra, expected):
    outgoing = (base[0],base[1]+extra[0],extra[1])
    assert all(u < q*w for u,w in zip(outgoing,price))
    # Price of the two nominated sixes together is at most one.
    numerator = (72*(price[0]+F(1,8)),72*price[1]+54,72*price[2])
    gap = tuple(q*d-n for d,n in zip((260,132,16),numerator))
    assert gap == tuple(map(F,expected))
    assert gap[2] > 0 and gap[1]**2 < 4*gap[0]*gap[2]
    print('maximum coefficient ratio',max(u/w for u,w in zip(outgoing,price)),
          'outside slack',gap)

check((3,F(11,10)+F(63,200),F(21,200)), (F(72,245),F(24,245)), ('32.4','-25.2','8.28'))
check((F('2.75'), F('1.41'), F('.168')), (a*(12*alpha[4]-b[4])/4,a*alpha[4]),
      ('50.4','-24.84','3.744'))
