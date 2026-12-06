"""Try exact necessary sign and payer exclusions on capped zero-step A/A parents."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import gzip
import json
from pathlib import Path
from time import perf_counter

from zero_step_job import PLAN, ROOT, enforce, input_certificate, load_case, write_output
from zero_step_sign_menu import whole_sign_menu
from role_menu import law


def occurrence_bits(stage):
    holders = defaultdict(int)
    for index, knot in enumerate(stage):
        for pair in combinations(knot, 2):
            holders[pair] |= 1 << index
    return holders


def unfunded_after_one_cut(root, branch):
    """The original physical payer must be present in each earlier kept roster."""
    moves = branch.moves
    upper = occurrence_bits(tuple(map(law, moves)))
    arms = [(f"lower_{i}", 1 << i, 0) for i in branch.cuts]
    arms.extend((f"birth_{age}", 0, 1 << (age-1)) for age in branch.ancestors)
    for name, dropped_lower, dropped_birth in arms:
        for ix, (payer, third, fresh) in enumerate(moves):
            if dropped_birth == 1 << ix:
                continue
            before_mask = (1 << ix) - 1
            if root[payer] & ~dropped_lower or upper[payer] & before_mask & ~dropped_birth:
                continue
            return {"failed_arm": name, "age": ix+1, "payer": payer, "third": third, "fresh": fresh}
    return None


def reconstruct(path):
    began = perf_counter()
    plan = json.loads(PLAN.read_bytes())
    original = path.read_bytes()
    receipt = json.loads(gzip.decompress(original))
    apply = plan["cases"][receipt["ordinal"]-1]
    enforce(receipt["family"] == "AA" and receipt["baseline"]["outcome"] == "no_paid_parent_in_bound"
            and not receipt["all_registered_spellings_settled"], "Only a capped missing A/A parent is in this logical replay")
    doc, source = input_certificate(ROOT / apply["path"], apply["sha256"])
    base = tuple(map(tuple, doc["base"]))
    parents, _, _ = load_case(doc["passing_candidates"][0], doc["n"], base)
    root = occurrence_bits(base)
    results = []
    for side, arm in enumerate(receipt["baseline"]["replay"]["results"][0]["parent_sides"]):
        if arm["counts"].get("fully_controlled_parent", 0):
            continue
        sign_survivors = []
        grade = whole_sign_menu(doc["n"], base, parents[side], accepted=sign_survivors)
        fail, examples = Counter(), {}
        after = 0
        for branch in sign_survivors:
            denial = unfunded_after_one_cut(root, branch)
            if denial:
                key = denial["failed_arm"], denial["age"]
                fail[key] += 1
                examples.setdefault(key, {"physical_spelling": branch.moves, **denial})
            else:
                after += 1
        enforce(sum(fail.values())+after == grade["counts"]["isolated_signed_word_passes"], "A parent sign survivor was lost")
        results.append({"side": side, "full_semantics_sweep": grade, "pair_funded_in_every_required_cut": after,
                        "refusals": [{"count": n, **examples[key]} for key, n in sorted(fail.items())],
                        "exact_impossibility_for_this_parent": after == 0})
        if after == 0:
            break
    return {"ordinal": receipt["ordinal"], "case_id": receipt["case_id"], "source": source,
            "bounded_C_receipt_sha256": sha256(original).hexdigest(), "parent_sweeps": results,
            "exact_family_refusal": any(x["exact_impossibility_for_this_parent"] for x in results),
            "seconds": perf_counter()-began, "new_native_draws": 0, "additional_paid_tests": 0}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("receipts", nargs="+", type=Path)
    p.add_argument("--output-folder", type=Path, required=True)
    args = p.parse_args()
    for path in args.receipts:
        result = reconstruct(path)
        output = args.output_folder / f"zero_step_{result['ordinal']:02d}_necessary.json.gz"
        print(json.dumps({"ordinal": result["ordinal"], "exact": result["exact_family_refusal"], "seconds": result["seconds"],
                          "sign_live_and_pair_funded": [r["pair_funded_in_every_required_cut"] for r in result["parent_sweeps"]],
                          "sha256": write_output(output, result)}), flush=True)
