"""Reproduce only the two sealed B379 panels, then reconcile every decisive receipt."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import gzip
import json
import os
from subprocess import run
import sys

from source_parent import DONORS, GROUP, HERE, MARK, ORIGINAL_MASK, OUTCOME, Q, Q_EXCLUDED, R, R_EXCLUDED, ROOT, parent, prior_path
from chronology370 import names, replay
from fixture import calibrate
from paid_paths import all_arms, candidate_roster, raw_arm, restrict
from readings379 import ALL_MODES, TALLY, branch_reads, omissions
from relations370 import Project, digest, git_bytes, mask, obeys, read_at, require, word


TICKET = "FREE-TWO-GENERATION-20261205-001"
FAMILY = f"{TICKET}/{TICKET}-E001_free"
DESIGN = "873bcf74ce"
CODE = "17040324a33b914dffa27d953e3e6c664ea66f32"
SEAL = "893320812319eeeca43a27f781730c11c1330d80"
PAID_LABELS = {"physical": None, "intact": "keep_M_K", "requested_intact": "keep_M_K", "omit_51": "omit_99"}


def plain(value):
    return json.loads(json.dumps(value))


def native(axes, words, slot):
    symbols = tuple(f"v{v}" for v in axes)
    missing = set("".join(x) for x in product("01", repeat=len(axes))) - set(words)
    constraints = [" ".join(symbol if value == "0" else f"-{symbol}" for symbol, value in zip(symbols, w, strict=True))
                   for w in sorted(missing)]
    reply = run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", "; ".join(constraints),
                 "--loops", *(s for i, s in enumerate(symbols) if i != slot), "--contact", symbols[slot],
                 "--erasure", "forgetting", "--json"], cwd=ROOT, check=True, capture_output=True,
                env={**os.environ, "PYTHONPATH": str(ROOT / "tools")})
    out = json.loads(reply.stdout)
    order = [out["variables"].index(s) for s in symbols]
    require(out["is_knot"] and sorted("".join(row[i] for i in order) for row in out["allowed"]) == sorted(words),
            "Canonical knotlab does not recognize the independently reconstructed exact projection")
    return out


def frozen_inputs():
    for a, b in ((DESIGN, CODE), (CODE, SEAL)):
        run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT, check=True)
    p = read_at(DESIGN, f"experiments/{FAMILY}/contract.json")
    require(p["status"] == "Frozen", "The replay consumes a nonfrozen study")
    for loc, expected in p["input_sha256"].items():
        revision = DESIGN if loc == p["preregistration"] else p["input_revision"]
        require(sha256(git_bytes(revision, loc)).hexdigest() == expected, f"A frozen input differs from its declared seal: {loc}")
    return p["input_sha256"]


def state_check(hex_state, stage, order, value, mode="free"):
    x = int(hex_state, 16)
    scope = mask(names(stage))
    require(x & ~scope == 0 and obeys(x, tuple(map(mask, stage))) and word(x, order) == value,
            "An issued state fails a retained law, a name bound, or its ordered word")
    if mode == "R":
        require(word(x, R) not in R_EXCLUDED, "An issued state violates the reinstated R exclusions")
    if mode == "Q":
        require(word(x, Q) not in Q_EXCLUDED, "An issued state violates the reinstated Q exclusions")
    return x


def source_receipt(findings):
    fixed = parent()
    source_path = f"research/{TICKET}/source/group-6-b99.json.gz"
    archived = read_at(CODE, source_path)
    physical = read_at(CODE, f"research/{TICKET}/physical/parent.json")
    require(physical["names"] == 58 and physical["donor_regenerated"] and physical["source"]["donor_isomorphism"] is False
            and physical["source"]["birth_71_donor_laws"] == 32 and physical["last_offer"]["payer_roster_indices"] == [99]
            and physical["source"]["group"] == GROUP and physical["source"]["stage_sha256"] == fixed["physical_roster_sha256"]
            and physical["rng_state_sha256"] == fixed["native_trace"]["rng_state_sha256"], "The prior blinded physical origin differs")
    labels = ("donor", "birth_71_donor", "history")
    for label in labels:
        ref = physical["source"][label]
        require(sha256(git_bytes(ref["revision"], ref["path"])).hexdigest() == ref["sha256"], "An earlier donor or input archive byte differs")
    require(digest(archived["base"]) == digest(fixed["base"]) and digest(archived["births"]) == digest(fixed["births"])
            and archived["source_stage_sha256"] == fixed["physical_roster_sha256"], "The readout starts from another actual state")
    arms, info = all_arms()
    after = archived["phases"]["after"]["rosters"]
    for label, record in after.items():
        arm = PAID_LABELS.get(label, label)
        wanted = fixed["base"] + fixed["births"] if arm is None else arms[arm].roster
        require(record["sha256"] == digest(record["roster"]) == digest(wanted), "An issued chronological source comparator differs")
    paid = info["ranked_fresh_source"]
    given = archived["matched_local"]["selection"]
    require(given["rank"] == paid["selected_one_based_rank"] == 6 and given["anchors"] == [4, 8] and given["exact_drawn_third"] == 11
            and given["holder_sensitivity"]["passes"] == (findings["fixed_source_sensitivity_retaining_45"]["selected"] is not None),
            "The sealed first qualified fresh source or its fixed holder sensitivity differs")
    return {"source_receipt_sha256": sha256(git_bytes(CODE, source_path)).hexdigest(), "matching_root_rosters": len(after),
            "native_old_Q_K1_K3": native(Q, findings["old_Q_formation"]["after"], 2),
            "native_source_K1_K3": native(R, findings["known_intermediate"]["after"], 2)}


def physical_trace(group, body):
    fixed = parent()
    formed = fixed["base"] + fixed["births"]
    suffix = tuple(map(tuple, body["births"]))
    origin = body["origin"]
    seed = 202612052379000 + group
    n = len(suffix)
    require(body["group"] == group and body["seed"] == seed and body["authority"]["seed"] == seed
            and 0 < n <= 96 and (n == 96 if group == 0 else n == 15)
            and body["starting_accepted_position"] == 0 and body["requested_local_cap"] == 96
            and body["birth_offset"] == MARK and body["requested_absolute_cap"] == 195
            and body["terminal_birth"] == body["terminal_local_birth"] == n and body["terminal_absolute_birth"] == MARK + n,
            "The sealed tape starts or finishes outside its bounded independent seed")
    require(origin["group"] == GROUP and origin["birth"] == MARK and origin["seed"] == fixed["physical_seed"]
            and body["whole_source_stage"] == origin["stage_sha256"] == fixed["physical_roster_sha256"]
            and origin["donor"]["path"] == prior_path("donors", GROUP) and origin["donor"]["revision"] == DONORS
            and origin["history"]["path"] == prior_path("later", GROUP) and origin["history"]["revision"] == OUTCOME,
            "A fresh tape was drawn on an altered source")
    trace = replay(formed, suffix, body["raw"], body["refusals"], seed, 0.9)
    check = body["checkpoint"]
    require(body["raw_sha256"] == digest(body["raw"])
            and body["stage_sha256"] == trace["terminal_roster_sha256"] == digest(formed + suffix)
            and digest(check["rng_state"]) == trace["rng_state_sha256"] == check["rng_state_sha256"]
            and digest(check["gate_bank"]) == check["gate_bank_sha256"] and check["at_birth"] == n
            and check["at_raw_draw"] == len(body["raw"]), "An exchanged physical tape or checkpoint fails its exact digest")
    payers = []
    raw = [row for row in body["raw"] if row[5] == "accepted"]
    require(body["new_accepted_events"] == body["accepted_events"] and len(raw) == n, "The fresh tape includes inherited or missing accepted events")
    for i, (event, knot, row) in enumerate(zip(body["accepted_events"], suffix, raw, strict=True), 1):
        before = formed + suffix[:i - 1]
        pay = tuple(event["held_pair"])
        donors = [j for j, law in enumerate(before) if set(pay) < set(law)]
        require(donors and donors == event["payer_roster_indices"] and tuple(event["knot"]) == knot == tuple(row[4])
                and tuple(row[2]) == pay and row[3] == event["third"] and event["raw_draw"] == row[0] and row[1] == i
                and event["birth"] == event["absolute_birth"] == MARK + i and event["local_birth"] == i
                and event["birth_offset"] == MARK and event["stage_sha256"] == digest(before + (knot,))
                and event["gate_reason"] == row[6] and event["verdict"] == "accepted", "An actual payer, draw index or accepted stage differs")
        payers.append(pay)
    trace["exact_payer_indices_and_clocks"] = n
    return suffix, tuple(payers), trace


def checked_payments(issued, independent, suffix):
    histories = independent["paid_history"]
    for industry, claimed in issued["first_paid_failures"].items():
        label = PAID_LABELS.get(industry, industry)
        predicted = histories["first_failures"].get(label)
        require((predicted is None) == (claimed is None), "An issued paid arm has a different first refusal status")
        if predicted:
            require(claimed["birth"] == predicted["birth"] and tuple(claimed["required_payer"]) == predicted["payer"]
                    and {tuple(p) for p in claimed["aliases"]} == set(predicted["all_payable_pairs"]),
                    "A paid refusal differs in age, exact payer or surviving aliases")
    actual_b = parent()["births"]
    base = parent()["base"]
    arms = all_arms()[0]
    for step in issued["payments"]["steps"]:
        b = step["birth"]
        n = b - MARK
        by_arm = histories["timeline"][b]
        require(step["stage_sha256"] == digest(base + actual_b + suffix[:n]), "The issued paid step points to a different actual stage")
        for industry, claim in step["arms"].items():
            name = PAID_LABELS.get(industry, industry)
            if name is None:
                require(claim["passes"] and claim["gate"]["ordered_stage_sha256"] == step["stage_sha256"],
                        "The independent physical gate and issued paid chronology disagree")
                continue
            require(claim["passes"] == by_arm["live"][name], "A paid history claims survival without its exact payer or gate")
            exact = by_arm["attempted"].get(name)
            if not exact:
                continue
            require(exact["before_sha256"] == claim["before_sha256"] and exact["payer"] == tuple(claim["required_payer"])
                    and tuple(claim["mapped_knot"]) == exact["law"]
                    and sorted(claim["required_payer_donor_indices"]) == exact["donors"],
                    "A returned paid receipt is attached to a different preceding law set or required payer")
            if exact["passes"]:
                full = candidate_roster(arms[name], suffix[:n])
                require(claim["gate"]["ordered_stage_sha256"] == digest(full), "A paid gate claims a different updated complete roster")


def match_loss(record, checked, births):
    keys = ("birth", "knot", "payer", "holder", "holder_birth", "slot", "axes", "words")
    require(all(record[k] == plain(checked[k]) for k in keys), "A reported exact loss has a different rank or signed reading")
    base = parent()["base"]
    before, after = base + births[:-1], base + births
    axes, signs = checked["axes"], checked["words"]
    for label, solved in checked["tallies"].items():
        mapped = {"local_raw": "raw_local", "ancestral_raw": "raw_ancestral", "both_raw": "raw_both"}.get(label, label)
        require(solved == record[mapped], "A reported classification differs from the exact independent signed result")
    for original_row in record["intact_originals"]:
        w = original_row["word"]
        solve = checked["intact_originals"][w]
        actual = {int(x, 16): key for key, group in solve["classes"].items() for x in group["ids"]}
        witness_ids = set()
        for datum in original_row["rows"]:
            u = datum["original_input"]
            pre = state_check(datum["before"], before, axes, w)
            require(pre & ORIGINAL_MASK == u and u not in witness_ids, "An issued before witness changes or repeats the complete input")
            witness_ids.add(u)
            class_name = actual[u]
            if datum["after"] is None:
                require(class_name == "erased", "An issued erasure has an independent surviving state")
                continue
            post_word = word(int(datum["after"], 16), axes)
            post = state_check(datum["after"], after, axes, post_word)
            require(post & ORIGINAL_MASK == u and (post_word == solve["sibling"]) == (class_name == "same"),
                    "A reported after witness fails the original or retained-data comparison")
        require(witness_ids == set(actual), "The issued complete-input cohort is incomplete")
    for recorded, panel in record["raw_cuts"].items():
        label = PAID_LABELS.get(recorded, recorded)
        reference = checked["raw_cuts"][label]
        stage = raw_arm(base, births, label)
        erased = omissions(base, births)[label]
        for mode, cert in panel["tables"].items():
            seen = set()
            for w, m in cert["signed_states"].items():
                x = state_check(m["state"], stage, axes, w, mode)
                require(list(m["R_word"]) == list(word(x, R)) and m["Q_word"] == word(x, Q)
                        and {tuple(z) for z in m["violated_omissions"]} == {law for law in erased if not obeys(x, (mask(law),))},
                        "A raw restoration no longer violates its literal omitted law or has a different route")
                seen.add(w)
            require(seen == {w for w, m in reference["cells"][mode]["signed"].items() if m is not None},
                    "An exact raw restoration or reimposition disagrees")
    if checked["restoring_complete_originals"]:
        for labelled, released in record["returning_original_inputs"].items():
            for s, found in released.items():
                exact = checked["restoring_complete_originals"][PAID_LABELS.get(labelled, labelled)][s]
                require(found["count"] == exact["count"] and found["inputs"] == [int(x, 16) for x in exact["ids"]],
                        "Issued restoring complete original identities differ")
    if record["paid_check"]:
        verify_issued_signed_paid(record["paid_check"], checked, base, births)


def verify_issued_signed_paid(proof, checked, base, births):
    axes = checked["axes"]
    solved = checked["checked_paid_projections"]
    arms = all_arms()[0]
    for edge, old in (("before", births[:-1]), ("after", births)):
        for label, panel in proof[edge].items():
            name = PAID_LABELS.get(label, label)
            raw = base + old if name is None else raw_arm(base, old, name)
            arm = arms.get(name)
            reachable = panel["paid_reached"]
            fitted = None
            if name is None:
                fitted = raw
            elif name in solved:
                fitted = candidate_roster(arm, old[MARK:])
            elif reachable and edge == "before":
                # A comparison may be live on the preceding birth and stop on the candidate.
                fitted = candidate_roster(arm, old[MARK:])
            require(reachable == (fitted is not None), "The paid proof uses a branch that already stopped")
            for read_name, index in (("target", axes), ("R", R), ("Q", Q)):
                for issued_mode, cell in panel["tables"][read_name].items():
                    mode = {"open": "free", "R_only": "R", "Q_only": "Q"}[issued_mode]
                    with Project(raw, ALL_MODES[mode]) as p:
                        require(set(p.table(index)) == set(cell["raw"]), "Issued exact raw table disagrees with independent projections")
                    for w, m in cell["raw"].items():
                        state_check(m, raw, index, w, mode)
                    if fitted is None:
                        require("paid" not in cell, "An unpaid candidate contains paid states")
                        continue
                    require(set(cell["raw"]) == set(cell["paid"]), "A paid table changes the real projection")
                    for w, m in cell["paid"].items():
                        x = int(m, 16)
                        y = x if arm is None else restrict(x, arm.boundary, arm.amount)
                        require(x & ~mask(names(fitted)) == 0 and obeys(x, tuple(map(mask, fitted))),
                                "The recorded paid witness fails its full funded roster")
                        state_check(hex(y), raw, index, w, mode)
                    if name in solved:
                        require(sorted(cell["paid"]) == solved[name]["tables"][edge][mode][read_name],
                                "An issued paid table differs from the independent exhaustive paid table")
            for w, state in panel["signed"].items():
                raw_value = state_check(state["real"], raw, axes, w)
                require(state["original"] == hex(raw_value & ORIGINAL_MASK), "A paid signed result changes the recorded complete originals")
                if fitted is None:
                    continue
                if arm is None:
                    predicted = {raw_value}
                else:
                    lifted = int(arm.witness(raw_value, fitted), 16)
                    pm = mask(range(arm.boundary, arm.boundary + arm.amount))
                    real_only = lifted & ~pm
                    choices = {real_only | sum(x << (arm.boundary + i) for i, x in enumerate(bits))
                               for bits in product((0, 1), repeat=arm.amount)}
                    predicted = {v for v in choices if obeys(v, tuple(map(mask, fitted)))}
                canonical = int(state["canonical_paid_lift"], 16)
                require(canonical in predicted and {int(x, 16) for x in state["paid_extensions"]} == predicted,
                        "Issued private extensions do not exhaust all allowed assignments above the literal state")
                gone = omissions(base, old).get("omit_99" if name == "fresh_null" else name, ())
                counts = [sum(obeys(x, (mask(law if arm is None else arm.mapped(law)),)) for x in predicted) for law in gone]
                require(counts == state["keeping_each_deleted_law"], "An issued paid extension incorrectly survives reinstating a deleted law")


def run_group(group):
    physical = read_at(SEAL, f"artifacts/{FAMILY}/physical/group-{group}.json")
    issued = read_at(SEAL, f"artifacts/{FAMILY}/readings/group-{group}.json.gz")
    suffix, payers, trace = physical_trace(group, physical)
    checked = branch_reads(suffix, payers)
    fixed = parent()
    require(issued["group"] == group and issued["seed"] == physical["seed"] and issued["end"] == MARK + len(suffix)
            and plain(checked["decision"]) == physical["decision"] == issued["decision"], "The sealed stopping decision or order differs")
    require(issued["by_holder_birth"] == checked["by_holder_birth"]
            and issued["distinct_births_by_holder_birth"] == checked["distinct_births_by_holder_birth"]
            and issued["distinct_births"] == checked["distinct_births"], "The independent direct panel or loss census disagrees")
    for earlier, current in zip(issued["prefixes"], checked["prefixes"], strict=True):
        require(all(earlier[k] == plain(current[k]) for k in ("birth", "knot", "payer"))
                and all(Counter(earlier["counts"][kind]) == Counter(c) for kind, c in current["counts"].items()),
                "An individual reached birth has different updated target counts")
    aliases = {"omit_99": "N", "omit_M_K": "MK", "omit_D": "D", "omit_J": "J"}
    marked = set()
    saw_loss = {aliases[l]: row["R"] for l, row in checked["liveness"].items() if row["R"] is not None}
    require(set(saw_loss) == set(issued["lifetime"]["closed"]), "A literal cut closes at a different stage")
    exposure = Counter(dict.fromkeys(issued["lifetime"]["exposure"], 0))
    for i, (law, payer) in enumerate(zip(suffix, payers, strict=True), MARK + 1):
        h = len(set(law) & marked)
        for key, age in (("before", i - 1), ("after", i)):
            if any(r["birth"] <= age for r in saw_loss.values()):
                continue
            exposure[f"all_arms_open_{key}"] += 1
            exposure[f"direct_births_open_{key}"] += bool(h)
            exposure[f"direct_panels_open_{key}"] += 4 * h
        marked.update(v for v in law if v >= 58)
    for label, row in saw_loss.items():
        old = issued["lifetime"]["closed"][label]
        require(old["birth"] == row["birth"] and tuple(old["knot"]) == row["physical_knot"]
                and tuple(old["payer"]) == payers[old["birth"] - MARK - 1], "Issued lifetime closure is attached to another native birth")
    require(dict(exposure) == issued["lifetime"]["exposure"] and sorted(marked) == issued["lifetime"]["marked_holders"]
            and sorted(set(aliases.values()) - set(saw_loss)) == issued["lifetime"]["open_at_end"],
            "The observed exposure ages or admitted newly grown identities differ")
    checked_payments(issued, checked, suffix)
    for expected, exact in zip(issued["losses"], checked["losses"], strict=True):
        require(expected["before_mask"] == 65535 and expected["after_mask"] == sum(1 << int(w, 2) for w in exact["allowed_words"]),
                "An issued exact before/after mask differs")
        match_loss(expected, exact, fixed["births"] + suffix[:exact["birth"] - MARK])
    primary = None
    contrast = None
    if checked["decision"]:
        row = next(r for r in checked["losses"] if r["tallies"]["primary"])
        primary = native(row["axes"], row["allowed_words"], row["slot"])
        contrast = {}
        for w, intact in row["intact_originals"].items():
            physical_ids = {int(u, 16) for u in intact["support"]["ids"]}
            returns = {}
            for label, groups in row["restoring_complete_originals"].items():
                released_ids = {int(u, 16) for u in groups[w]["ids"]}
                returns[label] = {"originals": len(released_ids), "also_intact_originals": len(released_ids & physical_ids),
                                  "starting_distinction_0_values": sorted({u & 1 for u in released_ids})}
            contrast[w] = {"intact_originals": len(physical_ids), "intact_same_retained_sibling": intact["classes"]["same"]["count"],
                           "intact_starting_distinction_0_values": sorted({u & 1 for u in physical_ids}), "returned": returns}
    checked.update(physical=trace, absolute_end=MARK + len(suffix), primary_native_K1_K3=primary,
                   primary_side_by_side_complete_originals=contrast, lifetime_exposure=dict(exposure), issued_reconciliation=True)
    funded = [row for row in checked["prefixes"] if all(row["controls_live"].values())]
    checked["fully_paid_exposure"] = {
        "births": len(funded),
        "post_mark_panels": sum(row["counts"]["post_mark"]["panels"] for row in funded),
        "post_mark_direct_births": sum(bool(row["counts"]["post_mark"]["panels"]) for row in funded),
    }
    return checked


def save(file, obj):
    raw = (json.dumps(obj, separators=(",", ":") if file.endswith(".gz") else None,
                      indent=None if file.endswith(".gz") else 2) + "\n").encode()
    raw = gzip.compress(raw, mtime=0) if file.endswith(".gz") else raw
    (HERE / file).write_bytes(raw)
    return sha256(raw).hexdigest()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source-only", action="store_true")
    args = cli.parse_args()
    inputs = frozen_inputs()
    fixture = calibrate()
    fixture["issued"] = source_receipt(fixture)
    paths = {"source_checked.json.gz": save("source_checked.json.gz", fixture)}
    if args.source_only:
        print(json.dumps(paths))
        return
    summary = []
    for group in (0, 1):
        checked = run_group(group)
        file = f"group-{group}-checked.json.gz"
        paths[file] = save(file, checked)
        summary.append({"group": group, **{k: checked[k] for k in ("absolute_end", "decision", "by_holder_birth",
                           "distinct_births", "lifetime_exposure", "first_paid_failures", "fully_paid_exposure",
                           "primary_side_by_side_complete_originals")},
                        "raw_draws": checked["physical"]["raw_draws"], "draw_dispositions": checked["physical"]["dispositions"],
                        "every_physical_gate": checked["physical"]["every_initial_and_accepted_prefix_gate_follows"]})
    require(summary[0]["decision"] is None and summary[1]["decision"] is not None,
            "The scored prefix does not justify the independent stop")
    note = {"registration": DESIGN, "producer_code": CODE, "scientific_evidence": SEAL, "frozen_inputs": inputs,
            "independent_result": "first_success_verified", "branch_summaries": summary,
            "totals": {k: sum(s["by_holder_birth"][h][k] for s in summary for h in ("post_mark", "preexisting")) for k in TALLY},
            "compressed_evidence": paths, "no_unreached_seeds_or_offers": True}
    save("referee.json", note)
    print(json.dumps({"verdict": note["independent_result"], "totals": note["totals"], "evidence": paths}))


if __name__ == "__main__":
    main()
