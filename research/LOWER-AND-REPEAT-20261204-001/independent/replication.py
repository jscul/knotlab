"""Independently validate the sealed new-layer choice and its exact archived offer stream."""

from collections import Counter
import gzip
from hashlib import sha256
import json
import subprocess

from pysat.solvers import Cadical195

from lower import HERE, INPUTS, ROOT, admitted, atomic_record, clauses, exact, names, pins, require
from transfer_core import exact_selected_pair, first_scheduled_candidate


# These modules are loaded by lower's archived-source import, before any scored replay.
from selection_audit import match_trace_row, prefix_gates
from stream import Stream, restore_draws


SCOPE = HERE.parent.name
FAMILY = SCOPE + "-E001_two_tests"
ARTIFACT = ROOT / "artifacts" / SCOPE / FAMILY
DESIGN = "31889e8a619d14081424a01756a69ed834e4c408"
SETUP_SEAL = "e0b0119c9640ee13c6216be3ec5e1f49cc4a8329"
SETUP_SHA = "b40710839ed5e643cd654b56659d1f2e5445a76df57dd7c8624ad05d50c0e286"
RAW_LAYER = ROOT / "research/PAIR-GROW-20261203-001/out/h2_P6_r0_pair_s_k0_R20_11.json"
RAW_LAYER_SHA = "a7cdb2721704fdd54cb45cc4324ea4f837ae9b9e9f08370de29b15afdcf72a00"
BASE_SEED = 202612040900000
CHECKPOINTS = (150, 300, 450, 600)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def git_bytes(path, revision, expected=None, check_worktree=True):
    blob = git("show", f"{revision}:{path.relative_to(ROOT)}")
    require((expected is None or sha256(blob).hexdigest() == expected) and (not check_worktree or blob == path.read_bytes()),
            f"The archived byte seal differs for {path}")
    return blob


def ref(doc, revision):
    path = ROOT / doc["file"]
    blob = git_bytes(path, revision, doc["sha256"])
    return json.loads(gzip.decompress(blob) if path.suffix == ".gz" else blob)


def independent_raw(stream, suffix, offered, start, offset):
    held = set(stream.written)
    known = set(names(stream.roster))
    raw = offered["rows"]
    require((offered["raw_offset"], offered["last_preceding_accepted_birth"]) == (offset, start)
            and offered["raw_sha256_compact_json"] == exact.stamp(raw), "The raw draw ledger starts at a different accepted byte position")
    receipts = {row["raw_draw"]: row for row in offered["refusals"]}
    require(len(receipts) == len(offered["refusals"]), "At least one original proposal has duplicate refusal certificates")
    total, checked = Counter(), set()
    unusual = []
    cap = max(max(max(known), max(max(k) for k in suffix)), max(max(row[4]) for row in raw)) + 2
    with Cadical195(bootstrap_with=list(clauses(stream.roster))) as solver:
        for i, offer, verdict, accepted in restore_draws(stream, suffix, len(raw)):
            absolute = start + accepted + (verdict != "accepted")
            number = i + offset
            row = raw[i - 1]
            match_trace_row(number, absolute, offer, verdict, row)
            total[verdict] += 1
            if verdict == "repeat":
                require(row[-1] is None and number not in receipts, "A repeated raw offer was counted as a scientific gate decision")
                continue
            total[verdict + "_" + row[-1]] += 1
            if verdict == "accepted":
                held.add(offer.knot)
                known.update(offer.knot)
                for term in clauses((offer.knot,)):
                    solver.add_clause(term)
                continue
            failed = receipts[number]
            require((failed["next_birth"], tuple(failed["offer"]), failed["gate_reason"]) == (absolute, offer.knot, row[-1]),
                    "A saved required-word refusal attaches to a different proposal")
            exposed = tuple(failed["missing_triple"])
            word = failed["missing_word"]
            signed = pins(exposed, word)
            required = exact.NAE3 if exposed in held | {offer.knot} else exact.ALL3
            require(word in required and set(exposed) <= known | set(offer.knot) and tuple(failed["sat_assumptions"]) == signed,
                    "The rejection does not name a required post-offer word with the correct literals")
            # During the first query a possible new name is unbound in the preceding roster.
            guard = cap + i
            for clause in clauses((offer.knot,)):
                solver.add_clause((-guard, *clause))
            require(solver.solve(assumptions=signed) and not solver.solve(assumptions=(guard,) + signed),
                    "A claimed missing word was impossible already or survives the rejected law")
            solver.add_clause((-guard,))
            checked.add(number)
            if len(unusual) < 3:
                unusual.append({"draw": number, "next_birth": absolute, "offer": offer.knot, "missing_word": word, "affected_triple": exposed})
    counts = {"raw_offers": len(raw), "repeat_offers": total["repeat"], "accepted_births": total["accepted"], "rejected_offers": total["rejected"]}
    for suffix_name in ("accepted_fresh", "accepted_word_scan", "rejected_three_held_laws", "rejected_word_scan"):
        counts[suffix_name] = total[suffix_name]
    require(checked == receipts.keys() and counts == offered["counts"], "One or more rejected proposals were not independently modeled")
    return {"draw_and_disposition_counts": counts, "all_refusal_words_queried_before_and_after": len(checked), "examples": unusual}


def chosen_source(record):
    origin = ref(record["origin"], SETUP_SEAL)
    raw = json.loads(git_bytes(RAW_LAYER, SETUP_SEAL, RAW_LAYER_SHA))
    selected = raw["rows"][1]
    base = exact.raw_knots(selected["thinned list"])
    labels = ref(origin["isomorphism_catalogue"], SETUP_SEAL)["classes"]
    first_shape = labels.index(["out/h2_P6_r0_pair_s_k0_R20_1.json#0"])
    new_shape = labels.index(["out/h2_P6_r0_pair_s_k0_R20_11.json#1"])
    require(selected["run"] == origin["archive_run"] == 1 and selected["finished"] and origin["generator_seed"] == 11
            and len(base) == selected["thinned"]["knots needed at the top"] == 33 and selected["thinned"]["strict"] and selected["thinned"]["gate"]
            and INPUTS == names(base) and (first_shape,new_shape) == (105,109)
            and base == exact.raw_knots(origin["selected_base"]) == exact.raw_knots(record["base"]) and exact.stamp(base) == origin["base_sha256"],
            "The independent lower layer does not match archive row 1 and its distinct isomorphism class")
    return base, {"source_sha256": RAW_LAYER_SHA, "stream_seed": 11, "zero_based_archive_row": 1, "strict_lower_knots": len(base),
                  "earlier_isomorphism_class": first_shape, "independent_isomorphism_class": new_shape, "base_sha256": exact.stamp(base)}


def setup():
    git("merge-base", "--is-ancestor", DESIGN, SETUP_SEAL)
    record = json.loads(git_bytes(ARTIFACT / "replication/setup.json", SETUP_SEAL, SETUP_SHA))
    require(record["frozen_design"] == DESIGN and record["outcome"] == "selected", "The sealed choice is not in the frozen workstream")
    base, origin = chosen_source(record)
    trace = ref(record["raw_traces"], SETUP_SEAL)
    candidate = record["selected"]
    require(record["seeds_examined"] == len(trace["histories"]) == len(record["rankings"]) == candidate["history_index"] + 1,
            "The ranked setup skips a seed or looks beyond its first selected history")
    evidence, assessed, winning_stream = [], [], None
    for index, (logs, ranks) in enumerate(zip(trace["histories"], record["rankings"], strict=True)):
        seed = BASE_SEED + index
        require((logs["seed"], ranks["seed"], logs["history_index"], ranks["history_index"], logs["rng_started_after_birth"])
                == (seed, seed, index, index, 0), "The frozen seed sequence or initial raw origin differs")
        stages = exact.raw_knots([row[4] for row in logs["rows"] if row[5] == "accepted"])
        ages = [n for n in CHECKPOINTS if n <= len(stages)]
        require([r["birth"] for r in ranks["ranked_checkpoints"]] == ages and (len(stages) == (candidate["birth"] if index == candidate["history_index"] else 600)),
                "The setup omits a checkpoint or adds a later actual birth after picking the target")
        stream = Stream(base, seed)
        raw = independent_raw(stream, stages, logs, 0, 0)
        gates = prefix_gates(base, stages, 0)
        for age, claimed in zip(ages, ranks["ranked_checkpoints"], strict=True):
            stage = base + stages[:age]
            found = first_scheduled_candidate(stage, INPUTS)
            require(exact.stamp(stage) == claimed["stage_sha256"] and found["source_feasible_originals"] == claimed["first_feasible_representatives"]
                    and list(found["grown_holders_in_order"]) == claimed["holders"]
                    and found["count_before_inclusive"]["eligible_order_positions_visited"] == claimed["ranked_keys_checked"],
                    "The independent checkpoint rank or explicit 64-word ordering differs")
            won = found["chosen"]
            require((won is not None) == (index == candidate["history_index"] and age == candidate["birth"]),
                    "An earlier scheduled prefix has an eligible choice or the sealed chosen prefix lacks one")
            if won:
                require((won["holder"], list(won["original_words"])) == (candidate["holder"], candidate["targets"])
                        == (claimed["selected"]["holder"], claimed["selected"]["words"]), "The exact holder or target word differs from the sealed first eligible key")
                for value in claimed["selected"]["signed"]:
                    for bit, state in enumerate(value["signed_states"]):
                        raw_state = int(state, 16)
                        require((raw_state >> candidate["holder"]) & 1 == bit and raw_state & ((1 << len(INPUTS)) - 1) == value["original_word"]
                                and all(admitted(raw_state, law) for law in stage), "A supplied signed selected-stage witness is invalid")
                winning_stream = stream
            assessed.append({"seed_index": index, "birth": age, "eligibility": found, "stage_sha256": exact.stamp(stage)})
        evidence.append({"seed_index": index, "accepted_prefixes": gates, "draw_replay": raw})
    require(len(assessed) == record["actual_ranked_checkpoints"] and sum(r["draw_replay"]["draw_and_disposition_counts"]["raw_offers"] for r in evidence)
            == record["raw_draws_across_setup_streams"] and winning_stream is not None, "A separate setup history was counted, omitted or never sealed")
    version, numbers, cache = winning_stream.rng.getstate()
    observed_rng = [version, list(numbers), cache]
    require(observed_rng == candidate["rng_state"] and exact.stamp(observed_rng) == candidate["rng_state_sha256"]
            and exact.stamp(candidate["gate_state"]) == candidate["gate_state_sha256"], "The raw proposal RNG or recorded packed gate state digest differs")
    selected_stage = base + exact.raw_knots(record["births"])
    require(selected_stage == tuple(winning_stream.roster) and exact.stamp(selected_stage) == record["stage_sha256"],
            "The same exact raw selection stopped at a different ordered roster")
    return {"setup_sha256": SETUP_SHA, "setup_seal": SETUP_SEAL, "independent_origin": origin, "expected_next_raw_draw": candidate["last_raw_draw"] + 1,
            "complete_raw_setup_replay": evidence, "all_observed_scheduled_checkpoints": assessed,
            "sealed_raw_rng_verified": True, "packed_gate_state_metadata_hash_verified": True}, record, base, winning_stream


if __name__ == "__main__":
    receipt, _, _, _ = setup()
    destination = HERE / "replication_setup.json"
    atomic_record(destination, receipt)
    print(destination)
