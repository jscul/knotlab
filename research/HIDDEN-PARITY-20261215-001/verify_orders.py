"""Check the two outside-single formulas directly against the eight-name rule."""

import argparse
from itertools import product


def mixed(weight, size):
    return 0 < weight < size


def projected_missing(group, size_r, r, u, fresh, outside_mask, outside_sum, total):
    """Require old missing words for every permitted restoration at one exterior."""
    for inside_letter, outside_letter in product(range(2), repeat=2):
        weight = inside_letter + outside_letter + fresh
        if weight % 2 == 0 and weight not in (0, 8):
            continue

        old_r = r + (inside_letter if group == "R" else 0)
        old_u = u + (inside_letter if group == "U" else 0)
        if not outside_mask & (1 << outside_letter):
            return False
        if (old_r + old_u + outside_letter + outside_sum) % 2 != total:
            return False
        if not mixed(old_u, 6) or (not mixed(old_r, size_r) and old_u % 2):
            return False
    return True


def predicted_missing(group, size_r, r, u, fresh, outside_mask, outside_sum, total):
    if outside_mask != 3 or not mixed(fresh, 6):
        return False
    if (r + u + fresh + outside_sum) % 2 == total:
        return False
    if group == "R":
        return mixed(u, 6) and (mixed(r, size_r - 1) or u % 2 == 0)
    return mixed(u, 5) and mixed(r, size_r)


def check(pilot):
    examined = positive = 0
    sizes = (2,) if pilot else (2, 3, 4)
    exteriors = [(3, 0, 0)] if pilot else list(product(range(4), range(2), range(2)))
    for size_r, group in product(sizes, ("R", "U")):
        remaining_r = size_r - (group == "R")
        remaining_u = 6 - (group == "U")
        for r, u, fresh in product(range(remaining_r + 1), range(remaining_u + 1), range(7)):
            for outside_mask, outside_sum, total in exteriors:
                case = (group, size_r, r, u, fresh, outside_mask, outside_sum, total)
                actual = projected_missing(*case)
                predicted = predicted_missing(*case)
                if actual != predicted:
                    raise AssertionError(f"{case}: projection {actual}, formula {predicted}")
                examined += 1
                positive += int(actual)
    return examined, positive


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="check the smallest fixed exterior")
    cases, matches = check(parser.parse_args().pilot)
    print(f"{cases} comparisons agreed, including {matches} missing weight cases")
