"""Independent rational enclosures for the unrestricted two-service bill."""

from fractions import Fraction as F
from functools import cache


def log_unit(value):
    """Enclose log(value) on [1,2] by 14 terms and a geometric tail."""
    t = (value - 1) / (value + 1)
    assert 0 <= t <= F(1, 3)
    lower = 2 * sum(t ** j / j for j in range(1, 28, 2))
    error = 2 * t ** 29 / (29 * (1 - t * t))
    return lower, lower + error


@cache
def h_bounds(w):
    term = F(max(0, 140 - w), 8000)
    if w >= 100:
        return term, term
    value = F(100, w)
    powers = 0
    while value > 2:
        value /= 2
        powers += 1
    interval = log_unit(value)
    log_two = log_unit(F(2))
    return tuple(
        term + F(13, 100) * (bound + powers * two_bound)
        for bound, two_bound in zip(interval, log_two)
    )


def terminal_margin(r, w):
    other = w - r + 2
    largest_loss = min(4, other)
    count_cross = max(0, F(3*w, 2)*(F(3*w, 2) - 6), 3*r*other)
    h_low, _ = h_bounds(w)
    _, h_down_high = h_bounds(w - largest_loss)
    _, h_up_high = h_bounds(w + 2)
    expense = F(15, 2)*other*(h_down_high - h_low) - count_cross*(h_low - h_up_high)
    fee = {3:F(1103,1000), 4:F(1562,1000), 5:F(482,1000)}[r]
    return (F(164,100) + h_low - fee)*r*(r-1) - expense


def main():
    for r in (3, 4, 5):
        margin, w = min((terminal_margin(r, w), w) for w in range(r-2, 145))
        assert margin > 0
        print("phase", r, "worst W", w, "margin > millionths",
              margin.numerator*10**6 // margin.denominator)

    rebate = F(30, 26)
    def shortfall(c):
        return (F(c-3,6*(c+3)) *
                (F(820,1000)*(c+3) - 3*rebate - 6*F(42,100)*(F(2,5)*(c-4)-3)))
    loss, c = max((shortfall(c), c) for c in range(4, 58, 2))
    assert loss <= F(87,100)
    print("four formation deficit", str(loss), "at part size", c)

    q = F(24,455)
    clean, guard, fresh = F(206,100), F(1), F(436,100)
    theta = q*fresh
    late = F(75,1088)
    guard_children = (clean+theta)/4 + late*2*(clean+theta) + F(3,32)
    fresh_children = 2*clean + theta
    assert guard-guard_children >= F(15,1000) + F(2,10**8)/8
    assert fresh-fresh_children >= F(9,1000)
    assert F(164,100) + h_bounds(5)[1] < F(2047,1000)
    print("conditional charges", "G", str(guard_children), "J", str(fresh_children))


if __name__ == "__main__":
    main()
