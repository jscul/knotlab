"""Check a later quartet loss while holding every original distinction fixed."""

import argparse
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from pysat.solvers import Cadical195, Minisat22


ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
FLIP = str.maketrans("01", "10")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD_TICKET = "REUSE-QUARTET-25-20261205-001"
ARCHIVED = (ROOT / "artifacts" / OLD_TICKET / f"{OLD_TICKET}-E001_one_birth"
            / "finalists" / "rank-0834-h30-slot3-0000-raw.json.gz")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def roster(laws):
    stage = tuple(tuple(row) for row in laws)
    require(all(len(row) == len(set(row)) == 3 and row == tuple(sorted(row))
                and all(type(v) is int and v >= 0 for v in row) for row in stage),
            "Expected distinct nonnegative names in sorted three-name laws")
    require(len(stage) == len(set(stage)), "Duplicate law in supplied stage")
    return stage


def clauses(stage, mapping):
    """Two signed clauses assert that a knot's three values are mixed."""
    result = []
    for law in stage:
        row = [mapping[name] for name in law]
        result.extend((row, [-lit for lit in row]))
    return result


def assignments(axes, word, mapping):
    return [mapping[name] if bit == "1" else -mapping[name]
            for name, bit in zip(axes, word, strict=True)]


def bits(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def obeys(state, stage):
    return all(bits(state, law) not in ("000", "111") for law in stage)


def complete_state(model, mapping):
    """Recover a complete assignment in the original, unrenamed identities."""
    model = set(model)
    require(all(literal in model or -literal in model for literal in mapping.values()),
            "SAT model did not assign every declared name")
    return sum(1 << name for name, literal in mapping.items() if literal in model)


def literal_witness(state, laws, axes, word):
    require(obeys(state, laws) and bits(state, axes) == word, "A saved state does not realize its exact reading")
    return {
        "actual_state_hex": hex(state), "reading_word": word,
        "starting_input_hex": hex(state & ORIGINAL_MASK), "starting_input_word": bits(state, ORIGINALS),
    }


def certificate(formula, assumptions, sat, cross):
    """Run the exact same unit-assumption query under two SAT backends."""
    permitted = sat.solve(assumptions=assumptions)
    agrees = cross.solve(assumptions=assumptions)
    require(permitted == agrees, "SAT backends disagree about the fixed-input query")
    verdict = "SAT" if permitted else "UNSAT"
    units = [[lit] for lit in assumptions]
    return {
        "result": verdict, "solvers": {"CaDiCaL195": verdict, "MiniSat22": verdict},
        "formula_sha256_with_units": digest(formula + units),
        "clause_count_with_units": len(formula) + len(units),
        "unit_assumptions": assumptions,
    }


def check(stage, candidate):
    """Test one nominated loss on the identical 27 starting values across three copies.

    stage is the intact prefix before candidate["knot"]. The three copies have
    their own grown values. Each receives the same three retained readings
    explicitly, including any retained grown name. Restored states under cuts
    are reported separately and never constrain the input of the three copies.
    """
    pre = roster(stage)
    law, = roster((candidate["knot"],))
    axes = tuple(candidate["axes"])
    holder, slot = candidate["holder"], candidate["replaced_slot"]
    lost = tuple(candidate["lost_by_bin"])
    names = tuple(sorted({name for row in pre for name in row}))
    named = set(names)
    require(set(ORIGINALS) <= named and set(law) <= named and law not in pre, "Expected a new all-old knot on the supplied prefix")
    require(len(axes) == len(set(axes)) == 4 and set(axes) <= named and type(slot) is int
            and 0 <= slot < 4 and axes[slot] == holder and holder >= len(ORIGINALS), "Invalid grown quartet readout")
    require(len(lost) == 2 and all(isinstance(word, str) and len(word) == 4 and set(word) <= {"0", "1"} for word in lost)
            and lost[0].translate(FLIP) == lost[1], "Expected complementary lost words")
    retained = (*axes[:slot], *axes[slot + 1:])
    require("retained_axes" not in candidate or tuple(candidate["retained_axes"]) == retained,
            "Nominated retained values differ from the holder erasure")
    if "base" in candidate and "births" in candidate:
        require(roster((*candidate["base"], *candidate["births"][:-1])) == pre
                and tuple(candidate["births"][-1]) == law, "Candidate is from another actual prefix")
    post = pre + (law,)
    require("complete_stage_sha256" not in candidate or candidate["complete_stage_sha256"] == digest(post),
            "Candidate has a different intact post stage")

    actual = {name: name + 1 for name in names}
    pre_raw, post_raw = clauses(pre, actual), clauses(post, actual)
    grown = tuple(name for name in names if name not in ORIGINALS)
    maps = {
        role: {**{name: name + 1 for name in ORIGINALS},
               **{name: len(ORIGINALS) + index * len(grown) + i + 1 for i, name in enumerate(grown)}}
        for index, role in enumerate(("pre_with_lost", "pre_with_sibling", "post_with_sibling"))
    }
    role_stages = {"pre_with_lost": pre, "pre_with_sibling": pre, "post_with_sibling": post}
    before_formula = clauses(pre, maps["pre_with_lost"]) + clauses(pre, maps["pre_with_sibling"])
    joint_formula = before_formula + clauses(post, maps["post_with_sibling"])

    rows = []
    with (
        Cadical195(bootstrap_with=pre_raw) as prior, Cadical195(bootstrap_with=post_raw) as after,
        Cadical195(bootstrap_with=before_formula) as before_pair, Minisat22(bootstrap_with=before_formula) as before_cross,
        Cadical195(bootstrap_with=joint_formula) as joint, Minisat22(bootstrap_with=joint_formula) as joint_cross,
    ):
        for sign_index, word in enumerate(lost):
            sibling = word[:slot] + word[slot].translate(FLIP) + word[slot + 1:]
            retained_word = word[:slot] + word[slot + 1:]
            globally = {
                "before_lost_allowed": prior.solve(assumptions=assignments(axes, word, actual)),
                "before_sibling_allowed": prior.solve(assumptions=assignments(axes, sibling, actual)),
                "after_lost_allowed": after.solve(assumptions=assignments(axes, word, actual)),
                "after_sibling_allowed": after.solve(assumptions=assignments(axes, sibling, actual)),
            }
            global_loss = (globally["before_lost_allowed"] and globally["before_sibling_allowed"]
                           and not globally["after_lost_allowed"] and globally["after_sibling_allowed"])
            role_words = {"pre_with_lost": word, "pre_with_sibling": sibling, "post_with_sibling": sibling}
            fixed = {}
            for role, role_word in role_words.items():
                mapping = maps[role]
                fixed[role] = [*assignments(retained, retained_word, mapping),
                               *assignments((holder,), role_word[slot], mapping)]
            before_result = certificate(before_formula, fixed["pre_with_lost"] + fixed["pre_with_sibling"],
                                        before_pair, before_cross)
            fixed_all = [literal for role_literals in fixed.values() for literal in role_literals]
            issued = certificate(joint_formula, fixed_all, joint, joint_cross)
            states = None
            starting = None
            if issued["result"] == "SAT":
                require(before_result["result"] == "SAT", "The three-copy model has no two-copy before restriction")
                model = joint.get_model()
                raw = {role: complete_state(model, mapping) for role, mapping in maps.items()}
                require(len({value & ORIGINAL_MASK for value in raw.values()}) == 1,
                        "The three completions use different starting inputs")
                states = {role: literal_witness(value, role_stages[role], axes, role_words[role])
                          for role, value in raw.items()}
                starting = {key: states["pre_with_lost"][key] for key in ("starting_input_hex", "starting_input_word")}
                if global_loss:
                    require(not obeys(raw["pre_with_lost"], (law,)), "A lost before-state satisfies the new knot")
            reason = ("global_loss_not_verified" if not global_loss else
                      "no_same_input_choice_before" if before_result["result"] == "UNSAT" else
                      "no_same_input_sibling_after" if issued["result"] == "UNSAT" else "fixed_input_resolution")
            rows.append({
                "bin_index": sign_index, "lost_word": word, "sibling_word": sibling,
                "retained_values": dict(zip(retained, map(int, retained_word), strict=True)), "retained_word": retained_word,
                "passes": reason == "fixed_input_resolution", "reason": reason, "global_queries": globally,
                "global_loss_verified": global_loss, "copy_units": fixed,
                "two_copy_before": before_result, "three_copy_through_birth": issued,
                "starting_input": starting, "witnesses": states,
            })
    require(rows[0]["passes"] == rows[1]["passes"]
            and rows[0]["reason"] == rows[1]["reason"], "Complementary readings give inconsistent fixed-input results")
    cut_starts = []
    for witness in candidate.get("actual_witnesses", ()):
        value = int(witness["actual_state_hex"], 16)
        cut_starts.append({
            "omitted": witness["omitted"], "bin_index": witness["bin_index"],
            "reading_word": bits(value, axes), "starting_input_hex": hex(value & ORIGINAL_MASK),
            "starting_input_word": bits(value, ORIGINALS),
        })
    return {
        "passes": all(row["passes"] for row in rows), "knot": law, "axes": axes, "holder": holder,
        "replaced_slot": slot, "retained_axes": retained, "arm_rank": candidate.get("arm_rank"),
        "shared_original_names": ORIGINALS, "copy_sat_variables": maps,
        "pre_stage_sha256": digest(pre), "post_stage_sha256": digest(post),
        "by_sign": rows, "cut_restoration_starting_inputs": cut_starts,
    }


def calibrate():
    """Exercise the frozen archived negative and an independently planted positive."""
    with gzip.open(ARCHIVED, "rt") as handle:
        known = json.load(handle)
    require(known["arm_rank"] == 834 and known["knot"] == [3, 24, 30], "Wrong calibration input")
    negative = check(known["base"] + known["births"][:-1], known)
    require(not negative["passes"] and len(negative["cut_restoration_starting_inputs"]) == 4
            and all(row["global_loss_verified"] and row["two_copy_before"]["result"] == "UNSAT"
                    and row["three_copy_through_birth"]["result"] == "UNSAT"
                    and row["reason"] == "no_same_input_choice_before" for row in negative["by_sign"]),
            "The known rank does not reproduce its fixed-input obstruction")

    # The two knots on a common auxiliary exclude 0011 and 1100. Choosing
    # original 1 opposite to 0 leaves both holder values free before the join.
    start = [tuple(range(i, i + 3)) for i in range(0, 27, 3)]
    toy = start + [(0, 1, 27), (0, 1, 28), (0, 24, 29), (2, 27, 28)]
    proposal = {"axes": (0, 24, 28, 27), "holder": 27, "replaced_slot": 3,
                "knot": (27, 28, 29), "lost_by_bin": ("0011", "1100")}
    require(any(set(pair) <= set(law) for pair in combinations(proposal["knot"], 2) for law in toy),
            "The planted fixture has no preceding payer")
    positive = check(toy, proposal)
    require(positive["passes"] and all(
        len({witness["starting_input_hex"] for witness in row["witnesses"].values()}) == 1
        and row["witnesses"]["pre_with_lost"]["reading_word"] != row["witnesses"]["post_with_sibling"]["reading_word"]
        for row in positive["by_sign"]
    ), "The planted fixed-input resolution did not reproduce")
    return {
        "rank_834": [{"word": row["lost_word"], "reason": row["reason"],
                      "two_copy": row["two_copy_before"]["result"],
                      "three_copy": row["three_copy_through_birth"]["result"]} for row in negative["by_sign"]],
        "planted": [{"word": row["lost_word"], **row["starting_input"],
                     "three_copy": row["three_copy_through_birth"]["result"]} for row in positive["by_sign"]],
        "new_ranks_scored": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(calibrate(), sort_keys=True))
