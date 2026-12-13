"""Finite rational inequalities for all principal sizes. No simulation."""
import json
from fractions import Fraction as Q
from math import comb
from pathlib import Path

SHAPES = json.loads((Path(__file__).parent.parent / "replay/shapes.json").read_text())
V = [Q(0), Q(0), Q(0),
     Q(4, 3), Q(5, 2), Q(35, 11), Q(41, 8), Q(80, 13),
     Q(61, 7), Q(207, 20), Q(425, 32), Q(2387, 153), Q(113, 6),
     Q(416, 19), Q(203, 8), Q(2250, 77), Q(362, 11), Q(5185, 138)]
W = Q(5, 2)


def separate(r):
    return Q(r*(r+4), 8)


def principal(r):
    return V[r] if r < len(V) else separate(r)


def after(m, t):
    """Charge t departing marks, unless the principal part has emptied."""
    return principal(m-t) + (separate(t) if m > t else 0)


def before(r, di, sx, transfer=0):
    """Double bound at outside size z is di + transfer*z/2."""
    k = r % 2
    near = (comb(r, 2)*(di + transfer*Q(k, 2)) + r*k*sx) / (
        comb(r+6, 2) + (r+6)*k)
    far = (comb(r, 2)*transfer*Q(1, 2) + r*sx)/(r+6)
    return max(near, far)


def generic(r):
    ds = [after(r+4, t) + (Q(r+4, 2) if t else 0)
          for t in range(0, r+5, 2)]
    ss = [after(r-1, t) + (Q(r-1, 2) + W if t else 0)
          for t in range(0, r, 2)]
    return before(r, max(ds), max(ss), 1)

def special(key, r):
    """Use only the size of the departure. Count every nonempty one."""
    shape = SHAPES[key]
    assert not shape["without_single_flip_before"]
    assert not shape["without_double_flip_before"]
    d = shape["counts_by_t"]["double"]
    s = shape["counts_by_t"]["single"]
    n = comb(r, 2)
    assert sum(d.values()) == n and sum(s.values()) == r
    p = Q(n-d.get("0", 0), n)
    di = sum(count * after(r+4, int(t)) for t, count in d.items())/n
    sx = sum(count * (after(r-1, int(t)) + (Q(r-1, 2)+W if int(t) else 0))
             for t, count in s.items())/r
    return before(r, di+p*Q(r+4, 2), sx, p)


def main():
    for r in range(3, 18):
        assert generic(r) <= principal(r) <= separate(r), (r, generic(r), principal(r))
    # Verify both tail identities by polynomial interpolation.
    for r in range(18, 23):
        i = separate(r+3)+separate(1)+Q(r+4, 2)
        x = separate(r-1)+Q(r-1, 2)+W
        a = (r+6)*(r+5)*separate(r)-r*(r-1)*i
        b = (r+6)*separate(r)-r*x-Q(r*(r-1), 4)
        assert a == Q(r*(2*r*r+46*r+162), 8), a
        assert b == Q(r*(2*r+13), 8), b

# At the pure triple a single leaves a sterile opposite pair.
    triple = before(3, separate(6), W)
    eight = special("q4 D(TT)", 8)
    for key in ("q5 S(T)/D(TT)", "q5 D(TT)/S(T)"):
        assert special(key, 8) == eight
    other = special("q5 D(TT)/S(U)", 8)
    q4 = before(4, eight, triple)
    t, m, u = (special("q5 D(TT)/D("+what+")", 13) for what in ("TT", "TU", "UU"))
    nine = before(9, (3*t+18*m+15*u)/36, (3*eight+6*other)/9)
    q5 = before(5, nine, q4)
    for key, value in (("eight", eight), ("other eight", other), ("TT", t),
                       ("TU", m), ("UU", u), ("nine", nine),
                       ("three", triple), ("four", q4), ("five", q5)):
        print(key, value, float(value))
    assert max(triple, q4, q5) < Q(19, 20)


if __name__ == "__main__":
    main()
