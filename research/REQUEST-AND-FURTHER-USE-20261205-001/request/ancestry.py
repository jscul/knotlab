"""Replay the fixed B375 ancestry on sealed B376 tapes using the actual payer."""

import argparse
from contextlib import ExitStack
import gzip
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"{TICKET}-E001_two_tests"
PARENT_SEAL = "26ae6d9941b86ff7fbf46e8e8e016c25e1862bd6"
TAPE_SEALS = {
    "f943ec3b6ad9896a8f10a4f09d3724166ce2ea9d": (0,),
    "1bf063ebf602413cba3251bb4f72175bc6d577b6": tuple(range(8)),
}
START, M, K, J = 51, 22, 30, 16
R, R_SIGNS = (0, 3, 32, 15), ("0010", "1101")
Q, Q_SIGNS = (0, 3, 8, 15), ("0000", "1111")
CASES = {
    0: {(60, (0, 3, 38, 15))},
    2: {(55, (35, 3, 32, 15)), (101, (0, 3, 32, 46))},
    4: {(87, (0, 3, 52, 15))},
}

spec = spec_from_file_location("b375_fixed_request", ROOT / "experiments" / TICKET / FAMILY / "request.py")
request = module_from_spec(spec)
spec.loader.exec_module(request)
Arm, exact, require = request.Arm, request.exact, request.require
paired, paid = request.paired, request.paid


def normalized(roster):
    return tuple(map(tuple, roster))


def accepted_only(stage, rows):
    """Reconstruct an already certified paid prefix by its recorded writes."""
    for step in rows:
        if step.get("skipped_K"):
            require(step["passes"] and step["stage_sha256"] == exact.stamp(stage),
                    "A saved K skip changes the locked paid roster")
            continue
        law = tuple(step.get("mapped_knot", step.get("knot", ())))
        require(step["passes"] and step["before_sha256"] == exact.stamp(stage) and len(law) == 3,
                "An issued lawful paid step names a different prefix")
        gate_hash = step["gate"]["ordered_stage_sha256"] if "gate" in step else step["ordered_stage_sha256"]
        stage += (law,)
        require(gate_hash == exact.stamp(stage), "The issued paid endpoint hash differs")
    return stage


def frozen_origins():
    prefix = f"research/{TICKET}"
    result, primary_ref = request.recorded(PARENT_SEAL, f"{prefix}/request/receipt.json.gz")
    source, source_ref = request.recorded(PARENT_SEAL, f"{prefix}/request/source.json.gz")
    independent, independent_ref = request.recorded(PARENT_SEAL, f"{prefix}/independent_request/later_replay.json.gz")
    context = request.chosen_context(result)
    require(context["passes"] and context["birth"] == START and context["real_width"] == 40
            and result["paid_passes"] and independent["status"] == "paid_request"
            and independent["paired_paid_endpoint"]["primary"],
            "The previously verified matched payment at 51 is missing")
    physical = normalized(context["real_stage"])
    base_count = len(physical) - START
    require(base_count == 32 and physical[base_count + J - 1] == (7, 15, 30)
            and physical[base_count + M - 1] == (13, 23, 30)
            and physical[base_count + K - 1] == (12, 23, 30) and physical[5] == (2, 9, 22),
            "The fixed ancestor identities differ")
    chronology = result["primary_chronology"]
    arms = {}
    for name, parent in (("intact", "actual"), ("omit_M", "omit_M"), ("omit_K", "actual"), ("omit_M_K", "omit_M")):
        seed = request.baseline_arm(name, source["baseline_rosters"][parent], source["context"])
        steps = chronology[name]["steps"]
        if name in ("omit_K", "omit_M_K"):
            inherited = "intact" if name == "omit_K" else "omit_M"
            steps = [step for step in chronology[inherited]["steps"] if step["birth"] < K] + steps
        arms[name] = Arm(name, accepted_only(seed.stage, steps), seed.shifts, seed.private_bits)
    j_source = result["J_source_proof"]["source"]
    layout = j_source["selection"]
    selected, = [row for row in j_source["attempts"] if row["status"] == "funded_through_M"]
    j_pre = physical[:base_count + J - 1]
    j_M = accepted_only(j_pre, selected["inserted_steps"] + selected["retained_steps"])
    arms["omit_J"] = Arm("omit_J", accepted_only(j_M, chronology["omit_J"]["steps"]),
                         ((layout["g"], 1),), ((layout["r"], layout["a"], 1),))
    for label, name in (("requested_intact", "intact"), ("omit_D", "omit_D")):
        item = context[name]
        arms[label] = Arm(label, item["roster"], item["shifts"], item["private_bits"])
    for name, arm in arms.items():
        require(chronology[name]["first_failure"] is None and chronology[name]["at_51"]["drawn_used"]
                and chronology[name]["last_valid_stage_sha256"] == exact.stamp(arm.stage),
                "A starting paid comparison is outside its locked legal scope")
    cuts = {"intact": (), "requested_intact": (), "omit_M": (base_count + M - 1,),
            "omit_K": (base_count + K - 1,), "omit_M_K": (base_count + M - 1, base_count + K - 1),
            "omit_D": (5,), "omit_J": (base_count + J - 1,)}
    return physical, arms, cuts, [source_ref, primary_ref, independent_ref]


def copy_arms(arms):
    return {label: Arm(label, arm.stage, arm.shifts, arm.private_bits) for label, arm in arms.items()}


def taped(group, seal):
    physical, physical_ref = request.recorded(seal, f"artifacts/{TICKET}/{FAMILY}/physical/group-{group}.json")
    readings, reading_ref = request.recorded(seal, f"artifacts/{TICKET}/{FAMILY}/readings/group-{group}.json.gz")
    require(physical["group"] == readings["index"] == group and physical["birth_offset"] == START
            and physical["terminal_local_birth"] == readings["end_local"]
            and physical["terminal_absolute_birth"] == readings["end_absolute"] == START + len(physical["births"])
            and physical["seed"] == readings["registered_seed"] == 202612052376000 + group,
            "The taped history disagrees with the sealed sample")
    return physical, readings, [physical_ref, reading_ref]


def replay(origin, arms, physical, ages):
    book = paid.old.GateBook()
    stage = origin
    width = max(map(max, stage)) + 1
    require(physical["whole_source_stage"] == physical["origin"]["stage_sha256"] == exact.stamp(origin),
            "A taped branch starts outside the fixed physical b51 roster")
    checkpoints, true_steps = {}, []
    accepted = [row for row in physical["raw"] if row[5] == "accepted"]
    for local, (law, event, issued) in enumerate(zip(normalized(physical["births"]), physical["accepted_events"],
                                                     accepted, strict=True), 1):
        age = START + local
        pair = tuple(event["held_pair"])
        funding = paid.old.funding(stage, law, width, pair)
        donors = [i for i, knot in enumerate(stage) if set(pair) <= set(knot)]
        require(event["local_birth"] == local == issued[1] and event["absolute_birth"] == age
                and tuple(event["knot"]) == law == tuple(issued[4]) and list(pair) == issued[2]
                and event["raw_draw"] == issued[0] and donors == event["payer_roster_indices"]
                and funding["chosen"] == pair, "An actual accepted write differs from its sealed draw")
        new = stage + (law,)
        gate = book.check(new)
        require(gate["passes"] and gate["ordered_stage_sha256"] == event["stage_sha256"],
                "A saved actual accepted write fails its whole-stage gate")
        true_steps.append({"birth": age, "knot": law, "actual_drawn_pair": pair, "gate": gate})
        if age in ages:
            before = {name: arm.stage if arm.first_failure is None else None for name, arm in arms.items()}
        for arm in arms.values():
            row = arm.retain(book, age, law, pair, width, require_drawn=True)
            if row is not None:
                require(row["fresh"] == funding["fresh"] and row["passes"] == row["drawn_used"],
                        "A paid arm changes the fresh-name clock or retains a write without the actual payer")
        if age in ages:
            after = {name: arm.stage if arm.first_failure is None else None for name, arm in arms.items()}
            checkpoints[age] = {"stage_before": stage, "stage_after": new, "paid_before": before, "paid_after": after,
                                "actual_payer": pair}
        stage = new
        width += int(funding["fresh"])
    require(exact.stamp(stage) == physical["stage_sha256"], "The reconstructed physical endpoint differs")
    return {"checkpoints": checkpoints, "actual_steps": true_steps,
            "gate_proofs": book.proofs, "physical_final_sha256": exact.stamp(stage)}


def block(axes, missing):
    return [[-lit for lit in exact.literals(axes, value)] for value in missing]


def projections(raw, axes, paid_stage=None, arm=None):
    raw_width = max(map(max, raw)) + 1
    real = range(raw_width)
    entries = {}
    private = {name for name, _, _ in arm.private_bits} if arm else set()
    if paid_stage is not None:
        require({law for law in paid_stage if not private.intersection(law)} == {arm.names(law) for law in raw},
                "A comparison changes a real law beyond the specified deletion")
    for mode, blocks in (("open", ()), ("R_only", ((R, R_SIGNS),)), ("Q_only", ((Q, Q_SIGNS),))):
        with ExitStack() as stack:
            raw_filter = [clause for reading, words in blocks for clause in block(reading, words)]
            native = exact.Projection(stack, raw, (1 << raw_width) - 1, raw_filter)
            witnesses = native.table(axes)
            out = {"raw": paired.Paired._values(witnesses)}
            if paid_stage is not None:
                width = raw_width + len(private)
                paid_filter = [clause for reading, words in blocks for clause in block(arm.names(reading), words)]
                copied = exact.Projection(stack, paid_stage, (1 << width) - 1, paid_filter)
                models = copied.table(arm.names(axes))
                out["paid"] = paired.Paired._values(models)
                require(tuple(out["raw"]) == tuple(out["paid"]), "A live paid table differs from its raw omission")
                for word, raw_model in out["raw"].items():
                    raw_state = int(raw_model, 16)
                    lifted = arm.lift(raw_state)
                    require(exact.bits(lifted, arm.names(real)) == exact.bits(raw_state, real)
                            and exact.bits(lifted, arm.names(axes)) == word and paired.deep.law_holds(lifted, paid_stage),
                            "A full raw state fails its constructive lift")
                    for reading, words in blocks:
                        require(exact.bits(lifted, arm.names(reading)) not in words, "A lift evades reinstatement")
            entries[mode] = out
    return entries


def signed_lifts(raw, stage, paid_stage, restored_laws, arm, axes, signs, tables, saved_signed):
    width = max(map(max, stage)) + 1
    names = range(width)
    output = {}
    for word, issued in zip(signs, saved_signed, strict=True):
        exists = word in tables["open"]["raw"]
        require(exists == (issued is not None), "A sealed signed cut verdict differs")
        if not exists:
            continue
        physical = int(issued["state"], 16)
        require(paired.deep.law_holds(physical, raw) and exact.bits(physical, axes) == word
                and exact.bits(physical, R) == issued["R"] and exact.bits(physical, Q) == issued["Q"],
                "A sealed full restoration fails its literal cut")
        entry = {"real": hex(physical), "R": issued["R"], "Q": issued["Q"],
                 "violated_laws": [law for law in restored_laws if not paired.deep.law_holds(physical, (law,))]}
        if paid_stage is not None:
            canonical = arm.lift(physical)
            private_names = tuple(name for name, _, _ in arm.private_bits)
            assignments = [canonical ^ sum(bit << name for bit, name in zip(bits, private_names, strict=True))
                           for bits in product((0, 1), repeat=len(private_names))]
            extends = [p for p in assignments if paired.deep.law_holds(p, paid_stage)]
            require(canonical in extends and all(exact.bits(p, arm.names(names)) == exact.bits(physical, names)
                                                 for p in extends), "A fixed restoration changes its full real state")
            entry.update(paid_extensions=list(map(hex, extends)),
                         keeping_each_deleted_law=[sum(paired.deep.law_holds(p, (arm.names(law),)) for p in extends)
                                                   for law in restored_laws],
                         with_R=[hex(p) for p in extends if exact.bits(p, arm.names(R)) not in R_SIGNS],
                         with_Q=[hex(p) for p in extends if exact.bits(p, arm.names(Q)) not in Q_SIGNS])
        output[word] = entry
    return output


def intact_support_lifts(counts, checkpoint, physical_names, arms):
    result = {}
    for name in ("intact", "requested_intact"):
        arm = arms[name]
        entries = {}
        for count in counts:
            example = count["example_surviving_original"]
            phases = {}
            for key, phase, state_key in (("before", "paid_before", "before_lost"),
                                          ("after", "paid_after", "after_sibling")):
                roster = checkpoint[phase][name]
                if roster is None:
                    continue
                real_state = int(example[state_key]["actual_state_hex"], 16)
                lifted = arm.lift(real_state)
                require(exact.bits(real_state, physical_names) == exact.bits(lifted, arm.names(physical_names))
                        and paired.deep.law_holds(lifted, roster), "The intact original-input example does not lift")
                phases[key] = hex(lifted)
            entries[count["word"]] = phases
        result[name] = entries
    return result


def case_report(case, checkpoint, arms, cuts):
    age, axes, signs = case["birth"], tuple(case["axes"]), tuple(case["words"])
    before, after = checkpoint["stage_before"], checkpoint["stage_after"]
    width = max(map(max, after)) + 1
    require(case["direct"] and case["original_survival"] and tuple(case["law"]) == after[-1]
            and case["holder"] in after[-1] and tuple(case["payer"]) == checkpoint["actual_payer"],
            "A selected case differs from its sealed direct physical reading")
    output, payment = {}, {}
    labels = {"omit_M": "M", "omit_K": "K", "omit_M_K": "MK", "omit_D": "D", "omit_J": "J"}
    for name, arm in arms.items():
        row = next((item for item in arm.steps if item["birth"] == age), None)
        payment[name] = {"used_actual_at_target": bool(row and row["passes"] and row["drawn_used"]),
                         "target_step": row, "first_failure_through_target":
                             arm.first_failure if arm.first_failure and arm.first_failure["birth"] <= age else None}
        cut = cuts[name]
        raw_before, raw_after = (paired.erased(stage, cut) for stage in (before, after))
        paid_before, paid_after = checkpoint["paid_before"][name], checkpoint["paid_after"][name]
        panels = {}
        for phase, raw, current in (("before", raw_before, paid_before), ("after", raw_after, paid_after)):
            panels[phase] = {"target": projections(raw, axes, current, arm),
                             "R": projections(raw, R, current, arm),
                             "Q": projections(raw, Q, current, arm)}
        output[name] = {"tables": panels}
        if name not in labels:
            continue
        saved = case["cuts"][labels[name]]
        target = panels["after"]["target"]
        for mode, alias in (("open", "raw"), ("R_only", "restore_R_restriction"), ("Q_only", "restore_Q_restriction")):
            mask = sum(1 << int(value, 2) for value in target[mode]["raw"])
            require(mask == saved[alias]["mask"], "An ancestral written-word table differs")
        restored = all(value in target["open"]["raw"] for value in signs)
        only_R = restored and all(value not in target["R_only"]["raw"] for value in signs)
        only_Q = restored and all(value not in target["Q_only"]["raw"] for value in signs)
        require((restored, only_R, only_Q) == (saved["restores"], saved["only_R"], saved["only_Q"]),
                "An ancestral signed restoration or bypass differs")
        output[name].update(restores=restored, R_only=only_R, Q_only=only_Q, signed=signed_lifts(
            raw_after, after, paid_after, tuple(after[i] for i in cut), arm, axes, signs, target, saved["raw"]["signed"]))
    require(len(output["intact"]["tables"]["before"]["target"]["open"]["raw"]) == 16
            and tuple(w for w in exact.WORDS if w not in output["intact"]["tables"]["after"]["target"]["open"]["raw"]) == signs,
            "The direct complementary target loss differs")
    raw = (all(value not in output[name]["tables"]["after"]["target"]["open"]["raw"]
               for value in signs for name in ("omit_M", "omit_K"))
           and all(output[name]["R_only"] and output[name]["Q_only"] for name in ("omit_M_K", "omit_D", "omit_J")))
    require(raw == case["ancestry_raw"], "The raw ancestral criterion differs from the issued reading")
    counts = [exact.support_counts(before, after, (1 << width) - 1, axes, word, case["slot"]) for word in signs]
    require(all(count["all_supports_survive"] and count["before_lost"] == row["cohort"]
                for count, row in zip(counts, case["cohorts"], strict=True)), "The signed original-input counts differ")
    paid = all(row["used_actual_at_target"] for row in payment.values())
    return {"birth": age, "knot": case["law"], "holder": case["holder"], "axes": axes, "signs": signs,
            "raw_local": case["raw_local"], "local_51_restores": case["cuts"]["omit_51"]["restores"],
            "local_51_R_only": case["cuts"]["omit_51"]["only_R"], "ancestry_raw": raw,
            "all_seven_actual_paid_at_target": paid, "ancestry_paid": raw and paid,
            "physical_drawn_payer": case["payer"], "original_supports": counts,
            "intact_support_lifts": intact_support_lifts(counts, checkpoint, range(width), arms),
            "readings": output, "payment": payment}


def run(seal, groups):
    approved = TAPE_SEALS.get(seal, ())
    require(groups and len(set(groups)) == len(groups) and set(groups) <= set(approved),
            "Only the authorized taped groups may be replayed")
    origin, frozen, cuts, refs = frozen_origins()
    histories = []
    for group in groups:
        tape, observed, tape_refs = taped(group, seal)
        named = CASES.get(group, set())
        cases = [row for row in observed["losses"]
                 if row["raw_local"] or (row["birth"], tuple(row["axes"])) in named]
        require(named <= {(row["birth"], tuple(row["axes"])) for row in cases}, "A named signed recording is missing")
        arms = copy_arms(frozen)
        result = replay(origin, arms, tape, {row["birth"] for row in cases})
        checkpoints = result.pop("checkpoints")
        target_cases = [case_report(row, checkpoints[row["birth"]], arms, cuts) for row in cases]
        fund = {name: {"lawful_paid_births": sum(bool(row["passes"]) for row in arm.steps),
                       "first_failure": arm.first_failure, "actual_drawn_payment_steps": arm.steps}
                for name, arm in arms.items()}
        histories.append({"group": group, "tapes": tape_refs, "terminal_birth": tape["terminal_absolute_birth"],
                          **result, "ancestral_chronology": fund, "chosen_readings": target_cases})
        print(f"Group {group}: {len(result['actual_steps'])} actual steps, "
              f"{sum(arm.first_failure is None for arm in arms.values())} ancestral arms reached the cap",
              file=sys.stderr, flush=True)
    return {"source_receipts": refs, "tape_seal": seal, "start_birth": START, "groups": histories}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tape-seal", required=True)
    parser.add_argument("--groups", type=int, nargs="+", default=list(range(8)))
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = run(args.tape_seal, args.groups)
    if args.out is None:
        print(json.dumps(result, indent=2))
    else:
        raw = (json.dumps(result, indent=2) + "\n").encode()
        args.out.write_bytes(gzip.compress(raw, mtime=0) if args.out.suffix == ".gz" else raw)
