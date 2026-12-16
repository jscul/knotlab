"""Second payment from the newest issue, no opening birth marks needed."""
from fractions import Fraction as Q
from itertools import combinations
from readers import law


def run(b,pilot):
    t=law.place(tuple(int(w%2==b and 0<w<6) for w in range(7)),8)
    for i in range(3):
        t=law.pay(t,3+2*i,4+2*i,9+6*i)
    assert law.menu(t)[-1]==153
    cost=Q()
    classes={}
    for p in combinations(range(9,27),2):
        u,v=law.step(t,p,27)
        assert u and Q(v['named'])==Q(1,153)
        d=law.menu(u)[1]
        assert len({d[j] for j in range(27,33)})==1
        price=Q(6*5,22*d[27])
        cost+=Q(v['named'])*price
        classes[d[27]+1]=classes.get(d[27]+1,0)+1
        if pilot and p==(9,15):break
    print(b,cost,classes)
    return cost


if __name__=='__main__':
    import sys
    short='--pilot' in sys.argv
    a,b=(run(i,short) for i in range(2))
    if not short:
        assert (a,b)==(Q(109,1309),Q(5,77))
        assert (a-b)*Q(18,300)*Q(22,304)==Q(9,113050)
