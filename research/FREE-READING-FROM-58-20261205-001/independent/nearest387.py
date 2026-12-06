"""Locate the exact signed route obstruction on the already reported losses."""

import argparse
from itertools import combinations, product

from clock387 import ARTIFACTS, path
from origin387 import MARK, Q, R, WORDS, origin, read_at, require, save
from relations370 import Project, held, literal_state, word
from score385 import omitted_rosters


def routed(project, source, coordinates, signs):
    for old_sign in WORDS:
        result = project.obtain(coordinates, signs, held(source, old_sign))
        if result is not None:
            return result
    return None


def narrowed_reads(roster, source, axes, lost):
    """Read the smallest subsets of the target values that already exclude every route."""
    sources = {}
    for width in range(len(axes) + 1):
        with Project(roster) as sat:
            for ids in combinations(range(len(axes)), width):
                tested = tuple(axes[i] for i in ids)
                read = "".join(lost[i] for i in ids)
                if any(set(k) < set(ids) for k, value in sources.items() if value is None):
                    continue
                witness = routed(sat, source, tested, read)
                sources[ids] = None if witness is None else literal_state(witness, roster, tested, read)
    holes = [{str(axes[i]): lost[i] for i in ids} for ids, state in sources.items() if state is None]
    return holes


def route_receipt(case, given, physical):
    age, h_birth = given["birth"], given["holder_birth"]
    axes, lost, h_slot = tuple(given["axes"]), tuple(given["words"]), given["slot"]
    births = case["births"] + tuple(map(tuple, physical["births"]))
    require(MARK < h_birth < age <= len(births) and tuple(given["knot"]) == births[age - 1] and axes[h_slot] in births[age - 1],
            "The explanation attempts to move a target or change the same holder's introduction")
    retained = tuple(v for i, v in enumerate(axes) if i != h_slot)
    expected = set(case["origin_evidence"]["compatible_retained_words"]["by_slot"][h_slot]["all_three"])
    require(len(expected) == 2, "The fixed compatibility window changes")
    bound = sorted("".join(w) for w in product("01", repeat=4) if "".join(w[i] for i in range(4) if i != h_slot) in expected)
    signs = {}
    for s in lost:
        each = {}
        for label, old_source in (("immediate", R), ("omit_D", Q), ("omit_J", Q)):
            when, first_lost, was_live = [], None, True
            for at in range(h_birth, age + 1):
                _, cuts = omitted_rosters(case, births[:at])
                roster, gone = cuts[label]
                with Project(roster) as read:
                    found = routed(read, old_source, axes, s)
                require(found is None or was_live, "A liftable signed word reopened under a fixed omission")
                was_live = found is not None
                if not was_live and first_lost is None:
                    first_lost = at
                if at in (h_birth, age - 1, age) or at == first_lost:
                    when.append({"age": at, "source_bit_pattern": word(found, old_source) if found is not None else None,
                                 "complete_state": literal_state(found, roster, axes, s) if found is not None else None})
            roster, gone = omitted_rosters(case, births[:age])[1][label]
            with Project(roster) as read:
                erased = read.obtain(axes, s)
                old = routed(read, old_source, axes, s)
                still_present = [v for v in WORDS if read.obtain(old_source, v) is not None]
                input_set = word(erased, tuple(range(27))) if erased is not None else None
                if erased is not None:
                    literal_state(erased, roster, axes, s, gone[0])
                if old is not None:
                    literal_state(old, roster, axes, s, gone[0])
            each[label] = {"old_sign_source": old_source, "first_age_signed_route_unavailable": first_lost,
                           "select_timeline": when, "literal_return": None if erased is None else hex(erased),
                           "one_returning_original_bits": input_set, "old_sign_route_return_present": old is not None,
                           "least_target_pins_excluding_the_route": narrowed_reads(roster, old_source, axes, s) if old is None else [],
                           "source_signs_after_target": still_present}
        signs[s] = each
    return {"stream": given["stream"], "birth": age, "actual_knot": given["knot"], "holder_birth": h_birth, "target": axes,
            "retained_names": retained, "compatible_retained_words_at_58": sorted(expected), "possible_target_words_if_all_three_restored": bound,
            "all_missing_target_words_fit_at_58": set(lost) <= set(bound), "signed_routes": signs}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seal", required=True)
    arguments = p.parse_args()
    report = read_at(arguments.seal, f"{ARTIFACTS}/summary.json")
    fixed = origin()
    results = [route_receipt(fixed, row, read_at(arguments.seal, path(row["stream"], "physical"))) for row in report["candidates"]]
    require(len(results) == report["counts"]["exact"] == 2, "This bounded explanation applies to the released two losses")
    print(save("nearest_referee.json", {"science_seal": arguments.seal, "least_eligible_birth": MARK + 2, "only_scored_loss_candidates": results}))
    for row in results:
        sign = next(iter(row["signed_routes"].values()))
        print(row["stream"], row["birth"],
              {name: {"first": phase["first_age_signed_route_unavailable"], "pins": phase["least_target_pins_excluding_the_route"],
                      "restores": phase["literal_return"] is not None, "Q_or_R_present": phase["source_signs_after_target"]}
               for name, phase in sign.items()})
