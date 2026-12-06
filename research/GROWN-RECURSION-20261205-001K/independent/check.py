"""Exhaust every old relation on an original bit, a payer, a retained name and the old holder."""
from itertools import product
import json
from pathlib import Path


def mixed(*bits):
    return len(set(bits)) > 1


def main():
    states = list(product((0, 1), repeat=4))  # original label, payer a, retained x, old holder u
    # Per-state extension first, with no assumption about which old states coexist.
    lifts = {}
    for state in states:
        original, a, x, u = state
        after_intro = [v for v in (0, 1) if mixed(a, u, v)]
        both = [v for v in after_intro if mixed(x, u, v)]
        assert 1 - u in both
        assert (x in both) == (u == 1 - x)
        lifts[state] = both

    table_checks = 0
    for subset in range(1 << len(states)):
        old = [v for i, v in enumerate(states) if subset & (1 << i)]
        # Keep full original labels and the old payer, even when original/holder values differ across the fibre.
        wanted = {(orig, a, x) for orig, a, x, u in old if u == 1 - x}
        got = {(state[0], state[1], state[2]) for state in old if state[2] in lifts[state]}
        assert got == wanted
        assert all(lifts[state] for state in old)
        table_checks += 1

    # A second proposed closing knot adds no constraint wherever its old inputs are already opposite.
    # Check arbitrary preceding constraints on the next holder w by exhausting all subsets of its possible bits.
    repeat_checks = 0
    for x in (0, 1):
        v = 1 - x
        for old_w_mask in range(4):
            pre = {w for w in (0, 1) if old_w_mask & (1 << w)}
            post = {w for w in pre if mixed(x, v, w)}
            assert post == pre
            repeat_checks += 1

    # A different retained/outside reference may force a real new exclusion at the same opposite-holder pin.
    outside = [(x, 1 - x, 1 - x, 1 - x) for x in (0, 1)]  # x, v, y, proposed w
    assert all(mixed(x, v, w) and not mixed(y, v, w) for x, v, y, w in outside)
    return {
        "old_relation_count": table_checks,
        "local_states": len(lifts),
        "exact_old_label_and_payer_fibres": True,
        "all_old_states_extend_with_opposite_new_value": True,
        "repeat_pinned_subrelations": repeat_checks,
        "outside_reference_counterexamples": outside,
        "separate_assumptions": "This relation calculation does not assert whole-stage legality or payment at either step.",
    }


if __name__ == "__main__":
    out = Path(__file__).with_name("receipt.json")
    out.write_text(json.dumps(main(), indent=2) + "\n")
