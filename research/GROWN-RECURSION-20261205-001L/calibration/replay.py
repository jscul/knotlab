"""Replay only already sealed suffix events and their exact stop boundaries."""

from argparse import ArgumentParser
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
sys.path.insert(0, str(ROOT / "experiments" / TICKET / f"{TICKET}-E001_free_marks"))
import marks
import runner


B = "GROWN-RECURSION-20261205-001B"
B_SAMPLE = "e0e9af3e20433c6290795083fc3a2ed225125fa2"


def replay(group):
    clock = perf_counter()
    source = marks.archived(group)
    before = perf_counter()
    reader = marks.enroll(group)
    state = runner.Suffix(reader)
    path = marks.J_ARTIFACT / "streams" / f"group-{group}"
    saved, tape_ref = marks.sealed_json(marks.J_HISTORY, path / "use.json")
    saved_menus, menu_ref = marks.sealed_json(marks.J_HISTORY, path / "use-menus.json.gz")
    require = marks.require
    require(saved["phase_start_birth"] == source["birth"] and saved["terminal_birth"] == source["birth"] + 47,
            "The archived J receiving window differs from its parent")
    old_raw = source["reference"]["raw_offers_through_R"]
    raw = []
    events = []
    terminal = None
    for draw, age, pair, third, knot, verdict, reason in saved["raw"][old_raw:]:
        raw.append([draw-old_raw, age-source["birth"], pair, third, knot, verdict, reason])
        if verdict != "accepted":
            continue
        earlier = saved["accepted_events"][age-1]
        actual = {**earlier, "birth": age-source["birth"], "raw_draw": draw-old_raw}
        event = marks.event_at(actual, source["birth"], age-source["birth"])
        events.append(event)
        current = reader.stage + (tuple(knot),)
        terminal = state.accept(age, knot, current, offer=event)
        if terminal is not None:
            break
    expected = {4: 78, 5: 56}[group]
    require(terminal is not None and terminal["phase"] == "permanent_loss" and terminal["birth"] == expected,
            "The archived suffix did not stop at its known first irrecoverable payment")
    fixture = {"raw": raw, "raw_sha256": marks.digest(raw), "starting_accepted_position": 0,
               "terminal_birth": len(events), "absolute_accepted_events": events, "stage_sha256": marks.digest(reader.stage)}
    exposure = state.exposure(fixture)
    for now, old in zip(exposure["menus"], saved_menus["menus"][:len(events)], strict=True):
        require(marks.normalized(now["menu"]) == old["menu"] and now["menu_sha256"] == old["menu_sha256"]
                and now["accepted"]["raw_draw"] + old_raw == old["accepted"]["raw_draw"],
                "The frozen J menu or its actual payer differs from replay")
    require(marks.normalized(exposure["absorbing_screen_without_draw"]["menu"]) ==
              saved_menus["menus"][len(events)]["menu"] and not exposure["disagreements"]
            and len(exposure["raw_to_menu"]) == len(raw), "The absorbing screen is not the next known archived menu")
    return {"source_group": group, "marked_birth": source["birth"], "source_rebuild_seconds": source["source_seconds"],
            "source_reference": source["reference"], "strict_history_at_R": source["strict_history_at_R"],
            "historical_reference_alternates": source["historical_reference_alternates"],
            "closed_J_tape": tape_ref, "closed_J_menus": menu_ref, "would_stop": terminal,
            "accepted_births": len(events), "raw_offers": len(raw), "opportunity": exposure["totals"],
            "preoffer_menu_and_replay_seconds": perf_counter() - before, "wall_seconds": perf_counter() - clock,
            "new_draws": 0}


def archived_fresh_clock():
    """The native fresh-generator/absolute-offset adapter on a previously observed seed."""
    clock = perf_counter()
    past = marks.j_receiving.past.first
    prefix = past.archived_prefix()
    path = Path("artifacts") / B / f"{B}-E001_free" / "streams/stream-4/physical.json"
    archived, ref = marks.sealed_json(B_SAMPLE, path)
    engine = marks.j_physical.registered()
    events = []

    def on_birth(local, law, stage, *, offer):
        event = marks.event_at(offer, 58, local)
        events.append(event)
        return {"phase": "archived_fixture_end", "birth": event["birth"]}

    result = engine._stream(prefix["stage"], archived["seed"], 1, on_birth)
    require = marks.require
    require(result["raw"] == archived["raw"][:len(result["raw"])]
            and events == archived["accepted_events"][:1]
            and len(result["raw"]) == events[0]["raw_draw"] and result["stop"] == "observer"
            and result["stage_sha256"] == events[0]["stage_sha256"],
            "A known fresh draw was changed by the suffix clock or new generator adapter")
    return {"archive": ref, "terminal_birth": events[0]["birth"], "raw_offers": len(result["raw"]),
            "known_seed_replayed_only_through_archived_boundary": True, "seconds": perf_counter() - clock, "new_draws": 0}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("fixture", choices=("4", "5", "clock"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = archived_fresh_clock() if args.fixture == "clock" else replay(int(args.fixture))
    runner.write(args.output, result)


if __name__ == "__main__":
    main()
