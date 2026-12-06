"""Verify fixed-original sibling opportunities and the two named bypass histories."""

import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json

from clock391 import path
from chronology370 import native_pairs
from origin391 import GROWN, HERE, MARK, SLOT, TICKET, git_bytes, origin, read_at, require, save
from read391 import input_units
from relations370 import FLIP, Project, held
from replay385 import equal
from source391 import collect, omit
from transfer381 import ORIGINAL_MASK, reverse_at


REPORT = f"research/{TICKET}/opportunities/result.json"
CASES = f"research/{TICKET}/opportunities/named_cases.json"


def siblings(before, after, axes, target):
    opposite = reverse_at(target, SLOT)
    focal = set(collect(before, axes, target))
    pre = focal & set(collect(before, axes, opposite))
    post = focal & set(collect(after, axes, opposite))
    require(post <= pre, "An actual write supplies a formerly absent sibling to the same original input")
    return focal, pre, post


def stage_at(case, tape, age):
    return case["births"] + tuple(map(tuple, tape["births"][:age - MARK]))


def check_named(case, group, tape, details):
    marked = details["before_birth"]
    introduction = details["h_introducing_write"]
    after_birth, old_law = introduction["birth"], tuple(introduction["knot"])
    h, = set(old_law) - set(introduction["held_pair"])
    actual_pre = stage_at(case, tape, marked - 1)
    actual_post = stage_at(case, tape, marked)
    pre, reduced = omit(case, actual_pre)
    post, _ = omit(case, actual_post)
    equal(pre[-1], tuple(stage_at(case, tape, marked - 1)[-1]), "the bound actual prefix")
    equal(tape["accepted_events"][after_birth - MARK - 1], introduction, "the actual h introduction before reuse")
    equal(tape["accepted_events"][marked - MARK - 1], details["actual_write"], "the actual reuse of that h")
    require(tuple(sorted((4, h))) in native_pairs(pre) and set((3, 4, h)) != set(post[-1]), "The named unoffered alternate borrows the observed next write")
    _, before_intro = omit(case, stage_at(case, tape, after_birth - 1))
    _, after_intro = omit(case, stage_at(case, tape, after_birth))
    axes = (GROWN[0], h, *GROWN[1:])
    other, = set(old_law) - {4, h}
    require(old_law == tuple(sorted((4, other, h))), "Different birth forces the diagnostic bypass choice")
    confirmed = {}
    for letter in "01":
        opposite = letter.translate(FLIP)
        bypass = letter * 3 + opposite + letter
        pins = (*GROWN, 4, 3)
        initial = collect(before_intro["remove_65"][0], pins, bypass)
        no_h_value = collect(after_intro["remove_65"][0], (*pins, h), bypass + opposite)
        yes_h_value = collect(after_intro["remove_65"][0], (*pins, h), bypass + letter)
        with Project(before_intro["remove_65"][0]) as q:
            contrary = q.obtain(pins, bypass, held((other,), letter))
        require(initial and contrary is None and not no_h_value and initial.keys() == yes_h_value.keys()
                and not collect(reduced["remove_65"][0], (*pins, h), bypass + opposite),
                "The actual introducing law fails to force h in the named omitted-65 bypass cohort")
        signed_word = letter + opposite + letter * 2
        before, prior, after = siblings(pre, post, axes, signed_word)
        other_sibling = reverse_at(signed_word, SLOT)
        expected = details["siblings"][letter]
        equal((len(prior), len(after), signed_word, other_sibling, sorted(prior - after)),
              (expected["before"], expected["after"], expected["target_word"], expected["sibling"],
               expected["sibling_disappeared_at_actual_write"]), "all actual lost sibling identities")
        u = int(expected["one_full_example"]["original"], 16)
        require(u in prior - after and before == prior, "The filed named case has pre-existing failure or an irrelevant example")
        confirmed[letter] = {"introduction_bypass_originals": len(initial), "intact_pre_with_sibling": len(prior),
                             "intact_post_with_sibling": len(after), "actual_sibling_loss": len(prior - after)}
        if group == 6:
            late = stage_at(case, tape, 133)
            late_stage, _ = omit(case, late)
            with Project(late_stage) as q:
                require(q.obtain(axes, signed_word, input_units(u)) is not None and q.obtain(axes, other_sibling, input_units(u)) is None,
                        "The named complete original regained the sibling by the later 134 use")
    return {"actual_birth": marked, "holder": h, "introducing_birth": after_birth, "signed_input_control": confirmed}


def audit(seal):
    recorded = read_at(seal, REPORT)
    named = read_at(seal, CASES)
    menu = json.loads(gzip.decompress((HERE / "options_referee.json.gz").read_bytes()))
    science = menu["science_seal"]
    equal(recorded["science_seal"], science, "the diagnostic consumes the registered actual terminal batch")
    require(named["new_draws"] == recorded["new_draws"] == 0, "An opportunities analysis introduces a new draw")
    require(named["tracker_sha256"] == sha256(git_bytes(seal, REPORT)).hexdigest(), "The named receipts point to a different opportunity record")
    case = origin()
    counts, exact, witnesses = Counter(), [], []
    for group in range(8):
        issued_group = recorded["histories"][group]
        require(issued_group["group"] == group, "The opportunities data uses a different recorded seed")
        released = read_at(science, path(group, "physical"))
        tracker = issued_group["tracker"]
        scopes = menu["eligible_sites"][group]["sites"]
        for site in scopes:
            age, axes = site["birth"], tuple(site["axes"])
            pre = case["base"] + stage_at(case, released, age - 1)
            post = case["base"] + stage_at(case, released, age)
            seen = tracker["prefixes"][age - MARK]["siblings_from_before_to_after"][str(site["holder"])]
            before_possible = False
            for specification in site["targets"]:
                sign = specification["word"]
                allowed, first, remains = siblings(pre, post, axes, sign)
                check = seen[sign[0]][sign[SLOT]]
                equal((len(allowed), len(allowed - first), len(first - remains), len(remains)),
                      (check["intact_before"], check["no_sibling_before"], check["sibling_eliminated_at_write"], check["kept_sibling_after"]),
                      "complete original sibling support for each compatible orientation")
                mirror = siblings(pre, post, axes, sign.translate(FLIP))
                compare = (allowed, first, remains)
                require(all({u ^ ORIGINAL_MASK for u in x} == y for x, y in zip(compare, mirror, strict=True)),
                        "Independent sibling support cannot be complemented on the same identities")
                counts.update(orientations=1, any_original_lacks_sibling_before=first != allowed,
                              every_original_has_sibling_before=first == allowed)
                before_possible |= first == allowed
                exact.append([group, age, site["holder"], sign, len(allowed), len(first), len(remains)])
            counts.update(panels_with_before_siblings=before_possible)
        for item in named["sealed_cases"]:
            if item["group"] == group:
                witnesses.append(check_named(case, group, released, item))
    equal(dict(counts), {"orientations": 59, "any_original_lacks_sibling_before": 39, "every_original_has_sibling_before": 20,
                         "panels_with_before_siblings": 17}, "all 59 structural opportunities and fixed-input sibling obstruction")
    print(save("opportunities_referee.json", {"science_seal": science, "issued_seal": seal, "counts": counts, "exact": exact,
                                            "both_named_cases": witnesses, "new_draws": 0}))
    print(dict(counts), witnesses)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seal", required=True)
    options = parser.parse_args()
    audit(options.seal)
