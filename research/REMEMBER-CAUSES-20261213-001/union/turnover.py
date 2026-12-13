"""Counting every earlier position at once. Rational inequalities only."""
from certificate import F, TARGET, HELPER, rate, comb, entry

BASE = F(7,5)
RESET = 26
PROB = {2:F(1)}
AGE = {2:F(1)}
for r in range(3,6):
    PROB[r] = PROB[r-1]*F(r,r+6)
    AGE[r] = AGE[r-1]*F(r,r+4)


def stages():
    for r in range(3,6):
        q = r+6
        a,b = AGE[r],PROB[r]
        old_a, old_b = AGE[r-1],PROB[r-1]
        delta,old_delta = (a-b)/4,(old_a-old_b)/4
        assert (2*q-4)*delta == b+2*r*old_delta
        for x in (F(0), F(1,q-1+q%2)):
            s,t = rate(r,x)
            assert t*b >= s*old_b
            assert (t-4)*a >= s*old_a
            assert (t-s if r>3 else t) >= 10
            # m times the expected payment count comparison.
            slack = (1+x)*(q-1)*(2*r*old_delta-q*delta)
            slack += t*(b+F('.15')) - s*(old_b+(F('.15') if r>3 else 0))
            assert slack >= 0


def invalid(n):
    d = 14+4*n
    credit = sum(4*d-10+(4*i+4)*(4*(n-i)+6) for i in range(1,n+1))
    return credit-F(n,3)*comb(d,2)-n*(18*n+41)


def extra(n,r,old):
    """Width units for one opportunity. old is L−j or zero."""
    m = 16+4*n
    k = (AGE[r]-PROB[r])*(m-4)/4+F('.15')
    premium = F(5,54)
    return 3*(old*PROB[r]+k/2+premium+HELPER*AGE[r]*(m-4)/2)


def constant(n,tip,r):
    return BASE*entry(n,tip,r,False)+extra(n,r,0)


def cost(n,full_bypass=False):
    # Direct from G, then all four and five opportunities, before multiplying
    # by the probability of each G. The interior row is summed over j.
    M = 16+4*n
    tip = BASE*(F('1.12')+F('.32')*n)
    other = n*BASE*(F('1.2')+F('.32')*n)
    tip += n*constant(n,True,4)+2*constant(n,True,5)
    other += comb(n,2)*constant(n,False,4)+n*constant(n,False,5)
    other += 3*(PROB[4]*comb(n,3)+PROB[5]*comb(n,2))
    if full_bypass:
        # Separate, deliberately looser width allowance on the direct route.
        tip += 3*(3+n)
        other += 3*(n*(4+n)+comb(n,2))
    return 72*tip+48*other,(M-3)*(M+4)


def check():
    stages()
    assert all(invalid(n)==0 for n in range(5))  # degree at most three
    assert F(6,45)*F(36,91)*RESET < BASE
    assert 3*(2+6)+F('1.12')*BASE < TARGET*RESET
    vals = []
    for n in range(5):
        top,den = cost(n)
        vals.append(TARGET*(BASE+n)*den-top)
    for order in range(4):
        assert vals[0]>0
        print('order',order,'initial difference',vals[0])
        vals = [b-a for a,b in zip(vals,vals[1:])]
    assert vals == [0]
    for n in (0,1,4,8,100,10000):
        num,den = cost(n)
        print(n, 'upper ratio', round(float(num/(den*(BASE+n))),6))
    top,den = cost(1,True)
    assert top>(BASE+1)*den
    print('Blind addition of direct positive widths at L=1',float(top/(den*(BASE+1))))


if __name__ == "__main__":
    check()
