"""Bind checked offline grades to independently replayed weighted occurrences."""

from argparse import ArgumentParser
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import gzip
import json
from pathlib import Path
from subprocess import check_output

from ledger import BIAS, HERE, ROOT, ZERO, archive, fraction, ratio, require, total_assessment


OBSERVED = ("use", "passing")
CLASSES = ("verified_new", "verified_repetition", "unresolved")
PRIMARY = "structural_or"
DEFAULT = "research/WEIGHTED-PASSING-20261205-001/grading/weighted_grades.json.gz"


def read_receipt(path):
    payload = path.read_bytes()
    return json.loads(gzip.decompress(payload) if path.suffix == ".gz" else payload), sha256(payload).hexdigest()


def checked_class(exact):
    equiv = exact["equivalent_under_independent_signs_and_renaming"]
    require(equiv is True, "A marked 16-to-14 complementary relation cannot change type up to independent reorientation")
    primary = exact["part_search"]["primary_output_binding"]
    searches = primary["pair_searches"]
    submitted = primary["submitted_colorings"]
    require(submitted == sum(row["tested"] for row in searches), "Novelty colorings changed within a bound")
    if any(row["status"] == "verified_new" for row in searches):
        result = "verified_new"
        require(primary["grade"] == "verified_new", "The exact primary classifier omitted a recorded positive")
    elif all(row["status"] == "exhausted" for row in searches):
        require(len(searches) == len(primary["eligible_operand_pairs"]), "A repeat grade did not cover every offered operand pair")
        result = "verified_repetition"
        require(primary["grade"] == "exhausted", "An exhaustively checked eligible pair remains unresolved")
    else:
        result = "unresolved"
        require(primary["grade"] == "unresolved", "A blocked or capped ancestry test lost its unresolved mass")
    require(exact["grade"] == result, "An offline novelty grade has an inconsistent outcome")
    return result


def uncertainty(base_rows):
    assessments = {}
    for name, rows in (("assigned", list(base_rows.values())), ("enrolled", [r for r in base_rows.values() if r["lower"] == "enrolled"])):
        if rows:
            estimates = total_assessment(rows)["arms"]
            assessments[name] = {bias: {phase: arm[phase]["novelty"] for phase in OBSERVED} for bias, arm in estimates.items()}
    return assessments


def join(replayed, graded):
    base_rows = {(r["bias"], r["family"]): deepcopy(r) for r in replayed["family_receipts"]}
    require(tuple(graded["passed_phases_with_grades"]) == OBSERVED
            and set(graded["weighted_study"]) == set(BIAS) and graded["new_physical_draws"] == 0,
            "Offline graders changed the phase population or introduced another history")
    bound = {bias: {phase: Counter() for phase in OBSERVED} for bias in BIAS}
    counts = {bias: {phase: Counter() for phase in OBSERVED} for bias in BIAS}
    occurrences = {}
    for bias in BIAS:
        remaining = {family for arm, family in base_rows if arm == bias}
        report = graded["weighted_study"][bias]
        for row in report["families"]:
            family = row["family"]
            require(family in remaining, "A graded family was repeated or not in the source cohort")
            remaining.remove(family)
            old = base_rows[bias, family]
            require(all(row["reference"][k] == old["file"][k] for k in ("path", "sha256")), "An independently reconstructed family has different original bytes")
            pending = {(x["phase"], x["path"]): x for x in old["first_hits_available_for_grading"]}
            local = {phase: Counter() for phase in OBSERVED}
            for occurrence in row["weighted_hits"]:
                hit = pending.pop((occurrence["milestone"], occurrence["weighted_path"]))
                grade = occurrence["exact_result"]
                require(hit["event_sha256"] == occurrence["first_hit_event_sha256"] and hit["mass"] == occurrence["mass"]
                        and hit["accepted_history_sha256"] == occurrence["accepted_history_sha256"]
                        and hit["raw_history_sha256"] == occurrence["raw_history_sha256"]
                        and hit["birth"] == grade["birth"] and hit["stage_sha256"] == grade["stage_sha256"]
                        and old["real_start_sha256"] == grade["actual_lower_sha256"], "A grade is attached to a different exact path, first hit or weight")
                kind = checked_class(grade)
                local[hit["phase"]][kind] += fraction(hit["mass"])
                counts[bias][hit["phase"]][kind] += 1
                occurrences[bias, family, hit["phase"], hit["path"]] = hit | {
                    "primary_class": kind, "axes": grade["axes"], "excluded": grade["missing"], "source": old["file"]}
            require(not pending, "Offline grading missed an actual weighted U or U2 occurrence")
            for phase in OBSERVED:
                found = local[phase]
                total = sum(found.values(), ZERO)
                claim = row["milestones"][phase][PRIMARY]
                require(claim["grade_masses"] == {k: ratio(found[k]) for k in CLASSES}
                        and total == fraction(claim["all_hit_mass"]) == fraction(old["phases"][phase]["hit_mass"]),
                        "Offline novelty does not exhaust one family's first-hit weights")
                old["phases"][phase]["novelty_masses"] = {k: ratio(found[k]) for k in CLASSES}
                bound[bias][phase].update(found)
        require(not remaining, "Complete grade receipt omitted an assigned original family")
        for phase in OBSERVED:
            found = bound[bias][phase]
            total = sum(found.values(), ZERO)
            identified = [ratio(found["verified_new"] / total), ratio((found["verified_new"] + found["unresolved"]) / total)] if total else None
            require(report["classification_bounds"][phase][PRIMARY] == {"all_hit_mass": ratio(total),
                    "grade_masses": {k: ratio(found[k]) for k in CLASSES}, "weighted_novel_fraction_bounds": identified},
                    "Offline pooled grades carry different exact mass or identification bounds")
    return {"occurrence_counts": counts, "exact_graded_first_hit_masses": {
            bias: {phase: {k: ratio(row[k]) for k in CLASSES} for phase, row in tab.items()} for bias, tab in bound.items()},
            "novelty_estimates_and_uncertainty": uncertainty(base_rows)}, base_rows, occurrences


def supplement_join(primary, base_rows, occurrences, supplement):
    revised = deepcopy(base_rows)
    seen = {}
    by_status = deepcopy(primary["occurrence_counts"])
    by_mass = {arm: {p: {kind: fraction(value) for kind, value in x.items()} for p, x in metrics.items()}
               for arm, metrics in primary["exact_graded_first_hit_masses"].items()}
    cases = supplement["evidence"]["cases"]
    all_source_rows = {}
    for case_id, case in cases.items():
        require(case["source_hits"], "A supplementary decision lacks its original weighted occurrences")
        for row in case["source_hits"]:
            arm, family, phase, path = row["arm"], row["family"], row["phase"], row["path"]
            key = arm, family, phase, path
            occurrence = occurrences[key]
            require(key not in all_source_rows and row["first_hit_event_sha256"] == occurrence["event_sha256"]
                    and row["raw_history_sha256"] == occurrence["raw_history_sha256"] and row["mass"] == occurrence["mass"]
                    and row["accepted_history_sha256"] == occurrence["accepted_history_sha256"]
                    and case["physical_prefix_sha256"] == occurrence["physical_prefix_sha256"]
                    and case["stage_sha256"] == occurrence["stage_sha256"]
                    and case["axes"] == occurrence["axes"] and sorted(case["missing"]) == sorted(occurrence["excluded"]),
                    "A supplementary grade changes or duplicates a primary unresolved first-hit occurrence")
            source = row.get("source")
            if isinstance(source, dict):
                require(all(k not in source or source[k] == occurrence["source"][k] for k in ("path", "sha256")),
                        "A supplementary case grade changes its source root file")
            elif isinstance(source, str):
                require(source == occurrence["source"]["path"], "A supplementary case uses another original family file")
            all_source_rows[key] = (case_id, row)
            if PRIMARY not in row["unresolved_by_regime"]:
                continue
            require(occurrence["primary_class"] == "unresolved", "A sensitivity-only grade must not override a settled primary classification")
            decision = case["regimes"]["primary_output_binding"]
            grade = {"verified_new": "verified_new", "exhausted": "verified_repetition", "unresolved": "unresolved"}[decision["grade"]]
            mass = fraction(row["mass"])
            old = revised[arm, family]["phases"][phase]["novelty_masses"]
            require(fraction(old["unresolved"]) >= mass, "A supplementary resolution consumes more unresolved mass than its family carries")
            old["unresolved"] = ratio(fraction(old["unresolved"]) - mass)
            old[grade] = ratio(fraction(old[grade]) + mass)
            by_status[arm][phase]["unresolved"] -= 1
            by_status[arm][phase][grade] += 1
            by_mass[arm][phase]["unresolved"] -= mass
            by_mass[arm][phase][grade] += mass
            seen[key] = {"case": case_id, "grade": grade, "event_sha256": occurrence["event_sha256"], "weight": row["mass"]}
    announced = {}
    for r in supplement["evidence"]["occurrences"]:
        key = r["arm"], r["family"], r["phase"], r["weighted_path"]
        case, row = all_source_rows[key]
        require(key not in announced and r["case_id"] == case and r["mass"] == row["mass"]
                and r["first_hit_event_sha256"] == row["first_hit_event_sha256"],
                "A public supplementary occurrence aliases another event or weight")
        announced[key] = r
        if key in seen:
            require(r["supplemental_grades"][PRIMARY] == seen[key]["grade"], "Case and occurrence supplementary tables disagree")
    require(set(announced) == set(all_source_rows), "A supplementary result omitted an indexed weighted occurrence")
    for key, row in revised.items():
        for phase in OBSERVED:
            vals = row["phases"][phase]
            require(sum((fraction(x) for x in vals["novelty_masses"].values()), ZERO) == fraction(vals["hit_mass"])
                    == fraction(base_rows[key]["phases"][phase]["hit_mass"]), "Supplementary checks changed the event denominator")
    for arm in BIAS:
        for phase in OBSERVED:
            require(sum(by_status[arm][phase].values()) == sum(primary["occurrence_counts"][arm][phase].values()),
                    "Supplementary grade changed the number of sampled occurrences")
    primary_unresolved = {key for key, r in occurrences.items() if r["primary_class"] == "unresolved"}
    return {"supplementary_cases": len(cases), "unresolved_primary_occurrences": len(primary_unresolved),
            "unresolved_primary_occurrences_seen": len(seen), "unresolved_primary_occurrences_outside_supplement": len(primary_unresolved - set(seen)),
            "sensitivity_only_occurrences_held_out_of_primary": len(all_source_rows) - len(seen),
            "decision_bindings": [{"bias": arm, "family": root, "phase": phase, "path": path, **decision}
                                  for (arm, root, phase, path), decision in sorted(seen.items())],
            "occurrence_counts": by_status, "exact_graded_first_hit_masses": {
                bias: {phase: {k: ratio(weight) for k, weight in row.items()} for phase, row in tab.items()} for bias, tab in by_mass.items()},
            "novelty_estimates_and_uncertainty": uncertainty(revised)}


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("grade_revision")
    cli.add_argument("--grade-path", default=DEFAULT)
    cli.add_argument("--ledger", default="ledger_replay.json.gz")
    cli.add_argument("--write", default="novelty_replay.json")
    cli.add_argument("--supplement-revision")
    cli.add_argument("--supplement-path")
    args = cli.parse_args()
    desk = (HERE / args.ledger).resolve()
    dest = (HERE / args.write).resolve()
    require(desk.parent == HERE and dest.parent == HERE, "Read and write the independent receipts inside the owned directory")
    replayed, own_sha = read_receipt(desk)
    wrapped, ref = archive(args.grade_revision, args.grade_path)
    graded = wrapped["evidence"]
    release = check_output(["git", "rev-parse", replayed["release"]], cwd=ROOT).decode().strip()
    require(not replayed["timing_only_not_inference"] and not replayed["partial_release_not_the_full_inferential_cohort"]
            and graded["cohort_complete"] and release == graded["science_seal"],
            "Final grades need the full authenticated inferential cohort")
    result, base_rows, occurrences = join(replayed, graded)
    raw = {"scientific_release": release, "grade_revision": args.grade_revision, "grade_reference": ref,
           "checked_root_family_replay_sha256": own_sha, "frozen_primary": result}
    require(bool(args.supplement_revision) == bool(args.supplement_path), "A supplementary check needs both the verified revision and file")
    if args.supplement_revision:
        supplemental, ref = archive(args.supplement_revision, args.supplement_path)
        supplement_meta = supplemental["evidence"]
        require(supplement_meta["science_seal"] == release and supplement_meta["cohort_complete"]
                and supplement_meta["new_physical_draws"] == 0, "Supplementary decisions must bind the same complete sealed cohort without further draws")
        after = supplement_join(result, base_rows, occurrences, supplemental)
        raw["supplementary_separate_from_primary"] = {"revision": args.supplement_revision, "reference": ref, **after}
    dest.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"occurrence_counts": result["occurrence_counts"], "sha256": sha256(dest.read_bytes()).hexdigest()}, indent=2))


if __name__ == "__main__":
    main()
