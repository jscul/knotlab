"""Recover the two local service prices from the physical missing relation."""
from fractions import Fraction
from math import prod

from prefix import schedule


def menus(stop):
    R = schedule.R
    rows, _, _ = schedule.schedule(2, "sixteen")
    state = R.POLICY.seed()
    widths = []
    for index, row in enumerate(rows[:stop]):
        if index >= 5:
            d, h = R.missing_diagram(state)
            first, second = row.pair
            offered = {name for name in state.live if name != first
                       and R.POLICY.joint(d, h, [(first, name)])}
            assert second in offered
            widths.append(len(offered) + 1)
        state, _ = R.write(state, row)
    return widths


def bill(start, widths, counts):
    assert len(widths) == len(counts)
    return prod(Fraction(2*a, (start+4*j)*(c-1))
                for j, (c, a) in enumerate(zip(widths, counts)))


if __name__ == "__main__":
    widths = menus(28)
    print("opening", widths[:16], bill(6, widths[:16], [1]*16))
    block = widths[16:]
    assert block == [16, 20, 24, 12, 16, 20, 8]
    print("fixed", block, bill(16, block, [1]*7))
    options = bill(16, block, [20, 3, 36, 10, 3, 36, 15])
    assert options == Fraction(9, 2864202880)
    print("all symmetric choices", options)
