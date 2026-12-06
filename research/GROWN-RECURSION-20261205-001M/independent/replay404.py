"""Replay each explicitly released continuation up to its first qualifying draw or closure."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from random import Random
from subprocess import check_output
from time import perf_counter

from root404 import HERE, L_SEAL, ROOT, bind_event, digest, equal, require, save, sealed
from chronology370 import replay
from layers404 import Rung, axes_key, pairs, priority, translate_initial, verify_origin
from signed404 import slot_support


TICKET = "GROWN-RECURSION-20261205-001M"
FAMILY = f"{TICKET}/{TICKET}-E001_continue"
CAP = 47
OFFSET = 68
ORIGIN = 80
DESIGN = "a3d9c1729be2a551a7e50b8781fd9fa50932c85b"


def verify_commit_relationship(a, b):
    check_output(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT)


def verify_seals(authority, science):
    verify_commit_relationship(L_SEAL, DESIGN)
    require(all(authority[k]["seal"] == DESIGN for k in ("design", "contract")), "A released rung changes the frozen protocol")
    for ref in [authority["design"], authority["contract"], *authority["code"], *authority["original_L"].values()]:
        verify_commit_relationship(ref["seal"], science)
        _, found = sealed_bytes(ref["seal"], ref["path"])
        require(found == ref["sha256"], "One cited source or implementation differs from its seal")


def sealed_bytes(rev, path):
    from hashlib import sha256
    from relations370 import git_bytes

    blob = git_bytes(rev, path)
    return blob, sha256(blob).hexdigest()


def restore(raw_state):
    version, words, gauss = raw_state
    rng = Random(0)
    rng.setstate((version, tuple(words), gauss))
    return rng


def replay_segment(root_stage, previous, tape, segment):
    """Independently resume from the predecessor RNG and also verify the entire registered tape."""
    old_clock = previous["checkpoint"]
    new_clock = tape["checkpoint"]
    begin = old_clock["at_raw_draw"]
    position = old_clock["at_birth"]
    n = max(map(max, root_stage)) + 1
    held = pairs(root_stage)
    written = set(root_stage)
    accepted_so_far = root_stage
    rng = restore(old_clock["rng_state"])
    require(tape["seed"] == previous["seed"] and tape["birth_offset"] == OFFSET
            and tape["starting_accepted_position"] == position
            and tape["requested_absolute_cap"] == position + CAP
            and tape["resumed_from_sha256"] == digest(previous) and tape["predecessor_rng_reused"] is True
            and tape["raw"][:begin] == previous["raw"] and tape["raw_sha256"] == digest(tape["raw"])
            and tape["accepted_events"][:position] == previous["accepted_events"]
            and tape["absolute_accepted_events"][:position] == previous["absolute_accepted_events"]
            and tape["segment_absolute_accepted_events"] == tape["absolute_accepted_events"][position:]
            and tape["refusals"][:len(previous["refusals"])] == previous["refusals"], "One continuation rewrites its seed-local prefix")
    boundary = {"absolute_birth": position + OFFSET, "raw_already_closed": begin, "next_raw_draw": begin + 1,
                "stage_sha256": digest(root_stage), "rng_state_sha256": digest(rng.getstate()),
                "gate_bank_sha256": digest(old_clock["gate_bank"])}
    equal(tape["live_pre_draw_boundary"], boundary, "the sealed live same-RNG and gate-bank boundary")
    expected_rows = iter(tape["segment_absolute_accepted_events"])
    for index, (draw, local, pair, third, law, verdict, _) in enumerate(segment, begin + 1):
        selected = rng.choice(sorted(held))
        chosen_third = rng.randrange(n) if rng.random() < 0.9 else n
        knot = tuple(sorted((*selected, chosen_third)))
        equal((draw, local, pair, third, law), (index, position + 1, selected, chosen_third, knot),
              "one actual continued raw offer from the saved proposal state")
        repeat = chosen_third in selected or knot in written
        require(repeat == (verdict == "repeat"), "A continued offer mislabels a repeated knot or third")
        if verdict == "accepted":
            position += 1
            offered = next(expected_rows)
            payer = bind_event(accepted_so_far, knot, OFFSET + position, offered)
            equal((payer, offered["third"], offered["raw_draw"], offered["birth_offset"], offered["local_birth"]),
                  (pair, third, draw, OFFSET, position), "an accepted absolute birth matches its exact raw spelling")
            written.add(knot)
            held.update(combinations(knot, 2))
            n += int(third == n)
            accepted_so_far += (knot,)
    require(next(expected_rows, None) is None and new_clock["at_birth"] == tape["terminal_birth"] == position
            and tape["terminal_absolute_birth"] == position + OFFSET
            and begin + len(segment) == len(tape["raw"]) == new_clock["at_raw_draw"]
            and digest(rng.getstate()) == digest(new_clock["rng_state"]) == new_clock["rng_state_sha256"]
            and digest(new_clock["gate_bank"]) == new_clock["gate_bank_sha256"]
            and digest(accepted_so_far) == tape["stage_sha256"], "The resumed exact random cursor or terminal accepted history differs")
    prior_stage = root_stage[:-previous["terminal_birth"]]
    basis = tuple(map(tuple, tape["births"]))
    gates = replay(prior_stage, basis, tape["raw"], tape["refusals"], tape["seed"], 0.9)
    equal((gates["terminal_roster_sha256"], gates["rng_state_sha256"], gates["raw_draws"]),
          (tape["stage_sha256"], new_clock["rng_state_sha256"], new_clock["at_raw_draw"]),
          "the independent cumulative whole-stage and raw refusal certificate")
    return {"begin": boundary, "new_raw": len(segment), "newly_accepted": len(tape["segment_absolute_accepted_events"]), "gates": gates}


def qualified_rows(rows):
    each = {}
    for r in rows:
        k = tuple(r["knot"]), tuple(r["payer"]), r["third"]
        require(k not in each and r["panels"], "One raw paying spelling is duplicated or empty")
        each[k] = tuple((x["holder_birth"], *axes_key(x)) for x in sorted(r["panels"], key=priority))
        if "holder" in r:
            require((r["holder_birth"], *axes_key(r)) == each[k][0], "A payer menu chose a different same-draw tie")
    return each


def raw_panels(rows):
    return sorted((tuple(r["knot"]), pane["holder_birth"], *axes_key(pane)) for r in rows for pane in r["panels"])


def check_slot_support(recorded, independent):
    require({int(s) for s in recorded} == set(independent), "The menu changes the set of eligible original or youngest slots")
    for index, old in recorded.items():
        new = independent[int(index)]
        equal((old["names"], not old["blocked"]), (new["retained"], new["remains_possible"]),
              "same retained values and irreparable signed status in every slot")
        for value, roles in old["witnesses"].items():
            for role, sample in roles.items():
                require(bool(sample) == new["roles"][role][value]["exists"], "The issued older-sign availability differs")


def check_menu(row, own, serial):
    known = row["menu"]
    require(digest(known) == row["menu_sha256"] and row["serial"] == serial
            and row["phase"] == known["phase"] == own["phase"] and known["rung"] == own["rung"],
            "The raw history cites a different pre-offer menu")
    for key in ("width", "pre_stage_sha256", "before_birth", "next_birth", "distinct_held_pairs", "postmark_holders", "exact_raw_mass"):
        equal(known[key], own[key], f"preceding stage and exact menu {key}")
    if "source_signs_by_slot" in known:
        check_slot_support(known["source_signs_by_slot"], own["slots"])
    zero = known.get("permanent_zero")
    block = own["closure"]
    require(bool(zero) == bool(block), "An empty stage was incorrectly treated as irreversible")
    if zero:
        if "already_unpaid" in zero:
            equal(sorted(zero["already_unpaid"]), sorted(block["first_failures"]), "first irreversible paid failure roles")
        else:
            require(block["cause"] == "all_eligible_signed_slots_closed" and zero["every_slot_has_an_irrevocable_source_sign_loss"],
                    "Only a certified missing ancestral sign in every slot closes this line")
    equal(raw_panels(known["pure_signed"]), raw_panels(own["pure_signed"]), "exact literal offer/readings before funding")
    expected, chosen = qualified_rows(known["qualified"]), qualified_rows(own["qualified"])
    require(expected == chosen and known["qualified_spellings"] == len(chosen), "One complete paid spelling or tied reading was omitted or added")
    equal(sorted((r["knot"], r["payer"]) for r in known["paid_refusals"]), sorted((r["knot"], r["payer"]) for r in own["paid_refusals"]),
          "all exact signed spellings refused for chronological payment")
    return chosen


def actual_losses(read, own):
    source_rows = {(s["birth"], *axes_key(r)): r for s in own.steps for r in s["evaluated"]}
    recorded = {(r["birth"], *axes_key(r)): r for r in read["losses"]}
    require(source_rows.keys() == recorded.keys(), "The observed tape skips an exact 16-to-14 panel")
    for key, independent in source_rows.items():
        issued = recorded[key]
        accepted = next(step for step in own.steps if step["birth"] == key[0])
        all_paid = all(row["passes"] for row in accepted["checks"].values())
        require(issued["all_paid"] == all_paid and issued["complete"] == (all_paid and independent["literal_ok"]),
                "An actual exact panel changes its paid or signed eligibility")
        for word, found in independent["signs"].items():
            signed = issued["signed"][word]
            equal(signed["checks"]["aligned"], found["aligned"] is not None, "actual immediate source orientation")
            if found["aligned"] is None:
                continue
            originals = found["sibling_cohort"]
            equal(signed["checks"]["all_original_siblings"], originals["originals"] == originals["intact_sibling_originals"],
                  "all complete-original siblings of the actual signed loss")
            for role, row in signed["restorations"].items():
                require(row["only_aligned"] == found["cuts"][role]["signed"]
                        and len(row["originals"]) == found["distinct_original_returns"][role],
                        "An actual literal comparison's full signed original cohort differs")
            for role, row in signed["fixed_mates"].items():
                if found["cuts"][role]["signed"]:
                    mate = found["fixed_original_mates"][found["cuts"][role]["older_birth"]]
                    require(mate["intact_mates"] == row["count"], "The actual fixed-original reversal count differs")
                    if "pre_same_holder_count" in row:
                        require(row["pre_same_holder_count"] == mate["pre_same_new_holder_mates"]
                                and mate["post_same_new_holder_mates"] == 0, "The amended dual newest mate differs")


def verify_stops(stop, tape, recorded, reader, exposure, choices, segment):
    rows = exposure["menus"]
    equal((recorded["start"], recorded["end"], recorded["rung"], recorded["stage_sha256"], recorded["decision"]),
          (reader.start, reader.age, reader.rung, digest(reader.stage), reader.selected), "the recorded scientific chronology and first qualified mark")
    equal(exposure["disagreements"], [], "menu and direct actual reads")
    require(exposure["absolute_start"] == reader.start and exposure["absolute_end"] == reader.age
            and exposure["segment_raw_sha256"] == digest(segment) and len(segment) == stop["new_raw_draws"], "The raw exposure has a different accepted clock")
    stage_mass = raw_mass = Fraction()
    counts = Counter()
    for row in rows:
        age = row["next_birth"]
        stage_mass += Fraction(*choices[age]["own"]["exact_raw_mass"])
        counts.update(stages=1, stages_with_opportunity=bool(choices[age]["menu"]))
    links = []
    for draw, local, pair, third, law, status, _ in segment:
        age = OFFSET + local
        at = choices[age]
        qualified = (tuple(law), tuple(pair), third) in at["menu"]
        require(not qualified or status == "accepted", "A signed fully paid raw offer was physically refused")
        counts.update(raw_offers=1, offers_at_opportunity=bool(at["menu"]), qualified_offers=qualified,
                      qualified_accepts=qualified and status == "accepted")
        raw_mass += Fraction(*at["own"]["exact_raw_mass"])
        links.append({"raw_draw": draw, "next_birth": age, "menu_serial": at["shown"]["serial"], "qualified_choice": qualified})
    equal(links, exposure["raw_to_menu"], "all raw repeats and refusals share their stable pre-offer menu")
    require(exposure["raw_sha256"] == (tape["raw_sha256"] if tape else digest([])), "The exposure cites another cumulative tape")
    totals = dict(counts) | {"sum_exact_raw_mass_across_stages": (stage_mass.numerator, stage_mass.denominator),
                            "sum_exact_raw_mass_across_draws": (raw_mass.numerator, raw_mass.denominator)}
    equal(totals, exposure["totals"], "the exact visited-stage and realized-draw opportunity sums")
    equal(totals, stop["opportunity"], "the terminal exposure sums")
    ending = exposure["undrawn_permanent_zero"]
    if reader.selected is not None:
        require(not ending and stop["status"] == "provisional_primary", "The first actual qualifying draw was not the recorded stop")
        equal(stop["decision"], reader.selected, "the terminal first decision")
    elif ending is not None:
        independent = reader.menu()
        require(independent["closure"] and stop["status"] == "permanent_loss" and stop["decision"]["birth"] == reader.age,
                "The next undrawn stage is not an irreversible closure")
        require(stop["decision"]["closure"] == ending["menu"]["permanent_zero"]
                and stop["decision"]["phase"] == "permanent_loss", "The stop receipt cites a different closure")
        check_menu(ending, independent, len(rows) + 1)
    else:
        require(stop["status"] == "accepted_cap" and stop["decision"] is None and reader.age == reader.start + CAP,
                "A nonterminal stage was stopped early")
    require(stop["starting_birth"] == reader.start and stop["terminal_birth"] == reader.age
            and stop["terminal_stage_sha256"] == digest(reader.stage), "The stop designates a different actual stage")
    if tape:
        equal(tape["decision"], stop["decision"], "the actual physical and scientific decision")
    actual_losses(recorded, reader)
    equal({k: row["birth"] for k, row in recorded["first_failures"].items() if row},
          {k: a.first_failure["birth"] for k, a in reader.arms.items() if a.first_failure}, "the first irreversible exact-payer failures")
    return totals, reader.disposition(slot_support(reader.stage, reader.ancestry, reader.cuts, reader.slots))


def run_window(science, rung, root, previous):
    path = f"artifacts/{FAMILY}/rung-{rung}"
    available = {p.rsplit("/", 1)[1] for p in check_output(["git", "ls-tree", "-r", "--name-only", science, "--", path], cwd=ROOT).decode().splitlines()}
    references = {}

    def get(name):
        record, references[name] = sealed(science, f"{path}/{name}")
        return record

    stop = get("stop.json")
    require(stop["rung"] == rung and stop["status"] != "menu_audit_error", "The producer did not issue a valid terminal rung")
    verify_seals(stop["authority"], science)
    if root is None:
        require(available == {"preparation.json.gz", "stop.json"} and stop["status"] == "unpreparable_verified_source"
                and stop["new_raw_draws"] == 0 and stop["terminal_stage_sha256"] == previous["stage_sha256"],
                "An unpreparable source changed the exact continuation")
        return {"references": references, "status": stop["status"]}, None, previous
    get("preparation.json.gz")
    frozen = get("receiving-source.json.gz")
    verify_origin(root, frozen)
    tape = get("physical.json.gz") if "physical.json.gz" in available else None
    segment = [] if tape is None else tape["raw"][len(previous["raw"]):]
    physical = replay_segment(root["stage"], previous, tape, segment) if tape is not None else None
    exposure = get("menus.json.gz")
    require(exposure["seed_local_raw_previous"] == previous["checkpoint"]["at_raw_draw"], "The menu receipt shifts the predecessor raw cursor")
    recorded = get("readings.json.gz")
    reader = Rung(root)
    accepted = tape["segment_absolute_accepted_events"] if tape else []
    issued, menus = exposure["menus"], {}
    for serial, (entry, event, shown) in enumerate(zip(issued, accepted, recorded["steps"], strict=True), 1):
        age = reader.age + 1
        own = reader.menu()
        choices = check_menu(entry, own, serial)
        require(own["closure"] is None and age == event["birth"], "An actual raw offer followed an independently closed stage")
        actual = tuple(event["knot"]), tuple(event["held_pair"]), event["third"]
        step = reader.advance(event)
        chosen = reader.selected
        require(bool(chosen) == (actual in choices), "The exact complete menu disagrees with independent direct actual selection")
        if chosen:
            equal(step["qualified_panels"], [x[1:] for x in choices[actual]], "all qualifying reading ties on the drawn spelling")
        equal(entry["accepted"], {"raw_draw": event["raw_draw"], "knot": actual[0], "payer": actual[1], "third": actual[2],
                                  "qualified_choice": bool(chosen), "actual_reader_mark": chosen}, "the stable menu's accepted result")
        equal({k: row["passes"] for k, row in shown["arms"].items()}, {k: row["passes"] for k, row in step["checks"].items()},
              "each actual payer and whole-stage result")
        menus[age] = {"menu": choices, "own": own, "shown": entry}
    totals, closed = verify_stops(stop, tape, recorded, reader, exposure, menus, segment)
    next_source, preparation = (reader.new_source() if reader.selected and rung < 2 else (None, None))
    compact = {b: k["own"] for b, k in menus.items()}
    require(available == references.keys(), "The sealed rung contains an unaccounted artifact")
    return {"references": references, "status": stop["status"], "age": reader.age, "mark": reader.selected,
            "physical": physical, "menus": compact, "totals": totals, "terminal_obstruction": closed,
            "next_preparation": preparation, "direct_actual": reader.steps,
            "grown_closing_participants": None if reader.selected is None else sum(v >= 27 for v in reader.selected["knot"])}, next_source, tape


def write_handoff(rung, result):
    expected = result["references"]["physical.json.gz"]
    data = {"passes": True, "mark": result["mark"], "terminal_stage_sha256": result["physical"]["gates"]["terminal_roster_sha256"],
            "scientific_receipt_sha256": expected["sha256"]}
    path = HERE / f"handoff-rung-{rung}.json"
    encoded = (json.dumps(data, separators=(",", ":")) + "\n").encode("ascii")
    if path.exists():
        require(path.read_bytes() == encoded, "The previously issued handoff changes")
    else:
        temporary = path.with_suffix(".tmp")
        temporary.write_bytes(encoded)
        temporary.replace(path)
    return str(path)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--science", required=True)
    p.add_argument("--rung", type=int, choices=(0, 1, 2), required=True)
    opt = p.parse_args()
    start = perf_counter()
    root = translate_initial()
    past = root["tape"]
    for i in range(opt.rung + 1):
        result, root, past = run_window(opt.science, i, root, past)
        if i == opt.rung:
            ref = save(f"rung-{i}.json.gz", result, {"elapsed_s": perf_counter() - start})
            handoff = write_handoff(i, result) if result.get("mark") else None
            print(json.dumps({"result": result["status"], "age": result.get("age"), "mark": result.get("mark"),
                              "counts": result.get("totals"), "handoff": handoff, "receipt": ref}), flush=True)
        else:
            require(result.get("mark") is not None, "A later rung was opened after an earlier independent terminal miss")


if __name__ == "__main__":
    main()
