"""Reconcile the complete pre-offer menus with the raw recorded proposal clock."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import gzip
from itertools import combinations
import json
from subprocess import check_output

from count import ROOT, Comparison, enumerate_menu, first_layout, independent_arms, matched_N, origin58, origin65, second_layout
from chronology370 import replay


STUDY = "GROWN-RECURSION-20261205-001B"
FAMILY = f"artifacts/{STUDY}/{STUDY}-E001_free"
START, BASE_CAP, SEED = 58, 47, 202612053392000
B387 = "da45a66aab45f7ddc8043217a3207efe41bd1021"
B389 = "3a2e1cbab25a078bbb4dba20ecf5b9d5881c5b4e"
PRE391 = f"artifacts/FREE-READING-FROM-58-20261205-001/FREE-READING-FROM-58-20261205-001-E001_free/streams/stream-3/physical.json"
PRE392 = f"artifacts/FREE-READING-AFTER-65-20261205-001/FREE-READING-AFTER-65-20261205-001-E001_free/streams/stream-7/physical.json"


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def archived(path, revision):
    raw = check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw), {"revision": revision, "path": path, "sha256": sha256(raw).hexdigest()}


def replay_paid(roles, event, *, all_must_pass=False):
    law, payer = (tuple(event[key]) for key in ("knot", "held_pair"))
    rows = {name: arm.write(event["birth"], law, payer, exact=True) for name, arm in roles.items()}
    assert rows["physical"]["passes"] and rows["physical"]["uses_recorded_payer"]
    if all_must_pass:
        assert all(row["passes"] for row in rows.values())
    return rows


def born_step(stage, event, born):
    present = set().union(*stage)
    law = tuple(event["knot"])
    new = set(law) - present
    assert new <= {len(present)}
    born.update({v: event["birth"] for v in new})
    return stage + (law,)


def choice(row):
    return tuple(row["knot"]), tuple(row["payer"]), row["third"]


def offered(event):
    return tuple(event["knot"]), tuple(event["held_pair"]), event["third"]


def panel_identity(panel):
    return panel["holder"], panel["slot"], tuple(panel["axes"]), tuple(sorted(panel.get("lost", panel.get("words"))))


def calibrate():
    original = origin58()
    before_second = origin65()
    stops = ((original, PRE391, B387, 65, first_layout(), (3, 44, 46), (3, 46), 44),
             (before_second, PRE392, B389, 99, second_layout((46, 4, 44, 25), ("0001", "1110"), 46, 65), (25, 46, 58), (25, 58), 46))
    records = []
    for source, path, revision, birth, spec, law, payer, third in stops:
        tape, ref = archived(path, revision)
        stage = source["stage"]
        assert digest(stage) == tape["whole_source_stage"] and tape["birth_offset"] == spec["mark"]
        recorded_events = tape["accepted_events"][:birth - spec["mark"] - 1]
        cutoff = recorded_events[-1]["raw_draw"]
        recorded_laws = tuple(tuple(e["knot"]) for e in recorded_events)
        recorded_refusals = [r for r in tape["refusals"] if r["raw_draw"] <= cutoff]
        clock = replay(stage, recorded_laws, tape["raw"][:cutoff], recorded_refusals, tape["seed"], .9)
        paid = independent_arms(source, spec["phase"])
        born = {}
        for event in recorded_events:
            replay_paid(paid, event, all_must_pass=True)
            stage = born_step(stage, event, born)
            assert digest(stage) == event["stage_sha256"]
        earlier_actual = tape["accepted_events"][birth - spec["mark"] - 1]
        assert earlier_actual["birth"] == birth and tuple(earlier_actual["held_pair"]) == payer and earlier_actual["third"] != third
        result = enumerate_menu(stage, born, paid, spec)
        confirmed, = [entry for entry in result["qualified"] if choice(entry) == (law, payer, third)]
        assert all(len(pane["signed"]) == 2 for pane in confirmed["panels"])
        assert clock["terminal_roster_sha256"] == digest(stage)
        records.append({"phase": spec["phase"], "before_birth": birth, "tape": ref, "archive_stage_sha256": digest(stage),
                        "actual_draw": earlier_actual, "known_spelling": confirmed, "full_independent_menu": result,
                        "archival_offer_clock": clock})
    return {"calibration": records, "fresh_B392_draws": 0}


def compare_menu(independent, reported, already_zero):
    assert independent["width"] == reported["width"] and independent["pairs"] == reported["distinct_held_pairs"]
    assert independent["holders"] == reported["postmark_holders"]
    assert independent["mass"] == reported["exact_raw_mass"]
    assert dict((choice(row), sorted(map(panel_identity, row["panels"]))) for row in independent["qualified"]) == {
        choice(row): sorted(map(panel_identity, row["panels"])) for row in reported["qualified"]}
    if already_zero:
        assert not independent["structural"] and not reported["structural_candidates"] and "permanent_zero" in reported
        return
    assert independent["permanent_zero"] == reported.get("permanent_zero") or (
        independent["permanent_zero"] is not None and set(independent["permanent_zero"].get("already_unpaid", ())) == set(reported.get("permanent_zero", {}).get("already_unpaid", ()))
    )
    assert [list(k) for k in independent["structural"]] == reported["structural_candidates"]
    assert {tuple(row["knot"]): sorted(map(panel_identity, row["panels"])) for row in independent["raw"]} == {
        tuple(row["knot"]): sorted(map(panel_identity, row["panels"])) for row in reported["pure_signed"]}
    assert {(tuple(row["knot"]), tuple(row["payer"])) for row in independent["refused"]} == {
        (tuple(row["knot"]), tuple(row["payer"])) for row in reported["refused_signed_spellings"]}
    for x, y in zip(independent["qualified"], reported["qualified"], strict=True):
        assert choice(x) == choice(y) and x["paid_donor_indices"] == {name: row["donor_indices"] for name, row in y["paid"].items()}


def verify_receiving(case, stage_before, event, panel, receipt, arms):
    """Rebuild the ordinary first legal fresh pair rather than trusting the winning anchor."""
    law, payer = tuple(event["knot"]), tuple(event["held_pair"])
    local, ranking = matched_N(stage_before, law, payer, case["source"], case["repeated"], tuple(panel["axes"]))
    declared = receipt["enrollment"]
    assert bool(local) == receipt["passes"]
    assert len(ranking["ranked"]) == declared["eligible_anchor_count"]
    assert len(ranking["attempts"]) == len(declared["local_anchor_attempts"])
    for independent, recorded in zip(ranking["attempts"], declared["local_anchor_attempts"], strict=True):
        assert independent["anchors"] == tuple(recorded["anchors"]) and independent["rank"] == recorded["rank"]
        assert [row["passes"] for row in independent["written"]] == [row["passes"] for row in recorded["writes"]]
        for role in ("fresh_true", "fresh_null"):
            left = independent.get(role)
            right = recorded["forks"].get(role)
            assert (left is None) == (right is None) and (left is None or left["passes"] == right["passes"])
    if not local:
        return None
    chosen = ranking["first_success"]
    assert chosen["anchors"] == tuple(declared["local_preparation"]["anchors"])
    return {**arms, "omit_mark": Comparison(local["omit_N"]), "fresh_true_mark": Comparison(local["fresh_true"]),
            "fresh_null_mark": Comparison(local["fresh_null"])}


def raw_assignment(tape, menus, own_menus):
    """Verify every proposal, including refusals and repeats, belongs to this preceding stage."""
    assert digest(tape["raw"]) == menus["raw_sha256"] == tape["raw_sha256"]
    totals, hits = Counter(), []
    for row, link in zip(tape["raw"], menus["raw_to_menu"], strict=True):
        draw, age, payer, third, knot, verdict, _ = row
        index = age - 1
        entry = menus["menus"][index]
        assert entry["before_birth"] == age + START and link["raw_draw"] == draw and link["menu_serial"] == entry["serial"] == age
        cuts = {choice(y) for y in own_menus[index]["qualified"]}
        relevant = (tuple(knot), tuple(payer), third) in cuts
        assert relevant == link["qualified_choice"]
        if relevant:
            assert verdict == "accepted"
            hits.append({"raw_draw": draw, "menu_serial": age, "phase": entry["phase"], "birth": START + age, "knot": knot, "payer": payer, "third": third})
        totals[verdict] += 1
    return dict(totals), hits


def audit_group(case, group, seal):
    base = f"{FAMILY}/streams/stream-{group}"
    tape, physical = archived(f"{base}/physical.json", seal)
    menus, menu_ref = archived(f"{base}/pre_offer_menus.json.gz", seal)
    stop, stop_ref = archived(f"{base}/stop.json", seal)
    assert group == tape["group"] == stop["stream"] and tape["seed"] == stop["seed"] == SEED + group
    assert tape["birth_offset"] == START and digest(case["stage"]) == tape["whole_source_stage"] and stop["menu_disagreements"] == 0
    births = tuple(map(tuple, tape["births"]))
    raw_clock = replay(case["stage"], births, tape["raw"], tape["refusals"], tape["seed"], .9)
    assert raw_clock["rng_state_sha256"] == tape["checkpoint"]["rng_state_sha256"]
    assert raw_clock["terminal_roster_sha256"] == tape["stage_sha256"] == stop["stage_sha256"]
    first_doc, initial_reading = archived(f"{base}/first_readings.json.gz", seal)
    assert first_doc["decision"] == stop["first_primary"] and first_doc["start"] == START
    stage, epochs = case["stage"], independent_arms(case, 1)
    born, phase, seen, stages = {}, first_layout(), {}, []
    irreversible = None
    before_receiving = None
    for event, official in zip(tape["accepted_events"], menus["menus"], strict=True):
        age = event["birth"]
        assert age == official["before_birth"] == START + official["serial"] and phase["phase"] == official["phase"]
        assert digest(stage) == official["pre_stage_sha256"] == official["menu"]["pre_stage_sha256"]
        assert digest(official["menu"]) == official["menu_sha256"]
        assert official["menu"]["current_birth"] == age - 1 and official["menu"]["source_birth"] == phase["mark"]
        if irreversible is None:
            menu = enumerate_menu(stage, born, epochs, phase)
        else:
            labels = set().union(*stage)
            held = {pair for knot in stage for pair in combinations(knot, 2)}
            menu = {"width": len(labels), "pairs": len(held), "holders": sorted(born), "permanent_zero": irreversible,
                    "structural": [], "raw": [], "qualified": [], "refused": [], "mass": [0, 1]}
        compare_menu(menu, official["menu"], irreversible is not None)
        selected = next((candidate for candidate in menu["qualified"] if choice(candidate) == offered(event)), None)
        check = official["accepted"]
        assert (check["raw_draw"], choice(check), check["menu_qualified"]) == (event["raw_draw"], offered(event), bool(selected))
        proposed = check["reader_mark"]
        assert bool(selected) == bool(proposed)
        before = stage
        if irreversible is None:
            irreversible = menu["permanent_zero"]
        if irreversible is None:
            payment = replay_paid(epochs, event)
            dead = [name for name, result in payment.items() if not result["passes"]]
            if dead:
                irreversible = {"already_unpaid": dead}
        stage = born_step(stage, event, born)
        assert digest(stage) == event["stage_sha256"]
        stages.append({**menu, "birth": age, "phase": phase["phase"], "menu_sha256": official["menu_sha256"]})
        if selected is None:
            continue
        panel = min(selected["panels"], key=panel_identity)
        assert panel_identity(panel) == panel_identity(proposed) and irreversible is None
        seen[phase["phase"]] = proposed
        if phase["phase"] == 2:
            assert age == stop["end"]
            continue
        before_receiving, receiving_ref = archived(f"{base}/receiving.json.gz", seal)
        assert before_receiving["status"] == stop["preparation_status"]
        received = verify_receiving(case, before, event, panel, before_receiving, epochs)
        if received is None:
            assert age == stop["end"]
            continue
        checkpoint, checkpoint_ref = archived(f"{base}/first_checkpoint.json.gz", seal)
        second_read, second_ref = archived(f"{base}/second_readings.json.gz", seal)
        assert checkpoint["terminal_absolute_birth"] == age and checkpoint["stage_sha256"] == digest(stage)
        assert checkpoint["raw"] == tape["raw"][:len(checkpoint["raw"])] and tape["resumed_from_sha256"] == digest(checkpoint)
        assert second_read["decision"] == stop["second_primary"] and second_read["start"] == age
        phase = second_layout(panel["axes"], panel["lost"], panel["holder"], age)
        born = {}
        epochs = received
    assert seen.get(1) == stop["first_primary"] and seen.get(2) == stop["second_primary"]
    if seen.get(2) is None and before_receiving is not None and before_receiving["passes"]:
        assert stop["end"] == seen[1]["birth"] + BASE_CAP
    elif not seen:
        assert stop["end"] == START + BASE_CAP
    assert digest(stage) == tape["stage_sha256"] and len(stages) == stop["new_births"]
    raw_counts, hits = raw_assignment(tape, menus, stages)
    return {"stream": group, "sources": {"physical": physical, "menu": menu_ref, "stop": stop_ref, "first_reader": initial_reading},
            "raw_clock": raw_clock, "actual_raw_dispositions": raw_counts, "actual_menu_hits": hits, "marks": seen, "menus": stages}


def released(seal, groups):
    assert groups == list(range(len(groups))) and 0 < len(groups) <= 8
    case = origin58()
    histories = []
    for group in groups:
        if histories:
            assert 2 not in histories[-1]["marks"]
        histories.append(audit_group(case, group, seal))
    return {"science_seal": seal, "histories": histories, "fresh_B392_draws": 0}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--release")
    parser.add_argument("--groups", type=int, nargs="+", default=list(range(8)))
    args = parser.parse_args()
    print(json.dumps(released(args.release, args.groups) if args.release else calibrate(), sort_keys=True, separators=(",", ":")))
