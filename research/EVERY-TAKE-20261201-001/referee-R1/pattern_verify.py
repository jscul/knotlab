"""Verify each sampled sign from named roster candidates using the raw allowed states."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter
import gzip
import json
import resource

import numpy as np

from pattern_search import controls, displays, inspect, laws, positive_rows
from pattern_states import RawStates, sign_pairs
from replay_growth import grow, iter_saved, replay


def literal_projections(stage, pair):
    """List all raw assignments. Accumulate local ambiguity and all eight word counts."""
    names = sorted(set(x for row in stage for x in row))
    if len(names) > 22:
        raise ValueError("literal control limit is 22 distinctions")
    index = {x: i for i, x in enumerate(names)}
    raw = [tuple(index[x] for x in row) for row in stage]
    raw_masks = [sum(1 << v for v in row) for row in raw]
    blocks = sorted({block for roster in pair for block in roster})
    laws_read = {(block, j): np.zeros(2 << len(row), dtype=bool)
                 for block in blocks for j, row in enumerate(raw)}
    counts = [np.zeros(8, dtype=np.int64) for _ in pair]
    allowed = 0
    for lo in range(0, 1 << len(names), 65536):
        values = np.arange(lo, min(lo + 65536, 1 << len(names)), dtype=np.uint32)
        for mask in raw_masks:
            values = values[((values & mask) != 0) & ((values & mask) != mask)]
        allowed += len(values)
        bits = {v: (values >> v) & 1 for v in range(len(names))}
        majorities = {b: (sum(bits[index[x]] for x in b) >= 2).astype(np.uint32) for b in blocks}
        for i, roster in enumerate(pair):
            word = sum(majorities[b] << (2-j) for j, b in enumerate(roster))
            counts[i] += np.bincount(word, minlength=8)
        for j, row in enumerate(raw):
            word = sum(bits[v] << (i+1) for i, v in enumerate(row))
            for b in blocks:
                laws_read[b, j][word + majorities[b]] = True
    for count in counts:
        assert np.array_equal(count > 0, [False, True, True, True, True, True, True, False])
    all_ambiguous = sum(any(m[::2] & m[1::2]) for m in laws_read.values())
    assert all_ambiguous == len(blocks) * len(raw)
    return {"distinctions": len(names), "raw_assignments": 1 << len(names), "allowed_states": allowed,
            "pair": pair, "word_counts_000_to_111": [c.tolist() for c in counts],
            "ambiguous_block_law_comparisons": all_ambiguous}


def check_control():
    control = controls()
    names = control["copy"]["a_b_c_then_pairs"]
    pairs = sorted(set(displays(names)))
    entire = grow(1598, rounds=8).stages[8].rows
    isolated = tuple(laws(names))
    for stage in (isolated, entire):
        with RawStates(stage) as states:
            for pair in pairs:
                states.check_pair(pair)
    # Remove one interior law while keeping every raw distinction.
    dropped = 8
    diminished = isolated[:dropped] + isolated[dropped+1:]
    with RawStates(diminished) as states:
        assert states.names == set(names)
        old_pairs_kept = 0
        for pair in pairs:
            if all(states.projection(r) == ("001", "010", "011", "100", "101", "110")
                   and all(states.ambiguous(b) for b in r) for r in pair):
                old_pairs_kept += 1
    assert old_pairs_kept < len(pairs)
    return {"census_entry": 1598, "round": 8, "isolated_strict_pairs": len(pairs),
            "same_pairs_strict_on_larger_stage": len(pairs),
            "interior_law_removed": isolated[dropped], "pairs_retained_after_removal": old_pairs_kept,
            "literal_check_on_isolated_laws": literal_projections(isolated, pairs[0])}


def different_history_control():
    # A change at an actual take by round eight distinguishes a different
    # full history from an intact subset of paired births on the same start.
    for row in iter_saved(("DEV",)):
        if row["start"] != 1248 or not row.get("deviation") or "rounds" not in row:
            continue
        growth = replay(row)
        take_index, unused = row["deviation"]
        take = growth.takes[take_index]
        if take.round > 8 or 8 not in growth.stages:
            continue
        copies = inspect(growth, 8)["level_eight_or_more"]
        for copy in copies:
            if not copy["from_recorded_births"]:
                continue
            pairs = sorted(set(displays(copy["a_b_c_then_pairs"])))
            with RawStates(growth.stages[8].rows) as states:
                if not all(set(states.projection(r)) == {"001", "010", "011", "100", "101", "110"}
                           and all(states.ambiguous(b) for b in r) for pair in pairs for r in pair):
                    continue
            return {"census_entry": row["start"], "departure_number": row["history"],
                    "take_index_and_alternate": row["deviation"], "round_of_change": take.round,
                    "chosen_name": take.distinction, "newest_eligible_name": take.candidates[-1],
                    "copy_at_round_eight": copy, "strict_displayed_sign_pairs": len(pairs),
                    "stage_hash": growth.stages[8].stage_hash}
    raise ValueError("no different full history retaining the embedded paired-law sign")


def scheduled_hits():
    expected = {}
    for row in positive_rows():
        growth = replay(row)
        for saved in row["rounds"]:
            if saved.get("sign pairs", 0):
                ref = (row["mode"], row["start"], row["history"], saved["round"])
                expected[ref] = (growth.stages[saved["round"]].rows, saved["sign pairs"], saved["stage hash"])
    return expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidates", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    t0 = perf_counter()
    control = check_control()
    departure = different_history_control()
    expected = scheduled_hits()
    records, observed = [], set()
    smallest = None
    with gzip.open(args.candidates, "rt") as feed:
        for line in feed:
            candidate = json.loads(line)
            references = [tuple(ref) for ref in candidate["refs"] if tuple(ref) in expected]
            if not references:
                continue
            stage = tuple(tuple(row) for row in candidate["stage"])
            pairs = list(sign_pairs(candidate["triples"]))
            for ref in references:
                assert ref not in observed
                assert (stage, len(pairs)) == expected[ref][:2], ref
                observed.add(ref)
            with RawStates(stage) as states:
                for pair in pairs:
                    states.check_pair(pair)
                results = {
                    "refs": references, "stage_hash": expected[references[0]][2],
                    "positive_pairs": len(pairs), "participating_rosters": len(states.words),
                    "participating_blocks": len(states.ambiguities),
                    "ambiguous_block_law_comparisons": len(stage) * len(states.ambiguities),
                    "example": pairs[0],
                }
            n = len({x for row in stage for x in row})
            if smallest is None or n < smallest[0]:
                smallest = (n, references, stage, pairs[0])
            records.append(results)
    if not args.partial:
        assert observed == set(expected)
    extra = None
    if smallest and smallest[0] <= 22:
        extra = literal_projections(smallest[2], smallest[3])
        extra["refs"] = smallest[1]
    summary = defaultdict(Counter)
    for row in records:
        for mode, start, h, t in row["refs"]:
            summary[mode]["stages"] += 1
            for field in ("positive_pairs", "participating_rosters", "ambiguous_block_law_comparisons"):
                summary[mode][field] += row[field]
    for mode, counter in summary.items():
        counter["histories"] = len({(r[1],r[2]) for r in observed if r[0] == mode})
    output = {"positive_control": control, "changed_history_control": departure,
              "counts_by_weighting": summary, "stages": records,
              "smallest_stage_literal_check": extra,
              "seconds": round(perf_counter() - t0, 5), "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    print(dict(summary), output["seconds"], output["peak_rss_kib"])


if __name__ == "__main__":
    main()
