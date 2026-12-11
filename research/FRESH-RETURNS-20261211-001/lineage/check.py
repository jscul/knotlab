"""Check the local factors, arbitrary restrictions, and the rival-producer control."""

import json
from itertools import product


BITS = (0, 1)
UNARY = (("a", "b", "e"), ("c", "e", "d"), ("d", "a", "r"))
BINARY = (("c", "f", "d"), ("d", "a", "r"))


def states(names, knots):
    for word in product(BITS, repeat=len(names)):
        state = dict(zip(names, word))
        if all(len({state[name] for name in knot}) == 2 for knot in knots):
            yield state


def words(allowed, visible):
    return {tuple(state[name] for name in visible) for state in allowed}


def producer_factors():
    unary_names = tuple("abcedr")
    binary_names = tuple("abcfdr")
    unary = words(states(unary_names, UNARY), "abcr")
    binary = words(states(binary_names, BINARY), "abcfr")
    assert unary == {
        (a, b, c, r) for a, b, c, r in product(BITS, repeat=4)
        if a != b or c == a or r != a
    }
    assert binary == {
        (a, b, c, f, r) for a, b, c, f, r in product(BITS, repeat=5)
        if c == a or f == a or r != a
    }
    for names, knots, visible in ((unary_names, UNARY, "abcr"), (binary_names, BINARY, "abcfr")):
        for index in range(len(knots)):
            reduced = knots[:index] + knots[index + 1:]
            assert words(states(names, reduced), visible) == set(product(BITS, repeat=len(visible)))
    return {"unary_words": len(unary), "binary_words": len(binary), "single_knot_omissions": 5}


def requirements(name, value, trace):
    for index, (left, right, child) in enumerate(trace):
        if name == child:
            left_steps, left_values = requirements(left, 1 - value, trace[:index])
            right_steps, right_values = requirements(right, 1 - value, trace[:index])
            return {index} | left_steps | right_steps, left_values | right_values
    return set(), {(name, value)}


def prefix_states(initial, trace, keep, allowed_bases):
    names = initial + tuple(child for _, _, child in trace)
    knots = tuple(knot for knot, enabled in zip(trace, keep) if enabled)
    return [state for state in states(names, knots)
            if tuple(state[name] for name in initial) in allowed_bases]


def conjunction_control():
    initial = ("one", "p", "q")
    trace = (("one", "p", "u"), ("one", "q", "v"), ("u", "v", "r"))
    possibilities = [(1, p, q) for p, q in product(BITS, repeat=2)]
    names = initial + tuple(child for _, _, child in trace)
    base_tests = 0
    prefix_tests = 0
    force_tests = 0
    for use in product(BITS, repeat=len(possibilities)):
        allowed_bases = {word for word, enabled in zip(possibilities, use) if enabled}
        if not allowed_bases:
            continue
        for keep in product(BITS, repeat=len(trace)):
            full = prefix_states(initial, trace, keep, allowed_bases)
            assert full
            base_tests += 1
            for length in range(len(trace) + 1):
                old_names = names[:len(initial) + length]
                prefix = prefix_states(initial, trace[:length], keep[:length], allowed_bases)
                assert words(full, old_names) == words(prefix, old_names)
                prefix_tests += 1
            for name, value in product(names, BITS):
                ancestors, required = requirements(name, value, trace)
                expected = all(keep[index] for index in ancestors) and all(
                    base[initial.index(leaf)] == bit for leaf, bit in required for base in allowed_bases
                )
                assert all(state[name] == value for state in full) == expected
                force_tests += 1
    return {"restriction_erasure_pairs": base_tests, "projection_tests": prefix_tests,
            "forced_value_tests": force_tests}


def shared_mask_control():
    second = (("g", "h", "k"), ("k", "a", "s"))
    seed_names = "cfgh"
    knots = tuple(("a", "b", signal) for signal in seed_names) + BINARY + second
    projected = words(states(tuple("abcfdrghks"), knots), "cfrghs")
    expected = {
        values for values in product(BITS, repeat=6)
        if any(values[:3] != (1 - a, 1 - a, a) and values[3:] != (1 - a, 1 - a, a) for a in BITS)
    }
    assert projected == expected
    assert (1, 1, 0, 0, 0, 1) not in projected and (0, 0, 1, 1, 1, 0) not in projected
    return {"six_signal_words": len(projected), "opposite_polarity_conflicts": 64 - len(projected)}


def rival_producers():
    seed_p = ("a", "b", "p")
    seed_q = ("a", "b", "q")
    p_rule = (("a", "b", "e"), ("p", "e", "d"), ("d", "a", "r"))
    q_rule = (("a", "b", "f"), ("q", "f", "g"), ("g", "a", "r"))
    names = tuple("abpqredfg")
    mixed = set(product(BITS, repeat=3)) - {(0, 0, 0), (1, 1, 1)}
    both = p_rule + q_rule
    old_states_excluded = []
    for chosen, rival, retained_seed in ((p_rule, q_rule, seed_q), (q_rule, p_rule, seed_p)):
        assert words(states(names, (seed_p, seed_q) + chosen), "abr") == mixed
        assert len(words(states(names, (retained_seed,) + chosen), "abr")) == 8
        assert words(states(names, (retained_seed,) + both), "abr") == mixed
        before = set(words(states(names, (retained_seed,) + chosen + rival[:2]), names))
        after = set(words(states(names, (retained_seed,) + both), names))
        assert after < before
        assert any(dict(zip(names, state))["r"] == 0 for state in before - after)
        old_states_excluded.append(len(before - after))
    return {"both_choices_diverge_after_seed_erasure": 2,
            "old_states_excluded_by_final_rival_knot": old_states_excluded}


if __name__ == "__main__":
    print(json.dumps({
        "producer_factors": producer_factors(),
        "conjunction": conjunction_control(),
        "shared_mask": shared_mask_control(),
        "rival_producers": rival_producers(),
    }, indent=2))
