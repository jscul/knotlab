"""Independent exact-actual continuation of the reached ancestral payment controls."""

import argparse
import gzip
import json
from time import perf_counter

from request375 import (GROUP, HERE, LOCK, OUTCOME, REPEATS, ROOT, TARGET, after_m, audit, check_k, comparison_histories,
                        exact, first_request, need, previous, read, replay_branch, source_only, table_pair)


TICKET = HERE.parent.name
FAMILY = f"artifacts/{TICKET}/{TICKET}-E001_two_tests"
R, R_SIGNS = (0, 3, 32, 15), ("0010", "1101")
Q, Q_SIGNS = (0, 3, 8, 15), ("0000", "1111")
M_AGE, K_AGE, J_AGE = 22, 30, 16


def reached_ancestors(registration, plan, source_seal=None):
    """Anchor the selected matched lower control and the five original controls at birth 51."""
    with gzip.open(HERE / "later_replay.json.gz", "rb") as f:
        issued = json.load(f)
    need(issued["registration"] == registration and issued["status"] == "paid_request", "No successful matched B375 payment was sealed")
    if source_seal is not None:
        lock_bytes = previous.git_bytes(source_seal, str(LOCK.relative_to(ROOT)))
    else:
        lock_bytes = LOCK.read_bytes()
    frozen, (base, formation, source, j, ordinary, prepared) = source_only(registration, plan)
    need(gzip.decompress(lock_bytes) == previous.encode(frozen), "The inherited B375 source dispositions differ")
    old_repeat, _ = read(REPEATS, "repeat", GROUP)
    original, _ = read(OUTCOME, "later", GROUP)
    m = formation["terminal_birth"]
    k, _, _, _ = check_k(base, formation, old_repeat, m, source)
    events = original["accepted_events"][:TARGET]
    births, drawn = audit.archived_payers({"accepted_events": events, "births": original["births"][:TARGET],
                                           "raw": original["raw"][:events[-1]["raw_draw"]], "terminal_birth": TARGET})
    trigger, _ = first_request(base, births, drawn, m, formation["decision"]["source"]["starting_index"])
    chosen = prepared[trigger["drawn_pair"]]
    need(json.loads(previous.encode(trigger)) == issued["request"], "The inherited B375 selection changes the first physical request")
    _, histories = comparison_histories(base, births, drawn, m, k, ordinary, j)
    branches = {name: states[TARGET] for name, states in histories.items() if name != "omit_D"}
    for name, original_arm in (("matched_intact", "actual"), ("omit_D", "omit_starting")):
        paid, states = after_m(chosen[original_arm], births, drawn, m, (trigger["birth"], TARGET))
        recorded = issued["matched_intact" if name == "matched_intact" else "matched_D"]
        need(paid["first_failure"] is None and previous.encode(paid) == previous.encode(recorded), "A selected matched paid prefix at 51 changes")
        branches[name] = states[TARGET]
    return base + births, branches


def continue_actual(origin, arms, branch):
    """Use the drawn pair on each post-51 write and independently check the whole stage."""
    births, pays = audit.archived_payers(branch)
    need(branch["birth_offset"] == TARGET and branch["terminal_absolute_birth"] == TARGET + len(births)
         and branch["origin"]["stage_sha256"] == previous.stamp(origin) == branch["whole_source_stage"],
         "The continuation is not anchored at the fixed physical birth 51")
    physical = origin
    for offset, (law, pair, event) in enumerate(zip(births, pays, branch["accepted_events"], strict=True), 1):
        real = audit.step(physical, law, 1 + max(exact.names(physical)), pair)
        donors = [n for n, previous_law in enumerate(physical) if set(pair) <= set(previous_law)]
        physical += (law,)
        need(real["passes"] and event["local_birth"] == offset and event["absolute_birth"] == TARGET + offset
             and event["payer_roster_indices"] == donors and event["stage_sha256"] == previous.stamp(physical),
             "A physical draw or whole-stage check diverges on a continuation branch")
    need(previous.stamp(physical) == branch["stage_sha256"], "The physical endpoint differs under independent replay")
    proof, checkpoints = {}, {}
    raw_cut = origin[:-1]
    need(audit.gate(raw_cut)["passes"], "The literal deletion of birth 51 fails its initial whole-stage gate")
    direct_cut = audit.Arm(raw_cut, raw_cut, 1 + max(exact.names(raw_cut)), 0, ())
    for name, arm in (arms | {"omit_51_literal": direct_cut}).items():
        actual = tuple(arm.names(payer) for payer in pays)
        proof[name], checkpoints[name] = replay_branch(arm, births, pays, actual, TARGET)
    return physical, proof, checkpoints


def tables_at_reached_reading(age, axes, r, excluded, checkpoints):
    """Check complete target and Q-reimposed panels only on histories that still pay."""
    output = {}
    for name, snapshots in checkpoints.items():
        arm = snapshots.get(age)
        if arm is None:
            continue
        output[name] = {phase: {label: table_pair(raw, arm, coords, r, excluded, phase == "before")
                                for label, coords in (("target", axes), ("source", r))}
                        for phase, raw in (("before", arm.bare[:-1]), ("after", arm.bare))}
    return output


def inputs_for_case(group, outcome):
    physical, tape_ref = previous.git_record(outcome, f"{FAMILY}/physical/group-{group}.json")
    observed, notes_ref = previous.git_record(outcome, f"{FAMILY}/readings/group-{group}.json.gz")
    need(physical["group"] == observed["index"] == group and physical["seed"] == observed["registered_seed"] == 202612052376000 + group
         and physical["terminal_local_birth"] == observed["end_local"] and physical["terminal_absolute_birth"] == observed["end_absolute"]
         and physical["decision"] == observed["winner"], "The candidate file cites a different continuation")
    return physical, observed, {"physical": tape_ref, "readings": notes_ref}


def through_age(branch, age):
    count = age - TARGET
    need(0 < count <= branch["terminal_local_birth"], "A paid audit extends beyond its released physical branch")
    events = branch["accepted_events"][:count]
    return branch | {"terminal_birth": count, "terminal_absolute_birth": age, "births": branch["births"][:count],
                     "raw": branch["raw"][:events[-1]["raw_draw"]], "accepted_events": events,
                     "stage_sha256": events[-1]["stage_sha256"]}


def verify_candidate(origin, branch, proof, snapshots, case):
    age, holder, slot = (case[key] for key in ("birth", "holder", "slot"))
    axes, signs = tuple(case["axes"]), tuple(case["words"])
    need(axes == R[:slot] + (holder,) + R[slot+1:] and signs[0].translate(previous.FLIP) == signs[1],
         "The nominated branch reading changes the ordered R or its two signs")
    physical = origin + tuple(map(tuple, branch["births"][:age-TARGET]))
    drawn = tuple(branch["accepted_events"][age-TARGET-1]["held_pair"])
    need(physical[-1] == tuple(case["law"]) and drawn == tuple(case["payer"]) and (holder in physical[-1]) == case["direct"],
         "The candidate cites a different physical law or payer")
    pre, post = (audit.word_table(roster, axes) for roster in (physical[:-1], physical))
    need(tuple(pre) == exact.ALL4 and tuple(w for w in exact.ALL4 if w not in post) == signs and exact.check_knot(post),
         "The candidate does not have the declared canonical signed 16-to-14 loss")
    exact.canonical_cli(tuple(post), slot)
    counts = audit.exact_input_counts(physical[:-1], physical, 27, axes, signs, slot)
    survival = all(c["survives"] == c["support"] > 0 for c in counts.values())
    need(survival == case["original_survival"], "Exact original-input survival changes the local signed result")
    local_laws = origin[:-1] + physical[len(origin):]
    local = table_pair(local_laws, None, axes, R, R_SIGNS, False)
    out_signs = [word for word in signs if word in local["raw"]]
    bypass_signs = [word for word in signs if word in local["Q_reimposed"]]
    local_only_r = len(out_signs) == 2 and not bypass_signs
    need(local_only_r == case["cuts"]["omit_51"]["only_R"] and case["raw_local"] == (local_only_r and survival and case["direct"]),
         "The literal omission of birth 51 changes the local signed restoration or bypass")
    local_failure = (proof["omit_51_literal"]["first_failure"] or {}).get("birth")
    if local_failure is not None and local_failure > age:
        local_failure = None
    published_local = case["bare_payment_failure"]
    need(local_failure == (published_local["age"] if published_local else None), "The literal omit-51 has a different first payment refusal")
    both_panels = {name: tables_at_reached_reading(age, axes, old, forbidden, snapshots)
                   for name, old, forbidden in (("R", R, R_SIGNS), ("Q", Q, Q_SIGNS))}
    ancestry_cuts = {}
    m, k, j = (origin[len(origin)-TARGET+old_age-1] for old_age in (M_AGE, K_AGE, J_AGE))
    physical_erasures = {"omit_M": (m,), "omit_K": (k,), "omit_M_K": (m, k), "omit_D": ((2, 9, 22),), "omit_J": (j,)}
    width = 1 + max(exact.names(physical))
    for name, omitted in physical_erasures.items():
        bare = tuple(law for law in physical if law not in omitted)
        plain = audit.word_table(bare, axes)
        R_reimposed = audit.word_table(bare, axes, [[-v for v in exact.literals(R, w)] for w in R_SIGNS])
        Q_reimposed = audit.word_table(bare, axes, [[-v for v in exact.literals(Q, w)] for w in Q_SIGNS])
        out = {"raw_signs": [w for w in signs if w in plain], "R_bypassing_signs": [w for w in signs if w in R_reimposed],
               "Q_bypassing_signs": [w for w in signs if w in Q_reimposed], "paid_signed_states": {}}
        arm = snapshots[name].get(age)
        if arm is not None:
            need(arm.bare == bare, "An ancestral comparison reaches a different real cut")
            intact_name = "matched_intact" if name == "omit_D" else "keep_M_K"
            intact = snapshots[intact_name].get(age)
            for word in out["raw_signs"]:
                state = int(plain[word], 16)
                paid = arm.lift(state)
                pins = exact.read(state, range(width))
                need(exact.read(paid, arm.names(range(width))) == pins and all(exact.mixed(paid, law) for law in arm.paid),
                     "An ancestral restored state's lift changes a fixed real value")
                if intact:
                    for stage in (intact.paid[:-1], intact.paid):
                        with exact.Projection(stage) as model:
                            need(model.witness(intact.names(range(width)), pins) is None,
                                 "The matched intact state does not switch under ancestry erasure")
                out["paid_signed_states"][word] = {"real": hex(state), "paid": hex(paid), "R": exact.read(state, R), "Q": exact.read(state, Q)}
        ancestry_cuts[name] = out
    raw = not ancestry_cuts["omit_M"]["raw_signs"] and not ancestry_cuts["omit_K"]["raw_signs"] and all(
        len(ancestry_cuts[name]["raw_signs"]) == 2 and not ancestry_cuts[name]["R_bypassing_signs"] and not ancestry_cuts[name]["Q_bypassing_signs"]
        for name in ("omit_M_K", "omit_D", "omit_J"))
    need(raw == case["ancestry_raw"], "Separate exact R- and Q-reimposition changes the ancestral logical gate")
    reached = {name: age in reached for name, reached in snapshots.items() if name != "omit_51_literal"}
    return {"birth": age, "holder": holder, "slot": slot, "axes": axes, "signs": signs, "actual_drawn_pair": drawn,
            "raw_local": case["raw_local"], "ancestry_raw": raw, "actual_pairs_reached": reached,
            "ancestral_paid": raw and all(reached.values()), "original_support": counts, "raw_ancestral_cuts": ancestry_cuts,
            "literal_omit_51": {"restored_signs": out_signs, "R_bypassing_signs": bypass_signs, "whole_tables": local,
                                "lawful_through_candidate": local_failure is None},
            "reached_paid_panels": both_panels, "earlier_first_failures": {
                name: item["first_failure"] for name, item in proof.items() if item["first_failure"] and item["first_failure"]["birth"] <= age}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registration", required=True)
    parser.add_argument("--plan", default=f"research/{TICKET}/preregistration.md")
    parser.add_argument("--source-seal", required=True)
    parser.add_argument("--outcome", required=True)
    parser.add_argument("--groups", nargs="+", type=int, required=True)
    parser.add_argument("--case", action="append", default=[], help="Additional group:birth:holder:slot reading already in the sealed census")
    args = parser.parse_args()
    began = perf_counter()
    allowed = [tuple(map(int, identity.split(":"))) for identity in args.case]
    need(args.groups == sorted(set(args.groups)) and all(n in range(8) for n in args.groups), "Use distinct ordered released groups")
    need(all(len(key) == 4 and key[0] in args.groups for key in allowed), "Additional cases need a listed group and exact key")
    origin, arms = reached_ancestors(args.registration, args.plan, args.source_seal)
    history_reports = []
    for group in args.groups:
        physical, observed, refs = inputs_for_case(group, args.outcome)
        additions = {(age, holder, slot) for i, age, holder, slot in allowed if i == group}
        identity = lambda case: (case["birth"], case["holder"], case["slot"])
        included = [row for row in observed["losses"] if row["raw_local"] or identity(row) in additions]
        need(additions <= {identity(row) for row in included}, "A requested reading is missing from the sealed physical roster")
        record = {"group": group, "refs": refs, "candidates": []}
        if included:
            stop = max(row["birth"] for row in included)
            limited = through_age(physical, stop)
            _, proof, snapshots = continue_actual(origin, arms, limited)
            record.update(checked_through=stop, chronology=proof, candidates=[verify_candidate(origin, limited, proof, snapshots, row)
                                                                            for row in included])
        history_reports.append(record)
        print(json.dumps({"group": group, "candidate_count": len(record["candidates"]), "checked_through": record.get("checked_through"),
                          "candidates_with_paid_ancestry": sum(row["ancestral_paid"] for row in record["candidates"])}), flush=True)
    path = HERE / ("further_ancestry_" + "_".join(map(str, args.groups)) + ".json.gz")
    with path.open("xb") as output:
        written = {"registration": args.registration, "source_seal": args.source_seal, "outcome": args.outcome,
                   "ancestral_b51_stage": previous.stamp(origin), "groups": history_reports}
        output.write(gzip.compress(previous.encode(written), mtime=0))
    print(f"{perf_counter() - began:.2f} seconds")


if __name__ == "__main__":
    main()
