"""Rational certificate for the two-service price and all direct issues."""
from turnover import AGE, PROB, F, HELPER, TARGET, comb, entry, extra, stages
from certificate import helper, supplier

BASE = 3


def twice(s):
    """Twice the expected number disqualified minus s, cleared of denominators."""
    n = 14 + 4*s
    d = comb(n+4, 2)
    pos = 0
    for i in range(1, s+1):
        u, v = 4*i+4, 4*(s-i)+6
        left = comb(u-2, 2)-15-(i-1)*6
        right = comb(v, 2)-15-(s-i)*6
        pos += (4*n-10+u*v)*d
        pos += left*(4*(n+2)-10+(u+2)*v)
        pos += right*(4*(n+2)-10+(u-2)*(v+4))
    return 2*pos-s*comb(n, 2)*d


def row(n):
    u = HELPER*(14+4*n)-1
    def single(tip, r):
        return BASE*entry(n,tip,r,False)+F(2,3)*extra(n,r,0)
    t = BASE*(F('.64')+F('.16')*n+F('.08')*u)+u
    t += n*single(True,4)+2*single(True,5)
    i = n*(BASE*(F('.72')+F('.16')*n+F('.08')*u)+1+u+single(False,5))
    i += comb(n,2)*(single(False,4)+2+2*PROB[5])
    i += 2*PROB[4]*comb(n,3)
    debit = 72*t+48*i+(30 if n else 60)*(BASE+n+1)
    return TARGET*(n+BASE)*(13+4*n)*(20+4*n)-debit


def differences(f, start, degree):
    vals = [f(start+j) for j in range(degree+2)]
    for i in range(degree+1):
        print(f.__name__,start,i,vals[0])
        assert vals[0] >= 0
        vals = [b-a for a,b in zip(vals,vals[1:])]
    assert vals == [0]


if __name__ == "__main__":
    helper()
    stages()
    assert supplier(False)[2:] == [F('.4'),F('.28'),F('.16'),F('.12'),F('.08')]
    for x in (0,F(1,11)):
        assert (8-10*x)*HELPER >= 1+20*x*F(1,3)
    for x in (0,F(1,15)):
        assert (8+42*x)*F(1,3) >= 1+36*x
    differences(twice,0,5)
    for n in range(4):
        print("margin",n,row(n))
        assert row(n)>0
    differences(row,4,3)
    print("All checks passed.")
