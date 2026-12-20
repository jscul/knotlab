from fractions import Fraction as F
from time import perf_counter
import sys
a=[0,0,0,F(12,43),F(880,1677),F(60500,78819),F(1)]
def test(k):
    dx=a[k]-a[k-1]
    mx=max(dx,a[k-1]-a[k-2])
    gap=k*(1-2*dx-mx)-F(7,4)*a[k]
    assert gap>=0 and dx>0
    return k,a[k],dx,mx,gap
t=perf_counter()
if len(sys.argv)>1:
    print(test(3),perf_counter()-t)
else:
    for k in range(3,7):
        print(*test(k))
