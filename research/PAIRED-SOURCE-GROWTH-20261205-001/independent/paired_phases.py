"""Check prospective first-source and first-repeat choices at their separate Git seals."""

from collections import Counter

from paired_inputs import ARTIFACT, GROUPS, at_contract, descendants, groups_with, path, raw_growth, read_at, require, write
from paired_reader import cut_rosters, diagnostics_at_K, earliest_repeat, literal_state
from audit_later import read_selected_source
from audit_phases import assert_witness, audit_formation
from direct_sources import first_funded_source
from relations370 import Project, digest


def enrolled_group(group, donor, seal):
    record = read_at(seal, path("enrollment", group))
    census = read_at(seal, path("formation-readings", group, zipped=True))
    private = read_at(seal, path("source-control", group, zipped=True))
    base, births, payers, clock = raw_growth(group, donor, record, "enrollment")
    require(private["group"] == group and private["stage_sha256"] == digest(base + births), "Source controls are for a different group or stage")
    verified = audit_formation(base, births, payers, "deep", census, record["decision"])
    computed = first_funded_source(base, births, payers, census, verified, record["decision"])
    checked = 0
    chosen = verified["selected"]
    if chosen:
        require(record["stop"] == "observer" and private["source_decision"] == record["decision"], "The first source is not the exact frozen stop")
        source = private["source"]
        q, m, d = chosen["axes"], chosen["birth"], chosen["lower_index"]
        require(source["base"] == donor["base"] and source["births"] == record["births"] and source["source_offer"] == record["accepted_events"][-1],
                "The source explanation changes the prefix or actual source offer")
        for role, roster, erased in (("omit_source_witnesses", base + births[:m - 1], births[m - 1]),
                                     ("omit_lower_witnesses", base[:d] + base[d + 1:] + births, base[d])):
            for sign, witness in zip(chosen["forbidden"], source[role], strict=True):
                assert_witness(witness, roster, q, sign, erased)
                checked += 1
    else:
        require(record["stop"] == "cap" and "source" not in private, "The source stage stopped without selection or the cap")
    return record, {"group": group, "exact_first_source": chosen, "physical_trace": clock, "complete_formation": verified,
                    "lawful_control_and_first_funded_source": computed, "saved_signed_source_models_checked": checked}


def sources(freeze, donors, enrollment):
    descendants(freeze, donors, enrollment)
    at_contract(freeze)
    require(not groups_with(enrollment, "repeat") and not groups_with(enrollment, "later"), "Second sources or later uses were exposed at the first source seal")
    index = read_at(enrollment, f"{ARTIFACT}/enrollment-summary.json")["groups"]
    by_group = {x["group"]: x for x in index}
    require(len(index) == len(by_group) == len(GROUPS), "Some registered group lacks a source disposition")
    outcomes, totals = [], Counter()
    for i in GROUPS:
        issued = by_group[i]
        roster = read_at(donors, path("donors", i))
        if roster["outcome"] != "selected":
            require(issued.get("M") is None, "An exhausted donor has a selected source")
            outcomes.append({"group": i, "M": None, "reason": "no_donor"})
            continue
        closed, receipt = enrolled_group(i, roster, enrollment)
        chosen = receipt["exact_first_source"]
        require(issued["decision"] == closed["decision"] and issued["M"] == (chosen["birth"] if chosen else None)
                and issued["accepted"] == closed["terminal_birth"] and issued["draws"] == len(closed["raw"]) and issued["stage_sha256"] == closed["stage_sha256"],
                "The source summary changes the first selected M or the reached raw denominator")
        detail = receipt["complete_formation"]
        require(issued["attempts"] == dict(Counter(row["status"] for row in detail["attempts_in_order"])), "Source rejection tallies differ")
        totals.update(detail["counts"])
        outcomes.append({"group": i, "M": chosen, "reached_births": closed["terminal_birth"], "raw_draws": len(closed["raw"]),
                         "counts": detail["counts"], "receipt": write(f"formation_group_{i}.json.gz", receipt, compressed=True)})
        print(f"Source group {i} through {closed['terminal_birth']}", flush=True)
    return {"freeze": freeze, "donors": donors, "enrollment": enrollment, "totals": dict(totals), "groups": outcomes}


def k_cut_roster(base, births, m, age):
    return base + births[:m - 1] + births[m:age]


def exact_repeat_trace(group, donor, enrollment, record, private):
    base, births, payers, clock = raw_growth(group, donor, record, "repeat", enrollment)
    source = read_selected_source(enrollment)
    m, q, values = source["birth"], source["axes"], source["forbidden"]
    require(private["group"] == group and private["stage_sha256"] == digest(base + births)
            and record["enrollment_birth"] == m and record["enrollment_decision"] == enrollment["decision"],
            "The repeat phase replaced or changed its frozen enrolling source")
    earliest, sequence = earliest_repeat(base, births, source)
    pair = private["pair"]
    require(not pair["uses"] and pair["initial_raw"] == donor["base"] + enrollment["births"], "Later readings were visible in the K-selection record")
    chosen = record["decision"]
    require(chosen == pair["first_repeat"] and (chosen is not None) == (earliest is not None), "The first qualifying K differs from the issued stop")
    models_at_K = 0
    for label, stage_read in zip(pair["steps"], sequence[1:], strict=True):
        age = stage_read["birth"]
        require(label["birth"] == age and tuple(label["knot"]) == births[age - 1] and tuple(label["drawn_pair"]) == payers[age - 1],
                "The narrow source-only panel changes a raw legal payer, knot or birth")
        for when, actual in (("before", sequence[age - m - 1]), ("after", stage_read)):
            claim = label[f"source_M_off_{when}"]
            require(set(claim) == set(values), "A repeat reading changes its two fixed original signs")
            for value in values:
                saved = claim[value]
                require((saved is not None) == (actual["signed_states_omit_M"][value] is not None), "The fixed M omission source signs differ")
                if saved is not None:
                    roster = k_cut_roster(base, births, m, actual["birth"])
                    assert_witness(saved, roster, q, value, births[m - 1])
                    models_at_K += 1
    first_source_controls = None
    if earliest:
        k = earliest["birth"]
        require(chosen["birth"] == k and tuple(chosen["knot"]) == earliest["knot"] and tuple(chosen["drawn_pair"]) == payers[k - 1]
                and chosen["offer"] == record["accepted_events"][-1] and record["stop"] == "observer", "The recorded K identity or stop differs")
        first_source_controls = diagnostics_at_K(base, births, source, earliest)
        joint = cut_rosters(base, births, k, source, earliest)["omit_M_K"]
        for value, saved in pair["steps"][-1]["double_Q_witnesses"].items():
            exact = literal_state(int(saved["actual_state_hex"], 16), joint[0], q, value)
            require(exact and first_source_controls["omit_M_K"]["signed"][value]["possible"], "A claimed double-omission source state fails at K")
            models_at_K += 1
    else:
        require(record["stop"] == "cap" and len(births) == m + 64, "A history without its K stops early")
    return {"group": group, "source": source, "first_K": earliest, "complete_K_signs": sequence, "physical_trace": clock,
            "all_saved_source_only_sign_witnesses_checked": models_at_K, "signed_controls_at_K": first_source_controls}


def repeats(freeze, donor_seal, source_seal, repeat_seal):
    descendants(freeze, donor_seal, source_seal, repeat_seal)
    require(not groups_with(repeat_seal, "later"), "A later use was opened before every K disposition was frozen")
    index = read_at(repeat_seal, f"{ARTIFACT}/repeat-summary.json")["groups"]
    expected = {x["group"]: x for x in index}
    require(len(expected) == len(index) == len(GROUPS), "The first-K seal lacks distinct dispositions for all eight groups")
    result = []
    for group in GROUPS:
        issued = expected[group]
        if group not in groups_with(repeat_seal, "repeat"):
            require(issued.get("K") is None and issued.get("skipped"), "An unopened first-K stream has a scored K")
            result.append({"group": group, "K": None, "reason": issued["skipped"]})
            continue
        donor = read_at(donor_seal, path("donors", group))
        enrollment = read_at(source_seal, path("enrollment", group))
        repeat = read_at(repeat_seal, path("repeat", group))
        control = read_at(repeat_seal, path("repeat-control", group, zipped=True))
        body = exact_repeat_trace(group, donor, enrollment, repeat, control)
        first = body["first_K"]
        require(issued["M"] == enrollment["terminal_birth"] and issued["K"] == (first["birth"] if first else None)
                and issued["end"] == repeat["terminal_birth"] and issued["decision"] == repeat["decision"]
                and issued["accepted"] == len(repeat["new_accepted_events"]) and issued["draws"] == len(repeat["raw"]) - len(enrollment["raw"])
                and issued["source"] == enrollment["decision"]["source"] and issued["founder"] == enrollment["decision"]["founder"]
                and issued["stage_sha256"] == repeat["stage_sha256"],
                "The first-K disposition changes the chronological stop or effective denominators")
        body["end_source_states"] = end_source_words(donor, repeat, body, issued["source_signs_at_end"])
        result.append({"group": group, "M": issued["M"], "K": first, "reached_births": issued["accepted"], "draws": issued["draws"],
                       "receipt": write(f"repeat_group_{group}.json.gz", body, compressed=True)})
        print(f"Repeat group {group} through {issued['end']}, K={issued['K']}", flush=True)
    return {"freeze": freeze, "donors": donor_seal, "enrollment": source_seal, "repeat_seal": repeat_seal, "groups": result}


def end_source_words(donor, repeat, body, issued):
    base, births = tuple(map(tuple, donor["base"])), tuple(map(tuple, repeat["births"]))
    source, first = body["source"], body["first_K"]
    m, q, values = source["birth"], source["axes"], source["forbidden"]
    d, j = source["lower_index"], source["prior_introduction"]["birth"]
    actual = {"keep_M_K": (base + births, ())}
    if first:
        actual.update(cut_rosters(base, births, len(births), source, first))
    else:
        actual.update(omit_M=(k_cut_roster(base, births, m, len(births)), (births[m - 1],)),
                      omit_D=(base[:d] + base[d + 1:] + births, (base[d],)),
                      omit_J=(base + births[:j - 1] + births[j:], (births[j - 1],)))
    require(set(actual) == set(issued), "The terminal source panel omits a designated literal cut")
    out = {}
    for label, (roster, removed) in actual.items():
        out[label] = []
        with Project(roster) as qcheck:
            for value in values:
                state = qcheck.obtain(q, value)
                saved = issued[label][value]
                require((state is None) == (saved is None), "One terminal source word table differs from the released state")
                if saved:
                    assert_witness(saved, roster, q, value, removed[0] if len(removed) == 1 else None)
                    out[label].append(value)
    return out
