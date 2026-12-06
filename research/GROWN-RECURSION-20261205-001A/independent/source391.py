"""Audit the five signed source cuts, including Q with every original released."""

from itertools import combinations, product

from origin391 import GROWN, MARK, PARENT_SEAL, Q, R, S, S_WORDS, T, T_WORDS, TIP_RECEIPT, WORDS, origin, read_at, require, save
from original_domain import originals
from payment381 import exact_paid_read
from relations370 import FLIP, Project, blocked, held, literal_state, mask, obeys, word
from replay385 import equal
from source389 import ROLE as BEFORE_99_ROLE, omit as older_omit
from transfer381 import ORIGINALS, ORIGINAL_MASK, reverse_at


READINGS = {"T": (T, T_WORDS), "S": (S, S_WORDS), "R": (R, WORDS), "Q": (Q, WORDS)}
ALIGNED = {"0000": {"T": "0000", "S": "0001", "R": "1001", "Q": "1001"},
           "1111": {"T": "1111", "S": "1110", "R": "0110", "Q": "0110"}}
ROUTES = {"remove_99": "T", "remove_65": "S", "remove_58": "R", "omit_D": "Q", "omit_J": "Q"}
ROLE = BEFORE_99_ROLE | {"bare_Y": "remove_99", "framed_Y_true": "intact", "framed_Y_neutral": "remove_99"}
MODES = {"open": None} | {f"{name}_only": view for name, view in READINGS.items()}


def omit(case, births):
    stage, cuts = older_omit(case, births)
    cuts["remove_99"] = (case["base"] + births[:MARK - 1] + births[MARK:], (births[MARK - 1],))
    return stage, cuts


def collect(stage, axis, value, extra=()):
    with Project(stage, extra) as view:
        return originals(view, axis, value)


def matches_after_fixed_original(stage, states, target, sign, changed):
    literal = reverse_at(sign, target.index(changed))
    out = {}
    with Project(stage) as sat:
        for u, before in sorted(states.items()):
            pins = held(ORIGINALS, word(u, ORIGINALS))
            mate = sat.obtain(target, literal, pins)
            require(mate is not None and mate & ORIGINAL_MASK == u, "An exact signed returning original has no required intact mate")
            solo = before ^ (1 << changed)
            out[hex(u)] = {"before": hex(before), "intact_with_other_measured_values_fixed": literal_state(mate, stage, target, literal),
                           "this_representative_can_flip_alone": obeys(solo, tuple(map(mask, stage)))}
    return out


def align_with_original_4_free(case):
    """Tabulate both old signs with only the three grown values held."""
    _, cuts = omit(case, case["births"])
    result = {}
    for cut, mark in ROUTES.items():
        old, old_signs = READINGS[mark]
        roster = cuts[cut][0]
        result[cut] = {}
        for top in T_WORDS:
            grown = top[0] + top[2:]
            rate = {}
            for s in old_signs:
                extra = tuple((v,) for v in held(old, s))
                reached = collect(roster, GROWN, grown, extra)
                rate[s] = {hex(u): {"state": hex(v), "T": word(v, T)} for u, v in sorted(reached.items())}
            aligned = ALIGNED[top][mark]
            require(rate[aligned] and not rate[aligned.translate(FLIP)]
                    and {t["T"] for t in rate[aligned].values()} == {top},
                    "Freeing original 4 allows the opposite old sign or another T completion on a compatible route")
            result[cut][grown] = rate
    return result


def source(case):
    full, cut = omit(case, case["births"])
    required = read_at(PARENT_SEAL, TIP_RECEIPT)["evidence"]["signed_original_counts"]
    for name, branch in case["roots"].items():
        equal(branch.arm.bare, full if ROLE[name] == "intact" else cut[ROLE[name]][0],
              "literal roster of each fixed fourteen-plus-three comparison")
    matching = exact_paid_read({k: v.arm for k, v in case["roots"].items()}, T, T_WORDS, MODES, only_states=False)
    checked = {}
    for s in T_WORDS:
        cohorts, match = {}, {}
        for key, route in ROUTES.items():
            before, removed = cut[key]
            axis, forbidden = READINGS[route]
            true = collect(before, T, s)
            bypass = collect(before, T, s, blocked(axis, forbidden))
            require(true and not bypass and all(word(v, axis) == ALIGNED[s][route] for v in true.values()),
                    "A signed source does not return only through its aligned earlier word")
            cohorts[key] = {hex(u): literal_state(v, before, T, s, removed[0]) for u, v in sorted(true.items())}
            if key.startswith("remove_"):
                moved = {"remove_99": 58, "remove_65": 46, "remove_58": 44}[key]
                match[key] = matches_after_fixed_original(full, true, T, s, moved)
        require(all(set(cohorts[a]).isdisjoint(cohorts[b]) for a, b in combinations(cohorts, 2)),
                "The fixed source's distinct original cohorts unexpectedly overlap")
        counts = {"literal_omit_99": len(cohorts["remove_99"]), "fresh_null_99": len(cohorts["remove_99"]),
                  "intact_siblings": len(match["remove_99"]), "omit_65": len(cohorts["remove_65"]),
                  "fresh_null_65": len(cohorts["remove_65"]), "bare_K": len(cohorts["remove_58"]),
                  "fresh_null": len(cohorts["remove_58"]), "omit_D": len(cohorts["omit_D"]), "omit_J": len(cohorts["omit_J"])}
        equal(counts, required[s], "fixed source's five complete signed original cohorts")
        for mark, literal_role, private_role in (("remove_99", "bare_Y", "framed_Y_neutral"), ("remove_65", "bare_X", "framed_X_neutral"),
                                                ("remove_58", "bare_K", "framed_neutral"), ("omit_D", "omit_D", "omit_D"),
                                                ("omit_J", "omit_J", "omit_J")):
            for role in (literal_role, private_role):
                arm = case["roots"][role].arm
                got = collect(arm.paid, arm.names(T), s)
                require(set(map(hex, got)) == set(cohorts[mark]),
                        "A matched paid source changes the full signed original restoration projection")
        checked[s] = {"counts": counts, "complete_literal_cohorts": cohorts, "same_original_reversals": match}
    for label in ROUTES:
        equal(sorted(u ^ ORIGINAL_MASK for u in (int(v, 16) for v in checked["0000"]["complete_literal_cohorts"][label])),
              sorted(int(v, 16) for v in checked["1111"]["complete_literal_cohorts"][label]), "complementary complete originals")
    projected = align_with_original_4_free(case)
    return {"both_signed_source_reads": checked, "seventeen_paid_tables": matching,
            "alignment_of_both_old_signs_with_no_original_pinned": projected,
            "earliest_eligible_fresh_holder_use": MARK + 2}


def outside_names(case):
    """An archived bounded calibration of the two proposed older references."""
    stage = case["stage"]
    free = sorted(set(x for k in stage for x in k) - set(T))
    forced = {}
    with Project(stage) as board:
        for n in "01":
            pattern = n * len(GROWN)
            require(board.obtain(GROWN, pattern) is not None, "The three grown values are pinned to no intact states")
            forced[n] = [x for x in free if board.obtain(GROWN, pattern, held((x,), n)) is None]
    require(len(free) == 56 and forced == {"0": [3, 25], "1": [3, 25]},
            "The archived all-grown retained sector has different outside references")
    pair_triple = sorted({p for k in stage for p in combinations(k, 2)})
    require(all(p not in pair_triple for p in ((3, 4), (4, 25))), "An old fourth-difference route is already paid at enrollment")
    return {"outside_names_tested": len(free), "opposite_everywhere_on_held_46_44_58": forced,
            "old_original_pairs_3_4_and_4_25_held": False}


if __name__ == "__main__":
    fixed = origin()
    read = source(fixed)
    result = fixed["source391"] | read | {"archived_outside_reference_calibration": outside_names(fixed), "new_draws": 0}
    print(save("source99_referee.json.gz", result, compressed=True))
    print({s: row["counts"] for s, row in read["both_signed_source_reads"].items()})
