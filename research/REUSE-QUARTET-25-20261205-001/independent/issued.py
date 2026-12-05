"""Reconcile sealed gates, new relations and complete states with the replay."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import os
from subprocess import run
import sys

from gate_census import held, mask, obeys, require, word
from paid import COMMON, SHARED
from readings import FLIP, OLD_LOST, Project, Q, WORDS, canonical
from replay import HERE, ROOT, RESULT_PATH, digest, git_bytes, input_archive, offered, read_at


RESULT_SHA = "b8f9c6d8fe79b01526b44d07d6704119fe3c0a0f726fb72b0fb4e8df3f2d5e19"
REAL_NAMES = {"actual": "A", "omit24": "C", "lower": "L"}
PRIVATE_NAMES = {"lower_off": "cut13_off", "lower_on": "cut13_on"}


def receipt_loader(seal):
    hashes = {}

    def read(reference):
        path = reference.get("path", reference.get("file"))
        require(sha256(git_bytes(seal, path)).hexdigest() == reference["sha256"], f"Issued file digest differs: {path}")
        hashes[path] = reference["sha256"]
        return read_at(seal, path)

    return read, hashes


def catalogue(stage, menu, loaded, syntax):
    def donors(sources):
        return [{"origin": s["origin"], "index": s["index"], "knot": list(s["law"])} for s in sources]

    held_pairs = {}
    for row, saved in zip(menu, loaded["old_offers"], strict=True):
        aliases = [{"held_pair": list(x["pair"]), "third": x["third"], "donors": donors(x["donors"])} for x in row["payers"]]
        require(saved == {"rank": row["rank"], "knot": list(row["knot"]), "aliases": aliases}, "Frozen offer, rank, or payer alias differs")
        for alias in aliases:
            held_pairs[tuple(alias["held_pair"])] = alias["donors"]
    expected_fresh = [{"knot": [*pair, 31], "aliases": [{"held_pair": list(pair), "third": 31, "donors": origins}]}
                      for pair, origins in sorted(held_pairs.items())]
    require(expected_fresh == loaded["fresh_offers"] and len(expected_fresh) == syntax["held_pairs"] == 114,
            "The underlying paid-pair roster differs")
    require(loaded["stage_sha256"] == syntax["stage_sha256"] == digest(stage)
            and syntax["old_offers_sha256"] == digest(loaded["old_offers"])
            and syntax["fresh_offers_sha256"] == digest(loaded["fresh_offers"])
            and syntax["old_supported_pair_third_aliases"] == sum(len(row["payers"]) for row in menu),
            "Roster counts or stable source digests differ")


def actual_gate_receipts(base_stage, given, replayed):
    sys.path.insert(0, str(ROOT/"research/IMMEDIATE-JOINT-23-20261204-001/independent"))
    try:
        from census import check_gate
    finally:
        sys.path.pop(0)
    counts = Counter()
    for issued, independent in zip(given["rows"], replayed, strict=True):
        law = tuple(independent["knot"])
        gate = issued["gate"]
        require(issued["rank"] == independent["rank"] and tuple(issued["knot"]) == law
                and gate["passes"] == independent["gate"]["passes"], "A sealed actual gate differs from the second backend")
        kind, amount = check_gate(base_stage, law, gate)
        counts[kind] += 1
        counts[kind + "_size"] += amount
    return dict(counts)


def full_gate_cover(stage, offer, certificate):
    trial = stage + (offer,)
    written = set(trial)
    labels = sorted({v for k in trial for v in k})
    models = [int(z, 16) for z in certificate["models"]]
    require(certificate["stage_sha256"] == digest(trial) and certificate["names"] == labels
            and len(models) == certificate["model_count"] and digest(certificate["models"]) == certificate["models_sha256"]
            and all(0 <= s <= mask(labels) and obeys(s, tuple(map(mask, trial))) for s in models), "A paid coverage bank fails its exact roster")
    cols = {v: sum(1 << i for i, s in enumerate(models) if (s >> v) & 1) for v in labels}
    domain = (1 << len(models)) - 1
    for a, b, c in combinations(labels, 3):
        left, right = cols[a] ^ cols[b], cols[a] ^ cols[c]
        require(left & right and left & (right ^ domain) and (left ^ domain) & right
                and ((a, b, c) in written or (left ^ domain) & (right ^ domain)),
                "A paid issued bank misses a required projected word")
    return len(models)


def observed_words(sealed, replayed):
    axes = [r["axes"] for r in replayed["baseline_axes"]]
    before = [sum(1 << int(w, 2) for w in r["allowed"]) for r in replayed["baseline_axes"]]
    require(sealed["baseline"]["old_quartet"] == list(Q) and sealed["baseline"]["old_excluded"] == list(OLD_LOST)
            and [q["axes"] for q in sealed["baseline"]["readings"]] == axes
            and [q["before_mask"] for q in sealed["baseline"]["readings"]] == before, "Baseline projections differ")
    decisions = Counter()
    lawful = [c for c in replayed["checked_offer_prefix"] if c["gate"]["passes"]]
    for own, primary in zip(lawful, sealed["arms"], strict=True):
        require(primary["rank"] == own["rank"] and primary["knot"] == own["knot"], "A published reading uses a different lawful offer")
        rows = primary["readings"]
        for i, (r, allowed) in enumerate(zip(rows, own["exact_reading_masks"], strict=True)):
            observed = [v for v in WORDS if allowed & (1 << int(v, 2))]
            tag = ("before_not_free" if before[i] != 65535 else "still_free" if allowed == 65535
                   else "new_knot" if canonical(observed) else "proper_projections_constrained")
            require(r["axes"] == axes[i] and r["before_mask"] == before[i] and r["after_mask"] == allowed and r["classification"] == tag,
                    "An issued quartet table or K1–K3 verdict differs from literal projection")
            decisions[tag] += 1
    return decisions


def model(parts, stage, source, axes, reading):
    raw = int(parts["actual_state_hex"], 16)
    ref = int(parts["reference_state_hex"], 16)
    private = int(parts.get("private_state_hex", "0x0"), 16)
    require(0 <= raw < 2**31 and 0 <= ref < 2**31 and 0 <= private < 2**60 and not (private & (2**31 - 1))
            and word(raw, axes) == reading and word(raw, SHARED) == word(ref, SHARED)
            and obeys(raw | private, tuple(map(mask, stage))) and obeys(ref, tuple(map(mask, source))),
            "A reported exact state violates its real, copied or separately referenced laws")
    return raw


def raw_cases(records, independent, real, source):
    all_witnesses = 0
    for primary, case in zip(records, independent, strict=True):
        law, axes = tuple(case["knot"]), tuple(case["axes"])
        require((primary["rank"], primary["axes"], primary["knot"], primary["holder"], primary["replaced_slot"])
                == (case["rank"], case["axes"], case["knot"], case["holder"], case["replaced_slot"]), "A new loss is misidentified")
        for before, sibling, value in zip(primary["before_witnesses"], primary["intact_siblings"], primary["lost_by_bin"], strict=True):
            saved = case["witnesses"][value]
            prev = model(before, real["A"], source, axes, value)
            model(sibling, real["A"] + (law,), source, axes, saved["sibling_word"])
            require(not obeys(prev, (mask(law),)), "The issued pre-use model survives the nominated actual knot")
            all_witnesses += 2
        for label, ours, actual in (("birth24", "omit24", "C"), ("lower13", "omit_lower13", "L")):
            stage = real[actual] + (law,)
            removed = (5, 22, 28) if actual == "C" else (3, 14, 22)
            with Project(stage) as query:
                for row in primary["cuts"][label]:
                    value = row["reading_word"]
                    status = case["causal"]["signed"][ours][value]
                    compatible = [old for old in OLD_LOST if query.obtain(axes, value, held(Q, old)) is not None]
                    require(compatible == row["compatible_old_forbidden_words"] and bool(compatible) == row["old_quartet_restores"]
                            and status["restored"] == row["restores"] and status["bypasses_old_relation"] == row["still_possible_when_old_quartet_reimposed"],
                            "A primary omission or possible bypass differs from the independent exact call")
                    for slot, expected in (("restored", row["restores"]), ("via_old_quartet", bool(compatible)),
                                           ("bypass", row["still_possible_when_old_quartet_reimposed"])):
                        saved = row[slot]
                        require(bool(saved) == expected, "A resulting signed raw witness is missing")
                        if saved:
                            state = model(saved, stage, source, axes, value)
                            old = word(state, Q)
                            require(old == saved["old_quartet_word"] and not obeys(state, (mask(removed),))
                                    and (slot != "via_old_quartet" or old in OLD_LOST) and (slot != "bypass" or old not in OLD_LOST),
                                    "An issued restoration changes the actual causal omission or old word")
                            all_witnesses += 1
    return all_witnesses


def paid_gate_receipts(primary, winner, private):
    offer = tuple(winner["knot"])
    local = winner["paid"]["payment"]
    require(primary["rank"] == winner["rank"] and tuple(primary["knot"]) == offer and primary["passes"] == local["passes"]
            and primary["selected_paying_pair"] == local["selected"] and primary["stage_order"] == list(private)
            and primary["stage_sha256"] == {k: digest(v) for k, v in private.items()}, "The paid winner changes its five lawful chronological branches")
    alias = primary["nominations"][0]
    need_pair = local["selected"]
    actual_donor = list(primary["nominations"][0]["literal_real_donor_knots_in_all"])
    require(alias["held_pair"] == need_pair and primary["nominations_attempted"] == len(local["attempted_aliases"]) == 1
            and actual_donor == [[3, 25, 30]] and alias["status"] == "passed"
            and all(set(need_pair) <= set(k) for k in actual_donor), "The real paid support is not the archived birth 21 knot")
    for name, rows in primary["static_real_payments"].items():
        corresponding = "omit24" if name == "omit_real24" else "omit_lower13"
        observed = [{"pair": alias["held_pair"], "donors_remaining": [
            {"origin": o["origin"], "index": o["index"], "law": o["knot"]} for o in alias["donors"]
        ]} for alias in rows["aliases"]]
        require(observed == winner["static_donor_effects"][corresponding], "The actual static context removes a different paying law")
    count = 0
    for name, stage in private.items():
        given = primary["gates"][name]
        receipt = given["receipt"]
        require(given["status"] == "passed" and local["whole_gates"][name]["passes"]
                and receipt["passes"] and receipt["base_sha256"] == digest(stage) and tuple(receipt["knot"]) == offer,
                "An inherited private stage or its offered gate differs")
        donor = alias["stages"][name]["payment"]["donors"]
        require([(x["stage_index"], tuple(x["law"])) for x in donor]
                == [(i, k) for i, k in enumerate(stage) if set(need_pair) <= set(k)], "A paid arm's specified payer is absent or reported wrongly")
        count += full_gate_cover(stage, offer, receipt["certificate"])
    return count


def canonical_replay(diagnostics, studies):
    result = {}
    for case in studies:
        slot = case["replaced_slot"]
        retained = case["post"]
        key = f"{slot}-{sum(1 << int(w, 2) for w in retained)}"
        issued = diagnostics[key]
        order = issued["role_order"]
        formula = "; ".join(
            " ".join(name if bit == "0" else "-" + name for name, bit in zip(order, w, strict=True))
            for w in WORDS if w not in retained
        )
        require(formula == issued["cnf"] and issued["allowed_in_role_order"] == retained
                and issued["report"]["is_knot"], "The issued canonical test concerns a different relation")
        printed = run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", formula, "--loops",
                       *(v for i, v in enumerate(order) if i != slot), "--contact", order[slot], "--erasure", "forgetting", "--json"],
                      check=True, capture_output=True, cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT/"tools")})
        row = json.loads(printed.stdout)
        names = row["variables"]
        measured = sorted("".join(w[names.index(v)] for v in order) for w in row["allowed"])
        require(row["is_knot"] and measured == retained, "The native exact knot checker disagrees with the independent literals")
        result[str(case["rank"])] = {"all_proper_projections_free": True, "allowed_word_count": len(measured)}
    return result


def paid_semantics(primary, independent, real, private, source):
    law = tuple(independent["knot"])
    axes = tuple(independent["axes"])
    owned = independent["paid"]
    own_states = owned["complete_states"]
    stages = real | private
    require(primary["rank"] == independent["rank"] and tuple(primary["law"]) == law and tuple(primary["axes"]) == axes
            and tuple(primary["interface"]) == COMMON and primary["passes"], "A different paid reading is attached to the winner")
    counts = Counter()
    for phase, worlds in primary["tables"].items():
        extra = (law,) if phase == "after_25" else ()
        for label, known in worlds.items():
            stage_key = (REAL_NAMES | PRIVATE_NAMES).get(label, label)
            stage = stages[stage_key] + extra
            require(sorted(known) == sorted(owned["full_tables"][phase]["witnesses"][stage_key]), "An issued full paid quadrant differs")
            for value, state in known.items():
                model(state, stage, source, axes, value)
                counts["quartet_models"] += 1

    def scan(panel, raw, control, expected, observed_axes, observed_word, cardinality):
        seen = {}
        for row in panel["queried_complete_states"]:
            sig = row["interface_word"]
            source_state = model(row["raw_state"], raw, source, COMMON, sig)
            require(word(source_state, observed_axes) == observed_word and sig not in seen, "A complete-state query uses a different target or fixed three names")
            copied = row["private_extension"]
            require(expected == row["extends"] == bool(copied) and row["passes"], "A preserved or excluded paid complete state reverses its status")
            if copied:
                require(all(copied[k] == row["raw_state"][k] for k in ("actual_state_hex", "reference_state_hex")),
                        "A private complete extension changes the fixed raw or reference state")
                model(copied, control, source, COMMON, sig)
                counts["modeled_full_extensions"] += 1
            seen[sig] = row["raw_state"]
        require(len(seen) == cardinality and sorted(seen) == panel["reachable_words"] and panel["passes"],
                "A supposedly universal paid test omits a reachable signature")
        counts["complete_state_rows"] += len(seen)
        return seen

    for row in primary["relevant_intact"]:
        phase, reading = row["phase"], row["reading"]
        extra = (law,) if phase == "after_25" else ()
        corresponding = own_states["intact_relevant"][phase][reading]
        stage_key = PRIVATE_NAMES.get(row["private_arm"], row["private_arm"])
        require(corresponding["passes"] and row["retained_word"] == corresponding["pinned_word"], "The reported positive complete-state scope differs")
        scan(row, real["A"] + extra, private[stage_key] + extra, True, tuple(corresponding["retained_axes"]),
             corresponding["pinned_word"], corresponding["input_profiles"])
    for row in primary["restorations"]:
        key, reading = REAL_NAMES[row["raw_arm"]], row["reading"]
        independently = own_states["restorations"][key][reading]
        require(row["passes"] and independently["passes"], "The same restored state does not switch")
        scans = []
        for mode, expected in (("off", True), ("on", False)):
            arm = PRIVATE_NAMES.get(row[mode + "_arm"], row[mode + "_arm"])
            result = scan(row[mode], real[key] + (law,), private[arm] + (law,), expected, axes, reading, len(independently["states"]))
            require(set(result) == set(independently["states"]), "Restoration arms use different raw interface signatures")
            scans.append(result)
        require(scans[0] == scans[1], "OFF and ON used different fixed raw or observer witnesses")
    require(len(primary["relevant_intact"]) == 8 and len(primary["restorations"]) == 4 and primary["tables_match"]
            and primary["all_restoration_switches"] and primary["relevant_intact_preserved"], "A required paid control panel is absent")
    return dict(counts)


def reconcile():
    independent = json.loads((HERE/"raw_replay.json").read_text())
    real_input = independent["design_revision"]
    issued, hashes = receipt_loader(independent["science_revision"])
    summary = issued({"path": RESULT_PATH, "sha256": RESULT_SHA})
    base, births, real, private, _ = input_archive(real_input)
    source = base + births[:21]
    stage = real["A"]
    menu, _ = offered(base, births)
    references = summary["evidence"]
    gate_refs = references["physical_and_paid_gates"]
    syntax = issued(gate_refs["syntax"])
    catalogue(stage, menu, issued(syntax["candidate_roster"]), syntax)
    lawfile = issued(gate_refs["gates"])
    counts = actual_gate_receipts(stage, lawfile, independent["checked_offer_prefix"])
    facts = independent["tallies"]
    require(summary["offered"] == lawfile["tested"] == facts["tested"] == 834
            and summary["lawful"] == lawfile["accepted"] == facts["gate_legal"] == 212
            and summary["refused"] == lawfile["rejected"] == facts["gate_refusal"] == 622
            and summary["unexamined"] == lawfile["untested"] == len(menu) - 834 == 1674,
            "The issued chronological boundary differs")
    observations = issued(references["readings"])
    observed = observed_words(observations, independent)
    require(all(summary["counts"][k] == n for k, n in observed.items())
            and sum(observed.values()) == summary["counts"]["readings"] == facts["actual_quartet_tables"], "The issued aggregate reading counts differ")
    losses = independent["canonical_lost_word_cases"]
    given_raw = issued(references["losses"])
    raw_witness_count = raw_cases(given_raw, losses, real, source)
    canon = canonical_replay(observations["canonical"], losses)

    w = independent["terminal_paid_winner"]
    main = summary["winner"]
    physical = issued(main["raw"])
    require(w["rank"] == main["rank"] == physical["arm_rank"] == 834
            and w["knot"] == main["knot"] == physical["knot"]
            and w["axes"] == main["axes"] == physical["axes"]
            and w["paid"]["payment"]["selected"] == main["paying_pair"] == physical["offer"]["held_pair"]
            and physical["base"] == [list(k) for k in base] and physical["births"] == [list(k) for k in births] + [w["knot"]]
            and physical["after_words"] == w["post"] and given_raw[-1]["cuts"] == physical["cuts"],
            "The finalist's nominal history, funding or causal cut was substituted")
    for record in physical["actual_witnesses"]:
        tag = "C" if record["omitted"] == "birth24" else "L"
        law = tuple(w["knot"])
        full = model(record, real[tag] + (law,), source, tuple(w["axes"]), record["reading_word"])
        require(not obeys(full, (mask(record["omitted_knot"]),)) and word(full, Q) in OLD_LOST,
                "A finalist raw state does not witness the exact old quartet route")
    require(len(physical["actual_witnesses"]) == 4, "One restored sign/omission lacks its issued complete witness")
    paid_gates = issued(gate_refs["controls"])
    require(len(paid_gates["rows"]) == gate_refs["controls_tested"] == 1 and len(summary["finalists"]) == 1, "Unexpected extra finalist")
    coverage = paid_gate_receipts(paid_gates["rows"][0], w, private)
    paired_models = paid_semantics(issued(main["paid"]), w, real, private, source)
    receipt = {"source_design": real_input, "scientific_seal": independent["science_revision"], "checked_science_sha256": hashes,
               "matches_issued_stop": True, "actual_gate_certificates": counts, "actual_quartet_tables": sum(observed.values()),
               "actual_causal_and_sibling_witnesses_checked": raw_witness_count + 4, "knotlab_checks": canon,
               "paid_whole_gate_model_occurrences": coverage, "paid_evidence_verified": paired_models}
    (HERE/"sealed_reconciliation.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


if __name__ == "__main__":
    print(json.dumps({k: v for k, v in reconcile().items() if k != "checked_science_sha256"}, indent=2))
