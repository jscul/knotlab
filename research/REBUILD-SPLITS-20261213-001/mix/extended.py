"""Verify the unrestricted waiting estimate with exact integer ratios."""
from fractions import Fraction as F
from prices import price, values

def race(k_cost, count_cost, last=100):
    """Two five-name starts, no time exception after the last computed size."""
    assert k_cost >= 0 and count_cost >= 0
    tail = F(3, 4)*F(last, 4)*k_cost + F(1, 2)*count_cost
    future = {r: tail for r in [3,4,5]}
    for size in range(last,15,-4):
        future[2] = k_cost*F(size-12,4) + count_cost + max(future.values())

        def step(r,c):
            single = F(2*r*(c-r-6), c-1)
            hit = F((r+6)*(2*c-r-7), c-1)
            assert 0 <= single <= hit <= size
            assert single*(r+4) <= r*(hit-4)
            assert single*(r+6) <= r*hit
            return (single*future[r-1] + (size-hit)*future[r])/size

        future = {r:max(step(r,c) for c in range(6+r+r%2,size+1,2))
                  for r in [3,4,5]}
    return 2*future[5]


def check_shorter_extension():
    # Four possible menus when three immediate crosses release the pair.
    v = values(F(9,8), F(11,24))
    for s in ([4,5,5,6], [4,4,6,6], [3,5,6,6], [6,6,6]):
        assert price(list(s),1,v,inside=True) < F(7,4)
    subtotal = price([5,5],3,v,inside=True)
    assert (subtotal + F(7,4)*2*F(25,120)*F(40,190)*F(45,276))*3 == F(2761443,2796800)


def check():
    check_shorter_extension()
    k, n = race(1,0), race(0,1)
    print("Sum of ages and number", float(k),float(n))
    assert k < F(32,100) and n < F(54,1000)
    w_g, w_twelve, w_pair = F(5,8),F(1,10),F(1,8)
    v = values(1+w_twelve,w_pair+w_twelve)
    c = (w_g-w_twelve)*F(6,45)*F(14,20)*F(36,91)
    slope = max((v[i]-v[6])/(6-i) for i in range(6))
    assert (slope,v[6],c)==(F(197,1000),F(23,200),F(63,3250))
    a = 3*v[6]+2*slope+2*c
    b = 7*v[6]+2*slope+5*c
    add = a*F(32,100)+b*F(54,1000)
    print("Later price",a,b,add)
    ten = price([4,6],2,v)+c*(F(5,8)+F(7,16)*9)
    outside = price([1,5,6],3,v,skip=1)+c*F(12,18)*F(16,22)*F(20,26)*12
    inside = price([1,5],3,v,inside=True,skip=1)+c*F(273,6688)*9
    sixteen = price([5,5],3,v,inside=True)+c*F(13923,139840)*11
    stock = max(v[m]+F(m,2)*(v[6]+c) for m in (4,6,8,10,12))
    pair = max(ten/8,3*(v[6]+c)/4)
    print("Direct 16", sixteen)
    rows = [('10',ten,1),('12 outside',outside,1),('12 inside',inside,w_twelve),
            ('16 with any number of changes',sixteen+add,w_g),
            ('parity',stock,1),('pair',pair,w_pair)]
    for name,x,w in rows:
        print(name,x,float(x/w))
        assert x < F(99,100)*w


if __name__ == "__main__":
    check()
