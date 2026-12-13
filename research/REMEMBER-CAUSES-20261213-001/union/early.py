"""Credit the two early incompatible draws at their actual remaining prices."""
from certificate import BOTH, F, TARGET, comb, entry, row


def saving(n, i, interior):
    m = 16+4*n
    u, v = 4*i+1, 4*(n-i)+5
    assert u+v == m-10
    x = entry(n, tip=not interior)
    quiet = comb(v, 2) - (3*v-6 if interior else 0)
    hit = 4*v - (12 if interior else 0)
    first = u*v*(x+F('.07')) / comb(m, 2)
    second_quiet = comb(u, 2)*(u+4)*v + quiet*u*(v+4)
    second_hit = 4*u*(u+5)*v + hit*u*(v+5)
    second = ((second_quiet+F('1.65')*second_hit)*(x+F('.14'))
              / (comb(m, 2)*comb(m+4, 2)))
    assert 0 < first + second < x
    return first + second


def check():
    a,b,w = BOTH[4]
    c,d,v = BOTH[3]
    assert 4*a+w[6] > F('.07')
    assert all(y >= F('1.65')*x for x,y in zip([a,b]+w,[c,d]+v))
    for n in range(1,10):
        numerator,den = row(n,True)
        broad = numerator/den
        mixed = broad+48*sum((n-i)*saving(n,i,True) for i in range(1,n))
        narrow = mixed+72*sum(saving(n,i,False) for i in range(1,n+1))/TARGET
        assert (broad>0,mixed>0,narrow>0) == (n<=4,n<=5,n<=8)
        print(n, *(round(float(x),3) for x in (broad,mixed,narrow)))


if __name__ == "__main__":
    check()
