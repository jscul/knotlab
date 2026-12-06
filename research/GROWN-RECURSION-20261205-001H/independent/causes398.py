"""Explain the sealed D-route stop and one earlier signed bypass without further offers."""

from argparse import ArgumentParser
from itertools import product
from time import perf_counter

from pysat.solvers import Glucose3

from menu398 import ALPHABET, cut_rosters, read_loss, target
from original_domain import originals
from relations370 import Project, blocked, clauses, held, mask, obeys, word
from replay398 import authorized, equal
from retained_originals import gate
from source398 import MARK, RETAINED, W_WORDS, digest, fixed, output, pair_occurrences, require


STOP_BIRTH, NEAR_BIRTH = 74, 66
STOP_LAW, NEAR_LAW, NEAR_PAYER = (16, 19, 48), (12, 47, 48), (12, 48)


def core_for(stage, conditions, opposite):
    """Keep an inclusion-minimal local explanation of one forced literal."""
    beginning = max(map(max, stage)) + 2
    choices = list(range(beginning, beginning + len(stage)))
    formula = [[-key, *part] for key, law in zip(choices, stage, strict=True) for part in clauses((law,))]
    pins = conditions + [opposite]
    with Glucose3(bootstrap_with=formula) as solver:
        require(not solver.solve(assumptions=choices + pins), "A supposedly forced name can take the other value")
        core = set(solver.get_core()) & set(choices)
        for key in sorted(core):
            if not solver.solve(assumptions=sorted(core - {key}) + pins):
                core.remove(key)
        require(all(solver.solve(assumptions=sorted(core - {key}) + pins) for key in core), "The local forcing explanation contains a redundant law")
    subset = tuple(stage[key - beginning] for key in sorted(core))
    with Glucose3(bootstrap_with=clauses(subset)) as solver:
        require(not solver.solve(assumptions=pins), "The extracted local subset does not force the claimed value")
    return subset


def lost_routes(case, history):
    initial = case["stage"]
    realized = tuple(map(tuple, history["physical"]["births"]))
    quit = history["readings"]["decision"]
    require(quit["birth"] == STOP_BIRTH and tuple(quit["knot"]) == STOP_LAW and len(realized) == 10 and quit["raw_draw"] == 38,
            "This explanation is restricted to the first registered stop")
    before = initial + realized[:-1]
    after = initial + realized
    before_cut = cut_rosters(before)["omit_D"]
    after_cut = cut_rosters(after)["omit_D"]
    config = case["configuration"]
    Q = config["axes"]["Q"]
    result = {}
    with Project(before_cut) as old, Project(after_cut) as new:
        for sign in W_WORDS:
            retained, lower = sign[0] * 3, config["alignment"][sign]["Q"]
            coordinate = RETAINED + Q
            combined = retained + lower
            pins = held(coordinate, combined)
            viable = {w: x for bits in product("01", repeat=3) if (x := old.obtain(STOP_LAW, w := "".join(bits), pins)) is not None}
            require(len(viable) == 1 and next(iter(viable)) in ("000", "111") and new.obtain(coordinate, combined) is None,
                    "The stop knot fails to eliminate the unique forced word on the lower signed route")
            forced, witness = next(iter(viable.items()))
            proofs = {v: core_for(before_cut, pins, held((v,), bit.translate(str.maketrans("01", "10")))[0])
                      for v, bit in zip(STOP_LAW, forced, strict=True)}
            cohort = originals(old, coordinate, combined)
            result[sign] = {"retained_word": retained, "Q_word": lower, "originals_before_stop": tuple(hex(u) for u in sorted(cohort)),
                            "only_possible_word_on_stop_knot": forced, "one_prior_state": hex(witness), "independent_forcing_subsets": proofs,
                            "surviving_literal_sign_after_stop": False}
    require(before_cut + (STOP_LAW,) == after_cut, "The immutable D omission changed at the stop")
    return {"before_sha256": digest(before), "after_sha256": digest(after), "knot": STOP_LAW, "raw_draw": quit["raw_draw"],
            "signed_stop": result, "no_reopening": "Every later assignment on the unchanged omission restricts to an assignment before further writes. None can satisfy the lost old pins."}


def bypass(case, history):
    row = history["exposure"]["menus"][NEAR_BIRTH - MARK - 1]["menu"]
    shown = row["nearest_signed_miss"]
    require(tuple(shown["knot"]) == NEAR_LAW and shown["holder"] == 48, "The nominated early miss is outside the authorized receipt")
    before = case["stage"] + tuple(map(tuple, history["physical"]["births"][:NEAR_BIRTH - MARK - 1]))
    require(digest(before) == row["pre_stage_sha256"] and pair_occurrences(before).get(NEAR_PAYER), "The near miss changes the real pre-offer payer")
    after = before + (NEAR_LAW,)
    axes = target(48)
    words = tuple(shown["words"])
    with Project(before) as pre, Project(after) as post:
        require(set(pre.table(axes)) == set(ALPHABET) and set(post.table(axes)) == set(ALPHABET) - set(words),
                "The closest unoffered case does not have the claimed complementary loss")
    independent = read_loss(before, after, axes, words, case["configuration"])
    equal(independent["gates"], shown["gates"], "nearest unoffered all-signed test")
    s_axes = case["configuration"]["axes"]["S"]
    omitted = cut_rosters(after)["omit_mark"]
    signed = {}
    for w in words:
        expected = independent["signed"][w]["restorations"]["omit_mark"]["expected_source_word"]
        with Project(omitted, blocked(s_axes, (expected,))) as altered:
            wrong = altered.obtain(axes, w)
        require(wrong is not None and word(wrong, s_axes) != expected and obeys(wrong, tuple(map(mask, omitted))),
                "The alleged wrong signed route is absent")
        signed[w] = {"expected_b60_word": expected, "actual_b60_word_in_bypass": word(wrong, s_axes), "bypass_state": hex(wrong),
                     "complete_original_input": hex(wrong & ((1 << 27) - 1)),
                     "returned_originals_in_omit60": independent["signed"][w]["restorations"]["omit_mark"]["count"]}
    was_drawn = [r[0] for r in history["physical"]["raw"] if r[1] == NEAR_BIRTH - MARK and tuple(r[4]) == NEAR_LAW]
    require(not was_drawn, "The archived early alternative was actually offered")
    return {"before_birth": NEAR_BIRTH, "knot": NEAR_LAW, "payer_checked": NEAR_PAYER, "physical_gate": gate(after),
            "unoffered_in_raw_history": True, "signed_bypass": signed}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    args = parser.parse_args()
    started = perf_counter()
    history, _, ref = authorized(args.seal)
    case = fixed()
    evidence = {"released": ref, "irreversible": lost_routes(case, history), "earliest_unoffered_miss": bypass(case, history), "new_draws": 0}
    print(output("causes_referee.json.gz", evidence, {"elapsed_s": perf_counter() - started}))
