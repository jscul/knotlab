"""Coefficients in units of the full price of a single six."""
from fractions import Fraction as F

T=200
g=F(3,5)
u=F(3,2)
w=F(2,5)
assert F(66,100)*g < w
d=F(3,4)*(u+F(1,2))
e=1+u/2
c=(45*F(8,5)+28*F(4,3)+15*F(4,3)+66)/170+F(1,2)+F(9,10)*u
y=(6*c+40*d+45*(F(8,5)+u+F(6,19)))/104
r=(30*c+36*(w+F(1,2))+24*e+(3+u))/104
a=(33*(w+F(1,2))+3*e+55*d)/104
z=F(3,4)*(15*y+6*r+24*a)/54
for k in ('g','u','w','d','e','c','y','r','a','z'):
    q=globals()[k]
    print(k,q,float(q))
bills=[('G',1+T*max(u/4,F(1,4)+3*u/14),T*g),
       ('U',1+T+F(3,4)*g*T,T*u),
       ('T',2+z*T,T)]
for name,cost,credit in bills:
    print(name,cost,credit,float(cost))
    assert cost<credit
