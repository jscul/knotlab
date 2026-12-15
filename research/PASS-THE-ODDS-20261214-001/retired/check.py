"""Count the X--Y use after the original guard has been spent."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


EPIC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EPIC / "census"))
from draws import X, Y, issue, load_starts, named_draw_weight, new_six_form, payer_classes, separation


OPENINGS = ((25, 75), (19, 51))
Z = tuple(range(105, 111))


def live(cut):
    return {name for part in cut.state.parts for name in part.names}


def watched_losses(cut, after, payers):
    survived = cut.state.part_of(payers[0]).names.difference(payers)
    return [watch for watch in combinations(sorted(survived), 2) if not after.state.can_meet(*watch)]


def rival_payments(cut, paid, older):
    part = cut.state.part_of(paid[0])
    eligible = sorted(part.names.intersection(older))
    x, y = paid
    return {
        "replace_X": [tuple(sorted((n, y))) for n in eligible],
        "replace_Y": [tuple(sorted((x, n))) for n in eligible],
        "replace_both_in_part": list(combinations(eligible, 2)),
    }


def rival_outcomes(cut, paid, losses, older):
    candidates = rival_payments(cut, paid, older)
    results = {kind: [(pair, cut.next(pair)[0]) for pair in pairs] for kind, pairs in candidates.items()}
    outside = sum(comb(len(part.names.intersection(older)), 2) for part in cut.state.parts
                  if paid[0] not in part.names)
    partitions = {kind: Counter() for kind in results}
    by_watch = []
    for watch in losses:
        assert cut.state.can_meet(*watch)
        record = {"watch": watch}
        for kind, replies in results.items():
            counts = Counter()
            examples = {}
            for pair, after in replies:
                if set(pair).intersection(watch):
                    counts["spends_watched_name"] += 1
                    continue
                assert set(watch) <= live(after)
                status = "saves" if after.state.can_meet(*watch) else "recreates"
                counts[status] += 1
                examples.setdefault(status, pair)
            signature = (counts["saves"] > 0, counts["recreates"] > 0)
            label = {(True, False): "saves_only", (False, True): "recreates_only",
                     (True, True): "both", (False, False): "no_eligible_rival"}[signature]
            partitions[kind][label] += 1
            record[kind] = {"outcome": label, **counts, "example_payments": examples}
        by_watch.append(record)
    return {"watches": by_watch, "watch_outcomes": partitions,
            "other_part_old_pairs_preserve_all_watches": outside}


def prepared_section(start, opening, last=False, pilot=None):
    old_names = live(start)
    opened, open_row, _ = start.next(opening)
    assert open_row.fresh == X
    assert sorted(map(len, opened.state.parts)) == [2, 24, 42]
    home = opened.state.part_of(X[0]).names
    selected = list(payer_classes(opened.state, last))
    if pilot is not None:
        selected.sort(key=lambda row: (row[2] != 24, row[0] not in ((35, 36), (41, 42))))
    totals = Counter({kind: Fraction() for kind in (
        "all_second_draws", "third_XY_service", "third_XY_separation", "third_XY_X_needed_for_some_watch",
        "third_XY_Y_needed_for_some_watch", "third_XY_both_needed_for_some_watch",
    )})
    cases = []
    for second, multiplicity, size in selected[:pilot]:
        after_second, second_row, _ = opened.next(second)
        assert second_row.fresh == Y
        weight = named_draw_weight(opened, second) * multiplicity
        totals["all_second_draws"] += weight
        stays = [name for name in X if after_second.state.can_meet(name, Y[0])]
        record = {
            "second": second, "second_named_pairs": multiplicity, "second_weight": weight,
            "second_part_size": size, "third_XY_available": bool(stays),
            "third_XY_count": len(stays) * len(Y), "service_path_weight": Fraction(),
            "separating_XY_path_weight": Fraction(),
        }
        if stays:
            third = (stays[-1] if last else stays[0], Y[-1] if last else Y[0])
            third_weight = named_draw_weight(after_second, third)
            path_weight = weight * len(stays) * len(Y) * third_weight
            totals["third_XY_service"] += path_weight
            record["third_payers"] = third
            record["third_weight_per_pair"] = third_weight
            record["third_paid_part_size"] = len(after_second.state.part_of(third[0]))
            record["service_path_weight"] = path_weight
            after_third, third_row, third_move = after_second.next(third)
            assert third_row.fresh == Z
            if separation(third_move, third_row)[0]:
                losses = watched_losses(after_second, after_third, third)
                assert losses
                outcomes = rival_outcomes(after_second, third, losses, old_names)
                essential = any(w["replace_X"]["outcome"] == w["replace_Y"]["outcome"] == "saves_only"
                                for w in outcomes["watches"])
                totals["third_XY_separation"] += path_weight
                totals["third_XY_both_needed_for_some_watch"] += path_weight * essential
                for endpoint in ("X", "Y"):
                    needs_new = any(w["replace_" + endpoint]["outcome"] == "saves_only" for w in outcomes["watches"])
                    totals["third_XY_" + endpoint + "_needed_for_some_watch"] += path_weight * needs_new
                record.update({
                    "separating_XY_path_weight": path_weight,
                    "third_next_part_sizes": sorted(map(len, after_third.state.parts)),
                    "third_receipt_form": new_six_form(after_third, Z),
                    "third_receipt_issuing_factor": third_receipt_factor(after_third),
                    **outcomes,
                })
        cases.append(record)

    if pilot is None:
        assert totals["all_second_draws"] == 1
    price = named_draw_weight(start, opening)
    return {
        "opening": opening, "opening_weight": price, "part_of_X": sorted(home),
        "checked_second_classes": len(cases), "second_draws_in_part_of_X": sum(r["second_named_pairs"]
                                                                                for r in cases if r["second_part_size"] == 24),
        "conditional_on_opening": dict(totals),
        "including_opening": {k: price * v for k, v in totals.items()},
        "separation_given_XY_service": totals["third_XY_separation"] / totals["third_XY_service"]
        if totals["third_XY_service"] else None,
        "second_classes": cases,
    }


def third_receipt_factor(cut):
    part, = (part for part in cut.factors if Z[0] in part.varof)
    block, = (factor for factor in part.blocks if Z in factor.vars)
    return {"block_vars": block.vars, "block_words": sorted(block.words),
            "containing_part_parity": part.parity,
            "part_issuing_group_sizes": sorted(Counter(map(issue, part.names)).values())}


def compare_matched_second(left, right, mapping):
    inverse = {b: a for a, b in mapping.items()}
    a = {tuple(sorted(map(issue, r["second"]))): r for r in left["second_classes"]}
    b = {tuple(sorted(issue(inverse.get(n, n)) for n in r["second"])): r for r in right["second_classes"]}
    assert len(a) == len(left["second_classes"]) and len(b) == len(right["second_classes"])
    counts = Counter()
    success_controls = []
    for signature in sorted(a.keys() | b.keys()):
        l, r = a.get(signature), b.get(signature)
        if l and r:
            assert l["second_named_pairs"] == r["second_named_pairs"]
            counts["shared_legal_seconds"] += l["second_named_pairs"]
        else:
            counts["left_only_legal_seconds" if l else "right_only_legal_seconds"] += (l or r)["second_named_pairs"]
        if (l and l["separating_XY_path_weight"]) or (r and r["separating_XY_path_weight"]):
            success_controls.append({"left": [l[key] for key in ("second", "third_XY_available", "separating_XY_path_weight")]
                                     if l else None,
                                     "right": [r[key] for key in ("second", "third_XY_available", "separating_XY_path_weight")]
                                     if r else None})
    renamed_left = {mapping.get(n, n) for n in left["part_of_X"]}
    return {"common_named_members_of_X_part": sorted(renamed_left.intersection(right["part_of_X"])),
            "matched_legality_counts": counts, "successful_class_matches": success_controls}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-second", type=int)
    parser.add_argument("--last-representatives", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    starts, matching, _ = load_starts()
    assert tuple(sorted(matching[n] for n in OPENINGS[0])) == OPENINGS[1]
    rows = [prepared_section(start, opening, args.last_representatives, args.pilot_second)
            for start, opening in zip(starts, OPENINGS, strict=True)]
    result = {"sides": rows, "pilot": args.pilot_second is not None}
    if args.pilot_second is None:
        result["under_original_match"] = compare_matched_second(*rows, matching)
    text = json.dumps(result, indent=2, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x") as file:
            file.write(text)


if __name__ == "__main__":
    main()
