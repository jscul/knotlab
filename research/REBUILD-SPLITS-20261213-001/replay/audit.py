"""Census every losing birth and every earlier omission for the designated watches."""

import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("checked_split_replay", HERE / "check.py")
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)
R = CHECK.R


def planned_tape(internal, generations):
    add = CHECK.birth_factory()
    opening = tuple(add(f"opening {i}", pair) for i, pair in enumerate(CHECK.SHORT_OPEN, 1))
    first, source, initial_watch = CHECK.first_loss(add, opening[-1].output)
    build = CHECK.make_internal_filter_return if internal else CHECK.make_return
    root = build(add, source, "")
    returns = [root]
    if generations == 2:
        returns.extend(build(add, child, label) for child, label in zip(root.daughters, "LR"))
    tape = opening + first + tuple(step for block in returns for step in block.steps)
    watches = (initial_watch, *(event for block in returns for event in block.losses))
    return tape, watches


def menu(state):
    diagram, missing = R.missing_diagram(state)
    return R.FIRST.READER.meeting_pairs(diagram, missing, state.live)


def loss_census(tape, actual, watched_slots):
    lost_by_slot = {}
    before_menu = menu(actual[0])
    for slot, step in enumerate(tape, 1):
        after_menu = menu(actual[slot])
        live = actual[slot].live
        losses = {pair for pair in before_menu - after_menu if set(pair) <= live}
        if losses:
            witness = min(losses)
            CHECK.read(actual[slot - 1], witness, "written")
            CHECK.read(actual[slot], witness, "refused")
            lost_by_slot[slot] = {"slot": slot, "label": step.role, "inputs": step.pair,
                                  "designated": slot in watched_slots, "one_lost_pair": witness,
                                  "old_offers_lost": len(losses)}
        if slot in watched_slots:
            assert watched_slots[slot].watch in losses
        before_menu = after_menu
    return lost_by_slot


def classify(before, after):
    if "unavailable" in (before, after):
        return "watched_name_unavailable"
    if before != "written":
        return "watch_refused_before_loss"
    return "restored" if after == "written" else "watch_still_refused"


def try_all_omissions(tape, actual, watched_slots, lost_by_slot):
    counts = Counter()
    histories = []
    restorations = []
    end = max(watched_slots)
    for slot, step in enumerate(tape[:end - 1], 1):
        later = [(i, event) for i, event in watched_slots.items() if i > slot]
        matched, receipts = CHECK.turn(actual[slot - 1], tape[slot - 1:end], (step.role,))
        successes = slot - 2 + len(matched)
        blocked = None if successes == end else {"slot": successes + 1, **receipts[-1]}
        trials = []
        for i, event in later:
            trial = {"watch_slot": i, "watch_label": event.step.role, "pair": event.watch}
            if i > successes:
                assert blocked is not None
                trial["classification"] = f'retained_birth_{blocked["status"]}'
            else:
                before, after = matched[i - slot:i - slot + 2]
                CHECK.row_correspondence(actual[i], after, (step,))
                verdicts = CHECK.read(before, event.watch), CHECK.read(after, event.watch)
                trial["before_after"] = verdicts
                trial["classification"] = classify(*verdicts)
                if trial["classification"] == "restored":
                    restorations.append({"erased_slot": slot, "erased_label": step.role,
                                         "erased_inputs": step.pair, "erased_was_designated": slot in watched_slots,
                                         "erased_was_a_losing_birth": slot in lost_by_slot,
                                         "the_designated_predecessor": step.role == event.previous, **trial})
            counts[trial["classification"]] += 1
            trials.append(trial)
        histories.append({"erased_slot": slot, "erased_label": step.role, "erased_inputs": step.pair,
                          "erased_was_a_losing_birth": slot in lost_by_slot,
                          "first_block": blocked, "later_watches": trials})
    return {"comparison_counts": dict(sorted(counts.items())), "restorations": restorations,
            "one_history_per_omission": histories}


def run_one(internal, generations, previous):
    tape, watched = planned_tape(internal, generations)
    assert [list(row.row) for row in tape] == previous["actual_rows"][:len(tape)]
    labels = {row.role: slot for slot, row in enumerate(tape, 1)}
    watched_slots = {labels[event.step.role]: event for event in watched}
    assert all(previous["losses"][event.step.role]["watch"] == list(event.watch) for event in watched)
    actual, receipts = CHECK.turn(R.POLICY.seed(), tape)
    assert len(actual) == len(tape) + 1, receipts[-1]
    census = loss_census(tape, actual, watched_slots)
    return {"births_after_seed": len(tape), "generations": generations, "designated_losses": len(watched),
            "all_losing_births": list(census.values()), **try_all_omissions(tape, actual, watched_slots, census)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="census the first internal-filter generation")
    args = parser.parse_args()
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 6000))
    previous = json.loads((HERE / "results.json").read_text())
    if args.pilot:
        result = run_one(True, 1, previous["internal_filter_case"])
    else:
        result = {"internal_filter": run_one(True, 2, previous["internal_filter_case"]),
                  "short": run_one(False, 2, previous["short_case"])}
    print(json.dumps(result, indent=2))
