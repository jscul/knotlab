"""Rational drift and polynomial check, including the unbounded range."""
from fractions import Fraction as F
from math import comb
from prices import values

v = values(F(1), F(0))
slope = F('.184')
assert v[:7] == list(map(F, ('1','1','.4','.28','.16','.12','.08')))
assert all(v[r] <= v[6] + slope*(6-r) for r in range(7))
p = F('.152')
assert 3*v[6] + 2*slope == 4*p
assert 7*v[6] + 2*slope == 12*p - F('.896')
assert F('.896') >= p*5
alpha = {2:F(1),3:F(3,7),4:F(3,14),5:F(5,42)}
b = {2:F(5),3:F(2),4:F('1.25'),5:F('.82')}
for r in (3,4,5):
    assert alpha[r]*(r+4) == alpha[r-1]*r
    u = alpha[r]*(r+5)*(r+2)+2*r*b[r-1]-2*(r+6)*b[r]
    initial = alpha[r]*(r+5)*(r+2)*(r+6)-b[r]*(r+6)*(r+5)
    assert u>=0 and initial>=0
    print('single',r,'slope',u,'initial',initial)
assert sum(v[i] for i in (5,6,3,2,3,3,6,6))-4*v[4]+9*v[6] == F('1.68')


def gap(n):
    m = 16+4*n
    denom = comb(m,2)*comb(m+4,2)
    old = F('50.4')-F('24.84')*n+F('3.744')*n*n
    extra = 48*((360*comb(n,2)+540*n)*p*(m+4)
                +384*comb(n,4)*(F('.32')*n+F('1.68')))
    new = old+24*n-48*n*p*((m-4)*alpha[5]-b[5])
    return new*denom-extra,denom


def all_later(start, allowance):
    # Clearing the positive denominator gives degree at most six.
    y = [gap(n)[0]-allowance*n*n*gap(n)[1] for n in range(start,start+8)]
    for j in range(7):
        assert y[0] > 0, (j,y[0])
        y = [z-x for x,z in zip(y,y[1:])]
    assert y == [0]


assert all(gap(n)[0] > 0 for n in range(1,32))
all_later(32,F(0))
all_later(256,F('.16'))
d = 32768
# d may occur twice. Four successive indices may have the same exponent.
tail = 2*(F(64,d+7)+68*F(16,17)**(d//4))
assert tail < F('.004')
assert 48*p*(4+F(12,256))*F('.004') < F('.16')
print('all widths passed, including the tail')
