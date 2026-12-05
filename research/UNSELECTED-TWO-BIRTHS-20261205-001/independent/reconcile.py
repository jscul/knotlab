"""Compare every independent continuation with the sealed raw and signed evidence."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
import subprocess

from replay import ALL4, F, FAMILY, HERE, LOWER, Projection, Q, ROOT, SEEDS, canonical_json, check_knot
from replay import git_blob, git_record, mixed, names, read, require, source


def digest(value):
    return sha256(canonical_json(value)).hexdigest()


def decode(compact, domain):
    value = int(compact, 16)
    require(0 <= value < 1 << len(domain) and compact == hex(value), "An issued state is not complete on the declared names")
    return sum(1 << label for index, label in enumerate(domain) if value >> index & 1)


def check_table(issued, expected, roster, reading):
    require(tuple(sorted(issued)) == tuple(expected), "A sealed signed table omits or invents a word")
    for word, val in issued.items():
        model = int(val, 16)
        require(0 <= model < 1 << (max(names(roster)) + 1) and read(model, reading) == word
                and all(mixed(model, k) for k in roster), "A sealed signed-table model violates its literal roster")
    return len(issued)


def check_gate(roster, offer, gate, accepted):
    trial = roster + (offer,)
    domain = names(trial)
    written = set(trial)
    proof = gate["certificate"]
    require(gate["base_sha256"] == digest(roster) and gate["knot"] == list(offer) and gate["passes"] is accepted
            and proof["stage_sha256"] == digest(trial), "A sealed gate certificate is tied to a different offer or prefix")
    if accepted:
        encoded = proof["models"]
        bank = [decode(s, domain) for s in encoded]
        require(proof["names"] == list(domain) and proof["passes"] is True
                and proof["model_count"] == len(bank) == len(set(bank)) and proof["models_sha256"] == digest(encoded),
                "A sealed positive cover has a different literal bank")
        cols = {label: 0 for label in domain}
        for i, model in enumerate(bank):
            require(all(mixed(model, law) for law in trial), "A positive cover model fails a law in its roster")
            for v in domain:
                if model & (1 << v):
                    cols[v] |= 1 << i
        all_rows = (1 << len(bank)) - 1
        for a, b, c in combinations(domain, 3):
            ab, ac = cols[a] ^ cols[b], cols[a] ^ cols[c]
            require(ab & ac and ab & (ac ^ all_rows) and (ab ^ all_rows) & ac
                    and ((a, b, c) in written or (ab ^ all_rows) & (ac ^ all_rows)),
                    "A sealed positive cover omits an obligatory word")
        return "positive_gate_cover_models", len(bank)
    triple = tuple(gate["missing_triple"])
    word = gate["missing_word"]
    before = gate["preceding_sat"]
    model = decode(before["state"], domain)
    require(before["names"] == list(domain) and before["free_names"] == sorted(set(domain).difference(names(roster)))
            and tuple(sorted(set(triple))) == triple and set(triple) <= set(domain)
            and proof["names"] == list(triple) and word == proof["word"] and proof["required"]
            and (triple not in written or word not in ("000", "111")) and read(model, triple) == word
            and all(mixed(model, law) for law in roster) and not mixed(model, offer),
            "A sealed refusal does not supply a valid required word changing at the offered stage")
    with Projection(trial) as exact:
        require(exact.witness(triple, word) is None, "The sealed refusal's word survives the offered rule")
    return "negative_gate_queries", 1


def aliases(roster, law, base_count):
    candidates = []
    for pair in combinations(law, 2):
        holders = [{"origin": "start" if i < base_count else "birth",
                    "index": i if i < base_count else i - base_count + 1, "knot": list(k)}
                   for i, k in enumerate(roster) if set(pair) <= set(k)]
        if holders:
            candidates.append({"held_pair": list(pair), "third": next(v for v in law if v not in pair), "donors": holders})
    return candidates


def check_readings(issued, independent, stage23, stage24, stage25):
    first, second = independent["births"]
    require(issued["q24_stage_sha256"] == digest(stage24) and issued["q25_stage_sha256"] == digest(stage25)
            and issued["formed_at_first"] == independent["formed"]
            and issued["formed_only_at_second"] == independent["late_formation"]
            and issued["qualified"] == independent["formed_and_used"], "A history claims a different first or second result")
    checked = check_table(issued["q24"], independent["q24"], stage24, Q)
    checked += check_table(issued["q25"], independent["q25"], stage25, Q)
    if not independent["formed"]:
        require(issued["second_reading_status"] == "first_formation_absent" and issued["new_readings"] is None
                and issued["raw_strict_losses"] is None and not issued["paid_checks"],
                "The sealed observer reports an evaluated second read without formation")
        return checked, 0
    require(issued["second_reading_status"] == "scored_twelve" and len(issued["second_readings"]) == 12,
            "A formed history does not cover all twelve registered readings")
    own_candidates = {(tuple(case["reading"]), tuple(case["lost"])): case for case in independent["candidates"]}
    actual_panels = []
    checked_cuts = 0
    raw_new = 0
    for made, expected in zip(issued["second_readings"], independent["readings"], strict=True):
        reading = expected["reading"]
        status = ("before_not_free" if len(expected["before"]) != 16 else "still_free" if len(expected["after"]) == 16
                  else "new_knot" if check_knot(expected["after"]) else "proper_projections_constrained")
        raw_new += status == "new_knot"
        require(made["axes"] == reading and made["classification"] == status
                and made["before_mask"] == sum(1 << int(w, 2) for w in expected["before"])
                and made["after_mask"] == sum(1 << int(w, 2) for w in expected["after"]),
                "A sealed twelve-reading panel gives a different signed table or verdict")
        for loss in made.get("losses", ()):
            signs = tuple(loss["lost_by_bin"])
            key = (tuple(reading), signs)
            actual_panels.append(key)
            choices = own_candidates.get(key)
            # Independent paid scoring stops after the first qualifying loss. Fall back to exact cuts
            # for any later canonical signed table that the primary included in the observation.
            if choices is None:
                from replay import static_cuts
                base, births, _ = source()
                cuts = static_cuts(base, births, tuple(first), tuple(second), reading, signs[0])
            else:
                cuts = choices["cuts"]
            for raw, primary in (("C", "birth24"), ("L", "lower13")):
                roster = stage23 + (tuple(second),) if raw == "C" else tuple(k for k in stage25 if k != LOWER)
                removed = tuple(first) if raw == "C" else LOWER
                witnesses = loss["cuts"][primary]
                require([r["reading_word"] for r in witnesses] == list(signs), "A released sign is absent or reordered")
                for r in witnesses:
                    local = cuts[raw][r["reading_word"]]
                    require(r["restores"] == (local["restoration"] is not None)
                            and r["still_possible_when_old_quartet_reimposed"] == (local["bypass"] is not None),
                            "A reported restoration or bypass disagrees with the exact signed replay")
                    for key in ("restored", "via_old_quartet", "bypass"):
                        given = r[key]
                        if given is None:
                            continue
                        raw_model = int(given["actual_state_hex"], 16)
                        require(all(mixed(raw_model, k) for k in roster) and not mixed(raw_model, removed)
                                and read(raw_model, reading) == r["reading_word"]
                                and read(raw_model, Q) == given["old_quartet_word"]
                                and (key != "via_old_quartet" or read(raw_model, Q) in F)
                                and (key != "bypass" or read(raw_model, Q) not in F),
                                "An issued restoration model fails the literal cut or its claimed use of Q")
                        checked_cuts += 1
    require(set(own_candidates) <= set(actual_panels) and issued["new_readings"] == raw_new,
            "A qualifying canonical signed loss or its count is absent from the sealed record")
    paid = [case for case in own_candidates.values() if "paid" in case]
    for from_run, ours in zip(issued["paid_checks"], paid, strict=True):
        matched = from_run["matched"]
        own = ours["paid"]
        require(tuple(from_run["axes"]) == tuple(ours["reading"]) and from_run["lost"] == ours["lost"]
                and matched["passes"] == own["passes"], "The paid result is attached to a different loss or verdict")
        for text, prefix in (("first", "first_"), ("second", "")):
            payment = matched[text]
            selected = own.get(prefix + "selected_alias")
            require(payment["selected_paying_pair"] == selected
                    and payment["actual_drawn_payer"]["held_pair"] == own.get(prefix + "actual_pair", payment["actual_drawn_payer"]["held_pair"]),
                    "The sealed paid branch chooses a different real/common held pair")
        if matched["semantic"] is not None:
            semantic = matched["semantic"]
            tags = {"actual": "A", "omit24": "C", "lower": "L", "lower_off": "cut13_off", "lower_on": "cut13_on"}
            for when, tables in semantic["tables"].items():
                for name, table in tables.items():
                    require(sorted(table) == own["tables"][when.split("_")[0]][tags.get(name, name)],
                            "A matched paid table gives different signed words")
            require(semantic["tables_match"] == own["tables_match"]
                    and semantic["relevant_intact_preserved"] == all(r["passes"] for r in own["complete_states"]
                                                                    if len(r["fixed_names"]) == 3)
                    and semantic["all_restoration_switches"] == all(r["passes"] for r in own["complete_states"]
                                                                    if len(r["fixed_names"]) == 4),
                    "A fixed raw/reference paid switch has a different result")
    return checked, checked_cuts


def explain_changed_table(replayed, stage23):
    changes = []
    for row in replayed:
        if len(row["q25"]) == 16:
            continue
        first, second = map(tuple, row["births"])
        stage24 = stage23 + (first,)
        stage25 = stage24 + (second,)
        accepted = [raw for raw in row["raw"] if raw[5] == "accepted"]
        with Projection(stage25) as after, Projection(stage24) as before:
            old = before.table(Q)
            new = after.table(Q)
        claimed = tuple(word for word in ALL4 if word in new)
        if set(second) <= set(Q):
            explained = tuple(word for word in ALL4 if len({word[Q.index(v)] for v in second}) > 1)
            axis = next(v for v in Q if v not in second)
            remaining = tuple(v for v in Q if v != axis)
            lost = set(word for word in ALL4 if word not in new)
            require(tuple(old) == ALL4 and claimed == explained == tuple(row["q25"])
                    and not check_knot(new) and len({"".join(w[Q.index(v)] for v in remaining) for w in new}) == 6,
                    "The directly written three-place rule does not account for the sole changed table")
            changes.append({"seed": row["seed"], "first_accepted": accepted[0], "second_accepted": accepted[1],
                            "first_allowed": list(old), "final_allowed": list(new), "final_missing": sorted(lost),
                            "all_exclusions_directly_implied_by_birth25": True, "forgotten_distinction": axis,
                            "after_forgetting": sorted({"".join(w[Q.index(v)] for v in remaining) for w in new}),
                            "complete_final_witnesses": {w: hex(state) for w, state in new.items()}})
        else:
            changes.append({"seed": row["seed"], "first_accepted": accepted[0], "second_accepted": accepted[1],
                            "first_allowed": list(old), "final_allowed": list(new)})
    return changes


def run(science):
    independent = json.loads(gzip.decompress((HERE / "exact_replay.json.gz").read_bytes()))
    code = independent["authority"]["code"]
    require(subprocess.run(["git", "merge-base", "--is-ancestor", code, science], cwd=ROOT).returncode == 0,
            "The scientific result does not descend from the authorized code seal")
    for filename in ("contract.json", "run.py", "matched.py", "job.py"):
        path = f"experiments/{FAMILY}/{filename}"
        require(git_blob(code, path) == git_blob(science, path), f"The result seal changes authorized code: {filename}")
    base, births, _ = source()
    stage23 = base + births
    observed_hashes = {}

    def load(ref):
        name = ref["file"]
        observed_hashes[name] = ref["sha256"]
        return git_record(science, name, ref["sha256"])

    result = git_record(science, f"artifacts/{FAMILY}/result.json")
    require(result["start_sha256"] == independent["parent_sha256"] and result["histories"] == len(SEEDS)
            and result["two_accepted_each"], "The sealed summary changes the parent, denominator or stop")
    traces, citations, readouts = [load(result[k]) for k in ("draws", "gate_certificates", "readings")]
    require(citations["input"] == readouts["input"] == result["draws"] and traces["base"] == list(map(list, base))
            and traces["prefix23"] == list(map(list, births)) and traces["stage_sha256"] == digest(stage23)
            and traces["gate_bank_seed"] == 8431 and traces["initial_witness_bank_seed"] == 87
            and traces["proposal_rng"] == "random.Random(upper_seed)", "The published draws use a different source or RNG")
    check_proof_once = set()
    counts = Counter()
    counts["literal_Q_models"] += check_table(readouts["q23"], ALL4, stage23, Q)
    original = independent["histories"]
    require([row["seed"] for row in traces["histories"]] == [row["seed"] for row in original] == list(SEEDS),
            "A registered seed was skipped, reordered, repeated or substituted")
    for index, (trace, observation, raw) in enumerate(zip(traces["histories"], readouts["histories"], original, strict=True)):
        require(trace["history_index"] == observation["history_index"] == index and trace["rows"] == raw["raw"]
                and trace["raw_sha256"] == digest(raw["raw"]) and trace["suffix"] == raw["births"],
                f"The sealed proposal stream differs at history {index}")
        accepted_rows = iter(trace["accepted"])
        roster = stage23
        for row, key in zip(trace["rows"], trace["gate_keys_by_raw_draw"], strict=True):
            draw, age, pair, third, offer, action, reason = row
            law = tuple(offer)
            counts[action] += 1
            if action == "repeat":
                require(key is None, "A repeated offer was incorrectly sent to a gate")
                continue
            require(key == digest(roster) + "/" + "-".join(map(str, law)), "A draw points to another gate receipt")
            gate = citations["nonrepeat_proofs"][key]
            if key not in check_proof_once:
                label, entries = check_gate(roster, law, gate, action == "accepted")
                counts[label] += entries
                check_proof_once.add(key)
            if action == "accepted":
                actual = next(accepted_rows)
                expected = {"birth": age, "raw_draw": draw, "held_pair": pair, "third": third, "knot": offer,
                            "aliases": aliases(roster, law, len(base)), "verdict": action, "gate_reason": reason,
                            "fresh": third not in names(roster), "gate_key": key}
                require(actual == expected, f"A sealed accepted birth misstates its drawn alias or donors at history {index}")
                roster += (law,)
        require(next(accepted_rows, None) is None and len(roster) == len(stage23) + 2
                and trace["endpoint_sha256"] == digest(roster), "A first-table miss left an accepted birth unmatched")
        checked, cuts = check_readings(observation, raw, stage23, roster[:-1], roster)
        counts["literal_Q_models"] += checked
        counts["literal_cut_models"] += cuts
    summary = independent["summary"]
    first_histogram = {",".join(row["lost"]) or "none": row["count"] for row in summary["first_q_lost"]}
    final_histogram = dict(Counter(",".join(w for w in ALL4 if w not in row["q25"]) or "none" for row in original))
    fresh_or_old = {age: {"old": len(SEEDS) - count, "fresh": count}
                    for age, count in summary["fresh_accepted_by_birth"].items()}
    require(check_proof_once == set(citations["nonrepeat_proofs"])
            and len(check_proof_once) == result["distinct_stage_and_nonrepeat_offer_receipts"]
            and counts["repeat"] == result["syntax_redraws"] and counts["rejected"] == result["gate_rejections"]
            and counts["accepted"] == result["accepted_births"] == 200
            and sum(counts[k] for k in ("repeat", "rejected", "accepted")) == result["raw_proposals"],
            "The accepted, rejected, and repeat row counts or unique proof receipts do not account for the full run")
    require(result["exact_first_formations"] == summary["first_formed"]
            and result["late_only_indices"] == [seed - SEEDS[0] for seed in summary["late_formation"]]
            and result["qualified_indices"] == [seed - SEEDS[0] for seed in summary["formed_and_used"]]
            and result["histories_with_any_new_reading_after_first_formation"] == summary["with_new_reading_after_formation"]
            and result["histories_with_strict_both_real_cuts"] == summary["with_strict_signed_cuts"]
            and result["first_q_missing_histogram"] == first_histogram and result["second_q_missing_histogram"] == final_histogram
            and result["old_or_fresh_by_position"] == fresh_or_old,
            "A sealed aggregate differs from the paired arithmetic of the replayed rows")
    return {"science_seal": science, "source_seals": independent["authority"], "input_sha256": observed_hashes,
            "reconciled": dict(counts), "stage_and_offer_keys": len(check_proof_once), "observed": summary,
            "changed_final_tables": explain_changed_table(original, stage23)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--science", required=True)
    args = parser.parse_args()
    report = run(args.science)
    with (HERE / "reconciliation.json").open("xb") as file:
        file.write(canonical_json(report) + b"\n")
    print(json.dumps(report["reconciled"], indent=2))
