"""Replay the eight ordered lower selections at their pre-upper seal."""

from hashlib import sha256

from records381 import (GROUPS, SCOPE, ancestry, check_donor, checked_inputs, digest,
                        git_bytes, old_catalogue, pairwise, read_at, require, save)


FAMILY = f"{SCOPE}/{SCOPE}-E001_free"
ARTIFACT = f"artifacts/{FAMILY}"
DESIGN = "58ad3182d078d1cb22baa75b1fe819b2199fe8db"
CODE = "bdc399bfed9ad053f963e361c3e606f917f4cf90"
DONORS = "c41d374838141258e507ef39c3ae124f412830d3"


def path(phase, group, *, compressed=False):
    return f"{ARTIFACT}/{phase}/group-{group}.json" + (".gz" if compressed else "")


def scheduled(i):
    return tuple(202612051381000 + 8 * i + j for j in GROUPS), 202612052381000 + i


def verify_donors():
    ancestry(DESIGN, CODE, DONORS)
    checked_inputs(DESIGN, f"experiments/{FAMILY}/contract.json")
    summary = read_at(DONORS, f"{ARTIFACT}/donor-enrollment.json")
    require(summary["design"] == DESIGN and summary["lower_code"] == CODE and summary["enrolled_before_upper_draws"]
            and [r["group"] for r in summary["groups"]] == list(GROUPS), "The pre-upper lower seal does not include all eight dispositions")
    historical, refs = old_catalogue()
    needed = {p: sha256(git_bytes(rev, p)).hexdigest() for p, rev in refs.items()}
    going, base, stored, results = [], {}, {}, []
    for row in summary["groups"]:
        i = row["group"]
        filename = path("donors", i)
        issued = read_at(DONORS, filename, row["sha256"])
        settings = issued["authority"]["growth"]
        seeds, upper = scheduled(i)
        require(tuple(settings["donor_seeds"]) == seeds and settings["upper_seed"] == upper
                and settings["enrollment_cap"] == settings["repeat_cap"] == 64
                and settings["intermediate_cap"] == settings["use_cap"] == 96, "The registered donor and upper clock differ")
        refs_in_receipt = {x["path"]: x["sha256"] for x in issued["reference_archives"]}
        require(refs_in_receipt == needed and len(refs_in_receipt) == len(issued["reference_archives"]),
                "Some inherited donor reference bytes or duplicate identities differ")
        require(len(issued["earlier_donors"]) == i, "A lower donor skips a previous enrollment disposition")
        for j, ref in enumerate(issued["earlier_donors"]):
            require(ref["group"] == j and ref["record"]["path"] == path("donors", j)
                    and read_at(DONORS, ref["record"]["path"], ref["record"]["sha256"]) == stored[j],
                    "One lower donor compares an altered earlier enrollment")
        chosen, answer = check_donor(i, issued, seeds, going)
        require(row["attempts"] == len(answer["attempts"]) and row["lower_seed"] == answer["seed"]
                and row["disposition"] == issued["outcome"] and row["historical_layers_checked"] == len(historical)
                and row["earlier_layers_checked"] == len(going)
                and row["roster_sha256"] == (digest(chosen) if chosen else None), "The issued lower summary has a differing roster or denominator")
        stored[i] = issued
        results.append(answer)
        if chosen:
            require(row["knot_count"] == len(chosen), "The reported lower knot count differs")
            going.append((filename, chosen))
            base[i] = chosen
    comparisons = pairwise(base)
    require(not any(r["isomorphic"] for r in comparisons), "A selected donor is isomorphic to an earlier one within the new cohort")
    return {"design": DESIGN, "producer": CODE, "sealed_donors": DONORS, "archive_reference_rosters": len(historical),
            "selected": len(base), "seed_attempts": sum(len(r["attempts"]) for r in results),
            "groups": results, "within_batch_comparisons": comparisons}


if __name__ == "__main__":
    details = verify_donors()
    print(save("donors_refereed.json.gz", details, compressed=True))
