"""Check saved draws, refusal words, every accepted prefix, and the holder-30 census."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Cadical195

from replay_core import (ANCHOR, FULL_INPUT_MASK, HERE, HOLDER, HORIZON, INPUTS, RAW_OFFSET, ROOT, SCOPE, SEED,
                         admitted, atomic_record, clauses, exact, git, git_bytes, holder_boundary, independent_raw,
                         names, original_report, prefix_gates, ref, require, restore_archived,
                         signed_twins, validate_end)
from transfer_core import two_copy


FAMILY = f"{SCOPE}-E001_determination_and_use"
STREAM = ROOT / "artifacts" / SCOPE / FAMILY / "stream"
MILESTONE = STREAM / "determination.json"
TERMINAL = STREAM / "terminal.json"


def read_design(record, seal):
    design = record["design"]
    design_seal = design["commit"]
    git("merge-base", "--is-ancestor", design_seal, seal)
    declaration = ROOT / "research" / SCOPE / "preregistration.md"
    contract = ROOT / "experiments" / SCOPE / FAMILY / "contract.json"
    for expected, item in [(declaration, design["preregistration"]), (contract, design["contract"])]:
        require(ROOT / item["file"] == expected, "The frozen design points to a different declaration or contract")
        blob = git_bytes(expected, design_seal, item["sha256"], check_worktree=False)
        if expected == contract:
            require(json.loads(blob)["status"] == "Frozen", "The recorded execution sources need a frozen contract")
    return design_seal


def every_recorded_read(base, births, start, rows):
    """Check exact open/determined masks with a locally mirrored solver and replay the full pairs."""
    stop = len(births)
    require([row["birth"] for row in rows] == list(range(start, stop + 1)), "A saved accepted-birth read is missing or transposed")
    stage = list(base + births[:start])
    width = max(names(base + births)) + 1
    _, right = two_copy(base + births, INPUTS, HOLDER)
    mirrored = tuple(tuple(right[x] for x in law) for law in stage)
    formula = list(clauses(tuple(stage) + mirrored)) + [(-HOLDER - 1,), (right[HOLDER] + 1,)]
    counts = {"stage_reads": len(rows), "stored_opposing_pairs": 0, "stored_single_sign_models": 0, "stored_determination_proofs": 0}
    with Cadical195(bootstrap_with=formula) as solver:
        for row in rows:
            age = row["birth"]
            if age > start:
                law = births[age - 1]
                stage.append(law)
                for term in clauses((law, tuple(right[x] for x in law))):
                    solver.add_clause(term)
            current_width = max(names(stage)) + 1
            require(current_width <= width and row["width"] == current_width and row["stage_sha256"] == exact.stamp(stage),
                    f"The recorded width or stage identity at birth {age} differs")
            determined = not solver.solve()
            require(row["determined"] is determined and (row["twin_states_hex"] is None) is determined,
                    f"The independent shared-original SAT result differs at {age}")
            if not determined:
                saved = row["twin_states_hex"]
                signed_twins(saved, stage, HOLDER)
                require(tuple((int(state,16) >> HOLDER) & 1 for state in saved) == (0,1),
                        f"The stored opposing pair at {age} uses reverse or identical holder signs")
                counts["stored_opposing_pairs"] += 1
            saved_proof = row["unsat_proof"]
            if saved_proof is not None:
                require(determined and counts["stored_determination_proofs"] == 0 and row["determined"] and
                        exact.stamp(saved_proof["additions"]) == saved_proof["additions_sha256"], "The proof is attached to a nonterminal or wrong signed formula")
                counts["stored_determination_proofs"] += 1
            require(len(row["single_states_hex"]) == 2, f"An independently feasible holder sign lacks a recorded model at {age}")
            for sign, value in enumerate(row["single_states_hex"]):
                state = int(value,16)
                require(0 <= state < 1 << current_width and (state >> HOLDER) & 1 == sign and all(admitted(state, law) for law in stage),
                        f"An individual saved state does not satisfy sign {sign} and all laws at {age}")
                counts["stored_single_sign_models"] += 1
    return counts


def audit_phase(stream, base, births, record, seal):
    start, end = record["phase_start"], record["terminal_birth"]
    rng = record["rng_and_gate"]
    require(start == len(stream.roster) - len(base) and end == record["current_accepted_birth"] == len(births)
            and record["additional_accepted_births"] == end - ANCHOR and ANCHOR <= start < end <= ANCHOR + HORIZON
            and record["seed"] == rng["seed"] == SEED and record["holder"] == HOLDER and record["originals"] == list(INPUTS)
            and record["starting_accepted_birth"] == ANCHOR and record["cap"] == ANCHOR + HORIZON,
            "The saved phase uses a distinct lower layer, scoring window, holder or seed")
    trace = ref(record["phase_trace"], seal)
    raw_refused = ref(record["phase_refusals"], seal)
    require(raw_refused["raw_source"] == record["phase_trace"] and trace["rng_started_after_birth"] == 0 and trace["seed"] == SEED,
            "The refusal record or raw seed origin differs")
    trace["refusals"] = raw_refused["records"]
    offset = trace["raw_offset"]
    replay = independent_raw(stream, births[start:end], trace, start, offset)
    require(tuple(stream.roster) == base + births and exact.stamp(stream.roster) == record["stage_sha256"] == rng["stage_sha256"]
            and rng["accepted_through"] == end and rng["last_raw_draw"] == offset + len(trace["rows"])
            and exact.stamp(stream.rng.getstate()) == rng["rng_state_sha256"] == exact.stamp(rng["rng_state"])
            and exact.stamp(rng["gate_state"]) == rng["gate_state_sha256"] and trace["counts"] == record["phase_counts"],
            "The actual terminal seed, accepted stage or stored gate state digest differs")
    stored = ref(record["phase_readings"], seal)
    require((stored["holder"], stored["originals"]) == (HOLDER, list(INPUTS)), "The reading claims to hold different original names fixed")
    reads = every_recorded_read(base, births, start, stored["rows"])
    return {"absolute_phase": [start, end], "raw_offset": offset, "last_raw_draw": rng["last_raw_draw"],
            "proposal_rng_sha256": rng["rng_state_sha256"], "gate_state_bytes_match_digest": True,
            "raw_replay": replay, "exact_stored_stage_read_replay": reads}, trace["rows"]


def verify_residual(record, seal, stage, report):
    stored = ref(record["residual"], seal)
    end_masks = {row[0]: row[-1] for row in report["exact_first_sign_loss_ledger"]["rows"]}
    actual = [word for word, mask in end_masks.items() if mask == 3]
    words = [r["word"] for r in stored["rows"]]
    require(words == actual and words == sorted(set(words)) and stored["count"] == len(words)
            and stored["width"] == max(names(stage)) + 1 and stored["holder"] == HOLDER
            and stored["stage_sha256"] == exact.stamp(stage) and stored["rows_sha256"] == exact.stamp(stored["rows"]),
            "The direct small projection contradicts the recorded exhaustive open-word block")
    pairs = [[w, w ^ FULL_INPUT_MASK] for w in words if w < w ^ FULL_INPUT_MASK]
    require(stored["complement_pairs"] == pairs and stored["complement_pair_count"] == len(pairs)
            and len(pairs)*2 == len(words), "Not every open input has its complement")
    for row in stored["rows"]:
        a, b = (int(e,16) for e in row["twin_states_hex"])
        signed_twins((a,b), stage, HOLDER)
        require(a & FULL_INPUT_MASK == row["word"] and (a >> HOLDER) & 1 == 0 and (b >> HOLDER) & 1 == 1,
                "A direct terminal opposing pair pins a different original input or holder orientation")
    return {"exact_saved_open_word_identities_and_signed_pairs": len(words), "complement_pairs": len(pairs),
            "input_word_sha256": exact.stamp(words)}


def compare_supplied_census(path, source_sha, stage, report):
    blob = path.read_bytes()
    producer = json.loads(blob)
    require(producer["source"]["sha256"] == source_sha and producer["stage_sha256"] == exact.stamp(stage)
            and producer["stage_knots"] == len(stage) and producer["holder"] == HOLDER,
            "The separate endpoint word census comes from a different sealed stage")
    rows = report["exact_first_sign_loss_ledger"]["rows"]
    recorded = producer["rows"]
    require([(r["original_input"], r["mask"]) for r in recorded] == [(r[0],r[-1]) for r in rows],
            "At least one of the full endpoint labels has a different pair of available signs")
    solo = {r["word"]: r["solo_full_pair_hex"] is not None for r in report["terminal_solo_or_joint"]["terminal_open_word_classifications"]}
    status = {0: "absent", 1: "fixed0", 2: "fixed1", 3: "ambiguous"}
    expected_cohorts = {status[a]: {label: [] for label in status.values()} for a in (1,2,3)}
    for raw, a, _, _, b in rows:
        expected_cohorts[status[a]][status[b]].append(raw)
    require(producer["cohorts_from_198"] == expected_cohorts and producer["surviving_ambiguous"] == {
            "solo": [w for w,s in solo.items() if s], "joint_only": [w for w,s in solo.items() if not s]},
            "The grouped publisher row labels do not reproduce the exact independent classification")
    width = max(names(stage)) + 1
    signed_count = 0
    for row in recorded:
        raw, mask = row["original_input"], row["mask"]
        require(row.get("can_flip_alone") is solo.get(raw) and len(row["states_by_sign_hex"]) == 2,
                "The exact solo-change label or shape differs from the terminal row")
        for bit, encoded in enumerate(row["states_by_sign_hex"]):
            require((encoded is not None) == bool(mask & (1 << bit)), "An available sign lacks its full state")
            if encoded is None:
                continue
            state = int(encoded,16)
            require(0 <= state < 1 << width and state & FULL_INPUT_MASK == raw and (state >> HOLDER) & 1 == bit
                    and all(admitted(state, law) for law in stage), "A supplied complete row model fails its claimed original choice, output or raw law")
            signed_count += 1
    require(signed_count == producer["signed_original_outputs"], "The separate terminal census miscounts its exact signed witnesses")
    return {"source":str(path.relative_to(ROOT)), "sha256":sha256(blob).hexdigest(), "input_identities_cross_checked":len(rows),
            "signed_full_models_checked":signed_count, "open_input_solo_vs_joint_checks":len(solo)}


def run(kind, seal, expected_sha, census_path=None):
    primary = MILESTONE if kind == "milestone" else TERMINAL
    record = json.loads(git_bytes(primary, seal, expected_sha))
    design_seal = read_design(record, seal)
    stream, base, prefix, restored = restore_archived()
    births = exact.raw_knots(record["births"])
    require(births[:ANCHOR] == prefix and exact.raw_knots(record["base"]) == base, "The new full roster is from another archived branch")
    phases, all_trace = [], []
    if record["phase"] == "phase2":
        first_seal = record["determination_seal"]
        git("merge-base", "--is-ancestor", first_seal, seal)
        first = ref(record["prior_record"], first_seal)
        first_births = exact.raw_knots(first["births"])
        require(record["prior_record"]["file"] == str(MILESTONE.relative_to(ROOT)) and read_design(first, first_seal) == design_seal
                and births[:len(first_births)] == first_births and exact.raw_knots(first["base"]) == base
                and len(first_births) == first["determined_at"] == record["determined_at"] and first["use"] is None,
                "The second phase does not restart exactly at its previously sealed determination")
        checked, rows = audit_phase(stream, base, first_births, first, first_seal)
        phases.append(checked)
        all_trace.extend(rows)
    checked, rows = audit_phase(stream, base, births, record, seal)
    phases.append(checked)
    all_trace.extend(rows)
    complete_counts = Counter(restored["archived_raw_counts"])
    for phase in phases:
        complete_counts.update(phase["raw_replay"]["draw_and_disposition_counts"])
    require([r[0] for r in all_trace] == list(range(RAW_OFFSET + 1, RAW_OFFSET + len(all_trace) + 1))
            and record["complete_seed_counts"] == dict(complete_counts) and record["complete_seed_counts"]["raw_offers"] == RAW_OFFSET + len(all_trace)
            and record["complete_seed_counts"]["accepted_births"] == len(births), "A raw position was skipped or counted twice")
    suffix = births[ANCHOR:]
    clock = holder_boundary(base, prefix, suffix)
    if kind == "milestone":
        require(record["reason"] == "first_global_determination" and record["determined_at"] == clock["determining_birth"] == len(births)
                and record["use"] is clock["first_post_determination_use"] is None, "The marker is not the first determination")
    else:
        validate_end(clock, suffix, record["determined_at"], record["use"])
    require(exact.stamp(record["determining_knot"]) == exact.stamp(clock.get("determining_knot"))
            and exact.stamp(record["use_knot"]) == exact.stamp(clock.get("using_knot")), "The saved holder timing identifies a different actual offer")
    incidences = [{"birth":r[1], "raw_draw":r[0], "held_pair":r[2], "third":r[3], "knot":r[4], "gate_reason":r[6],
                   "strictly_after_determination":record["determined_at"] is not None and r[1] > record["determined_at"]}
                  for r in all_trace if r[5] == "accepted" and HOLDER in r[4]]
    require(incidences == record["holder_incidences"], "The sealed stream omits or misclassifies a true holder incidence")
    census = original_report(base, prefix, suffix, clock)
    census_match = compare_supplied_census(census_path, expected_sha, base + births, census) if census_path is not None else None
    unresolved = verify_residual(record, seal, base + births, census) if "residual" in record else None
    gates = prefix_gates(base + prefix, suffix, ANCHOR)
    receipt = {"source": str(primary.relative_to(ROOT)), "source_sha256": expected_sha, "source_seal": seal, "design_seal": design_seal,
               "placement_at_198": restored, "stopped_at": len(births), "reason": record["reason"], "raw_phases": phases,
               "actual_clock": clock, "holder_incidences": incidences, "independent_accepted_prefix_gates": gates,
               "original_word_census": census, "terminal_open_projection_saved_certificates": unresolved,
               "separate_terminal_word_census_cross_check": census_match}
    atomic_record(HERE / f"{kind}_receipt.json", receipt)
    print(json.dumps({"stopped_at": len(births), "clock": clock, "accepted_holder_incidences": len(incidences),
                      "end_domains": census["feasible_at_198_and_endpoint"], "end_open": census["open_at_endpoint"],
                      "cohort_transitions": census["cohort_transitions"], "solo_or_joint": census["terminal_solo_or_joint"]["counts"],
                      "earlier_named_words": census["earlier_named_words"]}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("milestone", "terminal"))
    parser.add_argument("--seal", required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--census", type=Path)
    opt = parser.parse_args()
    run(opt.kind, opt.seal, opt.sha256, opt.census.resolve() if opt.census is not None else None)
