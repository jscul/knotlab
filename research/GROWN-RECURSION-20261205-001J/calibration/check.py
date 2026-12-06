"""Replay closed source histories and the one nominated full pre-offer menu."""

import argparse
import gzip
import hashlib
import importlib.util
import json
import subprocess
import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
FAMILY = ROOT / "experiments" / SCOPE / f"{SCOPE}-E001_unselected"
UNSELECTED = "FROM-UNSELECTED-LAYERS-20261205-001"
B383 = "FREE-FROM-BIRTH-24-20261205-001"
B373 = "DIRECT-DEEP-REUSE-20261205-001"
B387 = "FREE-READING-FROM-58-20261205-001"
B385 = "ONE-READING-AFTER-46-20261205-001"
DONORS = "c41d374838141258e507ef39c3ae124f412830d3"
UPPER = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
SUFFIX58 = "0408e5ca0902bee45e9ebd83af0bdee48f8135af"
DONOR99 = "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b"
TAPE99 = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
RECEIPT58 = "7ce685742e6a3521aa512fc156dca6f5d3f2cdfe"
RECEIVING = "9c284ecc62146285fcd59cdba6e9a185b75b12e8"
STRICT_CALIBRATION = "dda5f50199546d17d4033184005ef63fa7b97da6"
WORDS = tuple("".join(bits) for bits in product("01", repeat=4))


def stamp(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def sealed(seal, relative, refs):
    path = str(relative)
    raw = subprocess.check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    digest = hashlib.sha256(raw).hexdigest()
    reference = {"seal": seal, "sha256": digest}
    if path in refs:
        assert refs[path] == reference
    refs[path] = reference
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def artifacts(scope, suffix, leaf):
    return Path("artifacts", scope, f"{scope}-E001_{suffix}", leaf)


def research(scope, leaf):
    return Path("research", scope, leaf)


def source_module(refs):
    path = FAMILY / "source.py"
    relative = str(path.relative_to(ROOT))
    refs[relative] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    spec = importlib.util.spec_from_file_location("j_calibration_source", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def check_tape(base, births, events):
    """Check exact accepted events and payer provenance before calling the new reader."""
    stage = tuple(base)
    names = {name for knot in base for name in knot}
    assert names == set(range(27))
    introduced = {}
    for age, (knot, event) in enumerate(zip(births, events, strict=True), 1):
        pair = tuple(event["held_pair"])
        assert event.get("absolute_birth", event["birth"]) == age and event["verdict"] == "accepted"
        assert tuple(event["knot"]) == knot == tuple(sorted((*pair, event["third"])))
        assert len(set(knot)) == 3 and knot not in stage
        donors = [i for i, law in enumerate(stage) if set(pair) < set(law)]
        assert donors and donors == event["payer_roster_indices"]
        fresh = set(knot) - names
        assert fresh in (set(), {len(names)})
        stage += (knot,)
        assert stamp(stage) == event["stage_sha256"]
        introduced.update({name: age for name in fresh})
        names.update(fresh)
    return introduced


def tape_record(base, births, events, sources):
    base = tuple(map(tuple, base))
    births = tuple(map(tuple, births))
    events = tuple(events)
    return {"base": base, "births": births, "events": events, "sources": sources,
            "introduced": check_tape(base, births, events)}


def first_at_58(refs):
    donor = sealed(DONORS, artifacts(UNSELECTED, "free", "donors/group-2.json"), refs)
    formation = sealed(UPPER, artifacts(UNSELECTED, "free", "formation/group-2.json"), refs)
    continuation = sealed(SUFFIX58, artifacts(B383, "free", "streams/stream-6/N.json"), refs)
    evidence = sealed(RECEIPT58, research(B385, "source58/result.json"), refs)["evidence"]
    assert len(formation["births"]) == 24 and continuation["birth_offset"] == 24
    assert stamp(donor["base"] + formation["births"]) == continuation["whole_source_stage"]
    births = formation["births"] + continuation["births"][:34]
    events = formation["accepted_events"] + continuation["accepted_events"][:34]
    assert stamp(donor["base"] + births) == evidence["fixed_stage_sha256"]
    return tape_record(donor["base"], births, events, evidence)


def first_at_99(refs):
    donor = sealed(DONOR99, artifacts(B373, "direct", "donors/group-6.json"), refs)
    tape = sealed(TAPE99, artifacts(B373, "direct", "later/group-6.json"), refs)
    calibration = sealed(STRICT_CALIBRATION, research(UNSELECTED, "source/calibration.json"), refs)["calibrations"]
    fixed, = [case for case in calibration if case["source"] == B373]
    births, events = tape["births"][:99], tape["accepted_events"][:99]
    assert stamp(donor["base"] + births) == fixed["physical_stage_sha256"]
    return tape_record(donor["base"], births, events, fixed)


def unselected(group, through, refs):
    donor = sealed(DONORS, artifacts(UNSELECTED, "free", f"donors/group-{group}.json"), refs)
    tape = sealed(UPPER, artifacts(UNSELECTED, "free", f"repeat/group-{group}.json"), refs)
    ledger = sealed(UPPER, artifacts(UNSELECTED, "free", f"sources/group-{group}.json.gz"), refs)
    return tape_record(donor["base"], tape["births"][:through], tape["accepted_events"][:through], ledger)


def direct_panels(tape, mark, first, last):
    introduced = tape["introduced"]
    return [(age, holder) for age in range(first, last + 1) for holder in tape["births"][age - 1]
            if mark < introduced.get(holder, 0) < age]


def pins(axes, word):
    return [(name + 1) * (2 * int(bit) - 1) for name, bit in zip(axes, word, strict=True)]


def clauses(stage):
    return [pins(knot, word) for knot in stage for word in ("000", "111")]


def projected_words(solver, axes):
    return {word for word in WORDS if solver.solve(assumptions=pins(axes, word))}


def actual_exact_losses(tape, q, mark, first, last):
    """Project just the recorded next writes on their own eligible holders."""
    by_birth = {}
    for age, holder in direct_panels(tape, mark, first, last):
        by_birth.setdefault(age, []).append(holder)
    losses = []
    for age, holders in by_birth.items():
        stage = tape["base"] + tape["births"][:age - 1]
        knot = tape["births"][age - 1]
        with Minisat22(bootstrap_with=clauses(stage)) as pre, Minisat22(bootstrap_with=clauses(stage + (knot,))) as post:
            for holder in sorted(holders):
                for slot in range(4):
                    axes = list(q)
                    axes[slot] = holder
                    before, after = projected_words(pre, axes), projected_words(post, axes)
                    if len(before) == 16 and len(after) == 14:
                        losses.append({"birth": age, "holder": holder, "slot": slot, "axes": axes,
                                       "missing": sorted(before - after)})
    return losses


def negative(group, stop, attempt, refs):
    tape = unselected(group, attempt, refs)
    previous = tape["base"] + tape["births"][:stop - 1]
    decision = tape["sources"]
    mark = decision["M"]
    paid_failure = decision["ancestral_chronology"]["first_failure"]["omit_J"]
    event = tape["events"][stop - 1]
    pair = event["held_pair"]
    donors = [i for i, law in enumerate(previous) if set(pair) < set(law)]
    j_index = len(tape["base"]) + mark["J"] - 1
    assert donors == [j_index] == event["payer_roster_indices"]
    assert paid_failure["birth"] == stop and paid_failure["proof"]["real_payer"] == pair
    assert paid_failure["status"] == "specified_pair_unavailable" and not paid_failure["actual_pair_used"]
    other_pairs = paid_failure["proof"]["common_public_pairs"]
    assert other_pairs == ([[28, 38]] if group == 4 else [])
    cut = tuple(knot for i, knot in enumerate(previous + (tape["births"][stop - 1],)) if i != j_index)
    with Minisat22(bootstrap_with=clauses(cut)) as raw:
        assert all(raw.solve(assumptions=pins(mark["Q"], word)) for word in mark["Q_words"])
    candidate, = actual_exact_losses(tape, mark["Q"], mark["birth"], attempt, attempt)
    return {"group": group, "mark_M": mark["birth"], "candidate_birth": attempt, "actual_shape": candidate,
            "first_J_payment_failure": stop, "actual_missing_payer": pair,
            "other_payers_in_archived_J_history_at_failure": other_pairs,
            "sole_old_donor_removed_in_J": previous[j_index], "both_Q_words_still_realizable_on_failed_J_prefix": True}


def receiving_archive(refs):
    archived = sealed(RECEIVING, research(B387, "reader/calibration.json"), refs)
    positive = archived["positive_through114"]
    assert archived["new_draws"] == 0 and positive["end"] == 114
    assert [row["birth"] for row in positive["decisions"]] == [107, 114]
    assert all(row["all_eleven_paid"] for row in positive["decisions"])
    assert all(row["gates"]["pure_logical"] for row in positive["losses"])
    return {"source_birth": 99, "roles_paid_per_decision": 11, "decisions": positive["decisions"],
            "legacy_references": positive["references"]}


def strict_51_archive(refs):
    archived = sealed(STRICT_CALIBRATION, research(UNSELECTED, "source/calibration.json"), refs)["calibrations"]
    row, = [candidate for candidate in archived if candidate["checked_through"] == 51]
    assert [mark["birth"] for mark in row["marks"]] == [22, 30, 51]
    assert row["first_D_request_paid"] and row["frozen_D_route"]["trigger_birth"] == 41
    assert all(row["required_payers"].values()) and row["fresh_pair"]["anchors"] == [4, 6]
    assert row["cohorts"] == [[14, 14], [14, 14]]
    return {key: row[key] for key in ("marks", "cohorts", "frozen_D_route", "fresh_pair", "required_payers")}


def replay(source, tape, menu_before=(), archived_window=None):
    """Observe only accepted historical events, with nominated full-menu calls."""
    reader = source(tape["base"], historical_actual_only=True, archived_window=archived_window)
    stage = tape["base"]
    menus, times = {}, {}
    start = perf_counter()
    for age, (knot, event) in enumerate(zip(tape["births"], tape["events"], strict=True), 1):
        if age in menu_before:
            began = perf_counter()
            menus[age] = reader.menu()
            times[f"full_menu_before_{age}_seconds"] = perf_counter() - began
        stage += (knot,)
        reader.observe(age, knot, stage, offer=event)
        if reader.R is not None:
            break
    actual_only = perf_counter() - start - sum(times.values())
    times["observing_accepted_archive_seconds"] = actual_only
    return reader, menus, times


def actual_summary(reader, tape):
    receipt = reader.receipts()
    mark = receipt["M"]
    end = receipt["birth"]
    if mark is None:
        assert not receipt["actual"] and receipt["R"] is None
        return {"M": None, "R": None, "through": end, "actual_rows": []}
    actual = receipt["actual"]
    assert [row["birth"] for row in actual] == list(range(mark["birth"] + 1, end + 1))
    direct = direct_panels(tape, mark["birth"], mark["birth"] + 1, end)
    independent = actual_exact_losses(tape, mark["Q"], mark["birth"], mark["birth"] + 1, end)
    computed = []
    counts = {"actual_panels": 0, "no_exact_loss": 0, "exact_losses": 0,
              "missing_siblings": 0, "missing_exclusive_Q_return_after_preserving_siblings": 0,
              "all_raw_requirements": 0, "marks": 0}
    compact = []
    for row in actual:
        assert row["panels"] == 4 * sum(age == row["birth"] for age, _ in direct)
        assert len(row["candidates"]) == row["exact"]
        panels = []
        for panel in row["candidates"]:
            shape = {"birth": row["birth"], "holder": panel["holder"], "slot": panel["slot"],
                     "axes": list(panel["axes"]), "missing": list(panel["words"])}
            computed.append(shape)
            if not panel["all_siblings"]:
                counts["missing_siblings"] += 1
            elif not panel["only_Q"]:
                counts["missing_exclusive_Q_return_after_preserving_siblings"] += 1
            else:
                counts["all_raw_requirements"] += 1
            panels.append({**shape, "all_siblings": panel["all_siblings"], "only_Q": panel["only_Q"]})
        counts["actual_panels"] += row["panels"]
        counts["no_exact_loss"] += row["panels"] - row["exact"]
        counts["exact_losses"] += row["exact"]
        counts["marks"] += int(row["mark"] is not None)
        compact.append({key: row[key] for key in ("birth", "knot", "payer", "panels", "exact", "mark")}
                       | {"candidates": panels, "refusal": row.get("refusal")})
    assert sorted(independent, key=stamp) == sorted(computed, key=stamp)
    assert counts["marks"] in (0, 1) and bool(counts["marks"]) == (receipt["R"] is not None)
    return {"M": mark, "R": receipt["R"], "through": end, "actual_rows": compact, "counts": counts,
            "independent_exact_shapes_sha256": stamp(independent), "stage_sha256": receipt["stage_sha256"]}


def mark_payments(reader):
    origin = reader.origin()
    event = reader.receipts()["actual"][-1]
    assert event["mark"] == origin["marker"] and origin["birth"] == event["birth"]
    originals = {word: [row["cohort"]["before_lost"], row["cohort"]["after_sibling_on_same_original"]]
                 for word, row in event["signed"].items()}
    assert all(left == right and left > 0 for left, right in originals.values())
    assert all(p["only_Q"] for row in event["signed"].values() for p in row["cuts"].values())
    local = event["matched_local"]
    assert local["passes"] and all(row["full_projection_exact"] for row in local["projection"].values())
    return {"same_input_original_counts_by_sign": originals, "signed": event["signed"],
            "matched_local": local, "paid_endpoint": event["paid_endpoint"],
            "configuration": origin["configuration"], "paid_roles": origin["primary_paid"]}


def check_formation(source, tape, case, expected_M, expected_R, expected_count, archived_window=None):
    reader, menus, timing = replay(source, tape, menu_before=(expected_R,), archived_window=archived_window)
    result = actual_summary(reader, tape)
    observed = result["R"]
    matched = bool(observed and observed["birth"] == expected_R and result["M"]["birth"] == expected_M)
    result.update(case=case, expected_M=expected_M, expected_R=expected_R,
                  expected_landmark_matches=matched, archived_window=archived_window,
                  inside_production_64_birth_after_M_window=bool(observed and observed["birth"] - result["M"]["birth"] <= 64))
    if observed is not None:
        result["mark_payments"] = mark_payments(reader)
    if matched:
        verify_formation(tape, result, expected_count)
    if expected_R in menus:
        menu = menus[expected_R]
        event = tape["events"][expected_R - 1]
        spellings = check_full_menu(tape, menu, expected_R)
        in_menu = (tuple(event["held_pair"]), event["third"]) in spellings
        assert in_menu == bool(observed and observed["birth"] == expected_R)
        if matched:
            expected = (41, [41, 8750], 42) if expected_R == 58 else (39, [27, 11020], 43)
            assert (len(spellings), menu["exact_raw_mass"], menu["counts"]["qualified_reading_spellings"]) == expected
        result.update(nominated_full_menu=menu, actual_in_nominated_menu=in_menu)
    return result, timing


def verify_formation(tape, result, expected_count):
    source = tape["sources"]
    mark = result["R"]
    paid = result["mark_payments"]
    assert paid["same_input_original_counts_by_sign"] == {word: [expected_count, expected_count] for word in mark["words"]}
    assert len(result["actual_rows"]) == mark["birth"] - result["M"]["birth"]
    if mark["birth"] == 58:
        expected = source["source"]
        assert result["counts"]["actual_panels"] == 52
        pre_K = [row for row in result["actual_rows"] if row["birth"] <= 46]
        assert sum(row["panels"] for row in pre_K) == 24 and all(row["exact"] == 0 for row in pre_K)
        assert list(paid["matched_local"]["selection"]["anchors"]) == source["preparation"]["anchors"] == [0, 10]
        result["pre_K_control"] = {"through": 46, "panels": 24, "exact": 0}
        keys = ("N", "R", "R_words", "N_payer")
    else:
        expected = source["marks"][-1]
        assert result["counts"]["actual_panels"] == 268
        assert mark["birth"] - result["M"]["birth"] == 81
        keys = ("knot", "axes", "words", "payer")
        result["legacy_anchor"] = source["fresh_pair"]["anchors"]
        result["same_anchor_as_legacy"] = list(paid["matched_local"]["selection"]["anchors"]) == result["legacy_anchor"]
    for key, found in zip(keys, ("knot", "axes", "words", "payer"), strict=True):
        assert list(mark[found]) == expected[key]


def check_full_menu(tape, menu, before_birth):
    stage = tape["base"] + tape["births"][:before_birth - 1]
    held = {pair for law in stage for pair in combinations(law, 2)}
    assert menu["pre_stage_sha256"] == stamp(stage) and menu["before_birth"] == before_birth - 1
    assert menu["next_birth"] == before_birth and menu["width"] == max(map(max, stage)) + 1
    assert menu["distinct_held_pairs"] == len(held)
    spellings = set()
    for offer in menu["qualified"]:
        pair, third = tuple(offer["payer"]), offer["third"]
        knot = tuple(offer["knot"])
        assert pair in held and third not in pair and third < menu["width"]
        assert knot == tuple(sorted((*pair, third))) and knot not in stage
        spellings.add((pair, third))
    assert len(spellings) == len(menu["qualified"]) == menu["qualified_spellings"]
    exact = Fraction(9 * len(spellings), 10 * len(held) * menu["width"])
    assert [exact.numerator, exact.denominator] == menu["exact_raw_mass"]
    return spellings


def pre17(source, refs):
    tape = unselected(4, 17, refs)
    reader, menus, timing = replay(source, tape, menu_before=(17,))
    result = actual_summary(reader, tape)
    result["case"] = "unselected_group_4_before_17"
    if not menus:
        result["expected_menu_reached"] = False
        return result, timing
    menu = menus[17]
    spellings = check_full_menu(tape, menu, 17)
    assert menu["source_birth"] == result["M"]["birth"] == 8
    assert (menu["width"], menu["distinct_held_pairs"], len(spellings), menu["exact_raw_mass"]) == (32, 105, 16, [3, 700])
    actual = tape["events"][16]
    assert actual["third"] == menu["width"] and actual["knot"] == [15, 24, 32] and result["R"] is None
    assert (tuple(actual["held_pair"]), actual["third"]) not in spellings
    result.update(expected_menu_reached=True, pre17_menu=menu, actual_b17=actual,
                  actual_b17_in_qualifying_menu=False)
    return result, timing


def run(which=None):
    refs = {}
    module = source_module(refs)
    jobs = {
        "at58": lambda: check_formation(module.Source, first_at_58(refs), "archived_actual_58", 24, 58, 12),
        "at99": lambda: check_formation(module.Source, first_at_99(refs), "archived_actual_99_extended_window",
                                        18, 99, 34, archived_window=81),
        "g4": lambda: pre17(module.Source, refs),
    }
    cases, timing = {}, {}
    for key, work in jobs.items():
        if which is not None and key != which:
            continue
        cases[key], timing[key] = work()
        case = cases[key]
        print(json.dumps({"case": key, "M": None if case["M"] is None else case["M"]["birth"],
                          "R": None if case["R"] is None else case["R"]["birth"],
                          "counts": case.get("counts"), "timing": timing[key]}), flush=True)
    payload = {"archive_only": True, "qualification_runs_use_historical_actual_only": True,
               "new_growth_histories": 0, "new_random_draws": 0, "cases": cases, "timing": timing, "refs": refs}
    if which is None:
        payload.update(negative_controls=[negative(4, 59, 61, refs), negative(7, 22, 54, refs)],
                       receiving_legacy_calibration=receiving_archive(refs), strict_birth51_comparison=strict_51_archive(refs))
    return payload


def normalized(receipt):
    return json.loads(json.dumps({key: value for key, value in receipt.items() if key != "timing"}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true", help="write the full archive calibration receipt")
    modes.add_argument("--case", choices=("at58", "at99", "g4"), help="report a single calibration without writing")
    args = parser.parse_args()
    receipt = run(args.case)
    path = HERE / "receipt.json"
    if args.write:
        path.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="ascii")
    elif args.case is None:
        assert normalized(receipt) == normalized(json.loads(path.read_bytes()))
    if args.case is None:
        print(hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
