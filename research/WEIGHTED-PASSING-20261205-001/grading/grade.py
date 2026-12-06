"""Offline novelty grades and exact weighted classification bounds on sealed ledgers."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import combinations, permutations
import json
from subprocess import check_output
import sys
from time import perf_counter

from parts import FLIP, HERE, ROOT, Limits, Tape, aligned_join, conditional_join, isolated_replay, native_gate, read_words, require, search
from grown_inputs import ancestry, at, digest, remember


EXPERIMENT = "WEIGHTED-PASSING-20261205-001A"
ARTIFACTS = f"artifacts/{EXPERIMENT}/{EXPERIMENT}-E001_sampling/families"
CODE = ROOT / "experiments" / EXPERIMENT / f"{EXPERIMENT}-E001_sampling"
sys.path.insert(0, str(CODE))
from novelty import canonical_type


DESIGN = "b764e6898af7cb8b72944b7f851c99dcced5ac5f"
PRODUCER_CODE = "302855e22f2bd07fb4302f42680576de656d3e0d"
MARK_SOURCE = "a58152b865d0d7c5e830a8f3dab0644055a81e2d"
SEEDS = f"research/{EXPERIMENT}/seeds.json"
PROTOCOL = str((HERE / "protocol.md").relative_to(ROOT))
PHASES = ("initial", "higher", "use", "passing")
STATUS = ("verified_new", "verified_repetition", "unresolved")
PASSES = ("use", "passing")
FULL_TABLE = {f"{v:04b}" for v in range(16)}
REGIMES = {"primary_output_binding": (Limits(), False), "measured_contribution_product": (Limits(), True),
           "full_shared_original_output_binding": (replace(Limits(), interface="all_original"), False)}
ALL_GRADES = ("structural_or", *REGIMES, "global_sign_table_sensitivity")


def normalized(mark):
    axes = mark.get("axes", mark.get("Q", mark.get("R")))
    words = mark.get("words", mark.get("Q_words", mark.get("R_words")))
    if axes is None or words is None:
        raise ValueError("The actual marked reading lacks its four names or two exact lost words")
    return tuple(axes), tuple(sorted(words))


def exact_mark(tape, mark):
    axes, missing = normalized(mark)
    age = mark["birth"]
    before = read_words(tape.stage_at(age - 1), axes)
    after = read_words(tape.stage_at(age), axes)
    mark_hash = mark.get("stage_sha256", digest(tape.stage_at(age)))
    require(mark_hash == digest(tape.stage_at(age)) and set(before) == FULL_TABLE and tuple(sorted(set(before) - set(after))) == missing
            and len(missing) == 2 and missing[1] == missing[0].translate(FLIP)
            and len(after) == 14 and sum(len({w[:i] + w[i+1:] for w in after}) == 8 for i in range(4)) == 4,
            "The recorded first hit does not reproduce the canonical actual four-distinction 16-to-14 reading")
    return axes, missing, after


@cache
def global_type(words):
    signs = (words, tuple(w.translate(FLIP) for w in words))
    return min(tuple(sorted("".join(w[i] for i in order) for w in table))
               for order in permutations(range(4)) for table in signs)


def stage_grade(base, events, mark, preceding):
    age = mark["birth"]
    require(age == len(events), "A weighted hit is detached from the exact accepted history")
    tape = Tape(base, events)
    authority = tape.before_law_is_faithful()
    event = events[-1]
    require(tape.closing == tuple(mark["knot"]) and tuple(mark.get("payer", event["held_pair"])) == tuple(event["held_pair"])
            and mark.get("third", event["third"]) == event["third"],
            "The reported milestone has a different drawn knot or actual payer")
    axes, missing, after = exact_mark(tape, mark)
    prior = None
    if preceding is not None:
        require(0 < preceding["birth"] < age and tuple(preceding["knot"]) == tape.knots[preceding["birth"]],
                "The immediately preceding registered reading is not on the same prefix")
        prior_axes, prior_missing, words = exact_mark(tape, preceding)
        prior = {"birth": preceding["birth"], "axes": prior_axes, "lost": prior_missing, "table": words}
    current_type = canonical_type(after)
    if prior is not None:
        equivalent = canonical_type(prior["table"]) == current_type
        global_equivalent = global_type(prior["table"]) == global_type(after)
    else:
        equivalent, global_equivalent = None, None
    outcomes = {}
    outputs = tuple(v for v in tape.closing if v in tape.born and tape.born[v] < age)
    for label, (limits, product) in REGIMES.items():
        rows = []
        for pair in combinations(outputs, 2):
            row = search(tape, pair, axes, missing, limits, contribution_product=product)
            rows.append(row)
            if row["status"] == "verified_new":
                break
        status = "verified_new" if any(row["status"] == "verified_new" for row in rows) else (
            "unresolved" if any(row["status"] != "exhausted" for row in rows) else "exhausted")
        outcomes[label] = {"grade": status, "eligible_operand_pairs": list(combinations(outputs, 2)), "pair_searches": rows,
                           "submitted_colorings": sum(row["tested"] for row in rows)}
    primary = outcomes["primary_output_binding"]["grade"]
    if primary == "verified_new" or equivalent is False:
        status = "verified_new"
    elif primary == "exhausted" and equivalent is True:
        status = "verified_repetition"
    else:
        status = "unresolved"
    return {"grade": status, "birth": age, "axes": axes, "missing": missing, "actual_offer": event,
            "stage_sha256": digest(tape.stage), "actual_lower_sha256": digest(tape.base), "observed_table": after,
            "preceding_level": prior, "equivalent_under_independent_signs_and_renaming": equivalent,
            "equivalent_under_global_sign_and_renaming": global_equivalent, "type": current_type,
            "independent_physical_gate_authority": authority, "part_search": outcomes}


def calibration():
    root = "GROWN-RECURSION-20261205-001"
    source, source_ref = at(MARK_SOURCE, f"research/{root}L/next_source/source.json.gz")
    older, older_ref = at(MARK_SOURCE, f"research/{root}J/independent/group-4-source.json.gz")
    original = source["origin"]
    base, events = original["base"], original["events"]
    m, r = (older["evidence"]["marks"][x] for x in ("M", "R"))
    actual = original["mark"]
    measures = [stage_grade(base, events[:mark["birth"]], mark, predecessor) for mark, predecessor in ((m, None), (r, m), (actual, r))]
    b68 = Tape(base, events[:68])
    pair, parts = (39, 44), ((32, 63, 64), (54, 66))
    axes, words = normalized(r)
    exact = {"funding": [isolated_replay(b68, part) for part in parts], "unconditional_output_screen": conditional_join(b68, *pair),
             "output_anchored": aligned_join(b68, pair, axes, words, parts, "shared_and_measured", Limits().conflicts_per_query, contribution_product=False),
             "measured_product": aligned_join(b68, pair, axes, words, parts, "shared_and_measured", Limits().conflicts_per_query),
             "full_shared_original": aligned_join(b68, pair, axes, words, parts, "all_original", Limits().conflicts_per_query, contribution_product=False),
             "full_fixed_ambient": aligned_join(b68, pair, axes, words, parts, "all_ambient", Limits().conflicts_per_query, contribution_product=False)}
    require(all(v["passes"] for v in exact["funding"]) and exact["output_anchored"]["status"] == "aligned"
            and exact["measured_product"]["status"] == "no_measured_contribution_from_each_part"
            and exact["full_shared_original"]["status"] == exact["full_fixed_ambient"]["status"] == "no_aligned_interface",
            "The archived separated-carrier interface and measured attribution controls have changed")
    require(measures[1]["grade"] == "verified_new" and measures[1]["part_search"]["measured_contribution_product"]["grade"] == "exhausted",
            "The generic search does not recover the archived bound parts while withholding measured attribution")
    observed_b80 = next(row for row in measures[2]["part_search"]["primary_output_binding"]["pair_searches"] if row["status"] == "verified_new")
    b80 = Tape(base, events[:80])
    separate = audit_isolated_positive(b80, observed_b80)
    pilots = []
    for method in ("defensive", "stratified"):
        path = f"{ARTIFACTS.removesuffix('/families')}/pilot/families/{method}/root-0.json.gz"
        ledger, receipt = at(PRODUCER_CODE, path)
        hits, _ = run_family(ledger, PHASES, {})
        require(ledger["registration"]["kind"] == "timing_only_outcomes_excluded_from_inference", "A timing-only pilot entered the inference cohort")
        pilots.append({"method": method, "source": receipt, "hits": hits})
    return {"grading_authority": grading_authority(), "archive_source": source_ref, "older_J_receipt": older_ref,
            "b68_previously_found_parts": exact, "b80_direct_isolated_gate_recheck": separate,
            "calibrations": measures, "excluded_archived_timing_tapes": pilots,
            "new_physical_draws": 0}


def audit_isolated_positive(tape, comparison):
    """Recompute full native gates on the archived proper histories without projection shortcuts."""
    parts = comparison["witness"]["parts"]
    identities = [{v for age in ages for v in tape.knots[age]} for ages in parts]
    grown = [values - set(range(27)) for values in identities]
    require(not grown[0] & grown[1] and not any(grown[0].intersection(knot) and grown[1].intersection(knot) for knot in tape.before),
            "The archived proper histories share a grown distinction before the recorded closing")
    checks = []
    for ages in parts:
        roster = list(tape.base)
        names = {v for k in roster for v in k}
        steps = []
        for age in ages:
            knot, payer, third = tape.knots[age], tape.payers[age], tape.events[age - 1]["third"]
            donors = [i for i, donor in enumerate(roster) if set(payer) <= set(donor)]
            require(donors and (third not in names) == (age in tape.introduced), "An isolated actual proposal lost its exact payer or third type")
            roster.append(knot)
            names.update(knot)
            renaming = {v: j for j, v in enumerate(sorted(names))}
            gate = native_gate(tuple(tuple(renaming[v] for v in law) for law in roster))
            require(gate["passes"], "The direct isolated whole-stage computation rejects a reported archive certificate")
            steps.append({"birth": age, "knot": knot, "payer": payer, "payer_indices": donors, "native_ternary_gate": gate})
        checks.append(steps)
    return {"parts": parts, "grown_distinctions": [sorted(g) for g in grown], "originals_touched": [sorted(v - g) for g, v in zip(grown, identities, strict=True)],
            "every_actual_isolated_birth": checks}


def genealogy(document):
    """Reconstruct exact path histories including the raw clock inherited at splits or clones."""
    base = document["real_start"]
    histories = {"root": {"events": [], "raw": [], "marks": [], "mass": Fraction(1)}}

    def clone(parent, mass):
        return {"events": list(parent["events"]), "raw": list(parent["raw"]), "marks": list(parent["marks"]), "mass": mass}

    for row in document["ledger"]:
        kind = row["kind"]
        if kind == "stratify":
            parent = histories[row["path"]]
            require(row["raw_before"] == len(parent["raw"]) and row["birth"] == len(parent["events"])
                    and Fraction(*row["mass"]) == parent["mass"] and row["phase"] == PHASES[len(parent["marks"])]
                    and sum(Fraction(*c["fraction"]) for c in row["children"]) == 1,
                    "The weighted conditional fork uses a different phase, raw clock or mass")
            for child in row["children"]:
                path = child["path"]
                require(path not in histories, "A weighted conditional path repeats its lineage")
                histories[path] = clone(parent, parent["mass"] * Fraction(*child["fraction"]))
        elif kind == "resample":
            ready = {p["path"]: Fraction(*p["mass"]) for p in row["parent_masses"]}
            subtotal = sum(ready.values())
            require(row["ready_count"] == len(ready) and subtotal == Fraction(*row["ready_mass"])
                    and all(histories[k]["mass"] == mass and PHASES[len(histories[k]["marks"]) - 1] == row["after_phase"]
                            for k, mass in ready.items()), "The post-hit population changes its measured ready mass")
            for pair in row["children"]:
                child, parent, mass = pair["child"], pair["parent"], Fraction(*pair["mass"])
                require(child not in histories and parent in ready and mass == subtotal / len(row["children"])
                        and Fraction(*pair["parent_selection_probability"]) == ready[parent] / subtotal,
                        "A resampled path repeats its lineage or changes the registered inherited weight")
                histories[child] = clone(histories[parent], mass)
        elif kind == "raw":
            path = histories[row["path"]]
            raw, event = row["raw"], row["accepted_event"]
            new_mass = path["mass"] * Fraction(*row["multiplier"])
            require(raw[0] == len(path["raw"]) + 1 and raw[1] == len(path["events"]) + 1
                    and Fraction(*row["prior_mass"]) == path["mass"] and Fraction(*row["mass"]) == new_mass
                    and row["phase"] == PHASES[len(path["marks"])],
                    "The weighted recorded parent loses a raw proposal, phase, skip or weight")
            path["mass"] = new_mass
            if event is not None:
                require(raw == [event["raw_draw"], event["birth"], event["held_pair"], event["third"], event["knot"], event["verdict"], event["gate_reason"]]
                        and raw[5] == "accepted", "A weighted accepted history changes its actual raw spelling")
                path["events"].append(event)
            else:
                require(raw[5] in ("rejected", "repeat"), "An accepted weighted proposal lacks its physical receipt")
            path["raw"].append(raw)
        elif kind == "first_hit":
            path = histories[row["path"]]
            history, mark, phase = path["marks"], row["mark"], row["phase"]
            require(row["raw_clock"] == len(path["raw"]) == path["events"][-1]["raw_draw"] and mark["birth"] == len(path["events"])
                    and PHASES[len(history)] == phase and Fraction(*row["mass"]) == path["mass"],
                    "The scored weighted mark is detached from its genealogical phase or accepted raw draw")
            last = None if not history else history[-1]
            history.append(mark)
            certificate = row["certificate"]
            require(certificate["events"] == path["events"] and certificate["base"] == base
                    and [x["decision"] for x in certificate["marks"]] == history
                    and [x["phase"] for x in certificate["marks"]] == list(PHASES[:len(history)]),
                    "The reconstructed paid path and issued first-hit certificate disagree")
            if phase in ("use", "passing"):
                require(certificate["stage"] == base + [e["knot"] for e in path["events"]]
                        and certificate["raw"] == path["raw"] and certificate["raw_draws"] == row["raw_clock"]
                        and certificate["age"] == mark["birth"], "The complete passing certificate loses a recorded stage or raw clock")
            yield row, base, tuple(path["events"]), last, digest(path["raw"])


def rational(value):
    return value.numerator, value.denominator


def summarize(masses):
    passed = sum(masses.values(), Fraction())
    verified = masses["verified_new"]
    unresolved = masses["unresolved"]
    return {"all_hit_mass": rational(passed), "grade_masses": {k: rational(masses[k]) for k in STATUS},
            "weighted_novel_fraction_bounds": None if not passed else (rational(verified / passed), rational((verified + unresolved) / passed))}


def run_family(document, observed, cached):
    by_phase = defaultdict(lambda: defaultdict(Counter))
    records, checked_all_masses = [], Counter()
    counts = Counter()
    for row, base, events, last, raw_history_sha256 in genealogy(document):
        phase = row["phase"]
        mass = Fraction(*row["mass"])
        checked_all_masses[phase] += mass
        counts[phase] += 1
        if phase not in observed:
            continue
        sig = digest((base, events, row["mark"], last))
        if sig not in cached:
            cached[sig] = stage_grade(base, events, row["mark"], last)
        result = cached[sig]
        by_phase[phase]["structural_or"][result["grade"]] += mass
        for regime, measurement in result["part_search"].items():
            status = "verified_repetition" if measurement["grade"] == "exhausted" else measurement["grade"]
            by_phase[phase][regime][status] += mass
        alternative = result["equivalent_under_global_sign_and_renaming"]
        type_grade = "unresolved" if alternative is None else "verified_repetition" if alternative else "verified_new"
        by_phase[phase]["global_sign_table_sensitivity"][type_grade] += mass
        records.append({"weighted_path": row["path"], "milestone": phase, "mass": row["mass"], "exact_result": result,
                        "first_hit_event_sha256": digest(row), "raw_history_sha256": raw_history_sha256,
                        "accepted_history_sha256": digest(events)})
    for phase in PHASES:
        require(checked_all_masses[phase] == Fraction(*document["phases"][phase]["first_hit_mass"])
                and counts[phase] == document["phases"][phase]["first_hits"],
                "The offline genealogy changes the denominator saved by the weighted sampler")
    return records, by_phase


def sealed_file(revision, path):
    return check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def file_reference(revision, path):
    return {"seal": revision, "path": str(path), "sha256": sha256(sealed_file(revision, path)).hexdigest()}


def grading_authority():
    from pysat import __version__ as pysat_version

    protocol = file_reference(DESIGN, PROTOCOL)
    require(sha256((ROOT / PROTOCOL).read_bytes()).hexdigest() == protocol["sha256"], "The grading rule has changed after design freeze")
    code_names = (HERE / "parts.py", HERE / "grade.py", CODE / "novelty.py",
                  *(ROOT / f"research/GROWN-RECURSION-20261205-001R/independent/{name}.py"
                    for name in ("grown_census", "grown_controls", "grown_inputs")))
    require((CODE / "novelty.py").read_bytes() == sealed_file(PRODUCER_CODE, (CODE / "novelty.py").relative_to(ROOT)),
            "The frozen comparison of signed allowed tables has changed")
    return {"protocol": protocol, "code_hashes": {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in code_names},
            "pysat_version": pysat_version, "solvers": ["Glucose4", "Minisat22"],
            "colorings_per_pair_per_regime": Limits().models_per_pair, "solver_conflicts_per_limited_query": Limits().conflicts_per_query}


def sampler_authority():
    design_files = [f"research/{EXPERIMENT}/preregistration.md", SEEDS, f"{CODE.relative_to(ROOT)}/contract.json"]
    code_files = [f"{CODE.relative_to(ROOT)}/{name}.py" for name in ("runner", "sampler", "smc", "stages", "second", "novelty")]
    return {"design": [file_reference(DESIGN, path) for path in design_files],
            "code": [file_reference(PRODUCER_CODE, path) for path in code_files]}


def verify_family(document, method, assignment, authority):
    given = document["registration"]
    require(document["family"] == assignment["family"] and document["assignment"] == assignment and document["bias"] == method
            and document["family_seed"] == assignment["upper_seed"]
            and all(given[k] == v for k, v in authority.items()), "A family does not match the frozen seed, design or code")
    lower = document["lower"]
    attempts = lower["attempts"]
    followed = [a["record"]["seed"] for a in attempts]
    admitted = [a for a in attempts if a["qualified"] and a["fixed_historical_comparison"]["inequivalent"]]
    require(0 < len(followed) <= 8 and followed == assignment["lower_seeds"][:len(followed)], "The lower attempt order changed")
    if lower["status"] == "exhausted":
        require(len(followed) == 8 and not admitted and document["real_start"] is None and not document["ledger"],
                "An exhausted lower family contributes an upper history")
    else:
        require(lower["status"] == "enrolled" and admitted == [attempts[-1]] and lower["selected_seed"] == followed[-1]
                and lower["fixed_historical_exclusions"] == 235 and document["real_start"] == admitted[0]["record"]["thinned list"],
                "A production lineage does not start on the first registered enrolled lower roster")


def measures(buckets, phases):
    return {phase: {label: summarize(buckets[phase][label]) for label in ALL_GRADES} for phase in phases}


def weighted(release, observed, *, partial=False):
    require(len(release) == 40 and all(c in "0123456789abcdef" for c in release), "Grade only a full immutable science revision")
    ancestry(DESIGN, PRODUCER_CODE, release)
    schedule, seeds_ref = at(DESIGN, SEEDS)
    expected = {f"{ARTIFACTS}/{method}/root-{a['family']}.json.gz": (method, a)
                for method, entries in schedule["arms"].items() for a in entries}
    require(set(schedule["arms"]) == {"defensive", "stratified"}
            and all([a["family"] for a in entries] == list(range(128)) for entries in schedule["arms"].values()),
            "The issued seed bank has a different frozen family count or order")
    found = set(check_output(["git", "ls-tree", "-r", "--name-only", release, "--", ARTIFACTS], cwd=ROOT).decode().splitlines())
    require(found and found <= expected.keys(), "The authorized release includes no registered family or contains an unregistered path")
    require(partial or found == expected.keys(), "Final grading needs the complete frozen list of 128 families in both methods")
    grading = grading_authority()
    authority = sampler_authority()
    study, last_grade = {}, {}
    for path, (method, assignment) in expected.items():
        if path not in found:
            continue
        doc, ref = at(release, path)
        verify_family(doc, method, assignment, authority)
        records, by_phase = run_family(doc, observed, last_grade)
        arm = study.setdefault(method, {"families": [], "pooled": defaultdict(lambda: defaultdict(Counter))})
        arm["families"].append({"family": assignment["family"], "reference": ref, "lower": doc["lower"]["status"],
                                "weighted_hits": records, "milestones": measures(by_phase, observed)})
        for phase, rows in by_phase.items():
            for label, counters in rows.items():
                arm["pooled"][phase][label].update(counters)
    return {"science_seal": release, "frozen_seed_schedule": seeds_ref, "producer_registration": authority, "grading_authority": grading,
            "cohort_complete": found == expected.keys(), "graded_family_count": len(found), "registered_family_count": len(expected),
            "passed_phases_with_grades": observed, "different_accepted_histories_scored": len(last_grade),
            "weighted_study": {method: {"families": arm["families"], "classification_bounds": measures(arm["pooled"], observed)}
                               for method, arm in study.items()}, "new_physical_draws": 0}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--calibrate", action="store_true")
    mode.add_argument("--science-seal")
    p.add_argument("--milestones", nargs="+", choices=PHASES, default=PASSES)
    p.add_argument("--partial", action="store_true", help="Do not issue a final report for an incomplete sealed cohort")
    opts = p.parse_args()
    started = perf_counter()
    if opts.calibrate:
        result = calibration()
        name = "calibration.json.gz"
        short = [{"birth": r["birth"], "grade": r["grade"], "regimes": {a: (v["grade"], v["submitted_colorings"]) for a, v in r["part_search"].items()}}
                 for r in result["calibrations"]]
    else:
        result = weighted(opts.science_seal, tuple(opts.milestones), partial=opts.partial)
        name = f"partial_grades_{opts.science_seal[:12]}.json.gz" if opts.partial else "weighted_grades.json.gz"
        short = {k: v["classification_bounds"] for k, v in result["weighted_study"].items()}
    wall = perf_counter() - started
    print(json.dumps({"receipt": remember(HERE, name, result, {"elapsed_s": wall}), "seconds": wall, "summary": short}, separators=(",", ":")))
