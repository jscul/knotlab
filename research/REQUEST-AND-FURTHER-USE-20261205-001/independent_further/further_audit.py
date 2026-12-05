"""Reconcile sealed suffix readouts, full states, and matched chronology."""

from collections import Counter
from subprocess import check_output

from fresh_control import FORKS, first_template, lift, mapped, project
from further_inputs import ARTIFACT, GROUPS, ROOT, chain, check_contract, compare_suffix_ledger, save, seed_for
from further_reading import (AGE, Q, Q_EXCLUDED, ORIGINALS, ORIGINAL_MASK, R, R_EXCLUDED, Glucose4, Project, blocked,
                             clauses, digest, held, known_parent, literal_state, mask, names, obeys, read_at, require,
                             stripped, suffix_readings, word)


DEFINITION = "1865be41f100416b3ee205ed5c7f5e4cf2a77a4f"
ANCESTOR_KEYS = {"M": "omit_M", "K": "omit_K", "MK": "omit_M_and_K", "D": "omit_D", "J": "omit_J"}
COUNTS = ("panels", "direct", "changed", "changed_direct", "lost_words", "lost_words_direct", "exact", "exact_direct")


def path(branch, group):
    return f"{ARTIFACT}/{branch}/group-{group}.json" + (".gz" if branch == "readings" else "")


def event_key(row):
    given = row.get("lost") or row["words"]
    return row["birth"], row["holder"], row.get("replaced_slot", row.get("slot")), given[0]


def availability(words):
    return sum(1 << int(w, 2) for w in words)


def exact_ids(stage, axes, value):
    found = set()
    with Glucose4(bootstrap_with=clauses(stage)) as solver:
        for_literals = held(axes, value)
        while solver.solve(assumptions=for_literals):
            u = sum(1 << (n - 1) for n in solver.get_model() if n > 0) & ORIGINAL_MASK
            require(u not in found, "A supposedly independent signed original identity was counted twice")
            found.add(u)
            solver.add_clause([-n for n in held(ORIGINALS, word(u, ORIGINALS))])
    return sorted(found)


def check_exact_originals(issued, computed, axes, before, after):
    checked = 0
    for label, packet in zip(computed["lost"], issued, strict=True):
        summary = computed["both_signed_intact_cohorts"][label]
        require(packet["word"] == label and packet["sibling"] == summary["sibling"]
                and packet["cohort"] == summary["supporting_originals"]["count"] and packet["passes"] == summary["all_survive_with_same_retained"],
                "The exact size, sibling or universal original-input result differs")
        groups = {"sibling": summary["classifications"]["same_retained_values_sibling"], "erased": summary["classifications"]["original_erased"],
                  "changed_32_both": summary["holder_fates_requiring_changed_32"]["both_holder_values"],
                  "changed_32_old": summary["holder_fates_requiring_changed_32"]["old_holder_value_only"],
                  "changed_32_opposite": summary["holder_fates_requiring_changed_32"]["opposite_holder_value_only"]}
        actual = {}
        for mode, row in groups.items():
            if row["count"]:
                for identifier in row["ids"]:
                    actual[int(identifier, 16)] = mode
        require(actual == {row["input"]: row["class"] for row in packet["rows"]}
                and len(packet["rows"]) == len(actual) and packet["counts"] == {m: v["count"] for m, v in groups.items() if v["count"]},
                "An issued complete-original identity changes any sibling, different-32, or erasure classification")
        for row in packet["rows"]:
            u = int(row["before"], 16)
            literal_state(u, before, axes, label)
            require(u & ORIGINAL_MASK == row["input"], "One intact earlier state changes its declared complete original input")
            if row["after"] is None:
                require(row["class"] == "erased", "An issued surviving original has no later complete state")
            else:
                v = int(row["after"], 16)
                require(v & ORIGINAL_MASK == row["input"] and obeys(v, tuple(map(mask, after))), "One later state changes its declared original input or violates an actual law")
                if row["class"] == "sibling":
                    require(word(v, axes) == summary["sibling"], "The complete later witness changes a retained name")
                else:
                    require(word(u, (32,)) != word(v, (32,)), "A changed-holder witness retains the same grown distinction 32")
            checked += 1 + (row["after"] is not None)
    return checked


def check_raw_panels(given, expected, roster, axes, signs):
    modes = {"raw": ((), "raw"), "restore_R_restriction": (blocked(R, R_EXCLUDED), "with_R_reimposed"),
             "restore_Q_restriction": (blocked(Q, Q_EXCLUDED), "with_old_Q_reimposed")}
    checked = 0
    assert_axes = tuple(axes)
    for mode, (constraints, tag) in modes.items():
        with Project(roster, constraints) as solver:
            exact = solver.table(assert_axes)
        reported = given[mode]
        require(reported["mask"] == availability(exact), "An allowed-word mask differs in an exact signed cut or reinstatement")
        for value, witness in zip(signs, reported["signed"], strict=True):
            exists = value in exact
            require((witness is not None) == exists and exists == (expected["modes"][tag]["witnesses"][value] is not None),
                    "A saved signed cut or reinstatement changes one verdict")
            if witness:
                state = int(witness["state"], 16)
                literal_state(state, roster, assert_axes, value)
                a, b = word(state, R), word(state, Q)
                require(witness["R"] == a and witness["Q"] == b and witness["input"] == state & ORIGINAL_MASK
                        and (tag != "with_R_reimposed" or a not in R_EXCLUDED) and (tag != "with_old_Q_reimposed" or b not in Q_EXCLUDED),
                        "An issued complete cut state changes an ordered reading, original identity or exclusion")
                checked += 1
    require(given["restores"] == expected["both_restore"] and given["only_R"] == expected["exclusive_via_R"]
            and given["only_Q"] == expected["exclusive_via_old_Q"], "The issued restored word does not require the declared R or Q relation")
    return checked


def compare_exact_case(row, exact, parent, all_births):
    age, axes, signs = exact["birth"], exact["axes"], exact["lost"]
    base, d = parent["base"], parent["lower_index"]
    require(event_key(row) == event_key(exact) and row["local_birth"] == age - AGE and tuple(row["law"]) == exact["knot"]
            and tuple(row["axes"]) == axes and tuple(row["words"]) == signs and row["direct"] == exact["direct"]
            and row["pre_mask"] == 65535 and row["post_mask"] == 65535 ^ availability(signs)
            and row["retains_32"] == (32 in axes) and row["introduced_after_51"] == (not exact["holder_preexisted_at_51"])
            and row["original_survival"] == exact["all_originals_same_retained"] and row["raw_local"] == exact["raw_primary"]
            and row["primary"] == exact["primary"], "The official exact loss, retained grown name, or local qualification differs")
    ancestry = exact["older_cuts_with_51_retained"]
    strict = ancestry["omit_M_and_K"]["requires_both_source_omissions"] and all(
        ancestry[label]["exclusive_via_R"] and ancestry[label]["exclusive_via_old_Q"] for label in ("omit_M_and_K", "omit_J", "omit_D"))
    require(row["ancestry_raw"] == strict, "The ancestral R versus Q mediation verdict differs")
    dates = {"omit_51": (AGE,), "M": (22,), "K": (30,), "MK": (22, 30), "J": (16,), "D": ()}
    checks = Counter()
    for role, omitted in dates.items():
        stage = stripped(base, all_births, age, omitted, lower=d if role == "D" else None)
        claim = row["cuts"][role]
        raw = exact["literal_51_omission"] if role == "omit_51" else ancestry[ANCESTOR_KEYS[role]]
        checks["issued_signed_cut_states"] += check_raw_panels(claim, raw, stage, axes, signs)
        if role == "omit_51" and raw["both_restore"]:
            require(claim["returning_inputs"] == {value: exact_ids(stage, axes, value) for value in signs},
                    "An exact original cohort under the literal 51 omission differs")
            checks["restoration_cohort_checks"] += 2
    checks["issued_complete_original_support_states"] += check_exact_originals(row["cohorts"], exact, axes, base + all_births[:age - 1], base + all_births[:age])
    return checks


def verify_fork_root(saved, planned):
    require(saved["eligible_pairs"] == list(map(list, planned["eligible_original_pairs"])), "The paid fork was selected from another menu")
    first = planned["selected"]
    selection = saved["selection"]
    require(first is not None and selection["pair"] == list(first["anchors"])
            and selection["shared_laws"] == list(map(list, first["sponsors"]))
            and selection["private_names"] == [40, 41] and selection["local_lift_words_checked"] == 8
            and selection["final_writes"]["true"] == [[7, 19, 32], [7, 19]]
            and selection["final_writes"]["null"] == [list(first["null_knot"]), [40, 41]], "The true or matched null fork changes its writes, payer, or fresh names")
    for got, want in zip(saved["attempts"], planned["attempts"], strict=True):
        require(got["pair"] == list(want["anchors"]) and len(got["shared_steps"]) == len(want["steps"])
                and set(got["arms"]) == set(want["forks"]), "The paid template tries another order or skips a tighter predecessor")
        for old, independently in zip(got["shared_steps"], want["steps"].values(), strict=True):
            require(tuple(old["knot"]) == independently["law"] and old["passes"] == independently["passes"], "A sponsor-stage gate differs")
        for label, row in got["arms"].items():
            require(row["passes"] == want["forks"][label]["passes"], "One source-stage fork's whole-gate result differs")
    return len(planned["attempts"])


def verify_missing_word(given, stage):
    if given is None or given["passes"]:
        return
    axes, value = tuple(given["missing_triple"]), given["missing_word"]
    require(len(axes) == 3 and set(axes) <= names(stage) and (axes not in stage or len(set(value)) == 2),
            "A private-gate refusal claims a word the global gate does not require")
    with Project(stage) as predicted:
        require(predicted.obtain(axes, value) is None, "The alleged globally required refusal word has a full satisfying state")


def verify_fork_history(saved, computed, plan, suffix):
    verify_fork_root(saved, plan)
    current = dict(plan["root_rosters"])
    failures = computed["first_failures"]
    exact_end = True
    for old, raw in zip(saved["retained_steps"], computed["steps"], strict=True):
        require(old["birth"] == raw["birth"] and old["both_arms_lawful"] == raw["both_lawful_at_N"], "One fork reaches a different chronological comparison age")
        for label in FORKS:
            given = old["arms"][label]
            row = raw["comparison_steps"].get(label)
            if row is None:
                require(not given["passes"] and given["status"] == "already_refused" and given["first_refusal_birth"] == failures[label]["birth"],
                        "An unavailable matched branch resumes after its first refusal")
                exact_end = False
                continue
            require(given["passes"] == row["passes"] and tuple(given["knot"]) == row["law"] and tuple(given["intended_payer"]) == row["payer"]
                    and given["before_sha256"] == row["before_sha256"]
                    and given["funding"]["original_pair_retained"] == bool(row["donors"]), "A paid fork changes its whole gate, exact drawn pair, or roster")
            if row["passes"]:
                current[label] += (row["law"],)
            else:
                require(saved["first_refusal"][label]["birth"] == old["birth"], "The first matched refusal differs")
                verify_missing_word(given.get("gate"), current[label] + (row["law"],))
                exact_end = False
    require(saved["arms_lawful"] == {x: x not in failures for x in FORKS} and exact_end == (not failures), "The terminal fork flags disagree")
    require(saved["last_lawful_stage_sha256"] == {x: digest(current[x]) for x in FORKS}, "A reported fork endpoint includes an unaccepted law")
    return len(computed["steps"])


def verify_bare_history(saved, computed, parent):
    phase = computed["erased_51_chronology"]
    fail = phase["first_failure"]
    report = saved["bare_failure"]
    require((fail is None) == (report is None), "Both exact bare-cut paths do not show the same absence or first failure")
    if fail:
        require(fail["birth"] == report["age"] and tuple(report["payer"]) == fail["payer"] and bool(fail["donors"]) == report["held"],
                "The first inability to pay the exact drawn pair in the literal-51 omission differs")
        before = parent["base"] + parent["prefix"][:-1] + tuple(r["law"] for r in phase["attempted_steps"][:-1])
        verify_missing_word(report["gate"], before + (fail["law"],))
    for raw, item in zip(phase["attempted_steps"], saved["prefix"]):
        marked = item["omit_51"]
        require(marked["age"] == raw["birth"] and tuple(marked["payer"]) == raw["payer"] and marked["held"] == bool(raw["donors"])
                and bool(marked["gate"] and marked["gate"]["passes"]) == raw["passes"], "An earlier bare-omission paid step differs")
    require(all(v["omit_51"] is None for v in saved["prefix"][len(phase["attempted_steps"]):]), "A failed bare omission resumes after its initial refusal")


def panel_tally(verified):
    edge = verified["law"]
    counts = Counter()
    for panel in verified["readings"]:
        direct = panel["holder"] in edge
        counts["panels"] += 1
        counts["direct"] += direct
        n = 2 * len(panel["lost_representatives"])
        if n:
            counts["changed"] += 1
            counts["changed_direct"] += direct
            counts["lost_words"] += n
            counts["lost_words_direct"] += n if direct else 0
        if len(panel["before"]) == 16 and len(panel["after"]) == 14:
            counts["exact"] += 1
            counts["exact_direct"] += direct
    return counts


def verify_paid_case(given, raw, parent, plan, suffix, stopped):
    if not raw["raw_primary"]:
        require(given is None, "A comparison was credited without a full raw local case")
        return 0
    age, axes, signs = raw["birth"], raw["axes"], raw["lost"]
    require(given["birth"] == age and tuple(given["axes"]) == axes and tuple(given["loss_words"]) == signs
            and bool(given["passes"]) == raw["fresh_pair_payments_through_L"], "The signed matched fresh-pair result is attached to a different candidate")
    count = 0
    for label in FORKS:
        live = label not in stopped or age < stopped[label]["birth"]
        reported = given["arms"][label]
        require((reported is not None) == live, "A failed fresh control contributes a current table")
        if not live:
            continue
        accepted = suffix[:age - AGE]
        underlying = parent["base"] + (parent["prefix"] if label == "true" else parent["prefix"][:-1]) + accepted
        private = plan["root_rosters"][label] + tuple(mapped(k) for k in accepted)
        for mode, signature in reported["modes"].items():
            for value, packet in signature.items():
                exists = label == "null" and mode == "raw"
                require((packet is not None) == exists, "The signed true or null projection changes under the exact R exclusions")
                if not exists:
                    continue
                ordinary = int(packet["physical_state_hex"], 16)
                augmented = int(packet["paid_state_hex"], 16)
                reduced = int(packet["projected_paid_state_hex"], 16)
                prescribed = int(packet["canonical_paid_lift_hex"], 16)
                a = plan["selected"]["anchors"][0]
                require(prescribed == lift(ordinary, a) and project(augmented) == reduced and project(prescribed) == ordinary,
                        "A saved private state projects to different complete real values")
                for value_hex in (ordinary, reduced):
                    literal_state(value_hex, underlying, axes, value, parent["prefix"][-1])
                    require(word(value_hex, R) in R_EXCLUDED, "A supposedly exclusive paid witness uses an allowed R word")
                for shifted in (augmented, prescribed):
                    literal_state(shifted, private, mapped(axes), value)
                count += 4
    return count


def group_audit(group, seal, parent, planned):
    body = read_at(seal, path("physical", group))
    release = read_at(seal, path("readings", group))
    given, suffix, payers, trace = compare_suffix_ledger(group, body, parent)
    exact = suffix_readings(given, suffix, payers, planned)
    require(release["index"] == group and release["registered_seed"] == seed_for(group) and release["draws"] == len(body["raw"])
            and release["end_local"] == len(suffix) and release["end_absolute"] == AGE + len(suffix)
            and release["winner"] == body["decision"], "The released readouts describe another physical suffix or stop")
    verify_bare_history(release, exact, parent)
    verify_fork_history(release["fresh_pair"], exact["true_and_fresh_null_chronology"], planned, suffix)
    totals, checked = Counter(), Counter()
    for old, native in zip(release["prefix"], exact["reading_panels"], strict=True):
        age = native["birth"]
        require(old["birth"] == age and old["local_birth"] == age - AGE and tuple(old["law"]) == native["law"]
                and tuple(old["payer"]) == payers[age - AGE - 1], "One readout occurs on another native draw")
        fields = panel_tally(native)
        require(all(old["counts"].get(k, 0) == fields[k] for k in COUNTS), "One full exact panel, four-name slot or complementary loss tally differs")
        totals.update(fields)
    require(all(release["tally"].get(k, 0) == totals[k] for k in COUNTS), "The suffix reading count changes the reached denominator")
    cases = [q for q in exact["all_complementary_losses"] if q["exact_16_to_14"]]
    births = parent["prefix"] + suffix
    found = exact["first_primary"]
    for quoted, local in zip(release["losses"], cases, strict=True):
        require(quoted["payer"] == list(payers[local["birth"] - AGE - 1]), "An exact signed reading cites a different drawn pair")
        checked.update(compare_exact_case(quoted, local, parent, births))
        checked["paid_full_state_witnesses"] += verify_paid_case(quoted["private"], local, parent, planned, suffix,
                                                                 exact["true_and_fresh_null_chronology"]["first_failures"])
    if found is not None:
        expected = {"birth": found["birth"], "local_birth": found["birth"] - AGE, "law": list(found["knot"]),
                    "holder": found["holder"], "slot": found["replaced_slot"], "axes": list(found["axes"]), "words": list(found["lost"])}
    else:
        expected = None
    require(release["winner"] == expected and body["stop"] == ("observer" if expected is not None else "cap"),
            "The independently found earliest full paid case differs from the reached stop")
    return {"seal": seal, "group": group, "native_physical_replay": trace, "labelled_exact_counts": dict(totals),
            "issued_complete_states_checked": dict(checked), "exact_replay": exact, "winner": expected}


def opened_in(seal):
    root = f"{ARTIFACT}/physical"
    files = set(check_output(["git", "ls-tree", "-r", "--name-only", seal, root], cwd=ROOT, text=True).splitlines())
    return [i for i in GROUPS if path("physical", i) in files]


def audit_release(seal, *, complete=False):
    chain(DEFINITION, seal)
    check_contract(DEFINITION)
    parent = known_parent()
    template = first_template(parent)
    reached = opened_in(seal)
    require(reached and reached == list(range(len(reached))), "The suffix results skip an earlier registered group")
    summary, totals, winner = [], Counter(), None
    for i in reached:
        require(winner is None, "A fresh group was opened after a verified primary")
        result = group_audit(i, seal, parent, template)
        result["receipt"] = save(f"group_{i}_checked.json.gz", result, compressed=True)
        totals.update(result["labelled_exact_counts"])
        replayed = result["exact_replay"]
        winner = result["winner"]
        diagnostic = [{k: r[k] for k in ("birth", "holder", "axes", "lost", "holder_preexisted_at_51", "direct", "raw_primary", "primary",
                                                   "ancestral_raw_pass", "all_originals_same_retained", "both_signed_intact_cohorts")}
                      for r in replayed["all_complementary_losses"] if r["raw_primary"] or r["literal_51_omission"]["exclusive_via_R"]]
        summary.append({"group": i, "trace_bounds": replayed["trace_bounds"], "physical_counts": result["native_physical_replay"]["dispositions"],
                        "exact_readings": result["labelled_exact_counts"], "first_R_re_exclusion": replayed["fixed_cut_R_liveness"]["first_R_re_exclusion"],
                        "bare_cut_first_failure": replayed["erased_51_chronology"]["first_failure"],
                        "true_null_first_failures": replayed["true_and_fresh_null_chronology"]["first_failures"],
                        "strict_or_close_R_cases": diagnostic, "decision": winner, "group_detail": result["receipt"]})
        print(f"Group {i}, {result['labelled_exact_counts']['panels']} panels through absolute {replayed['trace_bounds'][-1]}", flush=True)
    if complete:
        require(winner is not None or len(reached) == len(GROUPS), "The final sample has a missing group without a registered stop")
    return {"definition": DEFINITION, "seal": seal, "conditional_parent_sha256": parent["full_stage_sha256"],
            "fixed_paid_pair": template["selected"]["anchors"], "opened": reached, "counts": dict(totals), "groups": summary, "decision": winner}
