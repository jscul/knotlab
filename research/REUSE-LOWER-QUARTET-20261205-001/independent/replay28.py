"""Replay the independently authorized prefix of the fixed one-birth offer order."""

from collections import Counter
from hashlib import sha256
from subprocess import run
from time import perf_counter

from physical28 import (ExactGate, FLIP, OLD_LOST, PARENT_STAGE_SHA, Project, Q, ROOT, WORDS, baseline, classification,
                      digest, earlier_fixture, git_bytes, offer_menu, read_at, readings, require, signed_before_after,
                      signed_cuts)


SCOPE = "REUSE-LOWER-QUARTET-20261205-001"
CAP = 200


def authorship(freeze, implementation, science, family, stop):
    for first, later in ((freeze, implementation), (implementation, science)):
        run(["git", "merge-base", "--is-ancestor", first, later], cwd=ROOT, check=True)
    require(family.startswith(SCOPE + "/" + SCOPE + "-E001_"), "The issued contract is outside the authorized experiment")
    result = f"artifacts/{family}/result.json"
    primary = read_at(science, result)
    require(primary["last_rank"] == stop and 1 <= stop <= CAP, "The requested independent scan does not equal the sealed stop")
    contract = read_at(freeze, f"experiments/{family}/contract.json")
    registered = f"research/{SCOPE}/preregistration.md"
    git_bytes(freeze, registered)
    for path, expected in contract["input_sha256"].items():
        revision = freeze if path == registered else contract["input_revision"]
        require(sha256(git_bytes(revision, path)).hexdigest() == expected, f"A registered input at {path} changed")
    return sha256(git_bytes(science, result)).hexdigest(), contract["input_sha256"]


def offer_tables(after, baseline_readings, layout):
    rows = []
    with Project(after) as sat:
        for holder, index, axes in layout:
            pre = baseline_readings[axes]
            post = list(sat.table(axes))
            label = classification(pre, post)
            rows.append({"reading_index": len(rows), "holder": holder, "replaced_slot": index, "axes": axes,
                         "before": pre, "after": post, "classification": label,
                         "new_loss_representatives": [w for w in pre if w[0] == "0" and w not in post]})
    return rows


def evaluate_loss(prior, current, before, after, base, births, offer, read, representative):
    law = offer["knot"]
    axes, slot = read["axes"], read["replaced_slot"]
    witnesses = signed_before_after(prior, current, before, after, law, axes, slot, representative)
    raw = signed_cuts(base, births, law, axes, slot, representative)
    counts = {"restoring_cuts": sum(r["restores"] for r in raw.values()),
              "cuts_with_a_restoration_using_old_q": sum(r["uses_missing_q"] for r in raw.values()),
              "exclusive_cuts": sum(r["exclusive_old_q"] for r in raw.values()),
              "cuts_with_a_reimposition_bypass": sum(r["reimposition_bypass"] for r in raw.values())}
    return {"rank": offer["rank"], "knot": law, "reading_index": read["reading_index"], "axes": axes, "holder": read["holder"],
            "replaced_slot": slot, "holder_occurs_in_offer": read["holder"] in law, "before": read["before"],
            "classification": read["classification"],
            "after": read["after"], "lost": [representative, representative.translate(FLIP)],
            "literal_actual_witnesses": witnesses, "cuts": raw, **counts, "strict_raw_nominee": counts["exclusive_cuts"] == 2}


def scan(freeze, implementation, science, family, stop, paid_check, *, expected_sha):
    """Require a sealed result and a finite comparison for every reached raw nominee."""
    tick = perf_counter()
    result_sha, inputs = authorship(freeze, implementation, science, family, stop)
    require(expected_sha == result_sha, "The issued result differs from the released bytes")
    base, births, before = baseline()
    all_offers = offer_menu(base, births)
    require(len(all_offers) == 790 and sum(len(r["payers"]) for r in all_offers) == 969
            and sum(len(r["payers"]) for r in all_offers[:CAP]) == 243,
            "The exact old-name scope has a different menu or payer count")
    layout = readings()
    with Project(before) as prior:
        before_q = list(prior.table(Q))
        require(before_q == [w for w in WORDS if w not in OLD_LOST], "The source reading differs from its fixed predecessor")
        before_tables = {axes: list(prior.table(axes)) for _, _, axes in layout}

    gate = ExactGate(before)
    counts = Counter()
    accepted_cases = []
    cases = []
    nonwinners = []
    winner = None
    for offer in all_offers[:stop]:
        law = offer["knot"]
        admissible = gate.probe(law)
        row = {**offer, "gate": admissible}
        cases.append(row)
        counts["scored_offers"] += 1
        counts["scored_offers_paying_aliases"] += len(offer["payers"])
        if not admissible["passes"]:
            counts["refused_offers"] += 1
            continue
        counts["legal_offers"] += 1
        counts["legal_offer_paying_aliases"] += len(offer["payers"])
        after = before + (law,)
        checked = offer_tables(after, before_tables, layout)
        require(len(checked) == 16, "A lawful reached rank was screened on fewer than 16 readings")
        row["readings"] = checked
        counts["checked_readings"] += len(checked)
        for observation in checked:
            counts[observation["classification"]] += 1
        reading_candidates = []
        with Project(before) as prior, Project(after) as current:
            for observation in checked:
                for representative in observation["new_loss_representatives"]:
                    case = evaluate_loss(prior, current, before, after, base, births, offer, observation, representative)
                    accepted_cases.append(case)
                    counts["new_complementary_losses"] += 1
                    counts["new_canonical_complementary_losses"] += observation["classification"] == "new_canonical"
                    counts[f"restoring_cuts_{case['restoring_cuts']}"] += 1
                    counts[f"exclusive_old_q_cut_count_{case['exclusive_cuts']}"] += 1
                    for label, cut in case["cuts"].items():
                        counts[f"{label}_restores"] += cut["restores"]
                        counts[f"{label}_via_old_q"] += cut["uses_missing_q"]
                        counts[f"{label}_bypass"] += cut["reimposition_bypass"]
                        counts[f"{label}_exclusive"] += cut["exclusive_old_q"]
                    if case["strict_raw_nominee"]:
                        counts["strict_raw_nominees"] += 1
                        reading_candidates.append(case)
                    else:
                        nonwinners.append(case)
        for case in reading_candidates:
            counts["paid_comparisons_opened"] += 1
            private = paid_check(case, offer, base, births)
            require(type(private["passes"]) is bool, "The raw hit has no independent paid-comparison verdict")
            case["private"] = private
            if private["passes"]:
                winner = case
                break
            nonwinners.append(case)
        if winner is not None:
            break
    require(cases[-1]["rank"] == stop, "The independent selection ends before the authorized scientific stop")
    return {"registered_input_digests": inputs, "design": freeze, "implementation": implementation, "science": science,
            "sealed_result_sha256": result_sha, "fixed_parent_sha256": PARENT_STAGE_SHA, "eligible_syntax": len(all_offers),
            "last_rank": cases[-1]["rank"], "census": dict(counts), "baseline_readings": [{"holder": h, "slot": i, "axes": axes,
                                                                                           "allowed": before_tables[axes]} for h, i, axes in layout],
            "physical_cases": cases, "complementary_loss_cases": accepted_cases, "first_paid_match": winner,
            "nearest": sorted(nonwinners, key=lambda r: (-r["exclusive_cuts"], -r["cuts_with_a_restoration_using_old_q"],
                                                          -r["restoring_cuts"], r["classification"] != "new_canonical", r["rank"],
                                                          r["reading_index"], r["lost"][0]))[:3],
            "registered_old_fixture": earlier_fixture(), "runtime_s": round(perf_counter() - tick, 3)}
