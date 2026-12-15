"""Refine TWO-RETURNS-20261215-001/pair/bill.py at the same rate 10/3."""
from fractions import Fraction as F

r = F(10, 3)
p = 2/(2+r)
a = (6+r)/6
b = (10+r)*a/10
h3 = 14/(14+r)/b
h4 = h3*18/(18+r)
h5 = h4*22/(22+r)
T = F(2572, 1000)
G = F(2255,1000)
U = F(5264,1000)
assert U <= F(5, 2)*G
# General cut. One untapped two-input issue remains with probability >= r/(12+r).
g = 1+p/2*max(U, T+U*12/(12+r))
assert g <= G

# Two factors when the older fixes first.
reserve = [F(1), F(17, 10), b+28/(28+r)]
assert reserve[1] >= a
for H, cur, nxt in zip([6,10], reserve, reserve[1:]):
    assert H*((H-1)*(nxt-cur)-8*(cur-1)) <= r*cur*(H+3)
u = 1 + T + F(3,4)*G
assert u <= U

# Standalone mixed six at every finite horizon.
w = F(66,100)*G
e = T+p*U
d = 6/(6+r)*max(U+p*T,e)
c = T*(45*b+43*a+66)/(153+17*r/2) + p*T + 18*U/(18+r)
loose = 2*p*U + 12*T/(28+5*r)
y = (6*c+40*d+45*(b*T+loose))/91
old = (30*c+36*(w+p*T)+24*e+(3*T+U))/91
cross = (33*(w+p*T)+3*e+55*d)/91
first = h4+h5+F(128,455)*(h3-h5)
t = first+h3*(15*y+6*old+24*cross)/45
for charge, ceiling in [(g,G),(u,U),(t,T)]:
    print(charge, float(charge), ceiling)
    assert charge <= ceiling
pool = F(678125405,10**10)
pair = 10*pool*p*T
total = pair + F(2869,8316)
print('pair', pair, float(pair))
print('combined',total,float(total))
assert total<1
