"""Independent-family confidence bounds and exact controls for a stopped archive."""

from fractions import Fraction
from itertools import product
import json
from math import expm1, log, log1p, prod


F = Fraction


def binary_divergence(observed, possible):
    if observed == 0:
        return -log1p(-possible)
    if observed == 1:
        return -log(possible)
    return observed * log(observed / possible) + (1 - observed) * log((1 - observed) / (1 - possible))


def invert(observed, n, alpha, side):
    """Invert the one-sided Chernoff bound for a mean of independent [0,1] terms."""
    if not 0 <= observed <= 1 or not n > 0 or not 0 < alpha < 1 or side not in ("lower", "upper"):
        raise ValueError((observed, n, alpha, side))
    if observed == 0:
        return 0 if side == "lower" else -expm1(log(alpha) / n)
    if observed == 1:
        return alpha ** (1 / n) if side == "lower" else 1
    cutoff = -log(alpha) / n
    lo, hi = (0.0, observed) if side == "lower" else (observed, 1.0)
    for _ in range(62):
        middle = (lo + hi) / 2
        if middle in (lo, hi):
            break
        out = binary_divergence(observed, middle) > cutoff
        if out == (side == "lower"):
            lo = middle
        else:
            hi = middle
    return lo if side == "lower" else hi


def weighted_interval(verified_mass, possible_mass, bound=1, alpha=.05):
    """Return sample identification endpoints and uncertainty on the mean target.

    The pairs are independent between root families. Within a pair, the lower
    and upper indicators can be dependent, and the roots need not share one
    Bernoulli mean. A known outcome has equal lower and upper indicators.
    """
    pairs = list(zip(map(F, verified_mass), map(F, possible_mass), strict=True))
    if not pairs or not all(0 <= lo <= hi <= bound for lo, hi in pairs):
        raise ValueError("Each assigned family needs finite, ordered mass bounds")
    n = len(pairs)
    left, right = tuple(sum(v, F()) / n for v in zip(*pairs, strict=True))
    lower = invert(float(left / bound), n, alpha / 2, "lower") * bound
    upper = invert(float(right / bound), n, alpha / 2, "upper") * bound
    upper_one_sided = invert(float(right / bound), n, alpha, "upper") * bound
    return {"root_families": n, "bound": bound, "sample_identification": [[v.numerator, v.denominator] for v in (left, right)],
            "simultaneous_interval": [min(1, lower), min(1, upper)],
            "one_sided_upper": min(1, upper_one_sided), "alpha": alpha}


def stopped_control():
    """Integrate a cloning example in which one parent has already hit the new target."""
    parent_masses = {"already_hit": F(1, 3), "still_open": F(1, 6)}
    old_censor = F(1, 4)
    completed_negative = F(1, 4)
    true_after_censor = F(2, 5)
    child_hit = {"already_hit": F(1), "still_open": F(1, 3)}
    ready = sum(parent_masses.values())
    child_mass = ready / 2
    lower = upper = F()
    assert ready + old_censor + completed_negative == 1
    for parents in product(parent_masses, repeat=2):
        selection = prod(parent_masses[name] / ready for name in parents)
        for observed in product((0, 1), repeat=2):
            chance = selection * prod(child_hit[name] if hit else 1 - child_hit[name]
                                       for name, hit in zip(parents, observed, strict=True))
            visible = child_mass * sum(observed)
            lower += chance * visible
            upper += chance * (visible + old_censor)
    true = lower + old_censor * true_after_censor
    assert (lower, true, upper) == (F(7, 18), F(22, 45), F(23, 36))
    return {"observed_target_lower": str(lower), "complete_history_truth": str(true), "observed_target_upper": str(upper),
            "incorrect_count_if_prefix_and_inherited_hit_both_credited": str(lower + parent_masses["already_hit"])}


def spine_control():
    """Pick the archive split independently of its scored children and recover lost parents."""
    class_mass = (F(1, 8), F(7, 8))
    conditional_hits = (1, F(1, 3))
    overall = sum(w * q for w, q in zip(class_mass, conditional_hits, strict=True))
    parents = (F(2, 3), F(1, 3))
    complete = tuple(1 - (1 - parent) ** 2 for parent in parents)
    outcomes = tuple(pr * q + (1 - pr) * q for pr, q in zip(complete, conditional_hits, strict=True))
    assert overall == F(5, 12) and outcomes == conditional_hits
    return {"native_hit": str(overall), "recover_when_selected_ancestor_has_no_archive_child": [str(1 - v) for v in complete]}


if __name__ == "__main__":
    print(json.dumps({"old_stop_control": stopped_control(), "spine_control": spine_control(),
                      "independent_complete_zero_in_256": weighted_interval([0] * 256, [0] * 256)},
                     indent=2, sort_keys=True))
