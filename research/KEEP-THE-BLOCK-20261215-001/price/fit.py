"""Reproduce the six-coefficient discovery fit. The exact proof uses check.py."""
from functools import cache

import numpy as np
from scipy.optimize import linprog

from check import double_cost, rosters, theta


@cache
def value(phase, stock):
    """Six coefficient weights followed by a constant and a launch price slot."""
    terms = np.zeros(8)
    if stock >= 24:
        terms[6] = 0.46 + 7.5 / stock
        return terms
    first = 2 * (phase - 3)
    if stock <= 8:
        terms[first] = (8 - stock) / 7
        terms[first + 1] = (stock - 1) / 7
    else:
        terms[first + 1] = (24 - stock) / 16
        terms[6] = 0.7725 * (stock - 8) / 16
    return terms


def fit():
    rows = []
    bounds = []
    margin = 0.0001

    def constrain(terms, upper):
        rows.append([*terms[:6], terms[7]])
        bounds.append(upper - terms[6])

    for phase in (3, 4, 5):
        launch = value(phase, phase + 2).copy()
        launch[7] = -1
        constrain(launch, 0)
        for stock in range(phase - 2, 24):
            constrain(value(phase, stock + 1) - value(phase, stock), -margin)

        for stock in range(phase - 2, 28):
            for roster in rosters(stock - phase + 2):
                counts = list(zip((3, 4, 5, 6), roster))
                other = sum(size * n for size, n in counts)
                marked = phase + other
                doubles = sum(size * (size - 1) * n for size, n in counts)
                crossings = other * (other - 1) - doubles
                old = value(phase, stock)
                internal = crossings * value(phase, stock + 2) - marked * (marked - 1) * old
                for size, n in counts:
                    if n == 0:
                        continue
                    internal += size * (size - 1) * n * value(phase, stock - size + 2)
                    if phase > 3 or size > 3:
                        following = phase - 1 if phase > 3 else size - 1
                        internal += 2 * phase * size * n * value(following, stock + 2)

                if phase == 3:
                    partner_prices = [value(k, stock + k + 1) for k in (3, 4, 5)]
                else:
                    partner_prices = [value(phase - 1, stock + 3)]
                for partner in partner_prices:
                    external = 2 * (other * value(phase, stock + 3) + phase * partner - marked * old)
                    constrain(external, -2 * marked * margin)
                    # The other two phases have a constant terminal price.
                    outside = range(marked % 2, 17 + marked % 2, 2) if phase == 4 else [marked % 2]
                    for x in outside:
                        terminal = double_cost(phase, marked + x, upper=(x >= 16))
                        offers = marked * (marked - 1 + 2 * x)
                        constrain(
                            internal + x * external,
                            -phase * (phase - 1) * float(terminal) - offers * margin,
                        )

    objective = [0] * 6 + [1]
    lower = float(4 * theta) + margin
    result = linprog(
        objective,
        A_ub=np.array(rows),
        b_ub=np.array(bounds),
        bounds=[(lower, None)] * 6 + [(0, None)],
        method="highs",
    )
    if not result.success:
        raise RuntimeError(result.message)
    for phase in (3, 4, 5):
        at = 2 * (phase - 3)
        print(phase, *(f"{number:.4f}" for number in result.x[at : at + 2]))
    print(f"Fitted launch {result.fun:.9f}. Run check.py on the rounded certificate.")


if __name__ == "__main__":
    fit()
