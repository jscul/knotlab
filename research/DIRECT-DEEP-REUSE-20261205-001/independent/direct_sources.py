"""Reconcile every reached source rank before opening any later continuation."""

from collections import Counter

from actual_comparison import matched_stage, paid_introduction
from audit_phases import assert_witness, audit_formation
from direct_inputs import (ARTIFACT, GROUPS, contract_at, descendants, groups_with, path, physical_history, read_at, require, write)
from paid370 import PaidSourceAudit
from relations370 import digest


def verify_baseline_choice(given, plan, law):
    got = plan["selected"]
    replaced, = set(law) - {got["h"], got["t"]}
    expected = {"t": got["t"], "h": got["h"], "c": got["c"], "replaced": replaced,
                "private_names": list(got["private_names"]), "sponsors": list(map(list, got["sponsors"])), "substitute": list(got["substitute"])}
    require(given == expected, "The independently checked first standard private source changes")


def j_choice(replay, given, drawn):
    a, b = drawn
    g = replay["founder"]
    require(given == {"a": a, "b": b, "r": g, "g": g, "mapped_g": g + 1,
                      "template": list(map(list, replay["sponsor_laws"])), "payers": [[a, b], [a, g]]},
            "A source attempt changes the chosen smaller anchor, private names or actual paying pair")


def first_funded_source(base, births, payers, formation, raw, decision):
    by_age, checked_j = {}, {}
    passed = None
    receipts = []
    for actual, raw_row in zip(formation["attempts"], raw["attempts_in_order"], strict=True):
        if not any(row["raw_passes"] for row in raw_row["founders"]):
            continue
        i = actual["starting_index"]
        age = actual["source_birth"]
        if age not in by_age:
            by_age[age] = PaidSourceAudit(base, births[:age], payers[:age])
        inherited = by_age[age].first_paid(tuple(actual["quartet"]), i)
        status = "funded_comparison_source" if inherited["passes"] else inherited["status"]
        require(actual["baseline_status"] == status, "A source candidate enters a different baseline comparison status")
        receipts.append({"source": raw_row["key"], "baseline": status, "J_tests": []})
        if not inherited["passes"]:
            require(actual["status"] == status and all("status" not in r for r in actual["founders"]),
                    "The source advances to its J comparison despite a failed baseline")
            continue
        found = None
        for row, independent in zip(actual["founders"], raw_row["founders"], strict=True):
            if not independent["raw_passes"]:
                continue
            j = independent["founder_birth"]
            p = (age, j)
            if p not in checked_j:
                checked_j[p] = paid_introduction(base, births[:age], payers[:age], j, record_steps=False)
            compared = checked_j[p]
            found_status = ("funded_through_M" if compared["passes"] else "retained_real_step_failed"
                            if compared["first_failure"]["role"] == "retained" else "inserted_step_failed")
            require(row["status"] == found_status, "One ranked introduction has a different exact-drawn payer or gate result")
            j_choice(compared, row["selection"], payers[j - 1])
            receipts[-1]["J_tests"].append({"founder": independent, "status": found_status, "failure": compared["first_failure"]})
            if compared["passes"]:
                found = independent, inherited, compared
                break
        expected = "selected" if found is not None else "no_lawful_actual_payer_J_comparison"
        require(actual["status"] == expected, "The rank stops before or advances after the first paid source")
        if found is not None:
            earlier, inherited, compared = found
            require(decision is not None and passed is None and raw_row["key"] == decision["source"]
                    and all(earlier[k] == v for k, v in decision["founder"].items()), "A later source identity replaces the first fully eligible tuple")
            verify_baseline_choice(decision["baseline"], inherited, births[age - 1])
            j_choice(compared, decision["J_choice"], payers[earlier["founder_birth"] - 1])
            passed = raw_row["key"], earlier, compared
    require((passed is not None) == (decision is not None), "The independently funded source disposition differs")
    match = None
    if passed is not None:
        selected, earlier, compared = passed
        q, forbidden = tuple(selected["quartet"]), selected["old_excluded"]
        J, g, a = tuple(earlier["founder_knot"]), earlier["grown_name"], compared["smaller"]
        match = matched_stage(base + births, compared["bare_J_omission_roster"], compared["paid_roster"], J, g, a, q, forbidden, q)
        require(all(w not in match["intact"] and w in match["paid_omit_J"] and w not in match["paid_with_Q"] for w in forbidden),
                "Reinstating the old Q reading does not remove both restored original source words")
    return {"all_expensive_private_ranks_checked": receipts, "matched_source_Q_under_literal_and_paid_J": match}


def source_group(group, donor, enrollment_seal):
    ep = path("enrollment", group)
    rd = path("formation-readings", group, zipped=True)
    saved = read_at(enrollment_seal, path("source-control", group, zipped=True))
    require(saved["enrollment"]["path"] == ep and saved["formation_readings"]["path"] == rd,
            "The source links point to another sample or accepted tape")
    history = read_at(enrollment_seal, ep, saved["enrollment"]["sha256"])
    census = read_at(enrollment_seal, rd, saved["formation_readings"]["sha256"])
    base, births, payers, chronology = physical_history(group, donor, history, "enrollment")
    require(census["group"] == group and saved["stage_sha256"] == digest(base + births), "The source evidence identifies another group or physical stage")
    exact = audit_formation(base, births, payers, "deep", census, history["decision"])
    funded = first_funded_source(base, births, payers, census, exact, history["decision"])
    selected = exact["selected"]
    states = Counter()
    if selected:
        require(history["stop"] == "observer" and saved["source_decision"] == history["decision"], "The first selected source is not the physical stop")
        m, d = selected["birth"], selected["lower_index"]
        q, lost = selected["axes"], selected["forbidden"]
        source = saved["source"]
        require(source["source_offer"] == history["accepted_events"][-1] and source["stage_sha256"] == digest(base + births)
                and source["base"] == donor["base"] and source["births"] == history["births"], "A published source changes the authentic accepted history")
        for key, stage, removed in (("omit_source_witnesses", base + births[:m - 1], births[m - 1]),
                                    ("omit_lower_witnesses", base[:d] + base[d + 1:] + births, base[d])):
            for seen, value in zip(source[key], lost, strict=True):
                assert_witness(seen, stage, q, value, removed)
                states[key] += 1
    else:
        require(history["stop"] == "cap" and "source" not in saved, "A group stops earlier than its first funded enrollment")
    return history, {"group": group, "exact_physical_chronology": chronology, "exact_source_ranking": exact, "funded_source_ranking": funded,
                     "public_issued_source_witnesses_checked": dict(states)}


def source_sample(freeze, donor_seal, enrollment_seal):
    descendants(freeze, donor_seal, enrollment_seal)
    contract_at(freeze)
    require(not groups_with(enrollment_seal, "later"), "A future stage was recorded in the sealed selection revision")
    index = read_at(enrollment_seal, f"{ARTIFACT}/enrollment-summary.json")["groups"]
    require([r["group"] for r in index] == list(GROUPS), "The source seal lacks some of the eight complete independent dispositions")
    totals = Counter()
    group_rows = []
    for group, row in enumerate(index):
        donor = read_at(donor_seal, path("donors", group))
        if donor["outcome"] != "selected":
            require(not row.get("selected"), "A continuation source uses an ineligible donor")
            group_rows.append({"group": group, "status": "no_eligible_donor"})
            continue
        receipts = row["receipts"]
        require({v["path"] for v in receipts} == {path("enrollment", group), path("source-control", group, zipped=True),
                                                path("formation-readings", group, zipped=True)} and len(receipts) == 3,
                "A source rollup points outside its exact group or lacks a source file")
        for ref in receipts:
            read_at(enrollment_seal, ref["path"], ref["sha256"])
        history, detail = source_group(group, donor, enrollment_seal)
        require(row["selected"] == history["decision"] and row["formation_births"] == history["terminal_birth"] and row["formation_draws"] == len(history["raw"]),
                "The enrollment rollup reorders or changes an issued selection and its physical clock")
        receipt = write(f"formation_group_{group}.json.gz", detail, compressed=True)
        raw = detail["exact_source_ranking"]
        totals.update(raw["counts"])
        group_rows.append({"group": group, "selected": raw["selected"], "raw_draws": len(history["raw"]), "counts": raw["counts"], "detailed_receipt": receipt})
        print(f"Group {group} source clock through {history['terminal_birth']}", flush=True)
    return {"design": freeze, "donors": donor_seal, "enrollment": enrollment_seal, "groups": group_rows, "counts": dict(totals)}
