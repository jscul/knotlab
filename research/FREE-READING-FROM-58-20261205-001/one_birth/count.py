"""Count one-knot closure possibilities at reached prefixes without writing any test knots."""

from argparse import ArgumentParser
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TRACK_FILE = HERE.parent / "opportunities" / "track.py"
TRACK_SEAL = "8f5cc760a88a1c6fb9822229ea841f6e4620b9c9"
MEASURES = (
    "prebirths", "all_eleven_paid_prebirths", "observed_direct_panels", "prebirth_complete_panels",
    "all_eleven_paid_complete_panels", "paid_source_compatible_panels", "signed_orientations", "complementary_orientations",
    "signed_with_funded_closure", "signed_without_funded_closure", "signed_with_fewer_than_two_forced",
    "signed_with_pairs_but_no_payer", "complementary_with_funded_closure", "complementary_without_funded_closure",
    "unfunded_pairs_across_signed_orientations", "funded_triples_across_signed_orientations",
    "paying_aliases_across_signed_orientations", "funded_prefix_and_triples", "funded_prefix_triples_and_payers",
    "funded_prefix_triples_actually_offered", "funded_prefix_triples_never_offered", "funded_prefix_payers_actually_offered",
    "observed_closing_signed_orientations", "observed_closing_complementary_orientations", "all_observed_changed_panels",
    "all_observed_exact_panels", "all_observed_exact_words", "prefixes_with_observed_exact_loss",
    "actual_closed_words_checked", "prebirth_live_words_checked",
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load_tracker():
    name = TRACK_FILE.relative_to(ROOT).as_posix()
    frozen = check_output(["git", "show", f"{TRACK_SEAL}:{name}"], cwd=ROOT)
    require(TRACK_FILE.read_bytes() == frozen, "The opportunity tracker differs from its scientific seal")
    spec = spec_from_file_location("b387_one_birth_opportunities", TRACK_FILE)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


track = load_tracker()
past = track.archived


def spell_target(sign, slot, holder_value):
    return sign[:slot] + holder_value + sign[slot + 1:]


def compatible_sign(word, slot):
    found = [sign for sign in track.SIGNS if spell_target(sign, slot, word[slot]) == word]
    require(len(found) <= 1, "A target word has two incompatible source signs")
    return found[0] if found else None


def equal_when_read(board, fixed, value, names):
    """Test that each indicated name takes the holder value in every intact completion."""
    other = str(1 - int(value))
    return all(not board.solve(assumptions=fixed + past.pins((name,), other)) for name in names)


def forced_names(board, axes, word, slot, names):
    fixed = past.pins(axes, word)
    require(board.solve(assumptions=fixed), "The sought target word was already excluded")
    witness = sum(1 << (lit - 1) for lit in board.get_model() if lit > 0)
    same = [name for name in names if name != axes[slot] and ((witness >> name) & 1) == int(word[slot])
            and equal_when_read(board, fixed, word[slot], (name,))]
    return same, hex(witness)


def remember_pairs(first_donors, law, index):
    for pair in combinations(sorted(law), 2):
        first_donors.setdefault(pair, {"index": index, "knot": law})


def possible_pairs(holder, equal, prior_knots, first_donors):
    funded, unfunded = [], []
    for others in combinations(equal, 2):
        knot = tuple(sorted((*others, holder)))
        require(knot not in prior_knots, "A supported target would violate an allegedly preexisting knot")
        payers = [{"held_pair": pair, "third": next(name for name in knot if name not in pair),
                   "first_prefix_donor": first_donors[pair]}
                  for pair in combinations(knot, 2) if pair in first_donors]
        if payers:
            funded.append({"knot": knot, "two_forced_names": others, "payment_orientations": payers})
        else:
            unfunded.append(others)
    return funded, unfunded


def source_values(row, phase, holder, sign, bit):
    # The source tracker uses integer holder keys in memory and strings in saved receipts.
    reads = row[phase]
    holder_row = reads[holder] if holder in reads else reads[str(holder)]
    return holder_row["by_sign_by_value"][sign][bit]


def read_panel(board, row, panel, alive, names, prior_knots, first_donors):
    """Measure the prebirth condition and predict the actual law without appending it."""
    birth, law = row["birth"], tuple(row["knot"])
    h, slot, axes = panel["h"], panel["replaced_slot"], tuple(panel["axes"])
    require(h == axes[slot] and h in law and slot in track.SLOTS, "A panel is outside the direct-use census")
    units = {word: past.pins(axes, word) for word in track.WORDS}
    before = tuple(word for word in track.WORDS if board.solve(assumptions=units[word]))
    complete = len(before) == len(track.WORDS)
    require(complete == panel["pre_table_full"], "The literal prebirth table disagrees with the sealed opportunity tracker")
    actual_others = tuple(name for name in law if name != h)
    predicted = ()
    if set(actual_others) <= set(names):
        predicted = tuple(word for word in before if equal_when_read(board, units[word], word[slot], actual_others))
    orientations = []
    if complete and alive:
        for sign in track.SIGNS:
            for bit in "01":
                sources = source_values(row, "source_h_before", h, sign, bit)
                if not all(sources.values()):
                    continue
                word = spell_target(sign, slot, bit)
                equal, example = forced_names(board, axes, word, slot, names)
                funded, unfunded = possible_pairs(h, equal, prior_knots, first_donors)
                actual_would_close = law in {item["knot"] for item in funded}
                require(actual_would_close == (word in predicted), "The modeled actual offer disagrees with its physical paying pair")
                orientations.append({"before_actual_birth": birth, "holder": h, "replaced_slot": slot, "axes": axes,
                                     "source_sign": sign, "h_value": bit, "target_word": word, "prebirth_source_counts": sources,
                                     "intact_prebirth_example": example, "forced_other_names_equal_to_h": equal,
                                     "funded_unwritten_triples": funded, "unfunded_unwritten_other_name_pairs": unfunded,
                                     "actual_offer_can_close": actual_would_close})
    by_word = {item["target_word"]: item for item in orientations}
    for word, orientation in by_word.items():
        flipped = word.translate(past.FULL_FLIP)
        require(flipped in by_word, "A complementary source-compatible target has gone missing")
        paired = by_word[flipped]
        require(all(paired[key] == orientation[key] for key in ("forced_other_names_equal_to_h", "funded_unwritten_triples",
                    "unfunded_unwritten_other_name_pairs", "actual_offer_can_close")),
                "Complementary targets have different one-knot closure possibilities")
    return before, predicted, orientations, units


def matching_raw_offers(unique_laws, unique_payers, raw_tape, offset):
    offered = []
    for draw, local_birth, pair, third, knot, verdict, reason in raw_tape:
        age, tuple_knot, tuple_pair = offset + local_birth, tuple(knot), tuple(pair)
        if (age, tuple_knot) not in unique_laws:
            continue
        require((age, tuple_knot, tuple_pair) in unique_payers and verdict in ("accepted", "rejected"),
                "A structural option was offered on a payer missing from its retained physical stage")
        offered.append({"before_actual_birth": age, "raw_draw": draw, "knot": knot, "held_pair": pair, "third": third,
                        "verdict": verdict, "gate_reason": reason})
    law_keys = {(row["before_actual_birth"], tuple(row["knot"])) for row in offered}
    payer_keys = {(row["before_actual_birth"], tuple(row["knot"]), tuple(row["held_pair"])) for row in offered}
    return offered, len(law_keys), len(payer_keys)


def measure(base, prefix, events, opportunities, raw_tape, offset):
    stage = base + prefix
    prior_knots, names, first_donors = set(stage), set().union(*stage), {}
    for index, law in enumerate(stage):
        remember_pairs(first_donors, law, index)
    rows = opportunities["prefixes"]
    require(rows[0]["birth"] == track.MARK and rows[0]["paid_open"] and len(rows) == len(events) + 1,
            "The opportunity tape has a different physical scope or unresolved opening payment")
    tallies, all_orientations, observed, sampled = Counter(dict.fromkeys(MEASURES, 0)), [], [], []
    unique_laws, unique_payers, obs_ages = set(), set(), set()
    live = True
    with past.model(stage) as board:
        for event, row in zip(events, rows[1:], strict=True):
            age, law = row["birth"], tuple(row["knot"])
            require(age == event["birth"] and law == tuple(event["knot"]) and row["payer"] == event["held_pair"]
                    and event["verdict"] == "accepted" and tuple(event["held_pair"]) in first_donors,
                    "An opportunity row differs from the actual accepted offer")
            tallies.update(prebirths=1, all_eleven_paid_prebirths=live)
            panels = []
            for panel in row["eligible_panels"]:
                started = perf_counter()
                before, predicted, orientations, units = read_panel(board, row, panel, live, sorted(names), prior_knots, first_donors)
                if len(sampled) < 10:
                    sampled.append(perf_counter() - started)
                panels.append((panel, before, predicted, orientations, units))
                complete = len(before) == len(track.WORDS)
                tallies.update(observed_direct_panels=1, prebirth_complete_panels=complete, all_eleven_paid_complete_panels=complete and live,
                               paid_source_compatible_panels=bool(orientations), signed_orientations=len(orientations),
                               complementary_orientations=len(orientations) // 2, prebirth_live_words_checked=len(before))
                for item in orientations:
                    funded, unfunded = item["funded_unwritten_triples"], item["unfunded_unwritten_other_name_pairs"]
                    representative = item["target_word"] < item["target_word"].translate(past.FULL_FLIP)
                    tallies.update(signed_with_funded_closure=bool(funded), signed_without_funded_closure=not funded,
                                   signed_with_fewer_than_two_forced=len(item["forced_other_names_equal_to_h"]) < 2,
                                   signed_with_pairs_but_no_payer=bool(unfunded) and not funded,
                                   complementary_with_funded_closure=representative and bool(funded),
                                   complementary_without_funded_closure=representative and not funded,
                                   unfunded_pairs_across_signed_orientations=len(unfunded), funded_triples_across_signed_orientations=len(funded),
                                   paying_aliases_across_signed_orientations=sum(len(candidate["payment_orientations"]) for candidate in funded),
                                   observed_closing_signed_orientations=item["actual_offer_can_close"],
                                   observed_closing_complementary_orientations=representative and item["actual_offer_can_close"])
                    for candidate in funded:
                        unique_laws.add((age, candidate["knot"]))
                        for payer in candidate["payment_orientations"]:
                            unique_payers.add((age, candidate["knot"], payer["held_pair"]))
                all_orientations.extend(orientations)

            paid_after = all(row["paid_arms"].values())
            # Replay only the actual accepted write. No funded candidate from the census is appended.
            for bit in (1, -1):
                board.add_clause([bit * (name + 1) for name in law])
            for panel, before, predicted, orientations, units in panels:
                removed = tuple(word for word in before if not board.solve(assumptions=units[word]))
                require(removed == predicted, f"Actual closure disagrees with the forced-name condition at birth {age}")
                tallies["actual_closed_words_checked"] += len(removed)
                if not removed:
                    continue
                complete = len(before) == len(track.WORDS)
                exact = complete and len(removed) == 2 and removed[0].translate(past.FULL_FLIP) == removed[1]
                tallies.update(all_observed_changed_panels=1, all_observed_exact_panels=exact,
                               all_observed_exact_words=len(removed) if exact else 0)
                if exact:
                    obs_ages.add(age)
                h, slot = panel["h"], panel["replaced_slot"]
                signed = {}
                for word in removed:
                    source = compatible_sign(word, slot)
                    counts = {key: source_values(row, f"source_h_{key}", h, source, word[slot])
                              for key in ("before", "after")} if source is not None else None
                    signed[word] = {"matched_source_sign": source, "h_value": word[slot], "source_counts": counts,
                                    "eligible_for_prebirth_census": any(item["target_word"] == word for item in orientations)}
                observed.append({"birth": age, "actual_knot": law, "actual_payer": row["payer"], "holder": h,
                                 "replaced_slot": slot, "axes": panel["axes"], "forced_other_names_in_actual_knot": [v for v in law if v != h],
                                 "before_count": len(before), "after_count": len(before) - len(removed), "exact_16_to_14": exact,
                                 "all_eleven_paid_before": live, "all_eleven_paid_after": paid_after, "lost_words": signed})
            live = paid_after
            remember_pairs(first_donors, law, len(stage))
            stage += (law,)
            prior_knots.add(law)
            names.update(law)
    offered, found_laws, found_payers = matching_raw_offers(unique_laws, unique_payers, raw_tape, offset)
    require(any(row["verdict"] == "accepted" for row in offered) == bool(tallies["observed_closing_signed_orientations"]),
            "The structural census and exact raw-offer matching disagree on an accepted closure")
    tallies.update(funded_prefix_and_triples=len(unique_laws), funded_prefix_triples_and_payers=len(unique_payers),
                   funded_prefix_triples_actually_offered=found_laws, funded_prefix_triples_never_offered=len(unique_laws) - found_laws,
                   funded_prefix_payers_actually_offered=found_payers,
                   prefixes_with_observed_exact_loss=len(obs_ages))
    require(tallies["signed_without_funded_closure"] == tallies["signed_with_fewer_than_two_forced"] + tallies["signed_with_pairs_but_no_payer"],
            "The obstruction counts do not partition the structurally impossible signed targets")
    require(past.canonical_hash(stage) == opportunities["stage_sha256"], "The reconstructed physical endpoint differs")
    return {"last_birth": rows[-1]["birth"], "tally": dict(tallies), "prebirth_orientations": all_orientations,
            "actual_losses": observed, "matching_actual_raw_offers": offered,
            "first_panels_timed": {"count": len(sampled), "seconds": round(sum(sampled), 6)}}


def calibrate():
    chronology, births, events, _, _, _ = past.read_inputs()
    receipt = track.calibration()
    continuation = receipt["references"]["continuation"]
    tape, _ = past.archive(continuation["path"], continuation["revision"])
    offset = tape["birth_offset"]
    raw = [row for row in tape["raw"] if track.MARK < offset + row[1] <= 93]
    measured = measure(chronology[0], births[:track.MARK], events[track.MARK:93], receipt["archived_paid_59_to_93"], raw, offset)
    require(measured["last_birth"] == 93 and measured["tally"]["observed_direct_panels"] == 39
            and measured["tally"]["all_observed_changed_panels"] == 0, "The 35-birth archived calibration changed")
    return {"scope": "35 already-recorded births from 59 through 93", "source_references": receipt["references"],
            "result": measured, "new_draws": 0, "hypothetical_laws_written": 0}


def campaign(release, groups):
    started = perf_counter()
    chronology, births, _, _, _, _ = past.read_inputs()
    opportunity_receipt = track.sealed_histories(release, groups)
    totals, cases = Counter(), []
    for history in opportunity_receipt["histories"]:
        physical, _ = past.archive(history["physical"]["path"], release)
        measured = measure(chronology[0], births[:track.MARK], physical["accepted_events"], history["reads"],
                           physical["raw"], physical["birth_offset"])
        totals.update(measured["tally"])
        cases.append({"stream": history["stream"], "physical": history["physical"], "payments": history["payment"], **measured})
    return {"scope": "reached B387 physical prefixes immediately before actual direct reuse", "scientific_release": release,
            "opportunity_tracker_seal": TRACK_SEAL, "sum_by_stream": dict(totals), "streams": cases,
            "unoffered_triple_whole_stage_legality": "undecided", "new_draws": 0, "hypothetical_laws_written": 0,
            "seconds": round(perf_counter() - started, 3)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--release", help="Scientific seal to read for the reached B387 streams")
    args = parser.parse_args()
    output = campaign(args.release, list(range(8))) if args.release else calibrate()
    file = HERE / ("result.json" if args.release else "calibration.json")
    file.write_text(json.dumps(output, indent=2) + "\n")
    tally = output["sum_by_stream"] if args.release else output["result"]["tally"]
    print(json.dumps(tally, indent=2))
    if not args.release:
        print("First ten prebirth panels", output["result"]["first_panels_timed"])


if __name__ == "__main__":
    main()
