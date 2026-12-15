"""Reconstruct the four selected histories from seeds, including their loss draws."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import random
from resource import RUSAGE_SELF, getrusage
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SEED = tuple(range(1, 9))
ORDER_SOURCE = RESEARCH / "KEPT-CHANGES-20261214-001" / "referee-R1" / "law.py"
INCIDENCE_SOURCE = RESEARCH / "SELF-ORGANIZE-20261214-001" / "referee-R1" / "sample_engine.py"
sys.path[:0] = [str(ORDER_SOURCE.parent), str(INCIDENCE_SOURCE.parent)]
from law import State
from sample_engine import read_menus


EVENTS = (("first", 36, 81), ("first", 60, 273), ("pairs", 6, 62), ("pairs", 3, 67))
RETAINED_PAIRS_EVENT = ("pairs", 54, 119)
WINDOW = 40


def fresh(birth):
    start = 9 + 6 * (birth - 1)
    return tuple(range(start, start + 6))


def meets(menu, pair):
    x, y = pair
    return x in menu and y in menu and menu[x] == menu[y]


def ordering(state, menu):
    parts = [sorted(part.names) for part in state.parts]
    masks = {sum(1 << name for name in part) for part in parts}
    assert masks == set(menu.values())
    return parts


def draw_pair(rng, draw, parts):
    if draw == "first":
        eligible = [name for part in parts if len(part) >= 2 for name in part]
        first = eligible[rng.randrange(len(eligible))]
        part = next(part for part in parts if first in part)
        while (second := part[rng.randrange(len(part))]) == first:
            pass
        return first, second

    rank = rng.randrange(sum(comb(len(part), 2) for part in parts))
    for part in parts:
        weight = comb(len(part), 2)
        if rank < weight:
            i = rng.randrange(len(part))
            j = rng.randrange(len(part) - 1)
            return part[i], part[j + (j >= i)]
        rank -= weight
    raise AssertionError("pair draw was outside the menu")


def sample_losses(rng, names, menu, excluded):
    """Match the recorded rejection sampler, including all failed attempts."""
    accepted = []
    for attempt in range(200):
        if len(accepted) == 3 or len(names) < 2:
            return accepted, attempt
        a, b = rng.sample(names, 2)
        proposal = a, b
        if not meets(menu, proposal) and proposal not in accepted and not any(
            a in closed and b in closed for closed in excluded
        ):
            accepted.append(proposal)
    return accepted, 200


def read_record(draw, seed, stop):
    first, past = (1, 51) if seed < 51 else (51, 101)
    path = HERE.parent / "results" / f"keeper_{draw}_{first}_{past}_1600_L3_W40.json"
    raw = path.read_bytes()
    return [row for row in json.loads(raw) if row["seed"] == seed and row["t"] <= stop], path, sha256(raw).hexdigest()


def regrow(draw, seed, stop):
    rng = random.Random(seed)
    roster_order = State.seed()
    tape = [SEED]
    menu = read_menus(tape)
    losses_by_birth = {}
    divisions = []
    ancestry = dict.fromkeys(SEED, frozenset())
    inside = defaultdict(list)
    narrowed_at = {}
    prev_menu = None

    for birth in range(1, stop + 1):
        parts = ordering(roster_order, menu)
        x, y = pair = draw_pair(rng, draw, parts)
        assert meets(menu, pair), (draw, seed, birth, pair)
        # The predecessor order adapter sorted names before constructing P0.
        old = set(next(part for part in parts if x in part))
        issued = fresh(birth)
        enclosing = ancestry[x] & ancestry[y]
        for closure in enclosing:
            inside[closure].append(birth)
        ancestry.update(dict.fromkeys(issued, enclosing | {birth}))

        tape.append(pair + issued)
        roster_order.step(x, y, issued)
        prev_menu, menu = menu, read_menus(tape)
        assert menu.keys() == (prev_menu.keys() - {x, y}).union(issued)
        survivors = old - {x, y}
        split = {menu[name] for name in survivors | set(issued)}
        if len(split) < 2:
            continue

        touched = {closure for name, mask in menu.items() if mask in split for closure in ancestry[name]}
        departing = {}
        for closure in sorted(touched - narrowed_at.keys()):
            unpaid = {name for name in menu if closure in ancestry[name]}
            unpaid_mask = sum(1 << name for name in unpaid)
            if unpaid and all(menu[name] & unpaid_mask == menu[name] for name in unpaid):
                narrowed_at[closure] = birth
                departing[closure] = unpaid

        losses, attempts = sample_losses(rng, list(survivors), menu, departing.values())
        losses_by_birth[birth] = losses
        divisions.append({"birth": birth, "attempts": attempts, "losses": losses,
                          "narrowed_closures": sorted(departing)})

    assert prev_menu is not None
    ordering(roster_order, menu)
    candidates = {closure for closure in narrowed_at if stop - narrowed_at[closure] <= WINDOW and inside[closure]}
    containing_candidate = {
        ancestor for closure in candidates for ancestor in ancestry[fresh(closure)[0]] - {closure}
    }
    minimal = candidates - containing_candidate
    return tape, losses_by_birth, divisions, prev_menu, menu, inside, narrowed_at, minimal


def drop_with_users(tape, drop):
    """Preserve birth IDs and physical names through the intervention."""
    omitted = []
    missing_names = set()
    kept = [tape[0]]
    menu = read_menus(kept)
    before_last = None
    for birth, row in enumerate(tape[1:], 1):
        if birth == len(tape) - 1:
            before_last = menu
        x, y, *issued = row
        if birth in drop or x in missing_names or y in missing_names:
            omitted.append(birth)
            missing_names.update(issued)
        else:
            assert meets(menu, (x, y)), (birth, (x, y), sorted(drop))
            kept.append(row)
            menu = read_menus(kept)
    return omitted, before_last, menu


def outcome(before, after, loss):
    return {"before_present": all(n in before for n in loss),
            "after_present": all(n in after for n in loss),
            "before_meets": meets(before, loss), "after_meets": meets(after, loss)}


def run_event(draw, seed, birth):
    started = perf_counter()
    tape, losses_by_birth, divisions, before, after, inside, narrowed_at, candidates = regrow(draw, seed, birth)
    recorded, source, digest = read_record(draw, seed, birth)
    regenerated = [(t, pair) for t, losses in losses_by_birth.items() for pair in losses]
    assert regenerated == [(row["t"], tuple(row["pair"])) for row in recorded], (draw, seed, birth)
    losses = losses_by_birth[birth]
    target_rows = [row for row in recorded if row["t"] == birth]
    removals = {closure: drop_with_users(tape, set(inside[closure])) for closure in sorted(candidates)}
    keepers = []
    for row in target_rows:
        loss = tuple(row["pair"])
        full = outcome(before, after, loss)
        assert full == {"before_present": True, "after_present": True,
                        "before_meets": True, "after_meets": False}
        assert candidates == {item["closure"] for item in row["keepers"]}
        keeper_count = 0
        for expected in row["keepers"]:
            closure = expected["closure"]
            omitted, without_before, without_after = removals[closure]
            observed = outcome(without_before, without_after, loss)
            keeper = observed["after_meets"]
            keeper_count += keeper
            assert expected["outcome"] == ("keeper" if keeper else "not a keeper")
            assert expected["inside_births"] == len(inside[closure])
            assert expected["dropped_users"] == len(omitted) - len(inside[closure])
            keepers.append({"loss": loss, "closure_birth": closure, "narrowed_at": narrowed_at[closure],
                            "inside_births": inside[closure], "omitted_births": omitted,
                            "keeper": keeper, "full": full, "withheld": observed})
        assert row["k"] == keeper_count

    return {"draw": draw, "seed": seed, "birth": birth, "ordered_pairs": [row[:2] for row in tape[1:]],
            "losses": losses, "keepers": keepers, "dividing_births": divisions,
            "prefix_losses_matched_in_order": len(regenerated),
            "loss_record": str(source.relative_to(RESEARCH)), "loss_record_sha256": digest,
            "elapsed_seconds": perf_counter() - started}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--case", type=int, choices=range(1, len(EVENTS) + 1))
    selection.add_argument("--retained-pairs", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.retained_pairs:
        selected = (RETAINED_PAIRS_EVENT,)
    else:
        selected = EVENTS if args.case is None else (EVENTS[args.case - 1],)
    events = []
    for event in selected:
        result = run_event(*event)
        events.append(result)
        print(event, len(result["dividing_births"]), result["prefix_losses_matched_in_order"],
              round(result["elapsed_seconds"], 3), "seconds", flush=True)
    if args.output:
        sources = (ORDER_SOURCE, INCIDENCE_SOURCE)
        with args.output.open("x") as output:
            json.dump({"events": events, "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss,
                       "predecessor_sources_sha256": {str(source.relative_to(RESEARCH)): sha256(source.read_bytes()).hexdigest()
                                                       for source in sources}}, output, indent=2)
            output.write("\n")


if __name__ == "__main__":
    main()
