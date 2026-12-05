"""Independent fixed-payer replay of the four paired-source variants on the saved birth 99."""

import json
from time import perf_counter

from issued373 import TICKET, assemble, audit, emit, exact, need, previous, read, replay_actual_payers


PLAN = "32312ed84cfb738a9b17678e741aab1692418fa5"
DONORS = "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b"
SOURCE = "ffce4f21f5d5a473a8d9edc598561c3afd1c6fc2"
OUTCOME = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
GROUP, M_AGE, K_AGE, N_AGE = 6, 18, 22, 99
Q, FORBIDDEN = (0, 1, 6, 10), ("0101", "1010")
AXES, SIGNS, SLOT = (0, 1, 45, 10), ("0111", "1000"), 2


def bind_inputs():
    selection, plan_ref = previous.git_record(PLAN, f"research/{TICKET}/near_99/selection.json")
    donor, donor_ref = read(DONORS, "donors", GROUP)
    enrolled, enrolled_ref = read(SOURCE, "enrollment", GROUP)
    paid_source, control_ref = read(SOURCE, "source-control", GROUP, True)
    history, history_ref = read(OUTCOME, "later", GROUP)
    comparisons, compared_ref = read(OUTCOME, "later-readings", GROUP, True)
    base = tuple(map(tuple, donor["base"]))
    events = history["accepted_events"][:N_AGE]
    births, pairs = audit.archived_payers({"accepted_events": events, "births": history["births"][:N_AGE],
                                           "raw": history["raw"][:events[-1]["raw_draw"]], "terminal_birth": N_AGE})
    need(enrolled["terminal_birth"] == M_AGE and history["starting_accepted_position"] == M_AGE
         and previous.stamp(enrolled) == history["enrollment_sha256"]
         and history["births"][:M_AGE] == enrolled["births"]
         and history["accepted_events"][:M_AGE] == enrolled["accepted_events"], "Outcome does not begin at the sealed enrollment")
    starting, j, state = assemble(base, enrolled, paid_source)
    choice = selection["choice"]
    need(state["q"] == Q and state["forbidden"] == FORBIDDEN and state["m"] == births[M_AGE-1]
         and choice["birth"] == K_AGE and tuple(choice["knot"]) == births[K_AGE-1] == (6, 13, 21)
         and choice["recorded_offer"] == history["accepted_events"][K_AGE-1] and selection["original_seal"] == OUTCOME,
         "The frozen choice points to a different source or second accepted law")
    need([r["sha256"] for r in selection["inputs"]] == [r["sha256"] for r in (donor_ref, control_ref, history_ref)],
         "The source-only choice cites a different saved trajectory")
    witnesses = {}
    for birth in range(M_AGE, K_AGE + 1):
        without_m = base + births[:M_AGE - 1] + births[M_AGE:birth]
        with exact.Projection(without_m) as projection:
            found = {word: projection.witness(Q, word) for word in FORBIDDEN}
        need(all((model is not None) == (birth < K_AGE) for model in found.values()), "An earlier retained law already excludes the source words")
        witnesses[birth] = {word: hex(model) if model is not None else None for word, model in found.items()}
    fixed = comparisons["paid"]["accepted_suffix"][:N_AGE-M_AGE]
    return base, births, pairs, starting, j, fixed, state, {
        "freeze": PLAN, "source_choice": plan_ref, "donor": donor_ref, "enrollment": enrolled_ref, "paid_source": control_ref,
        "outcome": history_ref, "original_comparisons": compared_ref, "independent_choice_check": witnesses}


def replay_arm(label, start, laws, pairs, fixed, *, skip_k=False):
    stage = start
    rows = []
    for age, (law, actual, archived) in enumerate(zip(laws[M_AGE:], pairs[M_AGE:], fixed, strict=True), M_AGE + 1):
        need(archived["birth"] == age and tuple(archived["knot"]) == law and tuple(archived["drawn_pair"]) == actual,
             "The fixed payer names a different physical write")
        old = archived["baseline"]["arms"][label]
        frozen_payer = tuple(old["funding"]["chosen"])
        if skip_k and age == K_AGE:
            rows.append({"birth": age, "skips_exact_K": True, "physical_knot": law, "actual_physical_pair": actual,
                         "original_comparison_payer": frozen_payer, "paid_stage_sha256": previous.stamp(stage.paid)})
            continue
        width = 1 + max(exact.names(stage.bare))
        offer, mapped_actual = stage.names(law), stage.names(actual)
        check = audit.step(stage.paid, offer, width + stage.offset, frozen_payer)
        local_aliases = check["funding"]["all"]
        if not skip_k:
            need(frozen_payer == audit.payment(stage.paid, offer, width + stage.offset, mapped_actual)["chosen"]
                 and {tuple(r["held_pair"]) for r in old["funding"]["aliases"]} == set(local_aliases)
                 and old["before_sha256"] == previous.stamp(stage.paid) and old["gate"]["passes"] == check["passes"],
                 "Independent reconstruction picks a different historical payer or changes an old paid prefix")
        inverse = dict(zip(stage.names(range(width)), range(width), strict=True))
        real_aliases = [tuple(inverse[v] for v in p) for p in local_aliases if all(v in inverse for v in p)]
        details = {"birth": age, "physical_knot": law, "actual_physical_pair": actual, "mapped_actual_pair": mapped_actual,
                   "actual_pair_held": mapped_actual in local_aliases, "actual_pair_used": check["passes"] and frozen_payer == mapped_actual,
                   "original_comparison_payer": frozen_payer, "real_aliases": real_aliases,
                   "paid_stage_before_sha256": previous.stamp(stage.paid), "check": check}
        rows.append(details)
        if not check["passes"]:
            return None, {"first_failure": details, "reached": rows}
        stage = stage.append(law)
    return stage, {"first_failure": None, "reached": rows, "terminal_stage_sha256": previous.stamp(stage.paid)}


def table_phase(raw, paid, arm):
    raw_filter = [[-v for v in exact.literals(Q, word)] for word in FORBIDDEN]
    private_filter = [[-v for v in exact.literals(arm.names(Q), word)] for word in FORBIDDEN] if arm else None
    output = {}
    for kind, axes in (("target", AXES), ("Q", Q)):
        base = audit.word_table(raw, axes)
        reimposed = audit.word_table(raw, axes, raw_filter)
        report = {"raw": base, "raw_Q_reimposed": reimposed}
        if arm:
            copied = audit.word_table(paid, arm.names(axes))
            blocked = audit.word_table(paid, arm.names(axes), private_filter)
            need(tuple(base) == tuple(copied) and tuple(reimposed) == tuple(blocked), "A paid free or Q-reimposed table changes real words")
            lifts = {word: hex(arm.lift(int(model, 16))) for word, model in base.items()}
            need(all(exact.read(int(lift, 16), arm.names(axes)) == word and all(exact.mixed(int(lift, 16), k) for k in paid)
                     for word, lift in lifts.items()), "An allowed complete real state does not lift")
            report.update(paid=copied, paid_Q_reimposed=blocked, canonical_lifts=lifts)
        output[kind] = report
    return output


def verify_signed(panel, raw, arm, erased, width):
    tables = panel["after"]["target"]
    restored = {}
    for word in SIGNS:
        if word not in tables["raw"]:
            continue
        state = int(tables["raw"][word], 16)
        need(0 <= state < 1 << width and exact.read(state, AXES) == word and all(exact.mixed(state, k) for k in raw)
             and all(not exact.mixed(state, omitted) for omitted in erased), "A returned state fails its specified omissions")
        witness = {"raw": hex(state), "Q_word": exact.read(state, Q), "Q_bypass": word in tables["raw_Q_reimposed"]}
        if arm:
            model = arm.lift(state)
            pins = exact.read(state, range(width))
            need(exact.read(model, arm.names(range(width))) == pins and all(exact.mixed(model, k) for k in arm.paid),
                 "The private lift changes a complete fixed real state")
            for paid in (arm.paid[:-1], arm.paid):
                with exact.Projection(paid) as open_arm:
                    need(open_arm.witness(arm.names(range(width)), pins) is not None, "The paid omission cannot lift the fixed real state")
                for omitted in erased:
                    with exact.Projection(paid + (arm.names(omitted),)) as closed_arm:
                        need(closed_arm.witness(arm.names(range(width)), pins) is None, "Reinstating an omitted law preserves the restored fixed state")
            witness["paid"] = hex(model)
        restored[word] = witness
    return restored


def run():
    base, births, pairs, initial, j, fixed, source, refs = bind_inputs()
    m, k = births[M_AGE - 1], births[K_AGE - 1]
    d = source["d"]
    _, j_end, j_replay = replay_actual_payers(base + births[:M_AGE], j, births[M_AGE:], pairs[M_AGE:], M_AGE)
    if j_replay["first_failure"] is not None:
        j_end = None
    full = base + births
    width = 1 + max(exact.names(full))
    traces = {"omit_J": j_replay}
    arms = {"omit_J": j_end}
    erased = {"keep_M_K": (), "omit_K": (k,), "omit_M": (m,), "omit_M_K": (m, k), "omit_D": (d,), "omit_J": (source["j"],)}
    variants = (("keep_M_K", "actual", False), ("omit_K", "actual", True), ("omit_M", "omit_M", False),
                ("omit_M_K", "omit_M", True), ("omit_D", "omit_starting", False))
    for variant, model, skips in variants:
        arms[variant], traces[variant] = replay_arm(model, initial[model], births, pairs, fixed, skip_k=skips)
    endpoint = {}
    for variant, deleted in erased.items():
        arm = arms[variant]
        raw = tuple(law for law in full if law not in deleted)
        need(arm is None or arm.bare == raw, "The paid history changes another logical law")
        panel = {"before": table_phase(raw[:-1], arm.paid[:-1] if arm else None, arm),
                 "after": table_phase(raw, arm.paid if arm else None, arm)}
        endpoint[variant] = {**panel, "signed_restorations": verify_signed(panel, raw, arm, deleted, width), "lawful": arm is not None}
    actual = endpoint["keep_M_K"]
    before, after = actual["before"]["target"]["raw"], actual["after"]["target"]["raw"]
    need(tuple(before) == exact.ALL4 and tuple(w for w in exact.ALL4 if w not in after) == SIGNS
         and exact.check_knot(after) and AXES[SLOT] in births[-1], "The archived reading did not have the direct 16-to-14 loss")
    exact.canonical_cli(tuple(after), SLOT)
    counts = audit.exact_input_counts(full[:-1], full, 27, AXES, SIGNS, SLOT)
    intact_paid = arms["keep_M_K"]
    if intact_paid:
        need(counts == audit.exact_input_counts(intact_paid.paid[:-1], intact_paid.paid, 27, intact_paid.names(AXES), SIGNS, SLOT),
             "The intact payment comparison changes the original input sets")
    if j_end:
        reinstated = (j_end.names(source["j"]),)
        need(counts == audit.exact_input_counts(j_end.paid[:-1] + reinstated, j_end.paid + reinstated,
                                               27, j_end.names(AXES), SIGNS, SLOT), "Reinstating J in its comparison changes the original inputs")
    final_payment = {name: row["reached"][-1]["actual_pair_used"] if row["first_failure"] is None else False
                     for name, row in traces.items() if name != "omit_J"}
    final_payment["omit_J"] = bool(j_end and j_replay["steps"][-1]["introducing_comparison"]["payer"] == j.names(pairs[-1]))
    return {"refs": refs, "source": Q, "old_excluded": FORBIDDEN, "M": m, "K": k, "N": births[-1], "target": AXES, "lost": SIGNS,
            "actual_final_pair": pairs[-1], "actual_pair_held_and_used": final_payment, "original_support": counts,
            "chronologies": traces, "endpoint": endpoint}


if __name__ == "__main__":
    started = perf_counter()
    report = run()
    emit("paired_source_replay", report)
    print(json.dumps({"reference": report["refs"], "actual_final_pair": report["actual_final_pair"],
                      "final_payment": report["actual_pair_held_and_used"], "original_support": report["original_support"],
                      "outcomes": {arm: {"signed": r["signed_restorations"], "lawful": r["lawful"]} for arm, r in report["endpoint"].items()},
                      "seconds": perf_counter() - started}, indent=2))
