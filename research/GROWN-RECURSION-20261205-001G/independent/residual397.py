"""Classify every physically lawful all-grown 16-to-14 residual."""

import argparse
from collections import Counter
import gzip
import json
import resource

from source397 import D_SEAL, HERE, equal, load, names, native_pairs, origin, require, save
from pilot394 import raw_mass
from third394 import ROUTES, reconstruct_62, signed_calculation


def reconstruct_one(case, prior, order, items):
    cached = {}
    outcome, gates, blocker = [], Counter(), Counter()
    for f in items:
        location = f["root"]
        if location not in cached:
            _, first, second = order[location - 1]
            cached[location] = reconstruct_62(case, prior, first, second)
        root, earlier, setting, marks, _ = cached[location]
        pay = tuple(f["intro"])
        newer = len(names(root))
        intro = (*pay, newer)
        cmp = {k: a.clone() for k, a in earlier.items()}
        opening = {k: a.write(63, intro, pay, exact=True) for k, a in cmp.items()}
        require(all(v["passes"] for v in opening.values()), "A previously certified all-grown option lacks its exact lawful fresh prefix")
        before = root + (intro,)
        law, axes, lost = tuple(f["choice"]["offer"]), tuple(f["choice"]["read"]), tuple(f["choice"]["signed_words"])
        originals = names(case["base"])
        require(set(law).isdisjoint(originals) and newer in law and set(axes).isdisjoint(originals),
                "A residual tries an original in the knot or reads a different jointly grown cohort")
        after = before + (law,)
        cuts = {k: cmp[k].arm.bare + (law,) for k in ROUTES}
        detail = signed_calculation(before, after, cuts, axes, lost, setting)
        gates.update(physical_laws=1, raw_core=detail["raw_core"], raw_primary=detail["raw_primary"],
                     raw_strongest=detail["raw_strongest"])
        blocker.update(k for k, yes in detail["gates"].items() if not yes)
        tries = []
        given = [tuple(v) for v in f["choice"]["payable_pairs"]]
        from itertools import combinations
        equal(given, sorted(set(combinations(law, 2)) & native_pairs(before)), "every raw payer alias for an all-grown candidate")
        for payer in given:
            result = {k: a.clone().write(64, law, payer, exact=True) for k, a in cmp.items()}
            require(result["physical"]["passes"], "A residual scientific gate contradicts the previously verified native SAT gate")
            all_paid = all(a["passes"] for a in result.values())
            require(not (detail["raw_primary"] and all_paid), "A complete all-grown path escaped the old-root necessary-condition census")
            gates.update(payer_spellings=1, final_all_seventeen=all_paid, full_primary=detail["raw_primary"] and all_paid)
            third = next(v for v in law if v not in payer)
            mass = raw_mass(before, payer, third)
            tries.append({"payer": payer, "third": third, "exact_raw_offer_mass": mass["raw_mass"], "all_seventeen": all_paid,
                          "failed_arms": {k: a for k, a in result.items() if not a["passes"]}})
        reported = {"root": location, "intro": intro, "offer": law, "lapse": tries,
                    "causal_gates": detail["gates"], "raw_core": detail["raw_core"], "raw_primary": detail["raw_primary"],
                    "original_counts": {word: {"intact_siblings": row["intact_siblings"],
                                              "restorations": {k: {"count": v["count"], "only_aligned": v["only_aligned"],
                                                                   "bypass": v["bypass"]} for k, v in row["restorations"].items()},
                                              "fixed_mate_counts": {k: v["count"] for k, v in row["fixed"].items()}}
                                        for word, row in detail["signed"].items()}}
        outcome.append(reported)
    return gates, blocker, outcome


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--design", required=True)
    args = p.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    checked = json.loads(gzip.decompress((HERE / "all_grown_root_referee.json.gz").read_bytes()))
    require(checked["preregistration_seal"] == args.design and checked["prior_seal"] == D_SEAL,
            "A targeted residual changes the already scored certified scope")
    prior, _, order, _, _ = load()
    counts, failures, cases = reconstruct_one(origin(), prior, order, checked["fully_scored_residual"])
    print(save("all_grown_residual_referee.json.gz", {"design": args.design, "counts": counts, "failed_literal_cases": failures,
                                                    "cases": cases, "new_random_draws": 0}, compress=True))
    print(dict(counts), dict(failures))
