"""Include a double, with uniform control after the exact prefix."""
from fractions import Fraction as F
from prices import price, values

# States 3,4,5 are ordinary. 8,9 are the joint list H_2 or H_3.
# After ordinary 3 or joint 8, an external single can trigger a new loss.
states = (3,4,5,8,9)


def transition(m,r,c,later):
    rate = F(2*r*(c-r-6),c-1)
    touches = F((r+6)*(2*c-r-7),c-1)
    assert 0 <= rate <= touches <= m
    good = (m-touches)*later[r]
    if r == 8:
        # S against U can pass once, using U's remaining five.
        # An external hit on U can pass twice, also via that five.
        return (good + (rate + F(24,c-1))*later[2]
                + rate*F(3,4)*later[5])
    if r == 9:
        return good + rate*(later[8]+2*later[3])/3
    good += rate*later[r-1]
    if r >= 4:
        good += F(r*(r-1),c-1)*later[r+4]
    return good


def envelopes():
    return {0:[F(1,2),F(1,5),F(1,10),1,F(1,2)],
            4:[F(3,4),F(3,8),F(11,50),F(7,5),F(7,10)],
            8:[3,4,3,6,4]}


def tail():
    # Sum all further h with rewards 1, m_after-4 and its square.
    for cost, bounds in envelopes().items():
        b = dict(zip(states,bounds))
        b[2] = 1+max(bounds[:3])
        for r in states:
            first = r+6+r%2
            def gap(c):
                return (c-1)*((c-cost)*b[r]-transition(c,r,c,b))
            # The expression is affine in c after cancellation.
            assert gap(first+1) >= gap(first) >= 0
            assert gap(first+2) == 2*gap(first+1)-gap(first)


def race(k_cost, count_cost, last=100):
    t = envelopes()
    later = {r:t[4][i]*F(last,4)*k_cost + t[0][i]*count_cost
             for i,r in enumerate(states)}
    for m in range(last,15,-4):
        later[2] = k_cost*F(m-12,4)+count_cost+max(later[j] for j in (3,4,5))
        later = {r:max(transition(m,r,c,later)/m
                       for c in range(r+6+r%2,m+1,2)) for r in states}
    return 2*later[5]


def check():
    tail()
    for cap in (100,104,200):
        x,y = race(1,0,cap),race(0,1,cap)
        print("Size, age and number",cap,float(x),float(y))
        assert x < F(49,100) and y < F(85,1000)
    v = values(F(11,10),F(9,40))
    c = F(13,20)*(F(4,5)-F(1,10))*F(6,45)*F(14,20)*F(36,91)
    assert c == F(21,1250)
    q = max((v[i]-v[6])/(6-i) for i in range(6))
    a,b = 3*v[6]+2*q+2*c, 7*v[6]+2*q+5*c
    add = a*F(49,100)+b*F(85,1000)
    ten = price([4,6],2,v)+5*c
    out = price([1,5,6],3,v,skip=1)+c*F(12,18)*F(16,22)*F(20,26)*12
    inside = price([1,5],3,v,True,1)+c*F(273,6688)*9
    g = price([5,5],3,v,True)+c*F(13923,139840)*11
    stock = max(v[m]+F(m,2)*(v[6]+c) for m in (4,6,8,10,12))
    pair = max(ten/8,3*(v[6]+c)/4)
    print('h cost', a, b, add, 'direct G', g)
    ratios = []
    for name,x,w in [('ten',ten,1),('outside 12',out,1),('inside 12',inside,F(1,10)),
                     ('sixteen',g+add,F(4,5)),('parity',stock,1),('pair',pair,F(1,8))]:
        ratios.append(x/w)
        print(name,x,float(x/w))
    assert max(ratios) < F(99,100)


if __name__ == '__main__':
    check()
