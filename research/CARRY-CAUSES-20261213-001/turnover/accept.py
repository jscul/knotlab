"""Exact nonnegative reservation bill for adaptive, physically disjoint copies."""

import argparse
from fractions import Fraction
from math import lcm


SIZES = (2, 6, 10, 14, 12, 16, 16, 20, 18)
FIRST = Fraction(22346422313, 283391685720)
STEP_UNIT = 45 * 91


def invoice(horizon, delayed):
    if horizon < 2:
        return Fraction(0)
    # All current values below are numerators with this common denominator.
    unit = 1
    free = 0
    stock = [0] * len(SIZES)
    bundle = 1
    initial = []
    for j in range(horizon, 1, -1):
        population = 18 + 4 * j
        bound = max(population * free, (population - 18) * free + bundle)
        initial.append((bound, unit))
        if j == 2:
            break
        before = population - 4
        pair, six, ten, bad14, twelve, other16, copy16, twenty, eighteen = stock

        # Forty-five times each conditional outgoing reservation value.
        outgoing = [45 * six, 45 * ten, 39 * bad14 + 6 * 14 * free,
                    45 * 18 * free, 45 * other16, 45 * 20 * free,
                    45 * twenty, 45 * 24 * free, 45 * 22 * free]
        ready = 36 * bundle + 24 * (six + twelve) + 31 * eighteen
        free_next = max(STEP_UNIT * (before + 4) * free,
                        45 * (91 * (before - 14) * free + ready))
        stock_next = [
            STEP_UNIT * (before - size) * old + 91 * size * after
            for size, old, after in zip(SIZES, stock, outgoing)
        ]
        unit *= STEP_UNIT * before
        if delayed:
            waiting = ((before - 18) * bundle + 2 * (six + copy16)
                       + 16 * (pair + twenty))
            bundle = max(unit, STEP_UNIT * waiting)
        else:
            bundle = max(unit, stock_next[0] + stock_next[6])
        free, stock = free_next, stock_next

    tails = [
        min(FIRST, Fraction(35, (2 * j + 3) * (2 * j + 5)))
        for j in range(2, horizon + 1)
    ]
    tail_unit = lcm(*(weight.denominator for weight in tails))
    greatest = 0
    numerator = 0
    for (bound, denominator), weight in zip(reversed(initial), tails):
        # All earlier stage denominators are exact multiples of the later ones.
        assert unit % denominator == 0
        scaled = bound * (unit // denominator)
        if scaled > greatest:
            numerator += ((scaled - greatest) * weight.numerator
                          * (tail_unit // weight.denominator))
            greatest = scaled
    return Fraction(numerator, unit * tail_unit)


def bracket(value, places=12):
    scale = 10 ** places
    low, remainder = divmod(value.numerator * scale, value.denominator)
    high = low + bool(remainder)
    def display(number):
        return f"{number // scale}.{number % scale:0{places}d}"
    return f"[{display(low)}, {display(high)}]"


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--pilot", action="store_true")
    pilot = args.parse_args().pilot
    horizons = (16, 40) if pilot else (161, 162)
    for delayed in (True, False):
        rule = "while unused" if delayed else "at birth"
        for n in horizons:
            value = invoice(n, delayed)
            if not pilot:
                assert (value < 1) == (n == 161)
            print(rule, n, bracket(value), "below one" if value < 1 else "at least one")


if __name__ == "__main__":
    main()
