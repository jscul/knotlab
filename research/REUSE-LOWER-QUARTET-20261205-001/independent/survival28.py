"""Read whether a reached loss erases or preserves complete original inputs."""

from pysat.solvers import Glucose4

from physical28 import ORIGINAL_MASK, held, mask, obeys, require, word


def nae_clauses(stage, rename):
    return [[sign * (rename(v) + 1) for v in law] for law in stage for sign in (1, -1)]


def paired(before, after, axes, lost, sibling):
    """The two copies share all 27 original identities and no grown identity."""
    def second_name(v):
        return v if v < 27 else v + 4

    rhs = [second_name(v) for v in axes]
    before_mask, after_mask = tuple(map(mask, before)), tuple(map(mask, after))
    formula = nae_clauses(before, int) + nae_clauses(after, second_name)
    pins = held(axes, lost)
    with Glucose4(bootstrap_with=formula) as sat:
        for tag, extra in (("same_original_survives", []), ("same_original_and_three_retained_values_survive", held(rhs, sibling))):
            if not sat.solve(assumptions=pins + extra):
                yield tag, None
                continue
            signed = {v for v in sat.get_model() if v > 0}
            left = sum(1 << v for v in range(31) if (v + 1) in signed)
            right = sum(1 << v for v in range(31) if (second_name(v) + 1) in signed)
            require(left & ORIGINAL_MASK == right & ORIGINAL_MASK and word(left, axes) == lost
                    and (not extra or word(right, axes) == sibling) and obeys(left, before_mask) and obeys(right, after_mask),
                    "A paired read violates its literal histories, fixed originals, or retained observed values")
            yield tag, {"original_values_hex": hex(left & ORIGINAL_MASK), "pre_state_hex": hex(left), "post_state_hex": hex(right)}


def read_case(before, case):
    axes = case["axes"]
    both = {}
    for lost, before_row in case["literal_actual_witnesses"].items():
        both[lost] = dict(paired(before, before + (case["knot"],), axes, lost, before_row["sibling_word"]))
    require(len({tuple(v is not None for v in outcomes.values()) for outcomes in both.values()}) == 1,
            "The complete-input survival diagnostic is inconsistent on the two signs")
    return both
