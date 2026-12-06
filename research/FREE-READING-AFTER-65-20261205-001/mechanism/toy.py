"""Exhaustively replay the synthetic eight-distinction counterexample."""

import argparse
import hashlib
import json
from itertools import combinations, product
from pathlib import Path


NAMES = "uvxyagth"
ORIGINALS = "uvxya"
READING = "uvag"
RETAINED = "t"
KNOTS = ("uvx", "uxy", "uya", "xvg", "xyg", "uvt", "vth", "vgh")
PAYERS = (None, "ux", "uy", "xv", "xg", "uv", "vt", "vh")
MARK = 5
BLOCKER = 8
SIGNS = ("0001", "1110")
ALL_TRIPLE_WORDS = {f"{number:03b}" for number in range(8)}


def word(state, names):
    return "".join(str(state[name]) for name in names)


def allowed(state, knot):
    return 0 < sum(state[name] for name in knot) < 3


def flip_g(state):
    return {**state, "g": 1 - state["g"]}


def complement(bits):
    return bits.translate(str.maketrans("01", "10"))


def check_prefix(stop, omit_mark=False):
    earlier = {}
    payments = []
    for birth, (knot, pair) in enumerate(zip(KNOTS[:stop], PAYERS[:stop], strict=True), 1):
        if omit_mark and birth == MARK:
            continue
        assert len(set(knot)) == 3
        assert all(set(knot) != set(other) for other in earlier.values())
        if pair is not None:
            assert set(pair) < set(knot)
            donors = [age for age, other in earlier.items() if set(pair) < set(other)]
            assert donors
            payments.append({"birth": birth, "pair": pair, "prior_donors": donors})
        else:
            assert birth == 1
        earlier[birth] = knot

    names = [name for name in NAMES if any(name in knot for knot in earlier.values())]
    assignments = (dict(zip(names, values)) for values in product((0, 1), repeat=len(names)))
    states = [state for state in assignments if all(allowed(state, knot) for knot in earlier.values())]
    written = {frozenset(knot) for knot in earlier.values()}
    triples = list(combinations(names, 3))
    for triple in triples:
        expected = ALL_TRIPLE_WORDS
        if frozenset(triple) in written:
            expected = expected - {"000", "111"}
        seen = {word(state, triple) for state in states}
        assert seen == expected, (stop, omit_mark, triple, expected - seen, seen - expected)

    return {
        "through_birth": stop,
        "names": "".join(names),
        "complete_state_count": len(states),
        "written_triples_with_all_six": len(written),
        "unwritten_triples_with_all_eight": len(triples) - len(written),
        "latest_payment": payments[-1] if payments else None,
        "reading_words": sorted({word(state, READING) for state in states})
        if set(READING) <= set(names) else None,
    }, states


def signed_case(sign, intact, omitted):
    before = [state for state in omitted[BLOCKER - 1] if word(state, READING) == sign]
    after = [state for state in omitted[BLOCKER] if word(state, READING) == sign]
    assert before == after and before
    assert all(not allowed(state, KNOTS[MARK - 1]) for state in before)
    assert all(flip_g(state) in intact[BLOCKER - 1] for state in before)
    blocked = [state for state in after if flip_g(state) not in intact[BLOCKER]]
    assert len(blocked) == 1
    restored = blocked[0]
    fixed = ORIGINALS + "h" + RETAINED
    pinned = word(restored, fixed)
    assert not any(word(state, fixed) == pinned for state in intact[BLOCKER])
    assert not allowed(flip_g(restored), KNOTS[BLOCKER - 1])

    original_and_retained = ORIGINALS + RETAINED
    survivors = [
        state for state in intact[BLOCKER]
        if word(state, original_and_retained) == word(restored, original_and_retained)
    ]
    assert len(survivors) == 1
    survivor = survivors[0]
    assert survivor["g"] != restored["g"] and survivor["h"] != restored["h"]

    def possible_g(states):
        return sorted({state["g"] for state in states if word(state, fixed) == pinned})

    return {
        "restored_reading": sign,
        "original_word": word(restored, ORIGINALS),
        "fixed_U_h_t": pinned,
        "return_states_before_blocker": sorted(word(state, NAMES) for state in before),
        "return_states_after_blocker": sorted(word(state, NAMES) for state in after),
        "blocked_restoring_state": word(restored, NAMES),
        "intact_solo_g_mate_before_blocker": word(flip_g(restored), NAMES),
        "intact_same_U_and_t_after_blocker": word(survivor, NAMES),
        "possible_g_at_fixed_U_h_t": {
            "intact_before_blocker": possible_g(intact[BLOCKER - 1]),
            "omitted_before_blocker": possible_g(omitted[BLOCKER - 1]),
            "intact_after_blocker": possible_g(intact[BLOCKER]),
            "omitted_after_blocker": possible_g(omitted[BLOCKER]),
        },
    }


def run():
    intact, omitted = {}, {}
    intact_checks, omitted_checks = [], []
    for birth in range(1, len(KNOTS) + 1):
        check, intact[birth] = check_prefix(birth)
        intact_checks.append(check)
        if birth >= MARK:
            check, omitted[birth] = check_prefix(birth, omit_mark=True)
            omitted_checks.append(check)

    full = {f"{number:04b}" for number in range(16)}
    assert set(intact_checks[MARK - 2]["reading_words"]) == full
    for birth in range(MARK, BLOCKER + 1):
        assert set(intact_checks[birth - 1]["reading_words"]) == full - set(SIGNS)
        assert set(omitted_checks[birth - MARK]["reading_words"]) == full

    cases = [signed_case(sign, intact, omitted) for sign in SIGNS]
    for key in (
        "restored_reading", "original_word", "fixed_U_h_t", "blocked_restoring_state",
        "intact_solo_g_mate_before_blocker", "intact_same_U_and_t_after_blocker",
    ):
        assert complement(cases[0][key]) == cases[1][key]
    for key in ("return_states_before_blocker", "return_states_after_blocker"):
        assert sorted(map(complement, cases[0][key])) == cases[1][key]
    for key, signs in cases[0]["possible_g_at_fixed_U_h_t"].items():
        assert sorted(1 - sign for sign in signs) == cases[1]["possible_g_at_fixed_U_h_t"][key]

    without_h = NAMES.replace("h", "")
    projection_counts = {}
    for label, history in (("intact", intact), ("omitted", omitted)):
        before = {word(state, without_h) for state in history[BLOCKER - 1]}
        after = {word(state, without_h) for state in history[BLOCKER]}
        assert before == after
        projection_counts[label] = len(after)

    return {
        "synthetic": True,
        "full_state_word_order": NAMES,
        "original_word_order": ORIGINALS,
        "fixed_comparison_word_order": ORIGINALS + "h" + RETAINED,
        "reading_word_order": READING,
        "retained_grown_name": RETAINED,
        "ordered_knots": KNOTS,
        "marked_birth": MARK,
        "later_blocker_birth": BLOCKER,
        "intact_prefixes": intact_checks,
        "marked_omitted_prefixes": omitted_checks,
        "signed_cases": cases,
        "unchanged_projection_without_h_counts": projection_counts,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write toy.json")
    args = parser.parse_args()
    encoded = (json.dumps(run(), indent=2) + "\n").encode("ascii")
    receipt = Path(__file__).with_suffix(".json")
    if args.write:
        receipt.write_bytes(encoded)
    else:
        assert receipt.read_bytes() == encoded, "toy receipt does not replay"
    print(hashlib.sha256(encoded).hexdigest())


if __name__ == "__main__":
    main()
