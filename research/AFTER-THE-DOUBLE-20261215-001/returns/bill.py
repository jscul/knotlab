"""Upper prices for direct copies of J. Only integer and rational arithmetic."""
from fractions import Fraction as F

# Reserves in units of one billionth. Round a continuation upward on each update.
UNIT = 10**9
T, G, U = (k * (UNIT // 1000) for k in (360, 480, 430))


def rounded(x, y):
    return -(-x // y)


def large(h, b):
    return U + min(h // 2, b) * G


def post_reserves(steps, bound):
    # Whenever a successor has not been sharpened, use the analytic allowance.
    old = {}
    for remaining in reversed(range(steps)):
        current = {}
        for h in range(4, 24 + 4 * remaining, 2):
            for b in range(4, bound + 5 + 4 * remaining, 2):
                own, other = h * (h - 1), b * (b - 1)
                cross, expiry = 2*h*b, 2*(h + b - 1)
                x = max(b * G, old.get((h + 4, b), large(h + 4, b)))
                y = old.get((h, b + 4), large(h, b + 4))
                z = rounded(own*x + other*y + cross*U, own + other + cross + expiry)
                upper = max(z, U, current.get((h-2, b), 0), current.get((h, b-2), 0))
                current[h, b] = min(upper, old.get((h, b), large(h, b)))
        old = current
    return old


def third(post, bound, can_fix):
    # At most one further private H service at this stage. Allow 30 B services
    # before falling back to the earlier post-registration upper bound.
    old = {b: post[18, b] for b in range(4, bound + 5, 2)}
    for _ in range(30):
        current = {}
        for b in range(4, bound + 1, 2):
            upper = max(U, current.get(b-2, 0))
            other = b*(b - 1)
            y = old.get(b + 4, large(18, b + 4))
            for h in range(4, 19, 2):
                own, cross, expiry = h*(h - 1), 2*h*b, 2*(h + b - 1)
                x = max(b * G if can_fix else 0, post[h + 4, b])
                z = rounded(own*x + other*y + cross*U, own + other + cross + expiry)
                upper = max(upper, z)
            current[b] = min(old[b], upper)
        old = current
    return old


def phase():
    bound = 88
    post = post_reserves(16, bound)
    safe, split = [third(post, bound, x) for x in (False, True)]
    a1 = F(8,5)*U
    a2 = a1 + (80*(a1-U) + 26*a1)/90
    assert a1 >= F(4,3)*T and a2 >= F(8,5)*T and U >= T
    assert 30*(a1-U) <= 18*U
    assert 90*(a2-a1) <= 80*(a1-U) + 26*a1
    active = F(64,35)*T - F(24,455)*UNIT
    def need(b, residual):
        return (182*(active + residual) + 28*b*U) / (182 + 28*b + 2*(13+b))
    vals = [(need(b, F(319*safe[b]+136*split[b],455)), b)
            for b in range(4, bound + 1, 2)]
    # At all larger even b the numerator and denominator are affine,
    # with limiting ratio 28 U / 30 < a2.
    vals.append((need(bound+2, large(18, bound+2)), bound+2))
    high, where = max(vals)
    print('needed, allowed, worst b', high/UNIT, a2/UNIT, where)
    assert high <= a2


def six(r,T,G,U):
    p = 2/(2+r)
    a = (6+r)/6
    b = (10+r)*a/10
    h3 = 14/(14+r)/b
    w = F(66,100)*G
    e = T+p*U
    d = 6/(6+r)*max(U+p*T,e)
    c = T*(45*b+43*a+66)/(153+17*r/2) + p*T + 18*U/(18+r)
    loose = 2*p*U + 12*T/(28+5*r)
    y = (6*c+40*d+45*(b*T+loose))/91
    old = (30*c+36*(F(462,1000)*G+p*T)+24*e+(3*T+U))/91
    cross = (15*(w+p*T)+18*(F(462,1000)*G+p*T)+3*e+55*d)/91
    first = h3*F(24,455)
    t = first+h3*(15*y+6*old+24*cross)/45
    return t,first


def verify():
    t,g,u = (F(x,UNIT) for x in (T,G,U))
    # Newer-issue mergers. Either sign on the earned credit gives a bound.
    assert F(3,38) + F(1,4)*max(1+u, t+F(6,7)*(1+u)) <= g
    phase()
    # The two other prices at the faster rate follow by shortening the deadline.
    for rate, t in [(F(2), t), (F(10,3), F(1,5))]:
        use, first = six(rate,t,g,u)
        assert t <= u <= F(5,2)*g
        print('expiry, service 3, six price, cap', rate, first, use, t)
        assert use <= t
    pair=10*F(781894318,10**10)*F(3,8)*F(1,5)
    print('pair',pair,float(pair))
    assert pair < F(5865,100000)


if __name__ == '__main__':
    verify()
