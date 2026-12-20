"""One scalar calculation per reported endpoint. Rounded values are explanatory."""
from fractions import Fraction as F
from time import perf_counter
import sys
def poly(x): return x**4+30*x**3+272*x*x+288*x-5760
def bounds():
    a,b=F(3),F(7,2)
    assert poly(a)<0<poly(b)
    for _ in range(52):
        m=(a+b)/2
        if poly(m)>0: b=m
        else: a=m
    print("lambda",float(a),float(b))
    return float(b)/4
t=perf_counter()
alpha=bounds()
if len(sys.argv)>1:
    print("pilot (s)",perf_counter()-t)
    raise SystemExit
v={6:1}
for j in (5,4,3):
    v[j]=2*(j+1)*v[j+1]/(4*alpha+2*j)
total=sum(j*x for j,x in v.items())
p={j:x/total for j,x in v.items()}
b,d,e=5/4,3/2,7/4
y=1.5-alpha
h1=4.5*p[3]*p[6]*b**-6*(b**y-1)/y
h2=h1*b**6*(d-b)/(2*d**7)
h3=3*h2*d**7*(e-d)/(2*e**8)
h4=9*h3**2*e**16*(e**(-16-alpha)-2**(-16-alpha))/(16+alpha)
print("power",alpha,"group counts per name",p)
print("window factors",h1,h2,h3,h4)
