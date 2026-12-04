"""Join the independent history replay to the sealed B343 result tables."""

import argparse
from gzip import decompress
import json
from pathlib import Path

from audit import COUNT, FAMILY, HERE, HORIZON, ROOT, SEED, START_NAMES, exact, earlier
from audit import file_sha, put_receipt, read, starting_knots, valid_signed_states
from controls_check import inspect_control


ELIGIBILITY_SHA = "58ea39246cf9a92028e95d95cc2f2e05092c5b78bf17edb98cb66b953f47496b"
GROWTH = FAMILY / "growth"


def outcome(row):
    return row["case"], row["use"], row["holder"]


def validate_sealed_ledger():
    audit = read(HERE / "histories.json")
    path = GROWTH / "eligibility.json"
    manifest = read(path)
    base = starting_knots()
    if (file_sha(path) != ELIGIBILITY_SHA or exact.raw_knots(manifest["base"]) != base
            or manifest["base_sha256"] != audit["ordered_start_sha256"] or manifest["base_sha256"] != exact.stamp(base)
            or tuple(manifest["fixed_inputs"]) != START_NAMES or manifest["seed_base"] != SEED
            or manifest["history_count"] != COUNT or manifest["horizon"] != HORIZON
            or manifest["weighting"] != "W_pair" or manifest["old_probability"] != 0.9 or manifest["cadence"] != 1):
        raise ValueError("The agreed sealed eligibility source differs from the independently replayed population")
    if any(file_sha(ROOT / path) != sha for path, sha in manifest["inputs"].items()):
        raise ValueError("An eligibility input changed after the seal")
    fingerprints = {}
    keys = []
    for record in audit["rows"]:
        case = record["case"]
        actual = GROWTH / "histories" / f"{case}.json"
        if file_sha(actual) != record["file_sha256"] or manifest["raw_hashes"][case]["births_sha256"] != record["births_sha256"]:
            raise ValueError("The audited history does not match its sealed archive")
        fingerprints[str(actual.relative_to(ROOT))] = record["file_sha256"]
        keys.extend((case, j, holder) for j, holder in record["uses"])
    if fingerprints != manifest["histories"] or keys != [outcome(row) for row in manifest["eligible"]]:
        raise ValueError("The eligibility seal omits a verified key or contains an invalid key")
    totals = audit["totals"]
    counts = manifest["counts"]
    expected = {"histories": totals["histories"], "accepted_births": totals["births"],
                "fresh_names": totals["terminal_determined"] + totals["terminal_undetermined"],
                "terminal_determined_names": totals["terminal_determined"], "eligible_uses": totals["uses"],
                "histories_with_eligible_use": totals["histories_with_uses"]}
    if any(counts[k] != v for k, v in expected.items()):
        raise ValueError("Sealed aggregate counts differ from the independent replay")
    return audit, manifest


def check_empty_intersection():
    audit, manifest = validate_sealed_ledger()
    spacing_path = FAMILY / "spacing/summary.json"
    control_path = FAMILY / "controls/summary.json"
    spaced = read(spacing_path)
    tested = read(control_path)
    # The verified terminal witnesses cover every name, so an empty spatial and
    # deletion domain at use has a complete rather than a censored denominator.
    if (manifest["eligible"] or spaced["occurrences"] or spaced["counts"]["eligible_uses"]
            or has_scored_spacing(spaced) or tested["eligible_uses"] or tested["classifications"] or tested["private_comparisons"]
            or spaced["eligibility_sha256"] != ELIGIBILITY_SHA or tested["binding"]["eligibility_sha256"] != ELIGIBILITY_SHA):
        raise ValueError("A purported empty use population has a scored spacing or intervention row")
    for name in ("supports", "panels", "private"):
        source = FAMILY / "controls" / f"{name}.json"
        phase = read(source)
        if (phase["rows"] or phase["binding"]["eligibility_sha256"] != ELIGIBILITY_SHA
                or tested["binding"][name + "_sha256"] != file_sha(source)):
            raise ValueError("A control phase is not the sealed empty census")
    choice, base, births, _, old = earlier.load_selection(earlier.GROWTH / "selection.json")
    calibration = inspect_control(base, births, choice["use"], choice["holder"], choice["order"], old, [])
    return {"eligibility_sha256": ELIGIBILITY_SHA, "geometry_summary_sha256": file_sha(spacing_path),
            "control_summary_sha256": file_sha(control_path), "independent_histories_sha256": file_sha(HERE / "histories.json"),
            "accepted_histories": audit["totals"], "controlled_joint_witnesses": 0,
            "scope": "No eligible reading-holder use in the frozen 100 histories on the seed-one start. Distance and intervention at an eligible use have empty denominators.",
            "old_matched_control": {"observed": calibration["observed"]["indispensable"],
                                    "private": calibration["private"]["independent_control"]["panel"]["indispensable"],
                                    "matched_full_assignments": calibration["private"]["fixed_whole_states_matched"]}}


def has_scored_spacing(summary):
    counts = summary["counts"]
    return any(counts[k] for k in ("member_occurrences", "original_knot_occurrences", "whole_four_knot_occurrences",
                                    "excluded_knot_occurrences", "unresolved_knot_occurrences"))


def first_holder(case, expected_four=None):
    constraints = starting_knots()
    path = GROWTH / "histories" / f"{case}.json"
    row = read(path)
    sealed = read(GROWTH / "eligibility.json")
    if (file_sha(GROWTH / "eligibility.json") != ELIGIBILITY_SHA
            or sealed["histories"][str(path.relative_to(ROOT))] != file_sha(path)):
        raise ValueError("The first-holder check left the sealed history population")
    baseline = read(HERE.parent / "first_holder.json")
    reported, = (entry for entry in baseline["rows"] if entry["case"] == case)
    source = ROOT / reported["certificate"]
    if baseline["eligibility_sha256"] != ELIGIBILITY_SHA or file_sha(source) != reported["certificate_sha256"]:
        raise ValueError("A representative first-holder result is not bound to the current census or certificate")
    certificate = json.loads(decompress(source.read_bytes()))
    births = exact.raw_knots(earlier.evidence(row["births_zlib"], row["births_sha256"]))
    at = next(i for i, law in enumerate(births, 1) if max(law) >= len(START_NAMES))
    initial = constraints + births[:at]
    holder = 27
    if exact.names(initial) != tuple(range(28)) or holder not in births[at - 1] or holder in exact.names(constraints + births[:at - 1]):
        raise ValueError("The chosen first-holder birth is inconsistent with the source")
    with exact.Projection(initial) as reader:
        checks = {x: exact.shortest(reader, (holder, x), 5) for x in START_NAMES}
    four_members = [x for x in START_NAMES if checks[x].get("bond_distance") == 4]
    unresolved = [x for x in START_NAMES if checks[x]["kind"] not in ("bond", "screened pair")
                  and checks[x].get("no_bond_through_arity") != 5]
    whole = [i for i, k in enumerate(constraints) if set(k) <= set(four_members)]
    if (unresolved or four_members != reported["distance_four_members"] or whole != reported["whole_four_ids"]
            or certificate["stage_sha256"] != exact.stamp(initial) or (expected_four is not None and expected_four != whole)):
        raise ValueError("Independent complete first-holder support checks differ from the measured whole-four indices")
    terminal = constraints + births
    pairs = earlier.evidence(row["twins_zlib"], row["twins_sha256"])
    pair = next(two for two in pairs if (int(two[0], 16) ^ int(two[1], 16)) & (1 << holder))
    valid_signed_states(pair, terminal, holder, True)
    reuse = [j for j, law in enumerate(births, 1) if j > at and holder in law]
    if (reported["appearance"] != at or tuple(reported["joining"]) != births[at - 1] or reported["holder"] != holder
            or reported["seed"] != row["seed"] or reported["later_uses"] != len(reuse)
            or reported["first_later_use"] != (reuse[0] if reuse else None) or reported["later_eligible_uses"]):
        raise ValueError("The first-holder and raw later-use ledger disagrees with the fixed history")
    return {"case": case, "holder": holder, "introduced": at, "introduction": births[at - 1],
            "raw_history_sha256": row["births_sha256"], "whole_four_indices": whole,
            "distance_four_members": four_members, "geometry": checks,
            "raw_later_reuses": reuse, "first_raw_reuse": births[reuse[0] - 1] if reuse else None,
            "terminal_common_input_pair": pair, "status": "The raw holder remains ambiguous on the original inputs; this geometry is measured separately."}


def early_reuse():
    path = HERE.parent / "early_reuse.json"
    receipt = read(path)
    selected = receipt["selection"]
    manifest = read(GROWTH / "eligibility.json")
    if (file_sha(GROWTH / "eligibility.json") != ELIGIBILITY_SHA
            or selected["primary_eligibility_sha256"] != ELIGIBILITY_SHA
            or exact.stamp(selected) != receipt["selection_sha256"]):
        raise ValueError("The exploratory timing selection differs from its sealed roster")
    possible = []
    fixed_births = {}
    base = starting_knots()
    if len(selected["rows"]) != COUNT:
        raise ValueError("The timing criteria were not read over the whole population")
    for index, summary in enumerate(selected["rows"]):
        case = f"h{index:04d}"
        source = GROWTH / "histories" / f"{case}.json"
        history = read(source)
        births = exact.raw_knots(earlier.evidence(history["births_zlib"], history["births_sha256"]))
        initial, reuse, *_ = (i for i, knot in enumerate(births, 1) if 27 in knot)
        delay = reuse - initial
        enters = reuse <= 40 and delay <= 12
        if (summary["case"] != case or summary["index"] != index or ROOT / summary["history_path"] != source
                or manifest["histories"][summary["history_path"]] != file_sha(source)
                or summary["births_sha256"] != history["births_sha256"] or summary["introduced"] != initial
                or summary["first_reuse"] != reuse or summary["delay"] != delay or summary["selected"] != enters):
            raise ValueError("A history does not reproduce its timing-only selection row")
        if enters:
            possible.append((case, reuse))
            fixed_births[case] = births
    measured, = receipt["measurements"]
    case, use = possible[0]
    if (len(possible) != selected["included"] or receipt["scored"] != 1 or receipt["not_scored_after_first_witness"] != len(possible) - 1
            or measured["case"] != case or measured["first_reuse"] != use or measured["holder"] != 27):
        raise ValueError("The earliest timing-selected measurement differs from its recorded stage")
    births = fixed_births[case]
    stage = base + births[:use - 1]
    join = births[use - 1]
    if (exact.stamp(stage) != measured["prefix_sha256"] or join != tuple(measured["actual_join"])
            or not (exact.such_pairs((join,)) & exact.such_pairs(stage))):
        raise ValueError("The actual reuse differs from its pre-use roster or has no held pair")
    claim = measured["opposing_states"]
    raw_states = claim["raw_states_hex"]
    if claim["at"] != "terminal" or claim["stage_knots"] != len(base + births):
        raise ValueError("The claimed all-law witness has changed its stage")
    valid_signed_states(raw_states, base + births, 27, True)
    if exact.as_word(int(raw_states[0], 16), START_NAMES) != claim["common_start_word_ascending_raw_names"]:
        raise ValueError("The displayed shared original input word differs")
    stage_mask = (1 << (max(exact.names(stage)) + 1)) - 1
    at_use = [hex(int(state, 16) & stage_mask) for state in raw_states]
    valid_signed_states(at_use, stage, 27, True)
    same = exact.reading_disagreement(stage, START_NAMES, 27)
    if same is None:
        raise ValueError("The negative same-input determination claim did not independently reproduce")
    results = {}
    with exact.Projection(stage) as reader:
        for member in START_NAMES:
            pair = exact.shortest(reader, (27, member), 5)
            if pair.get("no_bond_through_arity") == 5:
                reported = measured["pairs"][member]
                if reported["upper_distance"] == 5:
                    support = tuple(reported["bond"]["support"])
                    alternative = reader.table(support)
                    if len(support) != 6 or not {27, member} <= set(support) or alternative["kind"] != "bond":
                        raise ValueError("The reported six-place upper bound is not a bond")
                    pair["bond_distance"] = 5
                    pair["bond"] = alternative | {"canonical": exact.canonical(support, alternative["words"])}
            results[member] = pair
    minima = [results[x].get("bond_distance") for x in START_NAMES]
    indices = [i for i, k in enumerate(base) if all(minima[x] == 4 for x in k)]
    if minima != measured["exact_member_distances"] or indices != measured["whole_four_ids"]:
        raise ValueError("The exact pre-reuse minima do not reproduce the claimed wholly-distance-four knots")
    return {"source_sha256": file_sha(path), "selection_sha256": receipt["selection_sha256"], "timing_selected": len(possible),
            "case": case, "use": use, "actual_join": join, "whole_four_ids": indices, "prefix_sha256": exact.stamp(stage),
            "recorded_terminal_pair_checked": raw_states, "pair_restricted_to_pre_use": at_use,
            "independent_pre_use_pair": same, "member_minima": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--final", action="store_true")
    modes.add_argument("--first-holder")
    modes.add_argument("--early-reuse", action="store_true")
    parser.add_argument("--expected-four", type=int, nargs="+")
    parsed = parser.parse_args()
    if parsed.final:
        receipt = check_empty_intersection()
        put_receipt(HERE / "verdict.json", receipt)
        print(receipt["accepted_histories"])
    elif parsed.early_reuse:
        receipt = early_reuse()
        put_receipt(HERE / "early_reuse.json", receipt)
        print({k: v for k, v in receipt.items() if k != "member_minima"})
    else:
        receipt = first_holder(parsed.first_holder, parsed.expected_four)
        put_receipt(HERE / f"first-{receipt['case']}.json", receipt)
        print({k: v for k, v in receipt.items() if k != "geometry"})


if __name__ == "__main__":
    main()
