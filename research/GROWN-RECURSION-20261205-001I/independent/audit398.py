"""Reconcile every released two-write journal row from the single frozen source."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from resource import RLIMIT_AS, RUSAGE_SELF, getrusage, setrlimit
from time import perf_counter

from source398 import H_AMENDMENT, H_SCIENCE, I, W, W_WORDS, exact_fraction, fresh_status, opening, raw_mass, save, spellings
from chronology370 import names
from relations370 import digest, git_bytes, read_at, require
from replay385 import equal
from score398 import PRIMARY, menu


def without_zero(counter):
    return {k: v for k, v in counter.items() if v}


def closing_key(item):
    return tuple(item["knot"]), tuple(item["payer"]), item["third"]


def concise(row):
    counts = {}
    for val, s in row["signed"].items():
        counts[val] = {"source_sign": s["source_sign"], "gates": s["gates"],
                       "intact_complete_original_count": s["intact_siblings"]["cohort"],
                       "intact_complete_sibling_count": s["intact_siblings"]["across_both_stages"],
                       "intact_complete_originals_sha256": digest(sorted(int(u, 16) for u in s["intact_siblings"]["states"])),
                       "restorations": {k: {"count": v["count"], "only_aligned": v["only_aligned"], "required_word": v["expected_source_word"],
                                            "originals_sha256": digest(sorted(int(u, 16) for u in v["states"])), "bypass_example": v["bypass"]}
                                        for k, v in s["restorations"].items()},
                       "fixed_mates": {k: {"post_count": z["count"], "pre_same_h_count": z.get("pre_same_h_count")}
                                       for k, z in s["fixed_mates"].items()}}
    return {"knot": row["knot"], "axes": row["axes"], "words": row["words"], "gates": row["gates"],
            "raw_primary": row["raw_primary"], "raw_strongest": row["raw_strongest"], "signed": counts}


def note_payment(row):
    return {"knot": row["knot"], "payer": row["payer"], "third": row["third"], "raw_mass": row["raw_mass"],
            "exact_whole_stage_passes": {role: written["passes"] for role, written in row["payments"].items()}}


def run_complete(source):
    real = source["stage"]
    payers = sorted(spellings(real))
    counts, universe, rejections, signed, grows = (Counter() for _ in range(5))
    routes, all_rows, winners, nearest, checks = set(), [], [], [], Counter()
    weight = Fraction()
    for rank, payer in enumerate(payers, 1):
        # Check the exact whole-stage gate on each supported introduction in
        # every role, even if another role already refuses its payer or knot.
        law, arms, payment, algorithms = fresh_status(source, payer, crosscheck_all=True)
        checks.update(algorithms)
        introductory = raw_mass(real, payer, law[-1])
        physical = payment["physical"]["passes"]
        accepted = all(v["passes"] for v in payment.values())
        counts.update(payers=1, physical_intros=physical, all_twenty_intros=accepted)
        entry = {"rank": rank, "payer": payer, "knot": law, "third": law[-1], "physical": physical, "all_twenty": accepted,
                 "first_spelling_raw_mass": introductory["raw_mass"], "intro_failed_roles": [k for k, v in payment.items() if not v["passes"]]}
        if accepted:
            after = real + (law,)
            found = menu(after, arms, source["configuration"], law[-1])
            few = [concise(r) for r in found["exact"]]
            universe.update(found["all_direct_offers"])
            rejections.update(found["rejections"])
            signed.update(found["signed_counts"])
            counts.update(necessary_closing_knots=len(found["structural"]), necessary_closing_spellings=found["structural_spellings"],
                          raw_signed_spellings=len(found["raw_unpaid"]) + len(found["qualified"]),
                          raw_signed_unpaid_spellings=len(found["raw_unpaid"]), matching_spellings=len(found["qualified"]))
            entry["menu"] = {"all_direct_offers": found["all_direct_offers"], "structural_closing_knots": found["structural"],
                             "structural_spellings": found["structural_spellings"], "source_pruning": found["source_pruning"],
                             "rejections": found["rejections"], "signed_counts": found["signed_counts"], "exact": few,
                             "raw_signed_unpaid": [note_payment(x) for x in found["raw_unpaid"]], "qualifying": [note_payment(x) for x in found["qualified"]],
                             "exact_raw_mass_at_this_stage": found["mass"]}
            if bad := [x for x in found["exact"] if not x["raw_primary"]]:
                best = max(bad, key=lambda r: sum(r["gates"][k] for k in PRIMARY))
                strength = sum(best["gates"][k] for k in PRIMARY)
                if not nearest or strength > nearest[0]["strength"]:
                    nearest = []
                if not nearest or strength == nearest[0]["strength"]:
                    nearest.append({"intro_rank": rank, "intro_payer": payer, "strength": strength, "panel": concise(best)})
            if found["qualified"]:
                for matched in found["qualified"]:
                    k2, pair2, third = closing_key(matched)
                    key = (law, k2)
                    routes.add(key)
                    raw = Fraction(*introductory["raw_mass"]) * Fraction(*matched["raw_mass"])
                    weight += raw
                    gained = sum(x >= 27 for x in k2)
                    grows.update({str(gained): 1, "47_in_payer": 47 in pair2, "47_in_closing_knot": 47 in k2, "h_in_payer": law[-1] in pair2,
                                  "all_grown_closing_knot": gained == 3})
                    winners.append({"intro_rank": rank, "intro": introductory, "intro_payments": payment,
                                    "all_grown_closing_knot": gained == 3, "fully_checked_closing": matched,
                                    "two_consecutive_raw_offer_mass": exact_fraction(raw), "physical_laws": key, "observed_draw": False})
        all_rows.append(entry)
        if rank % 24 == 0 or rank == len(payers):
            print(f"verified {rank}/{len(payers)} introductions; {len(winners)} complete spellings", flush=True)
    equal((counts["payers"], counts["physical_intros"], counts["all_twenty_intros"]), (188, 185, 174), "first-stage held, physical and all-comparison cardinalities")
    require(len({(x["intro_rank"], closing_key(x["fully_checked_closing"])) for x in winners}) == len(winners),
            "The aggregate weights two paying copies of the same native proposal spelling")
    half_choices = len(payers)
    require(half_choices == 188 and len(names(real)) == 48 and len(W) == 4 and min(W) >= 27, "The conditional calculation changes the stage or the grown source")
    representative = (188, 190, 49)
    for row in winners:
        require(row["two_consecutive_raw_offer_mass"] == exact_fraction(Fraction(9, 100 * representative[0] * representative[1] * representative[2])),
                "The accepted-only replay mass was substituted for a two-consecutive-raw-draw event")
    return {"source_stage_sha256": digest(real), "source_axes": W, "source_misses": W_WORDS,
            "census_counts": counts, "menu_direct_offer_counts": universe, "census_signed_counts": signed,
            "census_rejections": rejections, "grown_closing_participants_by_spelling": grows,
            "qualifying_distinct_two_knot_histories": len(routes), "complete_two_consecutive_raw_offer_mass": exact_fraction(weight),
            "qualified": winners, "closest": nearest, "entries": all_rows, "extra_exact_fresh_whole_stage_checks": checks,
            "new_draws": 0, "accepted_only_probability_computed": False}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--design", required=True)
    cli = p.parse_args()
    setrlimit(RLIMIT_AS, (3 << 30, 3 << 30))
    t = perf_counter()
    spec = read_at(cli.design, f"experiments/{I}/{I}-E001_next_grown/contract.json")
    path = spec["preregistration"]
    require(spec["status"] == "Frozen" and spec["input_revision"].startswith(H_SCIENCE)
            and path == f"research/{I}/preregistration.md", "The independent census needs the frozen 188-payer contract")
    for filename, expected in spec["input_sha256"].items():
        require(sha256(git_bytes(cli.design if filename == path else spec["input_revision"], filename)).hexdigest() == expected,
                "A sealed preregistration input changes")
    contract = git_bytes(cli.design, path)
    seal = {"design_commit": cli.design, "preregistration": path, "preregistration_sha256": sha256(contract).hexdigest(),
            "expected_source": H_SCIENCE, "expected_amendment": H_AMENDMENT, "comparison_not_opened": True}
    proof = run_complete(opening())
    proof["immutable_source_and_issue"] = seal
    proof["benchmark"] = {"elapsed_s": round(perf_counter() - t, 3), "resident_peak_KiB": getrusage(RUSAGE_SELF).ru_maxrss}
    store = save("census66_referee.json.gz", proof, compressed=True)
    small = {k: v for k, v in proof.items() if k not in ("qualified", "closest", "entries")}
    small["full_receipt"] = store
    print(save("census66_summary.json", small))
    print(small)
