"""Independent gate, visible-word, and paid-control replay within the sealed stop."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from subprocess import run
from time import perf_counter

from cut_chronology import run as chronology
from fresh_control import abstract_calibration, check_static_private_cuts, compare, fixed_cut_lifts
from timing import timing
from visible_states import (FLIP, HIDDEN, HERE, ROOT, ExactGate, Project, actual_omissions, canonical,
                            digest, git_bytes, held, menu, parent, planted_fixture, predecessor_fixture,
                            read_at, require, unconditioned)


SCOPE = "TWO-HIDDEN-LOWER-20261205-001"
FAMILY = f"{SCOPE}/{SCOPE}-E001_starting_knot"
RESULT = f"artifacts/{FAMILY}/result.json"
REGISTERED = "2929902de88e73fe46a6d137123c925f258aa440"
AMENDMENT = "687bb9c6b2153e65e309553c0d92c16df362c684"


def validate_authority(freeze, implementation, science):
    require(freeze == REGISTERED, "The frozen protocol changed")
    for first, later in ((freeze, AMENDMENT), (AMENDMENT, implementation), (implementation, science)):
        run(["git", "merge-base", "--is-ancestor", first, later], cwd=ROOT, check=True)
    check = read_at(freeze, f"experiments/{FAMILY}/contract.json")
    for path, expected in check["input_sha256"].items():
        ref = freeze if path == f"research/{SCOPE}/preregistration.md" else check["input_revision"]
        require(sha256(git_bytes(ref, path)).hexdigest() == expected, f"A bound input digest changed at {path}")
    amended = read_at(AMENDMENT, f"experiments/{FAMILY}/amendment.json")
    require(amended["amends"] == freeze and amended["fresh"] == {"r": 31, "p": 32, "q": 33}
            and amended["frozen_before_any_new_physical_gate"]
            and sha256(git_bytes(AMENDMENT, amended["document"])).hexdigest() == amended["sha256"],
            "The effective timing or private correction is not the registered four-sponsor amendment")
    return check["input_sha256"]


def registered_cut_stages(base, births, offer, lower):
    return {"before_M_or_omit_M": base + births, "intact_after_M": base + births + (offer,),
            "omit_25_keeps_M": base + births[:24] + births[25:] + (offer,),
            "omit_26_keeps_M": base + births[:25] + (offer,),
            "omit_starting_keeps_M": base[:lower] + base[lower + 1:] + births + (offer,)}


def smaller_readings(actual, width):
    results = []
    for size in range(1, width):
        for subset in combinations(range(width), size):
            prior = sorted({"".join(w[k] for k in subset) for w in actual["before_words"]})
            after = sorted({"".join(w[k] for k in subset) for w in actual["after_words"]})
            results.append({"positions": subset, "before_words": prior, "after_words": after,
                            "before_canonical": canonical(prior, size), "after_canonical": canonical(after, size)})
    return results


def explanation(base, births, winner):
    offer, axes = winner["offer"], winner["axes"]
    lost, lower = winner["word"], winner["lower"]
    stages = registered_cut_stages(base, births, offer, lower)
    rows = {}
    for name, roster in stages.items():
        by_sign = {}
        for value in (lost, lost.translate(FLIP)):
            with Project(roster) as sat:
                exact = list(sat.table(HIDDEN, ("00", "01", "10", "11"), complement=False, more=held(axes, value)))
            one, two = [sorted({w[v] for w in exact}) for v in (0, 1)]
            independent = [a + b for a in one for b in two]
            by_sign[value] = {"admitted_hidden_pair": exact, "product_of_single_hidden_values": independent, "matched_product": exact == independent}
        rows[name] = by_sign
    return {"selected_visible_word": lost, "hidden_pair": HIDDEN, "literal_hidden_tables": rows,
            "proper_visible_projections": smaller_readings(winner["visible_table"], len(axes))}


def replay(freeze, implementation, science, cap, sha=None, compare_order=("actual", "private")):
    started = perf_counter()
    issued = read_at(science, RESULT, sha)
    inputs = validate_authority(freeze, implementation, science)
    base, births, whole = parent()
    sequence = menu(base, births)
    require(len(sequence) == 166 and sum(len(row["payers"]) for row in sequence) == 197
            and 0 < cap <= len(sequence), "The nominated prefix has a different frozen offer or alias count")
    admissible = ExactGate(whole)
    cases = []
    counts = Counter()
    winner = None
    for row in sequence[:cap]:
        offer, axes = row["knot"], row["axes"]
        test = admissible.probe(offer)
        case = {**row, "unconditional_gate": test}
        cases.append(case)
        counts["offers_evaluated"] += 1
        if not test["passes"]:
            counts["offers_refused"] += 1
            continue
        counts["offers_lawful"] += 1
        observed = unconditioned(whole, offer, axes)
        case["visible_table"] = observed
        losses = []
        case["new_pairs"] = losses
        for representative in observed["representatives"]:
            raw = actual_omissions(base, births, offer, axes, representative, always_lower=True)
            counts["visible_loss_pairs"] += 1
            counts["erased_earlier_restores"] += bool(raw["earlier_releases"])
            counts["erased_a_starting_knot_restores"] += bool(raw["releasing_starts"])
            counts["raw_nominee_word_pairs"] += bool(raw["physical_nominee"])
            losses.append({"word": representative, "raw": raw})
        for record in losses:
            w, raw = record["word"], record["raw"]
            if not raw["physical_nominee"]:
                continue
            nominated = []
            record["qualified_tuples"] = nominated
            for earlier, lower in product(raw["earlier_releases"], raw["releasing_starts"]):
                counts["raw_nominee_tuples_checked"] += 1
                comparison = compare(whole, row, w, raw["actual_law_omissions"]["omit_M"]["states"],
                                     compare_order=compare_order)
                checked = {"earlier": earlier, "lower": lower, "paid": comparison}
                nominated.append(checked)
                if not comparison["passes"]:
                    continue
                first_alias = row["payers"][0]["pair"]
                diagnostic = {"actual": chronology(base, births, offer, first_alias),
                              "earlier_cut": chronology(base, births, offer, first_alias, earlier_omission=earlier),
                              "lower_cut": chronology(base, births, offer, first_alias, lower_omission=lower)}
                stages = registered_cut_stages(base, births, offer, lower)
                selected_earlier = f"omit_{earlier}_keeps_M"
                signed = {"earlier_cut": raw["actual_law_omissions"][f"omit_{earlier}"]["states"],
                          "lower_cut": raw["lower_cuts"][lower]["states"]}
                selected_cuts = {"earlier_cut": stages[selected_earlier][:-1], "lower_cut": stages["omit_starting_keeps_M"][:-1]}
                lifts = fixed_cut_lifts(selected_cuts, comparison["sponsor_laws"], comparison["private_replacement"],
                                       offer, comparison["chosen_c"], axes, signed)
                static_paid = check_static_private_cuts(selected_cuts, comparison["chosen_t"], comparison["chosen_c"],
                                                       offer, comparison["actual_paying_pair"])
                winner = {"rank": row["rank"], "offer": offer, "axes": axes, "word": w, "earlier": earlier, "lower": lower,
                          "lower_law": base[lower], "raw": raw, "visible_table": observed, "paid": comparison,
                          "actual_vs_static_cut_chronology": diagnostic, "only_static_cut_paid_witness_lifts": lifts,
                          "static_cut_private_chronology_diagnostics": static_paid,
                          "restorations_newly_possible_when_substitute_is_kept": 0}
                break
            if winner:
                break
        if winner:
            break
    return {"design_freeze": freeze, "effective_amendment": AMENDMENT, "implementation_seal": implementation, "scientific_result_seal": science,
            "scientific_canonical_sha256": digest(issued), "input_sha256": inputs, "registered_eligible_offers": len(sequence),
            "registered_paying_aliases": sum(len(r["payers"]) for r in sequence), "registered_cap": cap,
            "counts": dict(counts), "physical_prefix": cases, "winner": winner,
            "endpoint_retrospective": explanation(base, births, winner) if winner else None,
            "selected_word_timing": timing(base, births, winner["offer"], winner["axes"], winner["word"],
                                           winner["earlier"], winner["lower"]) if winner else None,
            "predecessor_calibration": predecessor_fixture(), "planted_calibration": planted_fixture(),
            "pre_scoring_control_correction_calibration": abstract_calibration(),
            "runtime_s": round(perf_counter() - started, 3)}


if __name__ == "__main__":
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--freeze", required=True)
    command.add_argument("--implementation", required=True)
    command.add_argument("--seal", required=True)
    command.add_argument("--rank", type=int, required=True)
    command.add_argument("--sha256")
    flags = command.parse_args()
    evidence = replay(flags.freeze, flags.implementation, flags.seal, flags.rank, flags.sha256)
    (HERE/"prefix_replay.json").write_text(json.dumps(evidence, separators=(",", ":")) + "\n")
    print(json.dumps({"counts": evidence["counts"], "winning_rank": evidence["winner"]["rank"] if evidence["winner"] else None,
                      "runtime_s": evidence["runtime_s"]}, indent=2))
