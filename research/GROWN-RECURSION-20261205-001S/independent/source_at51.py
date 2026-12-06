"""Check the first paid S source on its unchanged tape through birth 51."""

from collections import Counter
from time import perf_counter
import json

from replay_s import HERE, digest, early_mark
from source_s import qual_source
from grown_census import CANONICAL, history, pins, scan
from grown_controls import (complement, complete_siblings, literal, matched_originals, originals, payment_row,
                            read_map, read_state, remove, same_original_mate, signed)
from grown_inputs import at, q_tape, remember, require


Q_SEAL = "2d11030c737fedd7bcc529e6d5dadfc38cc32cd3"
S_SEAL = "0ffb4e1542649fb1e5b7ed45c21e4c9b65edf959"
GROUP, ARM, MARK, END, FOUNDER, D = 3, "newest_pair", 41, 51, 38, 8
READ, MISS = (27, 29, 31, 32), ("0001", "1110")
RESTORATIONS = ("omit_41", "fresh_null_41", "omit_lower", "omit_introducing")


def map_names(values, shift):
    return read_map(values, *shift) if shift else tuple(values)


def attach(stage, events, mark, initial, windows):
    summary = {"earlier": {}, "through": {}}
    for label, (roster, shift) in initial.items():
        rows = []
        displayed = map_names(READ, shift)
        signs = literal(roster, displayed, MISS)
        keep = label not in RESTORATIONS
        require(all((v is None) == keep for v in signs.values()), "The separate S comparison does not read the assigned source at its fork")
        starting = {w: originals(roster, pins(displayed, w)) for w in MISS}
        first_unpaid, first_closed = None, None
        for event in events[mark:]:
            age = event["birth"]
            law, drawn = (map_names(event[k], shift) for k in ("knot", "held_pair"))
            move = payment_row(roster, law, drawn, age)
            if first_unpaid is None and not move["passes"]:
                first_unpaid = move
            # Literal possibility is measured on exactly the written real tape even
            # if the corresponding proposed paid comparison has already failed.
            roster += (law,)
            live = literal(roster, displayed, MISS)
            require(not keep or all(v is None for v in live.values()), "An intact branch reopens a previously lost word")
            if first_closed is None and not keep and any(v is None for v in live.values()):
                first_closed = {"birth": age, "source_words": [w for w, v in live.items() if v is None]}
            rows.append({"birth": age, "physical_raw_draw": event["raw_draw"], "physical_payer": event["held_pair"],
                         "physical_knot": event["knot"], "mapped_payment": move, "source_words": live})
            windows[age][label] = (roster, shift)
        terminal = {w: originals(roster, pins(displayed, w)) for w in MISS}
        summary["earlier"][label] = starting
        summary["through"][label] = {"paid_from_mark": first_unpaid is None, "first_missing_payer_or_gate": first_unpaid,
                                     "first_lost_source_word": first_closed, "complete_originals": terminal,
                                     "original_counts_at_mark": {w: len(c) for w, c in starting.items()},
                                     "original_counts_at_end": {w: len(c) for w, c in terminal.items()},
                                     "equal_complete_original_sets": all(terminal[w].keys() == starting[w].keys() for w in MISS),
                                     "steps": rows, "paid_terminal_sha256": digest(roster)}
    require(windows[END]["physical"][0] == stage, "The real S endpoint and independently advanced physical arm differ")
    return summary


def slots(stage, arms, born):
    available = {h: f for h, f in born.items() if f > MARK}
    result = []
    for retired in READ:
        for h, age in available.items():
            axis = tuple(v for v in READ if v != retired) + (h,)
            intact_half = tuple(w for w in CANONICAL if read_state(stage, pins(axis, w)) is not None)
            old_positions = dict(zip(READ, MISS[0], strict=True))
            typed = []
            for bit in ("0", "1"):
                target = "".join(old_positions[v] for v in axis[:-1]) + bit
                pair = (target, complement(target))
                alignment = dict(zip(pair, MISS, strict=True))
                returns = {label: signed(arms[label][0], map_names(axis, arms[label][1]), pair,
                                         map_names(READ, arms[label][1]), alignment) for label in RESTORATIONS}
                # A future accepted write could exclude some current bypasses. A missing
                # pre-offer aligned state in any cut can never be supplied by that write.
                opening = all(v["aligned"] is not None for view in returns.values() for v in view.values())
                is_ready = len(intact_half) == 8 and opening
                tests = None
                if is_ready:
                    siblings = complete_siblings(stage, stage, axis, pair, h)
                    fixed = same_original_mate(stage, stage, arms["omit_41"][0], axis, pair, READ, alignment, 32, h)
                    tests = {"all_current_original_siblings": all(v["passes"] for v in siblings.values()),
                             "same_original_earlier_mates_currently_possible": all(v["passes"] for v in fixed.values()),
                             "current_original_siblings": siblings, "possible_mates": fixed}
                typed.append({"target_words": pair, "source_alignment": alignment, "cut_returns": returns,
                              "aligned_open_in_each_comparison": opening, "full_panel_and_aligned_openings": is_ready,
                              "necessary_fixed_original_tests_before_a_potential_next_write": tests})
            result.append({"retired": retired, "incoming": h, "incoming_introduction": age, "axes": axis,
                           "intact_word_count": 2 * len(intact_half), "intact_half_words": intact_half, "choices": typed})
    return result


def two_real_links(windows, events):
    links = []
    for age, axes, words in ((45, (27, 29, 31, 34), ("0001", "1110")), (51, (27, 29, 32, 37), ("0010", "1101"))):
        comparison = {}
        for f in range(max(42, next(b for b, e in enumerate(events, 1) if e["third"] == axes[-1])), age + 1):
            steps = {}
            for role in RESTORATIONS:
                roster, translation = windows[f][role]
                u, v = map_names(READ, translation), map_names(axes, translation)
                steps[role] = {"earlier_source": literal(roster, u, MISS), "later_reading": literal(roster, v, words),
                               "both_aligned": signed(roster, v, words, u, dict(zip(words, MISS, strict=True)))}
            comparison[f] = steps
        links.append({"birth": age, "axes": axes, "actual_write": events[age-1], "words": words, "chronological_routes": comparison})
    return links


def forced_equal(stage, assumptions, actual):
    law = actual["knot"]
    require(read_state(stage, assumptions) is not None, "There is no prior route to explain")
    possible = {f"{v:03b}": read_state(stage, assumptions + pins(law, f"{v:03b}")) for v in range(8)}
    require([w for w, found in possible.items() if found is not None] == ["000"],
            "The restrictive drawn knot does not directly rule out the proposed prior sector")
    return {"birth": actual["birth"], "actually_drawn_knot": law, "payer": actual["held_pair"], "word_table_before_with_pins": possible}


def run():
    base, events, _, stop, refs = q_tape(Q_SEAL, GROUP, ARM, need_receiving=False)
    real, born = history(base, events, digest)
    n = len(base)
    require(len(events) == END and tuple(base[D]) == (2, 11, 22) and born[32] == FOUNDER, "The current-source physical input changed")
    first = next(r for r in scan(base, events[:MARK], digest)["losses"]["older_16_to_14"] if r["birth"] == MARK and r["axes"] == READ)
    prefix = real[:n + MARK]
    registered = early_mark(prefix, base, first)
    checked = qual_source(base, events[:MARK], prefix, registered)
    role, = [z for z in checked if z["holder"] == 32 and z["status"] == "paid_first_mark_no_later_claim"]
    trace, = [z for z in role["lower_options"] if z["lower_index"] == D and z["status"] == "paid_first_mark_no_later_claim"]
    matched = trace["matched_first_mark"]
    pivot = matched["private"][0]
    initial = {"physical": (prefix, None), "omit_41": (prefix[:-1], None),
               "fresh_true_41": (matched["true_stage"], (pivot, 2)), "fresh_null_41": (matched["neutral_stage"], (pivot, 2)),
               "omit_lower": (remove(prefix, (D,)), None), "omit_introducing": (role["registered_two_write_J"]["stage"], (32, 1))}
    windows = {b: {} for b in range(MARK + 1, END + 1)}
    comparisons = attach(real, events, MARK, initial, windows)
    ready = slots(real, windows[END], born)
    tally = {}
    for r in READ:
        current = [v for v in ready if v["retired"] == r]
        choices = [w for v in current for w in v["choices"] if w["full_panel_and_aligned_openings"]]
        tally[r] = {"postmark_holders": len(current), "full_panels": sum(x["intact_word_count"] == 16 for x in current),
                    "full_panels_with_all_cut_openings": sum(any(w["full_panel_and_aligned_openings"] for w in v["choices"]) for v in current),
                    "compatible_complementary_sign_choices": len(choices),
                    "with_both_necessary_current_fixed_original_checks": sum(all(w["necessary_fixed_original_tests_before_a_potential_next_write"][k]
                                    for k in ("all_current_original_siblings", "same_original_earlier_mates_currently_possible")) for w in choices)}
    still = {r: v for r, v in comparisons["through"].items() if v["first_lost_source_word"] or v["first_missing_payer_or_gate"]}
    links = two_real_links(windows, events)
    stage49, _ = windows[49]["omit_lower"]
    stage50, _ = windows[50]["omit_lower"]
    blocking_align = forced_equal(stage49, pins(READ, "0001") + pins((37,), "0"), events[49])
    blocking_raw = forced_equal(stage50, pins((27, 29, 32, 37), "0010"), events[50])
    exact_tape, exact_ref = at(Q_SEAL, refs["tape"]["path"])
    k = exact_tape["checkpoint"]
    require(k["at_birth"] == END and k["at_raw_draw"] == 108 and digest(k["rng_state"]) == k["rng_state_sha256"]
            and exact_tape["arm"] == ARM and stop["stop"]["named_conditions"]["closed_aligned_signs"]
            and not still and all(v["compatible_complementary_sign_choices"] > 0 for v in tally.values()),
            "The independent S source continuation checks disagree with the issued b51 physical state")
    return {"designated_source_S_seal": S_SEAL, "physical_Q_release": Q_SEAL, "references": refs, "bound_physical_tape": exact_ref,
            "scope": "Observed S source and the actually issued same Q newest-pair tape, with no post-birth-51 draw or new continuation.",
            "prospective_S_source": registered, "registered_initial_paid_role": role,
            "clock": {"terminal_absolute_birth": END, "raw_cursor": 108, "registered_Q_kernel": ARM,
                       "seed": exact_tape["seed"], "rng_state_sha256": k["rng_state_sha256"],
                       "stage_sha256": exact_tape["stage_sha256"], "unopened_next_raw_index": k["at_raw_draw"] + 1},
            "distinct_Q_stop": stop["stop"], "S_controls": comparisons, "permanent_failures": still,
            "later_holder_slot_counts": tally, "actual_later_holders_and_words": ready, "two_actual_near_uses": links,
            "b50_ends_D_aligned_h37_sector": blocking_align, "b51_ends_raw_D_later_word_sector": blocking_raw,
            "closed_S_source": bool(still), "new_proposals": 0}


if __name__ == "__main__":
    start = perf_counter()
    checked = run()
    summary = {label: row["original_counts_at_end"] for label, row in checked["S_controls"]["through"].items()}
    print(json.dumps({"receipt": remember(HERE, "source_at51.json.gz", checked, {"elapsed_s": perf_counter() - start}),
                      "clock": checked["clock"], "no_permanent_failure": not checked["permanent_failures"],
                      "restoring_originals": summary, "slots": checked["later_holder_slot_counts"]}, separators=(",", ":")))
