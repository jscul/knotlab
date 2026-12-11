"""Check the repairs, coupled equal-gap control, and finite-start amendment."""

import argparse
import json
from itertools import product

from replay import COUPLED, Medium, closure, feedback_firsts, pulse_starts, selected_return


def check_rescues(order):
    max_i = 1 << order
    max_j = 9 * max_i + 5
    baseline = closure(COUPLED, max_i, max_j)
    records = []
    for n in sorted({0, 1, order - 3}):
        cut, _ = selected_return(n)
        rule, i, j = cut
        product_block = (rule[-1], i, j)
        speed = COUPLED.advance[rule[-1]][1]
        after_product = closure(COUPLED, max_i, max_j, cut, (product_block,))
        assert after_product == baseline
        for width in (1, 3):
            if n + width >= order:
                continue
            added = tuple(("V", i << k, 0) for k in range(1, width + 1))
            after_pulses = closure(COUPLED, max_i, max_j, cut, added)
            assert pulse_starts(after_pulses) == {1 << k for k in range(n + width + 1)}
            assert not any(kind == rule[-1] and v - speed * u == j - speed * i
                           for kind, u, v in after_pulses)
            records.append({"cut": cut, "supplied_pulses": added,
                            "last_pulse": max(pulse_starts(after_pulses)),
                            "restored_by_product_seed": len(after_product)})
    return records


def check_equal_gaps():
    modified = Medium(
        COUPLED.advance | {"H": (1, 6), "G0": (2, 12), "G1": (2, 12), "R0": (1, 2), "R1": (1, -1)},
        COUPLED.meet,
        (("H", 1, 1), ("V", 1, 0), ("A", 1, 5), ("G0", 1, 5), ("G1", 2, 14)),
        COUPLED.middle,
    )
    baseline = closure(modified, 32, 300)
    expected = {(1, 0)} | {(i, 6 * i - 5) for i in range(2, 33)}
    pulses = {(i, j) for kind, i, j in baseline if kind == "V" and (kind, i, j - 1) not in baseline}
    assert pulses == expected
    assert ("B", 2, 8) in feedback_firsts(modified, baseline)
    assert ("B", 3, 17) in baseline
    assert ("B", 3, 17) not in feedback_firsts(modified, baseline)
    cut = ("makeB", 3, 17)
    assert closure(modified, 32, 300, cut) == baseline
    return {"cut": cut, "earlier_first_block": ("B", 2, 8), "pulse_firsts": len(pulses)}


def wire_values(left, right):
    return tuple((left[k], *(right[m] for m in range(3) if m != k)) for k in range(3))


def mixed(word):
    return len(set(word)) == 2


def meeting_projection(input_links, output_link, erased=None):
    projected = set()
    for p, q, r, pp, qq, rr in product((0, 1), repeat=6):
        cores = ((pp, q, rr), (pp, qq, r))
        if any(k != erased and not mixed(word) for k, word in enumerate(cores)):
            continue
        x, y, z = (p, q, r), (p, qq, rr), (pp, qq, rr)
        left = [u for u, v in input_links if v == x]
        right = [u for u, v in input_links if v == y]
        outputs = [v for u, v in output_link if u == z]
        projected.update(product(left, right, outputs))
    return projected


def check_finite_start():
    words = list(product((0, 1), repeat=3))
    pairs = {(x, y) for x, y in product(words, repeat=2) if all(map(mixed, wire_values(x, y)))}
    powers = [{(word, word) for word in words}]
    counts = []
    for length in range(1, 5):
        powers.append({(x, z) for x, y in powers[length - 1] for y2, z in pairs if y == y2})
        counts.append(sum(mixed(x) and mixed(z) for x, z in powers[length]))
    assert counts == [18, 30, 36, 36]
    first_input = (0, 1, 1)
    second_input = (1, 0, 0)
    assert {y[0] for x, y in pairs if x == first_input} == {0}
    assert {y[0] for x, y in pairs if x == second_input} == {1}
    original = meeting_projection(powers[1], pairs)
    assert sum(all(map(mixed, row)) for row in original) == 168
    assert len({(left, right) for left, right, _ in original}) == 62
    assert powers[4] == {(x, y) for x, y in product(words, repeat=2) if mixed(y) or x == y}
    amended = meeting_projection(powers[3], pairs)
    assert amended == {(left, right, out) for left, right, out in product(words, repeat=3)
                       if mixed(out) or left == tuple(1 - bit for bit in out) or right == out}
    for erased in (0, 1):
        assert meeting_projection(powers[3], pairs, erased) == set(product(words, repeat=3))
    for link, place in product(range(4), range(3)):
        source = tuple(int(k != place) for k in range(3))
        target = tuple(int(k == place) for k in range(3))
        assignment = [source] * (link + 1) + [target] * (4 - link)
        violations = [(t, k) for t in range(4)
                      for k, word in enumerate(wire_values(assignment[t], assignment[t + 1])) if not mixed(word)]
        assert violations == [(link, place)]
    cut, _ = selected_return(2)
    rival = ("Q0", 4, 26)
    reuse = closure(COUPLED, 8, 30, cut)
    fresh_only_bound = closure(COUPLED, 8, 30, cut, omitted=(("toQ0", 4, 26),))
    assert ("Q0", 4, 25) not in reuse and rival in reuse and rival not in fresh_only_bound
    return {"mixed_word_pairs_by_link_count": counts, "conflicting_first_places": [0, 1],
            "amended_advance_projection": len(powers[4]), "amended_meeting_projection": len(amended),
            "each_single_core_cut_projection": len(words) ** 3, "rival_skipped_without_reuse": rival,
            "individually_necessary_advance_knots": 12}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order", type=int, default=7)
    args = parser.parse_args()
    if args.order < 3:
        parser.error("order must be at least 3")
    result = {"rescue_through_i": 1 << args.order, "rescues": check_rescues(args.order),
              "coupled_equal_gaps": check_equal_gaps(), "finite_start": check_finite_start()}
    print(json.dumps(result, indent=2))
