"""Verify the sealed suffix payments independently of the physical reading census."""

import argparse
import json
from time import perf_counter

from issued373 import (CODE, DESIGN, assemble, audit, emit, exact, failure_on_source, need, old_issued,
                       previous, qualify, read, replay_actual_payers)


def chronologies(initial, j_arm, starting, suffix, draws, source_age, panels):
    baseline = {}
    for arm, start in initial.items():
        _, end, trace = audit.replay_suffix(starting, {arm: start}, suffix, draws, source_age)
        baseline[arm] = {"trace": trace, "first_failure": old_issued.template_failure(trace, end)}
    _, _, j_trace = replay_actual_payers(starting, j_arm, suffix, draws, source_age)
    supplied = panels["J"]["first_paid_failure"]
    need(failure_on_source(j_trace["first_failure"], supplied["paid"] if supplied else None),
         "The fixed J comparison has a different first payer or gate refusal")
    maximum = max(len(j_trace["steps"]), *(len(row["trace"]["steps"]) for row in baseline.values()))
    paid_clock = panels["paid"]["accepted_suffix"]
    j_clock = panels["J"]["accepted_suffix"]
    for index, (law, payer, md, j) in enumerate(zip(suffix, draws, paid_clock, j_clock, strict=True)):
        age = source_age + index + 1
        need(md["birth"] == j["birth"] == age and tuple(md["knot"]) == tuple(j["knot"]) == law
             and tuple(md["drawn_pair"]) == tuple(j["physical_drawn_payer"]) == payer,
             "A private continuation moved a physical write or its actual payer")
        for arm, report in baseline.items():
            reached = report["trace"]["steps"]
            if index >= len(reached):
                continue
            own = reached[index]["arms"][arm]
            published = md["baseline"]["arms"][arm]
            available = {tuple(row["held_pair"]) for row in published["funding"]["aliases"]}
            need(available == set(own["funding"]["all"])
                 and old_issued.canonical(own["funding"]["chosen"]) == published["funding"]["chosen"]
                 and own["passes"] == (published["funding"]["passes"] and published["gate"]["passes"]),
                 "An earlier baseline payer or whole-stage gate differs")
        if index < len(j_trace["steps"]):
            row = j_trace["steps"][index]
            own = row["introducing_comparison"]
            published = j["paid"]
            need(published is not None and tuple(published["knot"]) == own["offer"]
                 and tuple(published["intended_payer"]) == own["payer"]
                 and published["before_sha256"] == row["prefix_sha256"]
                 and j["drawn_pair_held_in_J"] == (own["payer"] in own["funding"]["all"])
                 and own["passes"] == published["passes"], "A reached J write changes the prescribed payer or gate")
        else:
            need(j["paid"] is None and j["drawn_pair_held_in_J"] is None, "The paid J receipt continues past its refusal")
        if index >= maximum:
            prior = starting + suffix[:index]
            need(audit.step(prior, law, 1 + max(exact.names(prior)), payer)["passes"],
                 "A physical birth after all comparison refusals fails its paid gate")
    producer = panels["paid"]["terminal"]["comparisons"]["baseline"]["first_failure"]
    for arm, report in baseline.items():
        need(report["trace"]["first_failure"] == producer.get(arm, {}).get("birth"),
             "The first M/D chronological refusal differs")
    return baseline, j_trace


def paid_at(initial, j, traces, j_trace, suffix, step):
    funded = {a: row["trace"]["steps"][step] for a, row in traces.items()
              if step < len(row["trace"]["steps"]) and row["trace"]["steps"][step]["arms"][a]["passes"]}
    baseline_common = set.intersection(*(set(row["common_real_payers"]) for row in funded.values())) if len(funded) == len(initial) else set()
    j_row = j_trace["steps"][step] if step < len(j_trace["steps"]) else None
    j_paid = j_row is not None and j_row["introducing_comparison"]["passes"]
    j_common = {pair for pair in j_row["physical"]["funding"]["all"]
                if j.names(pair) in j_row["introducing_comparison"]["funding"]["all"]} if j_paid else set()
    public = next(iter(funded.values()))["real"] if funded else j_row["physical"] if j_row else None
    arms = dict(initial) if len(funded) == len(initial) else {}
    if j_paid:
        arms["omit_J"] = j
    for law in suffix[:step+1]:
        arms = {a: branch.append(law) for a, branch in arms.items()}
    return arms, baseline_common, j_common, {"real": public, "common_real_payers": sorted(baseline_common & j_common)}


def loss_key(row):
    return row["birth"], tuple(row["axes"]), row["word"]


def view_loss(physical, source, loss, j_use):
    axes, signs = tuple(loss["axes"]), (loss["word"], loss["complement"])
    slot, holder = loss["replaced_slot"], loss["holder"]
    need(axes[slot] == holder and axes[:slot] + axes[slot+1:] == source["q"][:slot] + source["q"][slot+1:]
         and signs[0].translate(previous.FLIP) == signs[1] and tuple(loss["knot"]) == physical[-1],
         "A paid loss uses a different real replacement reading")
    before, after = (audit.word_table(stage, axes) for stage in (physical[:-1], physical))
    need(list(before) == loss["before_words"] and list(after) == loss["after_words"]
         and all(w in before and w not in after for w in signs), "A nominated signed real loss disagrees")
    counts = audit.exact_input_counts(physical[:-1], physical, 27, axes, signs, slot)
    need([(counts[w]["survives"], counts[w]["support"], counts[w]["sibling"]) for w in signs] ==
         [(r["after_sibling_on_same_original"], r["before_lost"], r["sibling_word"]) for r in loss["original_supports"]],
         "The recorded same-input census differs")
    cuts = {}
    filters = [[-v for v in exact.literals(source["q"], w)] for w in source["forbidden"]]
    for label, archived, knot in (("M", "omit_source", source["m"]), ("D", "omit_lower", source["d"])):
        i = physical.index(knot)
        raw = physical[:i] + physical[i+1:]
        with exact.Projection(raw) as deleted, exact.Projection(raw, filters) as reimposed:
            cuts[label] = {w: {"restores": deleted.witness(axes, w) is not None, "bypass": reimposed.witness(axes, w) is not None}
                           for w in signs}
        for w, issued in zip(signs, loss["cuts"][archived]["signs"], strict=True):
            need(issued["word"] == w and cuts[label][w] == {"restores": issued["restores"],
                                                           "bypass": issued["still_possible_with_Q_reimposed"]},
                 "An independently read M/D restoration or bypass disagrees")
    cuts["J"] = old_issued.check_raw_j(physical, source, loss, j_use)
    restores = [name for name, rows in cuts.items() if all(row["restores"] for row in rows.values())]
    exclusive = [name for name in restores if all(not r["bypass"] for r in cuts[name].values())]
    same = all(r["survives"] > 0 for r in counts.values())
    total = all(r["survives"] == r["support"] > 0 for r in counts.values())
    fresh = tuple(before) == exact.ALL4 and tuple(w for w in exact.ALL4 if w not in after) == signs and exact.check_knot(after)
    return {"axes": axes, "signs": signs, "slot": slot, "holder": holder, "direct": holder in physical[-1],
            "before": len(before), "after": len(after), "exact_16_to_14": fresh, "same_input": same, "all_survive": total,
            "restore": restores, "exclusive": exclusive, "raw_three": same and len(exclusive) == 3,
            "cuts": cuts, "original_support": counts}


def full_match(arms, terminal, reading, source, loss, law, drawn):
    saved = old_issued.use_states(loss) | {"omit_J": {w: r["state"] for w, r in reading["cuts"]["J"].items()}}
    erased = {"omit_M": source["m"], "omit_starting": source["d"], "omit_J": source["j"]}
    endpoint = audit.check_tables_at_use(arms, {"first_failure": None, "steps": [terminal]}, reading["axes"],
                                        source["q"], source["forbidden"], reading["signs"], saved, erased,
                                        1 + max(exact.names(arms["actual"].bare)), census=True, replaced=reading["slot"])
    j = arms["omit_J"]
    restored = (j.names(source["j"]),)
    intact = audit.exact_input_counts(j.paid[:-1] + restored, j.paid + restored, 27, j.names(reading["axes"]),
                                      reading["signs"], reading["slot"])
    need(endpoint["original_support"] == intact == reading["original_support"], "The lawful paid endpoint changes original-input identities")
    merits = qualify(endpoint, law, reading["holder"], reading["slot"], reading["signs"], drawn)
    return endpoint | {"classification": merits, "J_reinstated_original_support": intact}


def reconcile(donor_seal, enrollment_seal, outcome_seal, group):
    donor, donor_ref = read(donor_seal, "donors", group)
    growth, growth_ref = read(enrollment_seal, "enrollment", group)
    enrollment, source_ref = read(enrollment_seal, "source-control", group, True)
    history, history_ref = read(outcome_seal, "later", group)
    panels, panels_ref = read(outcome_seal, "later-readings", group, True)
    summary, summary_ref = read(outcome_seal, "summary", group)
    base = tuple(map(tuple, donor["base"]))
    initial, j, source = assemble(base, growth, enrollment)
    births, pairs = audit.archived_payers(history)
    age = growth["terminal_birth"]
    need(summary == panels["summary"] and summary["decision"] == history["decision"] and summary["source"] == growth["decision"]
         and history["starting_accepted_position"] == age == summary["starting_age"]
         and history["raw"][:len(growth["raw"])] == growth["raw"] and history["births"][:age] == growth["births"]
         and history["accepted_events"][:age] == growth["accepted_events"] and history["enrollment_sha256"] == previous.stamp(growth)
         and len(births) <= age + 96 and summary["J_first_failure"] == panels["J"]["first_paid_failure"],
         "The completed continuation differs from its sealed enrollment or accepted clock")
    starting, suffix, draws = base + births[:age], births[age:], pairs[age:]
    baseline, j_trace = chronologies(initial, j, starting, suffix, draws, age, panels)
    raw_rows = {loss_key(row): row for birth in panels["readings"] for row in birth["losses"]}
    j_rows = {loss_key(row): row for row in panels["J"]["uses"]}
    reported_keys = [(row["birth"], tuple(row["axes"]), row["signs"][0]) for row in summary["losses"]]
    need(len(reported_keys) == len(raw_rows) and set(reported_keys) == set(raw_rows) == set(j_rows),
         "The archive skipped, repeated or substituted a signed loss")
    source["deep"] = {"founder_birth": growth["decision"]["founder"]["founder_birth"], "j": source["j"]}
    results = []
    for key, published in zip(reported_keys, summary["losses"], strict=True):
        index = key[0] - age - 1
        loss, j_use = raw_rows[key], j_rows[key]
        own = view_loss(starting + suffix[:index+1], source, loss, j_use)
        for k in ("axes", "signs", "slot", "holder", "before", "after", "direct", "exact_16_to_14", "same_input",
                  "all_survive", "restore", "exclusive", "raw_three"):
            need(old_issued.canonical(own[k]) == published[k], f"Independent loss status {k} differs in group {group}, birth {key[0]}")
        arms, common, j_common, end = paid_at(initial, j, baseline, j_trace, suffix, index)
        drawn = draws[index]
        baseline_matched = own["same_input"] and {"M", "D"} <= set(own["exclusive"]) and bool(common)
        j_matched = own["raw_three"] and "omit_J" in arms
        three_paid = j_matched and baseline_matched and drawn in common & j_common
        need(list(drawn) == published["drawn_pair"] and three_paid == published["paid_three"] == j_use["passes"]
             and j_matched == j_use["J_paid_matched"] and (published["baseline_paid"] is None or baseline_matched == published["baseline_paid"]),
             "The paid three-cut result disagrees on reached eligibility or the exact final payer")
        whole = full_match(arms, end, own, source, loss, suffix[index], drawn) if three_paid else None
        qualifies = bool(whole and whole["classification"]["full_match"])
        need(qualifies == published["primary"] == j_use["full_passes"], "A paid case changes the first full direct result")
        results.append(own | {"birth": key[0], "N": suffix[index], "actual_final_payer": drawn,
                              "baseline_reaches": "actual" in arms, "J_reaches": "omit_J" in arms,
                              "baseline_common": sorted(common), "J_common": sorted(j_common), "actual_pair_available_everywhere": drawn in common & j_common,
                              "paid_three": three_paid, "full_direct": qualifies, "matched_endpoint": whole})
    hits = [row for row in results if row["full_direct"]]
    if hits:
        hit, elected = hits[0], summary["decision"]
        need(elected and hit["birth"] == elected["birth"] == len(births) and tuple(elected["axes"]) == hit["axes"]
             and tuple(elected["signs"]) == hit["signs"], "A different qualifying case stopped the history")
    else:
        need(summary["decision"] is None and len(suffix) == 96, "An opened history stops early without a qualifying case")
    return {"group": group, "donor": donor_ref, "enrollment": growth_ref, "source": source_ref, "history": history_ref,
            "panels": panels_ref, "summary": summary_ref, "source_age": age, "terminal_birth": len(births),
            "actual_payer_J": j_trace, "baseline": baseline, "losses": results, "full_direct": bool(hits)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--donors", required=True)
    parser.add_argument("--enrollment", required=True)
    parser.add_argument("--outcome", required=True)
    parser.add_argument("--groups", nargs="+", type=int, required=True)
    args = parser.parse_args()
    need(args.groups == sorted(set(args.groups)), "Use the sealed group order")
    started = perf_counter()
    reports = []
    for i in args.groups:
        report = reconcile(args.donors, args.enrollment, args.outcome, i)
        reports.append(report)
        actual = report["actual_payer_J"]["first_failure"]
        print(json.dumps({"group": i, "losses": len(report["losses"]), "full_direct": report["full_direct"],
                          "J_first_failure": (actual["birth"], actual["reason"], actual["drawn_payer"]) if actual else None,
                          "baseline_first_failures": {arm: r["trace"]["first_failure"] for arm, r in report["baseline"].items()}}), flush=True)
    name = "later_replay_" + "_".join(map(str, args.groups))
    emit(name, {"design": DESIGN, "code": CODE, "donor_seal": args.donors, "source_seal": args.enrollment,
                "outcome_seal": args.outcome, "groups": reports})
    print(f"{perf_counter() - started:.2f} seconds")


if __name__ == "__main__":
    main()
