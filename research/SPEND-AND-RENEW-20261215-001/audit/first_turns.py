"""Exact complete-spending upper price, counting every turn through the cap."""

from fractions import Fraction
from math import prod


def continuation(remaining, size, double_probability, later, discount=1):
    if remaining == 0:
        return discount * (1 + later[0])
    single_probability = Fraction(2 * remaining, size) - 2 * double_probability
    value = (1 - single_probability - double_probability) * later[remaining]
    value += single_probability * later[remaining - 1]
    if remaining >= 2:
        value += double_probability * later[remaining - 2]
    return discount * value


def generic_turn(later, size, discount=1):
    result = []
    for remaining in range(7):
        lower = max(Fraction(0), Fraction(2 * remaining - size, size))
        upper = Fraction(2 * (remaining // 2), size)
        result.append(max(continuation(remaining, size, q, later, discount)
                          for q in (lower, upper)))
    return result


def cap_at_ten(first_part, cap=12):
    later = [Fraction(0)] * 7
    for i in range(cap - 1, 1, -1):
        later = generic_turn(later, 10 + 4 * i)
    second = generic_turn(later, 14)
    # Four surviving originals means the first service doubled two of the six.
    # The four are in a part of size at least ten on the next service.
    second[4] = max(continuation(4, 14, q, later)
                    for q in (Fraction(0), Fraction(12, 9 * 14)))
    return continuation(6, 10, Fraction(30, 10 * (first_part - 1)), second)


def three_coupon_bill(size, cap, discount=1):
    total = Fraction(0)
    for j in range(1, cap + 1):
        absent = [prod(1 - Fraction(2 * k, size + 4 * i) for i in range(j - 1))
                  for k in (1, 2, 3)]
        total += discount ** j * (1 - 3 * absent[0] + 3 * absent[1] - absent[2])
    return total


def discounted_bill(initial, first_part, cap, discount):
    later = [Fraction(0)] * 7
    for i in range(cap - 1, 2, -1):
        later = generic_turn(later, initial + 4 * i, discount)

    def four_with_six(size, after):
        upper = Fraction(12, size * (first_part + 3))
        return max(continuation(4, size, q, after, discount)
                   for q in (Fraction(0), upper))

    third = generic_turn(later, initial + 8, discount)
    third_if_unchanged = four_with_six(initial + 8, later)
    second = generic_turn(third, initial + 4, discount)
    after_outside = Fraction(initial - first_part, initial + 4)
    second[4] = (four_with_six(initial + 4, third)
                 - discount * after_outside * (third[4] - third_if_unchanged))
    return continuation(6, initial, Fraction(30, initial * (first_part - 1)),
                        second, discount)


if __name__ == "__main__":
    rows = [cap_at_ten(6), cap_at_ten(8), three_coupon_bill(12, 12)]
    assert rows == [Fraction(409845034, 440314875), Fraction(1486738, 1671525),
                    Fraction(6650035351, 7872184320)]
    assert max(rows) < Fraction(931, 1000)
    for label, row in zip(("v=10, c=6", "v=10, c=8", "v>=12"), rows):
        print(label, row)

    x = Fraction(2, 3)
    cap = 80
    tail = x ** (cap + 1) / (1 - x)
    tilted = [discounted_bill(v, c, cap, x) + tail
              for v in (10, 12) for c in range(6, v, 2)]
    tilted.append(three_coupon_bill(14, cap, x) + tail)
    upper = Fraction(30577, 1000000)
    assert max(tilted) < upper and upper ** 5 < x ** 43
    print("Discounted bills upper, including tail", upper)
