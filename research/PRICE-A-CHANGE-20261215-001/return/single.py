"""Price spending all six strictly before the third use of a surviving five."""
from fractions import Fraction as F
from functools import cache

@cache
def price(k,r,mixed=True):
    if r < 3:
        return F(0)
    if k == 0:
        return F(1)
    best=F(0)
    for u in ([k] if mixed else range(k+1)):
        # A loose input outside the r part has total use rate two.
        for ext in {0,(k-u) if k-u>=2 else 0}:
            # The common part has even size, at least r+u.
            for z in (0, F(1, r+u+(r+u)%2-1)):
                d = r*(r-1)*z
                e = u*(u-1)*z+ext
                b = 2*r*u*z
                m1 = mixed and k>3
                bill = (2*r-2*d-b)*price(k,r-1,mixed)
                bill += (2*k-2*e-b)*price(k-1,r,m1)
                bill += b*price(k-1,r-1,m1)
                if e:
                    bill += e*price(k-2,r,False)
                best = max(best,bill/(2*(r+k)-d-e-b))
    return best

if __name__ == '__main__':
    for r in [3,4,5]:
        v=price(6,r)
        print(r,v,float(v))
