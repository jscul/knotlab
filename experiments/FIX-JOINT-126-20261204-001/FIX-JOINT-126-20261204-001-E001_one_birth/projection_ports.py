"""Read the offered knot on each fixed original input and holder sign."""

import json
from itertools import product
from time import perf_counter

from pysat.solvers import Minisat22


ORIGINAL_NAMES = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINAL_NAMES)) - 1
WORDS = tuple("".join(word) for word in product("01", repeat=3))
EQUAL = {"000", "111"}
ELIMINATED = {("000",): "only_000", ("111",): "only_111", ("000", "111"): "both_equal_words"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def triple(row):
    names = tuple(row)
    require(len(names) == 3 and all(type(x) is int and x >= 0 for x in names) and len(set(names)) == 3,
            f"Expected three distinct nonnegative names, got {names!r}")
    return names


def complete_inputs(targets):
    words = tuple(int(x, 16) if isinstance(x, str) else x for x in targets)
    require(len(words) == 2 and all(type(word) is int and 0 <= word <= ORIGINAL_MASK for word in words)
            and words[0] ^ words[1] == ORIGINAL_MASK,
            "Expected two complementary complete 27-bit original inputs")
    return words


def clauses(laws):
    for law in laws:
        yield [x + 1 for x in law]
        yield [-x - 1 for x in law]


def word_at(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def pins(names, word):
    return [x + 1 if bit == "1" else -x - 1 for x, bit in zip(names, word)]


def input_hex(value):
    return f"0x{value:07x}"


def model_state(solver, width):
    raw = [literal for literal in solver.get_model() if abs(literal) <= width]
    require({abs(literal) for literal in raw} == set(range(1, width + 1)),
            "The solver did not return a complete state on the declared names")
    return sum(1 << (literal - 1) for literal in raw if literal > 0)


def read_words(solver, fixed, target, holder, sign, offer, old_width, width, law_masks, *, after):
    present = {}
    for word in WORDS:
        if not solver.solve(assumptions=fixed + pins(offer, word)):
            continue
        state = model_state(solver, width)
        require(state & ORIGINAL_MASK == target and (state >> holder) & 1 == sign
                and word_at(state, offer) == word
                and all((state & law) not in (0, law) for law in law_masks)
                and (not after or word not in EQUAL),
                "A conditional model fails its original word, holder sign, offered word or raw laws")
        if not after and width > old_width:
            present[word] = {
                "state_hex": hex(state & ((1 << old_width) - 1)),
                "extended_state_hex": hex(state),
                "free_port": {"name": old_width, "value": (state >> old_width) & 1},
            }
        else:
            present[word] = {"state_hex": hex(state)}
    return {"words": list(present), "states_by_word": present}


def analyze(stage, offer, targets, holder=126):
    """Return two complete, complementary conditional panels in target order.

    The solver adds only the supplied offer to the post stage. A next fresh
    port is an unconstrained extension before the offer and part of the
    held state afterward. Words follow the supplied offer's name order.
    """
    laws = tuple(map(triple, stage))
    offer = triple(offer)
    original_inputs = complete_inputs(targets)
    held = {x for law in laws for x in law}
    old_width = len(held)
    require(len({tuple(sorted(law)) for law in laws}) == len(laws) and held == set(range(old_width))
            and set(ORIGINAL_NAMES) <= held and type(holder) is int and holder in held and holder not in ORIGINAL_NAMES,
            "Expected a contiguous held stage, an original roster and a later held output")
    require(tuple(sorted(offer)) not in {tuple(sorted(law)) for law in laws}, "The offered knot is already written")
    fresh = set(offer) - held
    require(not fresh or fresh == {old_width}, "An offer can use at most the next fresh name")
    width = old_width + bool(fresh)
    law_masks = [sum(1 << x for x in law) for law in laws]
    # Reserve a separate fixed auxiliary so the model includes a free new
    # name even in the solver with no law on it.
    pre_cnf = [*clauses(laws), [width + 1]]
    post_cnf = pre_cnf + list(clauses((offer,)))

    rows = []
    with (Minisat22(bootstrap_with=pre_cnf) as before,
          Minisat22(bootstrap_with=post_cnf) as after):
        for target in original_inputs:
            original_word = word_at(target, ORIGINAL_NAMES)
            original_pins = pins(ORIGINAL_NAMES, original_word)
            by_sign = {}
            eliminated = {}
            for sign in (0, 1):
                fixed = original_pins + pins((holder,), str(sign))
                pre = read_words(before, fixed, target, holder, sign, offer, old_width, width, law_masks, after=False)
                post = read_words(after, fixed, target, holder, sign, offer, old_width, width, law_masks, after=True)
                require(post["words"] == [word for word in pre["words"] if word not in EQUAL],
                        "The post projection differs from adding only not-all-equal to the pre projection")
                if fresh:
                    position = offer.index(old_width)
                    require(all(word[:position] + str(1 - int(word[position])) + word[position + 1:] in pre["words"]
                                for word in pre["words"]), "The new port was constrained before the offer")
                if pre["words"] and not post["words"]:
                    eliminated[str(sign)] = ELIMINATED[tuple(pre["words"])]
                by_sign[str(sign)] = {"before": pre, "after": post}
            pre_signs = [int(sign) for sign, item in by_sign.items() if item["before"]["words"]]
            post_signs = [int(sign) for sign, item in by_sign.items() if item["after"]["words"]]
            require(not fresh or pre_signs == post_signs, "An offer with one free third changed the available holder signs")
            rows.append({
                "original_input_hex": input_hex(target), "original_word_in_name_order": original_word,
                "complement_input_hex": input_hex(target ^ ORIGINAL_MASK), "holder": holder, "offer": list(offer),
                "pre_holder_signs": pre_signs, "post_holder_signs": post_signs, "input_survives": bool(post_signs),
                "pre_state_names": old_width, "post_state_names": width,
                "pre_fresh_extension": {"name": old_width, "semantics": "unconstrained before the offer"} if fresh else None,
                "by_holder_sign": by_sign, "eliminated_signs": eliminated,
            })

    flip = str.maketrans("01", "10")
    for phase in ("before", "after"):
        for sign in (0, 1):
            left = rows[0]["by_holder_sign"][str(sign)][phase]["words"]
            right = rows[1]["by_holder_sign"][str(1 - sign)][phase]["words"]
            require({word.translate(flip) for word in left} == set(right),
                    "The complementary input, opposite sign or complemented port words disagree")
    for row in rows:
        row["checks"] = {"all_models_verified": True, "conditional_nae_restriction": True,
                         "complement_symmetry": True, "sat_word_queries": 32}
    return rows


def calibrate():
    """Test three small unrelated relations without reading a scored stage."""
    started = perf_counter()
    originals = tuple((x, x + 1, x + 2) for x in range(0, 27, 3))
    holder_law = (0, 1, 27)
    stage = originals + (holder_law, (1, 4, 28), (1, 7, 29))
    current = sum(1 << x for x in range(1, 27, 3))
    targets = (current, ORIGINAL_MASK ^ current)
    restricted = analyze(stage, (27, 28, 29), targets, holder=27)
    require(restricted[0]["pre_holder_signs"] == restricted[1]["pre_holder_signs"] == [0, 1]
            and restricted[0]["post_holder_signs"] == [1] and restricted[1]["post_holder_signs"] == [0]
            and restricted[0]["eliminated_signs"] == {"0": "only_000"}
            and restricted[1]["eliminated_signs"] == {"1": "only_111"},
            "Toy single-word elimination differs")
    fresh = analyze(stage, (27, 28, 30), targets, holder=27)
    require(all(row["pre_holder_signs"] == row["post_holder_signs"] == [0, 1] for row in fresh)
            and fresh[0]["by_holder_sign"]["0"]["before"]["words"] == ["000", "001"]
            and fresh[0]["by_holder_sign"]["0"]["after"]["words"] == ["001"]
            and fresh[0]["by_holder_sign"]["0"]["before"]["states_by_word"]["001"]["free_port"] == {"name": 30, "value": 1},
            "Toy fresh extension differs")
    equal_stage = originals + (holder_law,) + tuple((x, y, 31) for x in (0, 1) for y in (28, 29, 30))
    both = analyze(equal_stage, (28, 29, 30), targets, holder=27)
    require(all(row["pre_holder_signs"] == [0, 1] and row["post_holder_signs"] == []
                and row["eliminated_signs"] == {"0": "both_equal_words", "1": "both_equal_words"}
                for row in both), "Toy loss by both equal words differs")
    return {"calibrated": ["only_000_and_only_111", "fresh_port", "both_equal_words"],
            "seconds": round(perf_counter() - started, 6)}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
