"""Check a necessary joint original context over all raw A/A parent spellings."""

from argparse import ArgumentParser
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical153, Glucose3

from zero_step_aa_necessary import occurrence_bits, unfunded_after_one_cut
from zero_step_job import PLAN, ROOT, clauses, enforce, input_certificate, load_case, write_output
from zero_step_sign_menu import signed_pin, whole_sign_menu
from role_menu import laws, without


def one_side(n, base, parent, measured, side):
    begin = perf_counter()
    possible = []
    exact_sign = whole_sign_menu(n, base, parent, accepted=possible)
    held = occurrence_bits(base)
    base_arms = {i: clauses(without(base, i)) for i in parent.cuts}
    pins = tuple(signed_pin(v, b) for v, b in sorted(measured.items()))
    tally = Counter()
    first = {}
    survivor = None
    for branch in possible:
        denial = unfunded_after_one_cut(held, branch)
        if denial:
            tally["already_unpaid_in_a_required_cut"] += 1
            continue
        tally["paid_pairs_necessary_pass"] += 1
        constr = clauses(laws(branch.moves))
        want = (*pins, signed_pin(branch.output, 1-parent.held_sign))
        for cut in parent.cuts:
            formula = base_arms[cut] + constr
            with Glucose3(bootstrap_with=formula) as direct:
                has = direct.solve(assumptions=list(want))
            if has:
                continue
            tally[f"first_mandatory_joint_word_refused_at_lower_{cut}"] += 1
            if cut not in first:
                with Cadical153(bootstrap_with=formula) as independent:
                    enforce(all(not independent.solve(assumptions=[sign*x for x in want]) for sign in (1, -1)),
                            "A second solver realizes an excluded joint original word")
                first[cut] = {"physical_spelling": branch.moves, "cut": cut, "derived_pins": want}
            break
        else:
            tally["all_four_joint_word_checks_pass"] += 1
            if survivor is None:
                survivor = branch.moves
    return {"actual_side": side, "sign_filter": exact_sign, "joint_word_counts": tally, "examples": first,
            "first_shape_surviving_all_own_lower_queries": survivor, "exact_impossibility_for_this_side": survivor is None,
            "seconds": perf_counter()-begin}


def test(path):
    locked = json.loads(PLAN.read_bytes())
    source_bytes = path.read_bytes()
    outcome = json.loads(gzip.decompress(source_bytes))
    row = locked["cases"][outcome["ordinal"]-1]
    enforce(outcome["family"] == "AA" and outcome["baseline"]["outcome"] == "no_paid_top_in_bound", "Only a capped A/A top may enter this check")
    doc, bind = input_certificate(ROOT / row["path"], row["sha256"])
    base = tuple(map(tuple, doc["base"]))
    parents, measured, _ = load_case(doc["passing_candidates"][0], doc["n"], base)
    tests = []
    for side, parent in enumerate(parents):
        proof = one_side(doc["n"], base, parent, measured, side)
        tests.append(proof)
        if proof["exact_impossibility_for_this_side"]:
            break
    return {"ordinal": row["ordinal"], "bounded_C_receipt_sha256": sha256(source_bytes).hexdigest(), "base_source": bind,
            "all_swept_sides": tests, "exact_family_refusal": any(p["exact_impossibility_for_this_side"] for p in tests),
            "new_paid_offers_evaluated": 0,
            "reason": "The actual top uses the same measured originals and needs the opposite nominal parent output after each designated lower cut. "
                      "Adding the other parent and the top can only restrict these standalone parent extensions."}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("receipt", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    result = test(args.receipt)
    print(json.dumps({"ordinal": result["ordinal"], "exact": result["exact_family_refusal"],
                      "counts": [x["joint_word_counts"] for x in result["all_swept_sides"]],
                      "seconds": sum(x["seconds"] for x in result["all_swept_sides"]), "sha256": write_output(args.output, result)}), flush=True)
