"""External partner with its own double. All ratios are exact."""
from fractions import Fraction as F
from prices import price, values
from doubles import states

bounds = {0: (F(3,4),F(33,100),F(4,25),F(27,20),F(3,5)),
          4: (F(5,4),F(13,20),F(3,8),F(54,25),F(9,8)),
          6: (2,F(6,5),F(4,5),F(17,5),2)}


def step(r,c,b,reward):
    t = F((r+6)*(2*c-r-7),c-1)
    s = F(2*r*(c-r-6),c-1)
    outside = reward + max(b[3],b[4],b[5],
                           F(1,3)*(b[8]+2*b[3]+2*b[5]),
                           F(1,5)*(2*b[9]+3*b[4]+3*b[5]))
    if r == 3:
        hit = s*outside
    elif r in (4,5):
        hit = s*b[r-1]+F(r*(r-1),c-1)*b[r+4]
    elif r == 8:
        hit = s*(outside+F(3,4)*b[5])+F(24,c-1)*(reward+b[5])
    else:
        hit = s*(b[8]+2*b[3])/3
    return t,hit


def tails():
    for discount,coefficients in bounds.items():
        b = dict(zip(states,coefficients))
        for r in states:
            def gap(c):
                t, hit = step(r,c,b,1)
                return (c-1)*((t-discount)*b[r]-hit)
            c = 6+r+r%2
            assert gap(c+1) >= gap(c) >= 0, (discount,r,gap(c),gap(c+1))
            assert gap(c+2) == 2*gap(c+1)-gap(c)


def race(age,last):
    terminal = bounds[4 if age else 0]
    b = {r:x*(F(last,4) if age else 1) for r,x in zip(states,terminal)}
    for m in range(last,15,-4):
        def advance(r,c):
            t,hit = step(r,c,b,F(m-12,4) if age else 1)
            return ((m-t)*b[r]+hit)/m
        b = {r:max(advance(r,6+r+r%2),advance(r,m)) for r in states}
    return 2*b[5]


def check():
    tails()
    for last in (256,260,512):
        x,y = race(True,last),race(False,last)
        print("Last, age, changes",last,float(x),float(y))
        assert x < F(695,1000) and y < F(98,1000)
    g,k,p = F(19,20),F(19,200),F(1,8)
    v = values(1+k,p+k)
    c = F(13,20)*(g-k)*F(6,45)*F(14,20)*F(36,91)
    q = max((v[i]-v[6])/(6-i) for i in range(6))
    a,b = 3*v[6]+2*q+2*c, 7*v[6]+2*q+5*c
    extra = a*F(695,1000)+b*F(98,1000)
    ten = price([4,6],2,v)+5*c
    out = price([1,5,6],3,v,skip=1)+c*F(12,18)*F(16,22)*F(20,26)*12
    inside = price([1,5],3,v,True,1)+c*F(273,6688)*9
    direct = price([5,5],3,v,True)+c*F(13923,139840)*11
    stock = max(v[m]+F(m,2)*(v[6]+c) for m in (4,6,8,10,12))
    pair = max(ten/8,3*(v[6]+c)/4)
    print('Constants',v[6],c,q,a,b,'extra',extra,'direct',direct)
    for name,x,w in [('ten',ten,1),('outside 12',out,1),('inside 12',inside,k),
                     ('sixteen',direct+extra,g),('parity',stock,1),('pair',pair,p)]:
        print(name,x,float(x/w))
        assert x < F(99,100)*w


if __name__ == '__main__':
    check()
