"""Two extended sixes. Exact checks complementing direct.py."""
from direct import row, differences, F, BASE, comb, entry, HELPER, extra


def symmetric(s):
    n = 14+4*s
    d = comb(n+4,2)
    total = 0
    for i in range(1,s+1):
        x,y = 4*i+2,4*(s-i)+6
        a = comb(x,2)-15-6*(i-1)
        b = comb(y,2)-15-6*(s-i)
        total += (4*n-10+x*y)*d
        total += a*(4*(n+2)-10+(x+4)*y)
        total += b*(4*(n+2)-10+x*(y+4))
    return 2*total-s*comb(n,2)*d


def both(n):
    return row(n)-(30 if n else 0)*(BASE+n+1)


def failure(n,j):
    u = HELPER*(14+4*n)-1
    def z(r):
        return BASE*entry(n,False,r,False)+F(2,3)*extra(n,r,n-j)
    return BASE*(F('.72')+F('.16')*n+F('.08')*u)+2*(n-j)+1+u+(j-1)*z(4)+z(5)


def lastcut():
    v = [F(1)]*3
    for r in range(3,7):
        v.append(max(((2*r-2*d)*v[-1]+d*v[-2])/(2*r+6-d)
                     for d in (0,r-r%2)))
    assert v[3:] == [F(1,2), F(2,5), F(1,4), F(1,5)]
    assert F(1,6)*4*v[6]*7 == F(14,15)
    price = F(5,12)*(4+BASE*4*F('.08'))
    print("double from one supplier",price)
    assert 32*price < 48*2


if __name__ == "__main__":
    differences(symmetric,0,5)
    for i in range(5):
        assert both(i)>0
        print("two tips",i,both(i))
    differences(both,5,3)
    lastcut()
    slack = both(3)-48*(failure(3,3)-failure(3,1))
    print("paying full changes on either orientation at lengths 1 and 2",slack)
    assert slack < -40
