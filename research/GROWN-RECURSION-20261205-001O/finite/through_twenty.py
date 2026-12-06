"""Compact twenty-rung replay of the sole preselected alternating rule."""

from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
import resource
from time import perf_counter

import replay


HERE, ROOT = replay.HERE, replay.ROOT
EARLIER_SEAL = "ff266428346e0ea60695aa052bc02deb2f7c0e46"
EARLIER_RESULT = HERE.relative_to(ROOT) / "result.json.gz"
EARLIER_SHA = "7b6c4a5056977948caa0e269fd9415aa945da947dc5493169ad5e90e0cb5be79"
RULE = (4, 44)
BOUND = 20


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def bound_inputs():
    earlier, reference = replay.archive(EARLIER_SEAL, EARLIER_RESULT)
    replay.require(reference["sha256"] == EARLIER_SHA and earlier["new_draws"] == 0 and len(earlier["rules"]) == 9,
                   "The nine-rule receipt differs")
    code, replay_ref = replay.frozen(EARLIER_SEAL, Path(replay.__file__).resolve().relative_to(ROOT))
    replay.require(code == Path(replay.__file__).read_bytes() and sha256(code).hexdigest() == earlier["code_sha256"],
                   "The inherited finite reader differs from the sealed implementation")
    first = earlier["rules"][0]
    replay.require(tuple(first["partners_in_order"]) == RULE and first["all_four_and_enrolled"]
                   and first["ending_birth"] == 74 and len(first["frozen_paid_roles"]) == 35,
                   "The extended rule must be the first sealed four-rung rule")
    return earlier["source"], first, {"nine_rule_receipt": reference, "replay_implementation": replay_ref, "design": replay.check_plan()}


def one(rows):
    if not rows:
        return None
    original, witness = next(iter(rows.items()))
    return {"original": original, "witness": witness}


def signed_receipt(reading):
    """Preserve exact original-set digests and recoverable full-state exemplars."""
    output = {"axes": reading["axes"], "newly_lost": reading["newly_lost"],
              "strict_all_mates_pass": reading["strict_all_mates_pass"],
              "canonical": reading["canonical"], "complete_expansion_sha256": digest(reading["signed"]), "signs": {}}
    for word, row in reading["signed"].items():
        siblings = row["intact_siblings"]
        entry = {"source_word": row["source_word"], "checks": row["checks"],
                 "siblings": {"count": siblings["cohort"], "original_set_sha256": digest(sorted(x["original_input"] for x in siblings["rows"])),
                              "example": next(iter(siblings["rows"]), None)},
                 "restorations": {}, "mates": {}}
        for role, cut in row["restorations"].items():
            entry["restorations"][role] = {"count": cut["count"], "earlier": cut["expected_source_word"], "only_aligned": cut["only_aligned"],
                                            "bypass": cut["bypass"], "original_set_sha256": digest(sorted(cut["originals"])),
                                            "example": one(cut["originals"])}
        for role, mat in row["fixed_mates"].items():
            proof = mat.get("proof", {})
            states = proof.get("rows", {}) if mat["kind"] == "keep_new_holder" else proof
            entry["mates"][role] = {"kind": mat["kind"], "count": mat["count"], "pre_same_new_count": mat.get("pre_same_holder_count"),
                                    "full_proof_sha256": digest(proof), "example": one(states)}
        output["signs"][word] = entry
    return output


def exact_paid_projection(branch):
    """Verify the lift for every allowed real state by the existing private truth tables."""
    result = {}
    for role, arm in branch.arms.items():
        raw = replay.m.without(branch.stage, branch.cuts[role])
        projection = replay.third.transfer.layout_proof(arm, branch.stage, raw)
        replay.require(projection["full_projection_exact"], "A chronological paid arm changed a real-state projection")
        result[role] = {"stage_sha256": replay.sat.stamp(arm.stage), "projection_sha256": digest(projection),
                        "private_bits": projection["private_bits"], "unwritten_real_names": projection["unwritten_real_names"]}
    return result


def compact_preparation(source):
    prep = source["preparation"]
    return {"birth": source["source_birth"], "new_roles": source["new_roles"], "selection": prep.get("selection"),
            "eligible_anchors": prep["eligible_count"], "attempts": prep["attempts"],
            "projection_sha256": {role: digest(row) for role, row in prep.get("projection", {}).items()},
            "new_paid_stage_sha256": source.get("stage_sha256_by_new_role")}


def extend(origin, first, cap):
    state = replay.RuleHistory(origin)
    result, failure = [], None
    for rung in range(1, cap + 1):
        started = perf_counter()
        u, v = state.axes[replay.SLOT], replay.engine.source.width(state.stage)
        partner = RULE[(rung - 1) % 2]
        intro, close = tuple(sorted((1, u, v))), tuple(sorted((partner, u, v)))
        row = {"rung": rung, "retiring": u, "incoming": v, "partner": partner, "introduction": state.append(intro, (1, u))}
        result.append(row)
        if not row["introduction"]["passes"]:
            failure = replay.failure_at(row["introduction"], "introduction")
            break
        before = state.stage
        row["closing"] = state.append(close, (u, v))
        if not row["closing"]["passes"]:
            failure = replay.failure_at(row["closing"], "closing")
            break
        target = replay.m.replace(state.axes, replay.SLOT, v)
        expected = ("0100", "1011") if rung % 2 else ("0000", "1111")
        measured = state.verify_after(before, target, expected)
        if not measured["passes"]:
            failure = {"at": "signed_or_fixed_original" if measured["exact_reading"] else "reading",
                       "birth": state.age, "specified_payer": (u, v), "knot": close, "reading": measured}
            break
        row["reading"] = signed_receipt(measured)
        row["paid_projections"] = exact_paid_projection(state)
        prep = state.prepare(target, expected, measured["signed"], close, (u, v))
        row["new_source_fork"] = compact_preparation(prep)
        if not prep["preparation"]["passes"]:
            failure = replay.preparation_failure(prep)
            break
        row.update(seconds=perf_counter() - started, enrolled_roles=len(state.arms), end_stage_sha256=replay.sat.stamp(state.stage))
        if rung <= 4:
            prior = first["steps"][rung - 1]
            replay.require(row["reading"]["complete_expansion_sha256"] == digest(prior["reading"]["signed"])
                           and replay.json_value(row["new_source_fork"]["selection"]) == prior["new_source_fork"]["preparation"]["selection"]
                           and all(row["closing"]["checks"][role]["passes"] == verify["passes"]
                                   for role, verify in prior["closing"]["checks"].items()),
                           "The compact entry point differs from its independently sealed four-rung boundary")
        if rung == 4:
            replay.require(replay.json_value(state.export(origin["references"])) == first["end_origin"],
                           "The complete paid endpoints do not agree at birth 74")
        print(json.dumps({"rung": rung, "birth": state.age, "paid_roles": len(state.arms),
                          "anchor": row["new_source_fork"]["selection"]["anchors"], "seconds": row["seconds"]}), flush=True)
    return result, state.export(origin["references"]), failure


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("pilot", "finite"))
    args = cli.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024 ** 3, 3 * 1024 ** 3))
    started = perf_counter()
    origin, first, authority = bound_inputs()
    maximum = 4 if args.mode == "pilot" else BOUND
    out = HERE / "twenty.json.gz"
    replay.require(args.mode == "pilot" or not out.exists(), "A complete twenty-rung output already exists")
    implementation = sha256(Path(__file__).read_bytes()).hexdigest()
    if args.mode == "finite":
        timing = json.loads((HERE / "twenty_pilot.json").read_text())
        replay.require(timing["implementation_sha256"] == implementation and timing["completed_and_enrolled"] == 4,
                       "The exact compact implementation needs its own pilot")
        replay.require(timing["projected_twenty_rung_seconds"] < 3600, "The direct twenty-rung check exceeds the declared experiment budget")
    steps, end_origin, failure = extend(origin, first, maximum)
    timed = [row for row in steps if "seconds" in row]
    summary = {"partners": RULE, "bound": maximum, "completed_and_enrolled": len(timed), "first_failure": failure,
               "ending_birth": end_origin["birth"], "ending_paid_roles": len(end_origin["layouts"]),
               "strict_all_mates_pass": all(row["reading"]["strict_all_mates_pass"] for row in timed),
               "ending_stage_sha256": end_origin["stage_sha256"], "checked_paid_real_writes": sum(
                   len(row[key]["checks"]) for row in steps for key in ("introduction", "closing") if key in row),
               "elapsed_seconds": perf_counter() - started, "new_draws": 0, "additional_rules": 0,
               "implementation_sha256": implementation}
    if args.mode == "pilot":
        replay.require(len(timed) == 4 and failure is None, "The compact four-rung pilot must pass before the authorized extension")
        worst = max(row["seconds"] for row in timed)
        estimated_maximum = worst * (23 + 3 * BOUND) / 23 * (69 / 49) ** 3 * BOUND
        summary["worst_pilot_rung_seconds"] = worst
        summary["projected_twenty_rung_seconds"] = estimated_maximum
    else:
        record = {"authority": authority, "summary": summary, "source": origin, "steps": steps, "end_origin": end_origin}
        checksum = replay.persist(out, record, exclusive=True)
        summary.update(path=out.relative_to(ROOT).as_posix(), sha256=checksum)
    target = HERE / ("twenty_pilot.json" if args.mode == "pilot" else "twenty_summary.json")
    target.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
