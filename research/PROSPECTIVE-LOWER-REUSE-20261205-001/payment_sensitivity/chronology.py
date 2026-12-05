"""Replay actual accepted births against one sealed payment supplement. No proposer is used."""

import json
import subprocess

import check as source
import readout


LAST = 62
READING_SHA = "8dd9a54bd042efb29b7364b6264da67c0e375216f084337429300799a1154df9"
ARM_NAMES = ("physical", *source.ARMS)


def source_receipt(seal):
    source.require(len(seal) == 40 and all(c in "0123456789abcdef" for c in seal), "supply full Git source seal")
    subprocess.run(["git", "merge-base", "--is-ancestor", source.PLAN_SEAL, seal], cwd=source.ROOT, check=True)
    for name in ("source.json", "check.py", "readout.py"):
        path = source.HERE / name
        data = source.git_bytes(seal, path.relative_to(source.ROOT))
        source.require(data == path.read_bytes(), f"{name} differs from the source seal")
    data = (source.HERE / "source.json").read_bytes()
    receipt = json.loads(data)
    source.require(receipt["status"] == "source_enrolled" and receipt["plan_seal"] == source.PLAN_SEAL
                   and receipt["source_birth"] == 1, "no sealed first-birth source")
    return receipt, source.sha(data)


def remap(names, start_width):
    return tuple(v if v < start_width else v + 4 for v in names)


def prepare_rows(stages, knot, drawn, width, orig_width):
    mapped = remap(knot, orig_width)
    mapped_drawn = remap(drawn, orig_width)
    stages_data = {}
    for name in ARM_NAMES:
        if name == "physical":
            k, pair, n = knot, drawn, width
        else:
            k, pair, n = mapped, mapped_drawn, width + 4
        f = source.old.funding(stages[name], k, n, pair)
        aliases = [a["held_pair"] for a in f["aliases"]]
        stages_data[name] = {"knot": k, "drawn_mapped": pair, "funding": f, "eligible_pairs_mapped": aliases,
                             "before_sha256": source.old.core.digest(stages[name])}
    return stages_data


def common_held_pair(rows, knot, width, drawn):
    pairs = [tuple(a["held_pair"]) for a in rows["physical"]["funding"]["aliases"]]
    shared = [pair for pair in pairs if all(remap(pair, width) in rows[name]["eligible_pairs_mapped"]
                                            for name in source.ARMS)]
    chosen = drawn if drawn in shared else next(iter(shared), None)
    source.require(all(set(p) < set(knot) for p in shared), "invalid payer alias")
    return {"all_real_pairs": shared, "chosen_real_pair": chosen, "original_drawn_shared": drawn in shared}


def known_witnesses():
    name = "later-readings/group-6.json.gz"
    raw = source.git_bytes(source.OLD_ENDPOINT_SEAL, source.ART / name)
    source.require(source.sha(raw) == READING_SHA, "archived reading differs")
    readings = json.loads(source.gzip.decompress(raw))["readings"]
    matching = [m for r in readings if r["birth"] == LAST for m in r["exact_matches"]
                if tuple(m["axes"]) == readout.AXES and (m["word"], m["complement"]) == readout.FORBIDDEN]
    source.require(len(matching) == 1, "fixed exact comparison ambiguous")
    return matching[0]["actual_witnesses"]


def replay(seal):
    enrolled, digest = source_receipt(seal)
    original = source.archived(source.OLD_ENDPOINT_SEAL, "later/group-6.json")
    source.require(original["terminal_birth"] >= LAST, "archived history ends early")
    births = tuple(map(source.old.knot, original["births"][:LAST]))
    offers = original["accepted_events"][:LAST]
    drawn = source.old.offer_pairs(births, offers)
    base = tuple(map(source.old.knot, enrolled["base"]))
    source.require(births[0] == tuple(enrolled["M"]), "the first actual birth changed")
    paid = {arm: tuple(map(source.old.knot, enrolled["paid_source"][arm])) for arm in source.ARMS}
    stages = {"physical": base + births[:1], **paid}
    width = orig_width = max(map(max, stages["physical"])) + 1
    source.require(enrolled["paid_source_sha256"] == {a: source.old.core.digest(s) for a, s in paid.items()}
                   and all(max(map(max, s)) + 1 == width + 4 for s in paid.values()), "source clock or hash mismatch")
    book = source.old.GateBook()
    report = {"study": "retrospective payment sensitivity", "source_seal": seal, "source_sha256": digest,
              "plan_seal": source.PLAN_SEAL, "old_endpoint_seal": source.OLD_ENDPOINT_SEAL,
              "old_history_sha256": source.FILE_HASHES["later/group-6.json"], "first_birth": 2,
              "endpoint_limit": LAST, "selection": enrolled["selection"], "events": [], "first_failure": None,
              "completed_through": 1, "gates": book.proofs}
    for i in range(1, LAST):
        birth, law, payer, original_offer = i + 1, births[i], drawn[i], offers[i]
        source.require(original_offer["birth"] == birth and original_offer["verdict"] == "accepted"
                       and source.old.core.digest(stages["physical"] + (law,)) == original_offer["stage_sha256"],
                       "actual accepted event differs from its sealed physical stage")
        rows = prepare_rows(stages, law, payer, width, orig_width)
        source.require(rows["physical"]["funding"]["chosen"] == payer, "archived drawn pair was not held")
        fresh = rows["physical"]["funding"]["fresh"]
        source.require(all(v["funding"]["fresh"] == fresh for v in rows.values()), "fresh-name clocks disagree")
        event = {"birth": birth, "physical_knot": law, "original_drawn_pair": payer,
                 "physical_fresh": fresh, "physical_width_before": width, "archived_raw_draw": original_offer["raw_draw"],
                 "arms": rows, "common_final_payer": None}
        report["events"].append(event)
        failure = []
        common = None
        if birth == LAST:
            common = common_held_pair(rows, law, orig_width, payer)
            event["common_final_payer"] = common
            if common["chosen_real_pair"] is None:
                failure.append({"arm": "common_final_payer", "reason": "no_common_real_pair"})
        for arm, item in rows.items():
            k = item["knot"]
            chosen = item["funding"]["chosen"]
            if common is not None and common["chosen_real_pair"] is not None:
                pair = common["chosen_real_pair"]
                chosen = pair if arm == "physical" else remap(pair, orig_width)
            item["chosen_pair"] = chosen
            item["uses_archived_drawn_pair"] = chosen == item["drawn_mapped"]
            if chosen is None:
                failure.append({"arm": arm, "reason": "no_real_paying_pair"})
                continue
            source.require(chosen in item["eligible_pairs_mapped"], "paid alias absent")
            trial = stages[arm] + (k,)
            gate = book.check(trial)
            item["whole_stage"] = gate
            if not gate["passes"]:
                failure.append({"arm": arm, "reason": "required_word_unavailable", "gate": gate})
            else:
                stages[arm] = trial
        report["last_birth"] = birth
        if failure:
            report.update(status="stopped_at_first_failed_birth", first_failure={"birth": birth, "rows": failure})
            return report
        report["completed_through"] = birth
        width += int(fresh)
    verdict = readout.check(base, births, paid, enrolled["selection"]["x"], known_witnesses())
    source.require(verdict["paid_source_sha256"] == enrolled["paid_source_sha256"], "semantic code used other stages")
    report.update(status="verified_paid_result" if verdict["passes"] else "endpoint_semantic_requirements_failed",
                  old_readings_sha256=READING_SHA, endpoint=verdict,
                  final_roster_sha256={arm: source.old.core.digest(stage) for arm, stage in stages.items()})
    return report
