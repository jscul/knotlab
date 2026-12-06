"""Audit the two reported raw signed positives and their physical gate refusals."""

import argparse
from itertools import combinations

from clock391 import path
from chronology370 import native_pairs
from origin391 import GROWN, MARK, SLOT, digest, origin, read_at, require, save
from read391 import exact_candidate, mask_of
from relations370 import Glucose4, Project, clauses, held, literal_state
from retained_originals import gate


NOMINEES = ((6, 112, (3, 4, 63), (4, 63)), (7, 104, (3, 4, 60), (4, 60)))


def short_refusal(stage, axes, value):
    """Find and replay one small law list that excludes the required ternary word."""
    start = max(v for law in stage for v in law) + 2
    indexed = {start + i: law for i, law in enumerate(stage)}
    pins = held(axes, value)
    with Glucose4(bootstrap_with=[[-a, *c] for a, k in indexed.items() for c in clauses((k,))]) as q:
        require(not q.solve(assumptions=[*indexed, *pins]), "The stage's supposedly missing gate word is still possible")
        necessary = sorted(a for a in q.get_core() if a in indexed)
        for a in tuple(reversed(necessary)):
            rest = [r for r in necessary if r != a]
            if not q.solve(assumptions=rest + pins):
                necessary = rest
    core = tuple(indexed[a] for a in necessary)
    with Project(core) as independent:
        require(independent.obtain(axes, value) is None, "The minimized native law list does not certify the absence")
    return core


def evaluate(case, science, group, age, law, payer):
    tape = read_at(science, path(group, "physical"))
    readings = read_at(science, path(group, "readings"))
    event, known = tape["accepted_events"][age - MARK - 1], readings["prefixes"][age - MARK - 1]
    prior = case["births"] + tuple(tuple(k) for k in tape["births"][:age - MARK - 1])
    stage = case["base"] + prior
    offered = stage + (law,)
    require(law not in stage and payer in native_pairs(stage)
            and not any(tuple(r[4]) == law and tuple(r[2]) == payer for r in tape["raw"] if MARK + r[1] == age),
            "A claimed unoffered change is the observed knot or lacks its nominated native payer")
    h, = set(law) - {3, 4}
    axes = (GROWN[0], h, *GROWN[1:])
    original = next(row for row in known["panels"] if row["holder"] == h)
    with Project(stage) as pre, Project(offered) as post:
        before, after = pre.table(axes), post.table(axes)
    lost = tuple(sorted(before.keys() - after.keys()))
    require(len(before) == 16 and len(after) == 14 and lost == ("0100", "1011"), "A claimed near miss does not have the expected exact signed loss")
    panels = {"slot": SLOT, "axes": axes, "holder": h, "holder_birth": original["holder_birth"],
              "before_mask": mask_of(before), "after_mask": mask_of(after), "words_lost": lost, "exact_16_to_14": True}
    report = exact_candidate(case, prior + (law,), panels, {}, False)
    require(report["gates"]["raw_primary"], "A proposed signed near miss fails even the literal primary")
    verdict = gate(offered)
    require(not verdict["passes"], "A reported physically impossible alternate passes the whole registered stage")
    t, w = verdict["missing_triple"], verdict["missing_word"]
    require(set(t) < {v for k in stage for v in k} and (t not in offered or len(set(w)) == 2), "Refusal concerns an irrelevant or intrinsically forbidden word")
    with Project(stage) as pre:
        example = literal_state(pre.obtain(t, w), stage, t, w, law)
    core = short_refusal(offered, t, w)
    require(law in core, "The obstruction predates the alternate")
    return {"stream": group, "birth": age, "unoffered": law, "payer": payer, "actual_payer": event["held_pair"], "same_actual_pair": tuple(event["held_pair"]) == payer, "actual_knot": event["knot"],
            "present_payers": sorted(set(combinations(law, 2)) & native_pairs(stage)), "before_stage_sha256": digest(stage),
            "signed": report, "whole_stage_legal": verdict, "exact_smaller_refusal": {"laws": core, "before_complete_state": example}}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--science", required=True)
    a = p.parse_args()
    fixed = origin()
    rows = [evaluate(fixed, a.science, *item) for item in NOMINEES]
    print(save("literal_near_misses_referee.json.gz", {"science": a.science, "rows": rows, "new_random_draws": 0}, compressed=True))
    for result in rows:
        print(result["stream"], result["birth"], result["whole_stage_legal"], result["exact_smaller_refusal"]["laws"])
        print({v: (r["siblings"]["signed_counts"], {c: s["count"] for c, s in r["restorations"].items()},
                   {k: m["counts"] for k, m in r["mates"].items()}) for v, r in result["signed"]["signed"].items()})
