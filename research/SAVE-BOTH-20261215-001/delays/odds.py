"""Check exact large-part races by successively observing the next use."""
from decimal import Decimal, getcontext
from functools import cache
from fractions import Fraction
from sys import argv

@cache
def win(k, r):
    if r == 2:
        return Fraction(0)
    if k == 0:
        return Fraction(1)
    return (k*win(k-1, r) + r*win(k, r-1))/(k+r)

def main():
    # k=1 is the compulsory joint use of the two, k=2 absent
    @cache
    def race(k, r):
        if r == 2:
            return Fraction(0)
        if k == 0:
            return Fraction(1)
        return (k*race(1 if k==3 else k-1, r) + r*race(k, r-1))/(k+r)
    p=[race(6,r) for r in range(2,6)]
    print(p)
    if len(argv)>1:
        return
    print("artificial separate singles", [win(6,r) for r in range(2,6)])
    getcontext().prec=42
    lower, upper=Decimal(3),Decimal(4)
    for _ in range(135):
        t=(lower+upper)/2
        v=[Decimal(0)]*7
        v[6]=Decimal(1)
        for i in (5,4,3):
            v[i]=2*(i+1)*v[i+1]/(t+2*i)
        if sum(i*v[i] for i in (3,4,5))>6+t:
            lower=t
        else:
            upper=t
    weights=[i*v[i] for i in (3,4,5,6)]
    freq=[i/sum(weights) for i in weights]
    rho=sum(x*f.numerator/f.denominator for x,f in zip(freq,p))
    print(t,freq,rho,2*rho/(2-freq[0]))
if __name__=="__main__":
    main()
