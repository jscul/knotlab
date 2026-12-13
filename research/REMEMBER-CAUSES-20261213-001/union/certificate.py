"""Exact finite differences and local one-step inequalities. No sampled histories."""
from fractions import Fraction as F
from math import comb

TARGET = F('.99')
HELPER = F(21, 88)
TEN = F(1, 3)


def helper():
    for x in (0, F(1, 15)):
        assert (8 + 60*x)*TEN >= 1 + 45*x
    for x in (0, F(1, 11)):
        assert 8*HELPER >= 1 + 30*x*TEN


def supplier(full):
    b, low = (F('1.095'), F('.22')) if full else (F(1), F(0))
    v = [b, b]
    for n in range(2, 7):
        kill = 6*low if n == 2 else 0
        v.append(max(((2*n-2*d)*v[-1]+d*v[-2]+kill)/(2*n+6-d)
                     for d in (0, n-n%2)))
    return v


def rate(r, x):
    q = r + 6
    return 2*r*(1-(q-1)*x), q*(2-(q-1)*x)


def stage(r, row):
    """Choose the next rational prices, then independently verify every endpoint."""
    a, b, v = row
    q = 6+r
    points = (F(0), F(1, q-1+q%2))
    w = []
    for n in range(7):
        candidates = []
        for x in points:
            s, t = rate(r, x)
            for d in (0, n-n%2):
                cost = s*v[n]
                if n:
                    cost += (2*n-2*d)*w[n-1]
                if d:
                    cost += d*w[n-2]
                candidates.append(cost/(t+2*n-d))
                if n and x:
                    h = 2*n*x
                    candidates.append((cost+h*(r*(v[n-1]-v[n])-q*w[n-1])) /
                                      (t+2*n-d-h*q))
        w.append(max(candidates))
    assert min(w) >= 0 and all(x >= y for x,y in zip(w,w[1:]))
    new6 = 0 if r == 3 else v[6]
    A = (w[6]+2*r*a)/(2*q-4)
    B = max(rate(r,x)[0]*(b+new6)/rate(r,x)[1]-w[6] for x in points)
    assert min(A,B) >= 0
    for x in points:
        s,t = rate(r,x)
        assert (t-4)*A >= w[6]+s*a and t*(B+w[6]) >= s*(b+new6)
        for n in range(7):
            for d in (0,n-n%2):
                for h in (0,2*n*x):
                    first = w[n-1]-w[n] if n else 0
                    second = w[n-2]-w[n] if d else 0
                    after = v[n-1]-v[n] if n else 0
                    assert t*w[n] >= (s*v[n]+(2*n-2*d)*first+d*second
                                      + h*(r*after-q*first))
    return A,B,w


def build(full=True):
    v = supplier(full)
    trigger = F('.02052') if full else F(0)
    assert v[6] == (F('.114') if full else F('.08'))
    price = v[6]+trigger
    rows = {2:(HELPER*price, v[6]+v[2]-price, v)}
    for r in (3,4,5):
        rows[r] = stage(r,rows[r-1])
    return rows


BOTH = build()
OUT = build(False)


def entry(n,tip=False,r=4,full=True):
    # Count all suppliers except D, the tracked supplier and the frozen pair.
    A,B,w = (BOTH if full else OUT)[r]
    inventory = 2*w[5]+n*w[4] if tip else w[5]+w[6]+w[3]+(n-1)*w[4]
    return A*(12+4*n)+B+inventory-w[r]


def row(n,all_positions=False):
    M = 16+4*n
    den = comb(M,2)*comb(M+4,2)
    direct = F(135767+53931*n,50000)
    tip = (direct+n*entry(n,tip=True))/TARGET
    extra = F('.152')*(360*comb(n,2)+540*n)*(M+4)
    extra += 384*comb(n,4)*(F('.32')*n+F('1.68'))
    follow = comb(n,2) if all_positions else n-1
    interior = n*(F(5,8)+entry(n,r=5,full=False))+follow*entry(n)
    slack = TARGET*(M-3)*(M+4)-72*(tip+F(1,8))-48*interior
    return slack*den-48*extra, den


def certify():
    helper()
    front = []
    for n in range(1,9):
        val,den = row(n)
        front.append(val-F(5,2)*n*n*den)
    for order in range(7):
        assert front[0] > 0, (order,front[0])
        front = [b-a for a,b in zip(front,front[1:])]
    assert front == [0]
    assert all(row(n,True)[0] > 0 for n in range(1,5))
    assert row(5,True)[0] < 0
    for label,kw in [('tip',dict(tip=True)),('interior',{}),
                     ('interior five',dict(r=5,full=False))]:
        a = entry(2,**kw)-entry(1,**kw)
        b = entry(1,**kw)-a
        print(label, 'slope',a,'constant',b, 'approx',float(a),float(b))
    print('All widths, every tip watch and one interior four. Slack > (5/2)L^2.')
    print('Every earlier four, widths through 4. The sum fails at 5.')


if __name__ == '__main__':
    certify()
