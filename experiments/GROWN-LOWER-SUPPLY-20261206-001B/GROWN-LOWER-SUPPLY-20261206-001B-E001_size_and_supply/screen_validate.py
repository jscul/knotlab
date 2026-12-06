"""Verify issued original witnesses and reconcile exact screen denominators."""

from argparse import ArgumentParser
from collections import Counter
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path

from screen_supply import digest, require


def witness_holds(base, hex_value, pins, omit=None):
    value = int(hex_value, 16)
    if any(value >> n & 1 != b for n, b in pins):
        return False
    for i, knot in enumerate(base):
        all_equal = len({value >> v & 1 for v in knot}) == 1
        if all_equal != (i == omit):
            return False
    return True


def check_positive(record, row):
    pins = [tuple(pair) for pair in row["signed_original_pins"]]
    flips = [pins, [(v, 1-b) for v, b in pins]]
    width = record["n"]
    base = record["base"]
    mask = (1 << width) - 1
    signs = row["complete_originals_hex"]
    require(int(signs[0], 16) ^ int(signs[1], 16) == mask, "Intact witnesses do not complement")
    require(all(witness_holds(base, s, p) for s, p in zip(signs, flips, strict=True)), "One intact signed witness fails")
    require(row["relative_sign"] == 1 and all(p["output_value_at_canonical_signed_pins"] == 0 for p in row["parents"]),
            "A passing row has opposed physical output values")
    joined = [dict(parent["original_pins"]) for parent in row["parents"]]
    shared, bit = row["shared_public"]
    require(joined[0].keys() & joined[1].keys() == {shared} and joined[0][shared] == joined[1][shared] == bit,
            "The two parents share more than the designated same-signed public original")
    require(sorted((joined[0] | joined[1]).items()) == pins,
            "The signed word differs from the union of the two nominated parent words")
    seats = []
    crossed_conditions = {}
    for parent in row["parents"]:
        original_word = dict(parent["old_original_pins"])
        require(any(shared in source["public"] for source in parent["first_joins"]), "The shared name is not public in each parent")
        for source in parent["first_joins"]:
            require(len(source["public"]) == 2 and len(source["word"]) == 2 and len(source["feeds"]) == 2, "Malformed leaf")
            require("".join(str(original_word[v]) for v in source["public"]) == source["word"], "The nominated leaf changed its public signs")
            for own, role in enumerate(source["feeds"]):
                seats.append(role["lower_index"])
                require(original_word[role["measured"]] == 1 and
                        any(i != role["lower_index"] and {role["measured"], role["hidden"]} <= set(k)
                            for i, k in enumerate(base)), "Typed payer missing after its designated omission")
                if parent["family"] == "C":
                    other_hidden = source["feeds"][1 - own]["hidden"]
                    crossed_conditions[role["lower_index"]] = [(role["hidden"], 0), (other_hidden, 1)]
        if parent["family"] == "A":
            dropped = parent["replaced_original"]
            require(dropped in dict(parent["old_original_pins"]) and dropped not in dict(parent["original_pins"]),
                    "Literal transport has held its replaced original")
    require(len(set(seats)) == len(seats) == 8 and seats == [r["lower_index"] for r in row["cut_originals_hex"]],
            "The witnesses do not correspond to eight distinct designated lower rows")
    for cut_case in row["cut_originals_hex"]:
        pair = cut_case["states_hex"]
        omitted = cut_case["lower_index"]
        require(int(pair[0], 16) ^ int(pair[1], 16) == mask, "Omission witnesses do not complement")
        crossed = crossed_conditions.get(omitted, ())
        signed_cut_pins = [(*flips[0], *crossed), (*flips[1], *((v, 1-b) for v, b in crossed))]
        require(all(witness_holds(base, s, p, omit=omitted) for s, p in zip(pair, signed_cut_pins, strict=True)),
                "A signed omission witness did not violate precisely its omitted starting knot")


def check_result(record):
    require(record["schema_version"] == 1 and record["base_sha256"] == digest(record["base"]), "Damaged original receipt")
    counts = Counter(record["counts"])
    require(counts["public_group_comparisons"] == counts["wrong_measured_overlap"] + counts["sole_shared_measured_public"]
            and counts["sole_shared_measured_public"] == counts["raw_eight_distinct"] + counts["reused_lower_cause"]
            and counts["raw_eight_distinct"] == counts["signed_candidates_checked"] + counts["signed_unopened"], "Unaccounted aligned comparisons")
    require(counts["signed_candidates_checked"] == counts["signed_intact_refused"] + counts["signed_intact"]
            and counts["signed_intact"] == counts["signed_cuts_refused"] + counts["signed_cuts_pass"], "Unaccounted signed results")
    require(counts["opposite_relative_public_group_comparisons"] == counts["opposite_relative_wrong_measured_overlap"] +
            counts["opposite_relative_direct_closing_polarity_mismatch"], "Unaccounted opposed-output comparisons")
    require(counts["signed_passes_saved"] == len(record["passing_candidates"]), "A saved signed pass is missing")
    for row in record["passing_candidates"]:
        check_positive(record, row)
    return {"id": record["roster_id"], "n": record["n"], "timing_seconds": record["timing_seconds"], "counts": counts,
            "all_signed_in_declared_frame_scored": record["fully_classified_signed_menu"]}


def load(path):
    raw = path.read_bytes()
    return json.loads(decompress(raw) if path.suffix == ".gz" else raw), sha256(raw).hexdigest()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    for path in args.paths:
        doc, sha = load(path)
        print(json.dumps(check_result(doc) | {"result_sha256": sha}))
