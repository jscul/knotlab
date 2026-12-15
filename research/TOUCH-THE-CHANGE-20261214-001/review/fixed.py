"""Individual insertions in the 00 example, including every possible first alternative."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
import json

from insert import closed_arms, loss, offered, outcome, parts, pay, where


FIRST, SECOND, OTHER_SECOND = (35, 36), (18, 81), (18, 27)
FINAL, WATCH = (75, 87), (6, 19)
RESERVE = frozenset(range(27, 33))


def stems(first):
    start, _ = closed_arms("00")
    one = pay(start, first)
    if len(parts(one)) != 1:
        return "first_divides", None
    if offered(one, SECOND) != "yes" or offered(one, OTHER_SECOND) != "yes":
        return "second_unavailable", None
    two, ref = pay(one, SECOND), pay(one, OTHER_SECOND)
    if first != FIRST and loss(one, two, SECOND[0]):
        return "second_still_separates", None
    return "ready", (two, ref)


def test(stem, ins):
    actual, alt = stem
    if set(ins) & RESERVE:
        return "reserve_spent"
    a = outcome(actual, ins, FINAL, WATCH, RESERVE, False)
    if a != "new_loss":
        return a
    return outcome(alt, ins, FINAL, WATCH, RESERVE, True)


def check():
    ok, base = stems(FIRST)
    assert ok == "ready"
    successful = set()
    original_mass = Fraction()
    for part in parts(base[0]):
        for i in combinations(sorted(part), 2):
            if test(base, i) == "restored":
                successful.add(i)
                last_part = where(pay(base[0], i), FINAL[0])
                original_mass += Fraction(2, 64 * (len(part) - 1)) * Fraction(2, 68 * (len(last_part) - 1))
    start, _ = closed_arms("00")
    before, = parts(start)
    excluded = {x for i in successful for x in i}
    excluded.update((*RESERVE, *SECOND, *FINAL, *WATCH))
    free = before - excluded
    blockers = {}
    for first in combinations(sorted(free), 2):
        ok, stem = stems(first)
        if first == FIRST:
            blockers[str(first)] = "actual second separates"
        elif stem is None:
            blockers[str(first)] = ok
        else:
            failure = next(((i, test(stem, i)) for i in sorted(successful) if test(stem, i) != "restored"), None)
            assert failure
            blockers[str(first)] = failure
    prices = {}
    for a in (41, 46, 51):
        ok, stem = stems((35, a))
        assert ok == "ready"
        failures = Counter(test(stem, i) for i in successful)
        assert failures["restored"] + failures["insertion_spent"] == len(successful)
        own_count, own_p = 0, Fraction()
        for part in parts(stem[0]):
            for i in combinations(sorted(part), 2):
                if test(stem, i) == "restored":
                    own_count += 1
                    last = where(pay(stem[0], i), FINAL[0])
                    own_p += Fraction(2, 64 * (len(part) - 1)) * Fraction(2, 68 * (len(last) - 1))
        prices[a] = {"on_actual_successes": dict(failures), "number_under_own_prefix": own_count,
                     "conditional_probability_under_own_prefix": str(own_p)}
    extra = {}
    for opening in (FIRST, (35, 41)):
        _, stem = stems(opening)
        for title, tape in zip(("actual_second", "changed_second"), stem):
            redeemed = pay(tape, (37, 38))
            extra[str((opening, title))] = {"parts": sorted(map(len, parts(redeemed))),
                                             "6_can_meet_93": offered(redeemed, (6, 93)) == "yes"}
    return {"number_original_successful_insertions": len(successful),
            "conditional_original_mass": str(original_mass), "covered_initial_names": sorted(before & excluded),
            "possible_initial_payers_if_covering_every_actual_success": sorted(free),
            "remaining_first_candidates": blockers, "three_fixed_alternatives": prices,
            "extra_changed_second_offer_on_T": extra}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
