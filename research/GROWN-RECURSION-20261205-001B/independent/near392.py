"""Explain the failed first mark at the only exact actual loss."""

import argparse
from itertools import combinations
import sys

from replay392 import MARK, ROOT, origin, path, read_at, require, save
from chronology370 import native_pairs
from relations370 import FLIP, Project, digest, held, literal_state
from replay385 import equal

sys.path.append(str(ROOT / "research/GROWN-RECURSION-20261205-001A/independent"))
from raw_pairs391 import short_refusal


GROUP, AGE, PAYMENT_AGE, SOURCE = 4, 103, 97, (6, 15, 44)
AXES = (60, 4, 44, 25)
LAW, WORDS = (3, 44, 60), ("0001", "1110")


def branches(case, tape, before):
    lower = case["base"]
    earlier = case["births"] + tuple(map(tuple, tape["births"][:before - MARK - 1]))
    require(case["births"][MARK - 1] == SOURCE and lower[13] == (4, 13, 21) and case["births"][19] == (14, 23, 28),
            "The named omission in each replay moved")
    return {"intact": lower + earlier, "omit_58": lower + earlier[:MARK - 1] + earlier[MARK:],
            "omit_D": lower[:13] + lower[14:] + earlier, "omit_J": lower + earlier[:19] + earlier[20:]}


def first_funding(case, tape, read, before):
    source = tape["accepted_events"][before - MARK - 1]
    require(source["birth"] == before and source["held_pair"] == [15, 44] and source["knot"] == [15, 44, 60],
            "The independently found earlier comparison refusal has a different sufficient draw")
    retained = {k: a.arm for k, a in case["roots"].items() if k in ("physical", "bare_K", "framed_neutral")}
    for row, old in zip(read["retained_steps"][:before - MARK - 1], tape["births"][:before - MARK - 1], strict=True):
        for k, label in (("physical", "physical"), ("bare_K", "bare_K"), ("framed_neutral", "fresh_null")):
            p = row["arms"][label]
            a = retained[k]
            require(p["passes"] and p["before_sha256"] == digest(a.paid), "A targeted comparison already stopped or changed a paying roster")
            retained[k] = a.append(tuple(old))
    local = {}
    for name, arm in retained.items():
        translated, pair = arm.names(source["knot"]), arm.names(source["held_pair"])
        aliases = sorted(set(combinations(translated, 2)) & native_pairs(arm.paid))
        sponsor = [i for i, k in enumerate(arm.paid) if set(pair) < set(k)]
        local[name] = {"physical_payer": source["held_pair"], "translated_payer": pair, "available_pairs_with_this_law": aliases,
                       "translated_law": translated, "exact_sponsors": [arm.paid[i] for i in sponsor], "indices": sponsor}
    equal(local["physical"]["exact_sponsors"], [SOURCE], "sole actual sponsor from birth 58")
    require(not local["bare_K"]["exact_sponsors"] and not local["framed_neutral"]["exact_sponsors"],
            "An immediate omission can use the actually drawn pair despite the issued refusal")
    return {"birth": before, "event": source, "signed_arms": local}


def mechanism(seal):
    case = origin()
    raw, issued = (read_at(seal, path(GROUP, kind)) for kind in ("physical", "first_readings"))
    event = raw["accepted_events"][AGE - MARK - 1]
    require(event["birth"] == AGE and tuple(event["knot"]) == LAW and event["held_pair"] == [44, 60],
            "The exact failure reads another actual use")
    report, = issued["losses"]
    equal((report["axes"], report["words"]), (AXES, WORDS), "actual exact signed relation")
    rows = {}
    for cut, before in branches(case, raw, AGE).items():
        after = before + (LAW,)
        results = {}
        for lost in WORDS:
            with Project(before) as q, Project(after) as z:
                t = lost[0]
                contrary = t.translate(FLIP)
                choices = {t0: q.obtain(AXES, lost, held((3,), t0)) for t0 in "01"}
                require(choices[contrary] is None and z.obtain(AXES, lost) is None,
                        "An omission can restore the affected target despite its claimed stronger gate")
                witness = choices[t]
            core = short_refusal(before, (*AXES, 3), lost + contrary)
            results[lost] = {"can_use_retained_3_to_keep_the_target_after_birth_103": False,
                             "pre_103_same_3_as_h_and_44": None if witness is None else literal_state(witness, before, AXES, lost, LAW),
                             "forbids_opposite_3_at_pre_103": {"names": (*AXES, 3), "word": lost + contrary, "laws": core}}
        rows[cut] = results
    return {"seal": seal, "actual_exact_103": event, "projected_axes": AXES, "lost_words": WORDS,
            "four_independent_literal_refutations": rows, "prior_actual_payer_comparison": first_funding(case, raw, issued, PAYMENT_AGE),
            "new_proposals": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    options = parser.parse_args()
    result = mechanism(options.seal)
    print(save("near_referee.json", result))
    for arm, checks in result["four_independent_literal_refutations"].items():
        print(arm, {w: (v["pre_103_same_3_as_h_and_44"] is not None, len(v["forbids_opposite_3_at_pre_103"]["laws"])) for w, v in checks.items()})
    print(result["prior_actual_payer_comparison"]["signed_arms"])
