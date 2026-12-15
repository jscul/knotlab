"""Verify the three rational triples with terminal allowances at every cutoff."""
from decimal import Decimal
from fractions import Fraction as F
from sys import argv

from open import price_triple, six_price
from phase import phase_price
from stock import SCALE, price_groups


def check(rate, t, u, g, depth=44, triple_depth=30, phase_depth=16, width=88):
    rate, t, u, g = (F(Decimal(x)) for x in (rate, t, u, g))
    paid = 2/(2+rate)
    old = 12/(126+13*rate)
    general = old + paid/2 * max(1+u,t+12/(12+rate)*(1+u))
    internal = paid/2 * max(u,t+12/(12+rate)*u)
    assert t <= u <= F(5,2)*g and general <= g
    T,U,G = [int(a*SCALE) for a in (t,u,g)]
    assert all(F(n,SCALE)==a for n,a in zip((T,U,G),(t,u,g)))
    exposure = price_groups(rate,depth)
    triples = price_triple(rate,T,U,G,exposure,triple_depth)
    actual = six_price(rate,T,U,G,exposure,triples)/SCALE
    phase = phase_price(rate,T,G,U,phase_depth,width)
    print('rate',rate,'T U G',t,u,g,'internal K',internal)
    print('general',general,'T bill',actual,'phase maximum ratio',phase)
    print('T slack',float(t-actual),'phase slack',float(1-phase))
    if 'pilot' not in argv:
        assert actual <= t and phase <= 1


if __name__ == '__main__':
    if 'pilot' in argv:
        check('1.4','1','1.4','1.010',8,6,4,24)
    else:
        check('2','.2','.315','.412')
        check('1.4','1','1.4','1.010')
        check('1.2','8','10.7','5.91')
