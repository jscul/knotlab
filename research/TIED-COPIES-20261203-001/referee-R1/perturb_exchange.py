"""Replay every height-2 exchange in P6, with witnesses for free readings."""

import argparse
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from readings import PATTERNS, Stage, block_triple, gate, tensor_stage


HERE = Path(__file__).resolve().parent
COVER = PATTERNS["P6"]
PLAIN = tensor_stage(COVER, 2)
WORDS = ((0, 1, 2, 4), (3, 5, 6, 7))
TOP = (0, 1, 2)
ALL_TRIPLES = tuple(product(range(9), range(9, 18), range(18, 27)))
PILOT = (0, 8, 17, 22, 35)


def mask(distinctions):
    return sum(1 << index for index in distinctions)


def holds(state, knot_mask):
    return state & knot_mask not in (0, knot_mask)


def read_majorities(state, count):
    return sum(1 << block for block in range(count)
               if ((state >> (3 * block)) & 7).bit_count() >= 2)


def local_choices(omit):
    """Choices of the first two block words for each third word and two majorities."""
    laws = [mask(knot) for knot in COVER if knot != omit]
    return {
        (third, first_reading, second_reading): {
            (first, second)
            for first in WORDS[first_reading]
            for second in WORDS[second_reading]
            if all(holds(first | (second << 3) | (third << 6), law) for law in laws)
        }
        for third, first_reading, second_reading in product(range(8), range(2), range(2))
    }


def paired_crossings():
    pairs = tuple(tuple(knot for knot in COVER if knot[:2] == shared)
                  for shared in sorted({knot[:2] for knot in COVER}))
    if (any(len(pair) != 2 for pair in pairs)
            or {pair[0][0] for pair in pairs} != set(range(3))
            or {pair[0][1] for pair in pairs} != set(range(3, 6))
            or any(knot[2] not in range(6, 9) for knot in COVER)):
        raise ValueError("P6 must have separate first and second blocks for each pair")
    return pairs


def partial_states(removed, tables, target):
    """Every state of P6² less the removed knot with a zero reading at the target."""
    lost = block_triple(removed)
    inner = tuple(3 * group + index % 3 for group, index in enumerate(removed))
    intact = [mask(knot) for knot in COVER if knot != lost]
    pairs = paired_crossings()
    for coarse in range(512):
        # An intact copy binds its crossing, verified once on all 512 local states.
        if not all(holds(coarse, knot) for knot in intact):
            continue
        if target == "top":
            if read_majorities(coarse, 3):
                continue
        elif coarse & mask(lost):
            continue
        values = tuple(coarse >> index & 1 for index in range(9))
        for third_words in product(*(WORDS[values[index]] for index in range(6, 9))):
            choices = []
            for first_crossing, second_crossing in pairs:
                first, second, _ = first_crossing
                allowed = []
                for crossing in (first_crossing, second_crossing):
                    third_word = third_words[crossing[2] - 6]
                    allowed.append(tables[inner if crossing == lost else None]
                                   [third_word, values[first], values[second]])
                options = tuple((a << (3 * first)) | (b << (3 * second))
                                for a, b in sorted(allowed[0] & allowed[1]))
                if not options:
                    break
                choices.append(options)
            else:
                fixed = sum(word << (3 * block) for block, word in enumerate(third_words, 6))
                for words in product(*choices):
                    yield fixed | sum(words)


def witnesses(removed, tables, candidates, target):
    pending = {knot: mask(knot) for knot in candidates}
    base = tuple(mask(knot) for knot in PLAIN if knot != removed)
    lost_mask = mask(block_triple(removed))
    found = {}
    states = 0
    for state in partial_states(removed, tables, target):
        states += 1
        coarse = read_majorities(state, 9)
        zero_reading = read_majorities(coarse, 3) == 0 if target == "top" else coarse & lost_mask == 0
        if not zero_reading or not all(holds(state, knot) for knot in base):
            raise AssertionError((removed, target, state))
        accepted = [knot for knot, knot_mask in pending.items() if holds(state, knot_mask)]
        for knot in accepted:
            found[knot] = state
            del pending[knot]
    return found, states


def exchange_kind(removed, added):
    block = block_triple(added)
    if block == block_triple(removed):
        return "same copy"
    return "other copy" if block in COVER else "no copy"


def count_exchanges(rows):
    counts = Counter((row["kind"], row["top bound"], row["losing copy's crossing bound"], row["strict"])
                     for row in rows)
    return [{"kind": kind, "top bound": top, "losing copy's crossing bound": crossing,
             "strict": strict, "exchanges": count}
            for (kind, top, crossing, strict), count in sorted(counts.items())]


def replay(removed_indices):
    candidates = tuple(knot for knot in ALL_TRIPLES if knot not in PLAIN)
    tables = {omit: local_choices(omit) for omit in (None, *COVER)}
    # This also checks the necessary first-cover condition in partial_states.
    assert not [(a, b, c) for (c, _, _), choices in tables[None].items() for a, b in choices
                if a in WORDS[0] and b in WORDS[0] and c in WORDS[0]]

    rows = []
    state_counts = []
    for removed_index in removed_indices:
        removed = PLAIN[removed_index]
        base = tuple(knot for knot in PLAIN if knot != removed)
        top, top_count = witnesses(removed, tables, candidates, "top")
        crossing, crossing_count = witnesses(removed, tables, candidates, "crossing")
        state_counts.append({"removed": removed, "top zero": top_count, "losing crossing zero": crossing_count})
        for added in candidates:
            row = {
                "removed": removed, "added": added, "kind": exchange_kind(removed, added),
                "top bound": added not in top, "losing copy's crossing bound": added not in crossing,
                "top witness": top.get(added), "losing crossing witness": crossing.get(added),
                "crossings bound": 5 + (added not in crossing), "knots needed": None, "strict": False,
            }
            if row["top bound"]:
                stage_knots = (*base, added)
                with Stage(stage_knots, 2, {1: COVER}) as stage:
                    readings = stage.read()
                    assert stage.bound(1, block_triple(removed)) == row["losing copy's crossing bound"]
                assert readings["top bound"] and readings["crossings"][1]["bound"] == row["crossings bound"]
                row["strict"] = readings["strict"]
                row["knots needed"] = readings["knots needed at the top"]
                if row["strict"]:
                    row["faithful"] = gate(stage_knots)
                    row["groups"] = readings["groups"]
            rows.append(row)
    return rows, state_counts


def compare_archive(rows, counts):
    archive = json.loads((HERE.parent / "out" / "exchange_P6.json").read_text())
    assert counts == archive["counts"]
    actual_strict = {
        (tuple(row["removed"]), tuple(row["added"])): (row["kind"], row["faithful"], row["groups"])
        for row in rows if row["strict"]
    }
    expected_strict = {
        (tuple(row["removed"]), tuple(row["added"])): (row["kind"], row["faithful"], row["groups"])
        for row in archive["strict exchanges"]
    }
    assert len(actual_strict) == sum(row["strict"] for row in rows)
    assert actual_strict == expected_strict


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true", help="replay five representative deletions")
    parser.add_argument("--write", action="store_true", help="save the full checked replay")
    args = parser.parse_args()
    if args.pilot and args.write:
        parser.error("save only a full replay")
    start = perf_counter()
    rows, state_counts = replay(PILOT if args.pilot else range(len(PLAIN)))
    counts = count_exchanges(rows)
    if not args.pilot:
        compare_archive(rows, counts)
    summary = {
        "pattern": "P6", "first cover": COVER, "height": 2, "exchanges": len(rows),
        "off-copy exchanges": sum(row["kind"] != "same copy" for row in rows),
        "archive match": None if args.pilot else True, "counts": counts, "deletion states": state_counts,
        "replay seconds": round(perf_counter() - start, 3), "resident KiB": getrusage(RUSAGE_SELF).ru_maxrss,
    }
    if args.write:
        (HERE / "perturb_exchange_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        data = (json.dumps({"summary": summary, "rows": rows}, separators=(",", ":")) + "\n").encode()
        (HERE / "perturb_exchange_rows.json.gz").write_bytes(gzip.compress(data, mtime=0))
    print(json.dumps({key: value for key, value in summary.items() if key != "deletion states"}, indent=2))


if __name__ == "__main__":
    main()
