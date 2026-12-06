"""Check the independent J adjudicator on the closed 17, 58, 107 and 114 fixtures."""

import json
from time import perf_counter

from inputs400 import B381_DONORS, B381_UPPER, digest, donors381, equal, require, save, sealed
from menu400 import spelling, stage_minus
from payment381 import Paid, old
from replay400 import check_menu, meter, qualified_options, signed_options
from study400 import ReceivingReplay, SourceReplay


CODE = "75ad2235357e8b9abe8fe18001ce6758b01d8e4f"
ARCHIVE = "893320812319eeeca43a27f781730c11c1330d80"
FAMILY = "FREE-TWO-GENERATION-20261205-001"
CAL = "research/GROWN-RECURSION-20261205-001J/calibration"


def clean_laws(roster):
    return tuple(map(tuple, roster))


def init_formation(base, events, first):
    laws = clean_laws(row["knot"] for row in events)
    paid = clean_laws(row["held_pair"] for row in events)
    return SourceReplay(base, laws[:first], paid[:first], complete_controls=True)


def read_event(reader, event):
    law, payer, third = spelling({"knot": event["knot"], "payer": event["held_pair"], "third": event["third"]})
    require(digest(reader.stage + (law,)) == event["stage_sha256"], "A closed accepted event refers to a different real prefix")
    return reader.advance(law, payer, third)


def formation():
    expected, ref = sealed(CODE, f"{CAL}/receipt.json")
    g4, sources = expected["cases"]["g4"], expected["refs"]
    donor, base_ref = sealed(B381_DONORS, donors381.path("donors", 4))
    tape, tape_ref = sealed(B381_UPPER, donors381.path("repeat", 4))
    events = tape["accepted_events"][:17]
    reader = init_formation(clean_laws(donor["base"]), events, 8)
    equal(reader.M, g4["M"], "closed formation M")
    for event in events[8:16]:
        require(read_event(reader, event)[0] is None, "The closed fixture had an earlier eligible source")
    began = perf_counter()
    menu = reader.menu()
    elapsed = perf_counter() - began
    when = g4["pre17_menu"]
    equal(signed_options(menu, "raw"), signed_options(when, "pure_signed"), "closed formation exact signs")
    yes = qualified_options(menu, "R")
    require(yes == qualified_options(when, "R"), "The archived formation offers differ in exact payer and local match")
    require(len(yes) == 16 and menu["raw_mass"] == (3, 700), "The archived exact positive opportunity did not reproduce")
    require(read_event(reader, events[16])[0] is None, "The archived actual fresh third was misclassified as a selected source")

    learning = g4["actual_b17"]
    equal(events[16], learning, "the archived actual offer missing the exact menu")
    archived = expected["cases"]["at58"]
    wanted = "artifacts/FREE-FROM-BIRTH-24-20261205-001/FREE-FROM-BIRTH-24-20261205-001-E001_free/streams/stream-6/N.json"
    upper, continued = sealed(sources[wanted]["seal"], wanted)
    require(continued["sha256"] == sources[wanted]["sha256"], "The archived 58 source input has changed")
    aged, aged_ref = sealed(B381_UPPER, donors381.path("formation", 2))
    donor2, donor_ref = sealed(B381_DONORS, donors381.path("donors", 2))
    whole = aged["accepted_events"] + upper["accepted_events"][:34]
    positive = init_formation(clean_laws(donor2["base"]), whole, 24)
    equal(positive.M, archived["M"], "closed source enrollment at M24")
    for event in whole[24:57]:
        require(read_event(positive, event)[0] is None, "The closed source at 58 was not the first")
    live = positive.menu()
    require(qualified_options(live, "R") == qualified_options(archived["nominated_full_menu"], "R"),
            "The closed stage before 58 differs in exact raw offers")
    found, _ = read_event(positive, whole[-1])
    equal(found, archived["R"], "earliest actual closed R at 58")
    return {"at17": {"references": (ref, base_ref, tape_ref), "M": reader.M, "menu": menu,
                     "actual_fresh_third": events[16], "exact_independent_menu_s": elapsed},
            "at58": {"references": (continued, aged_ref, donor_ref), "M": positive.M, "R": found,
                     "responsible_omissions": {k: len(p["restored_paid_witnesses"][k])
                                              for _, p in positive.source["complete_original_paid_controls"].items()
                                              for k in ("omit_D", "omit_J")},
                     "menu": live, "complete_original_paid_controls": positive.source["complete_original_paid_controls"]}}


def hearing():
    bundle, base_ref = sealed(ARCHIVE, f"research/{FAMILY}/source/group-6-b99.json.gz")
    tape, tape_ref = sealed(ARCHIVE, f"artifacts/{FAMILY}/{FAMILY}-E001_free/physical/group-1.json")
    recorded, archived_ref = sealed(CODE, f"{CAL}/physical/114.json.gz")
    expected = recorded["result"]
    label = {"omit_51": "bare_R"}
    cuts = {label.get(k, k): tuple(v) for k, v in bundle["cuts"].items()}
    stage = clean_laws(bundle["stage"])
    require(digest(stage) == bundle["source_stage_sha256"] == expected["source_99_sha256"], "The closed receiving fixture has another source")
    arms = {}
    for name, (roster, shifts, bits) in bundle["phases"]["after"]["layout"].items():
        name = label.get(name, name)
        require(len(shifts) <= 1, "The closed fixture does not use a single row of private names")
        pivot, size = shifts[0] if shifts else (0, 0)
        arms[name] = Paid(old.Arm(stage_minus(stage, cuts[name]), clean_laws(roster), pivot, size, clean_laws(bits)))
    source = bundle["source"]
    frozen = {"stage": stage, "mark": {"birth": 99, "holder": source["source_holder"], "axes": tuple(source["R"]), "words": tuple(source["R_words"])},
              "cuts": cuts, "arms": arms, "Q": tuple(source["Q"]), "Q_words": tuple(source["Q_words"])}
    reader = ReceivingReplay(frozen)
    official = expected["menus_and_actual_links"]
    rows, decisions = {}, []
    for entry, offer in zip(official["menus"], tape["accepted_events"][:15], strict=True):
        serial = reader.age - 99 + 1
        before = reader.menu()
        choices = check_menu(entry, before, "use", reader.age + 1, serial)
        mark, _ = read_event(reader, offer)
        equal(mark, entry["accepted"]["actual_reader_mark"], "closed actual receiving selection")
        actual = tuple(offer["knot"]), tuple(offer["held_pair"]), offer["third"]
        require((actual in choices) == bool(mark), "The closed receiving actual disagrees with the complete raw menu")
        rows[reader.age] = {"raw_mass": before["raw_mass"], "choices": choices, "certification": before}
        if mark:
            decisions.append({"mark": mark, "complete_original_paid_controls": reader.complete_original_paid_controls})
            # Read the rest of the already closed fixture to check the separate 114 observation.
            reader.mark = None
    equal([r["mark"] for r in decisions], [expected["first_J_decision"], expected["verified_later_archived_event"]],
          "closed receiving marks at 107 and 114")
    raw = [row[:1] + [row[1] + 99] + row[2:] for row in tape["raw"] if row[1] <= 15]
    totals = meter(official, 99, 114, tape | {"raw": raw}, rows)
    for row in rows.values():
        del row["choices"]
    return {"references": (base_ref, tape_ref, archived_ref), "observed_marks": decisions, "menus": rows, "totals": totals,
            "continued_on_archive_after_first": True, "same_birth_empty": not rows[100]["certification"]["qualified"]}


if __name__ == "__main__":
    base = perf_counter()
    first = formation()
    gap = perf_counter()
    later = hearing()
    print(json.dumps(save("menu_calibration.json.gz", {"new_draws": 0, "formation": first, "receiving": later},
                          {"formation_s": gap - base, "receiving_s": perf_counter() - gap})), flush=True)
