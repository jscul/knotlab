"""Check the exhaustive catalogue against literal witnesses from the four-law construction."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE / name).read_text())


def majority_word(state, blocks):
    word = 0
    for block in blocks:
        word = 2 * word + (sum((state >> x) & 1 for x in block) >= 2)
    return word


def broken_laws(state, supports):
    return [i for i, knot in enumerate(supports) if len({(state >> x) & 1 for x in knot}) == 1]


def verify(pilot):
    stage_rows = load("census_results.json")
    assert not stage_rows["archive_mismatches"]
    independent = {(row["start"], row["round"]):row for row in stage_rows["stages"]}
    local = load("local_catalogue.json")
    assert independent.keys() == {(row["start"], row["round"]) for row in local["stages"]}
    stats = Counter()
    distinct = set()
    for row in local["stages"][:1] if pilot else local["stages"]:
        start, turn = row["start"], row["round"]
        enum = independent[start, turn]
        supports = enum["supports"]
        assert all(len(k) == len(set(k)) and len(k) >= 3 for k in supports)
        holders = Counter(x for k in supports for x in k)
        assert set(holders.values()) <= {1, 2} and 1 in holders.values()
        connected = set(supports[0])
        changed = True
        while changed:
            before = len(connected)
            for knot in supports:
                if connected.intersection(knot):
                    connected.update(knot)
            changed = len(connected) != before
        assert connected == set(holders)
        stats["matched_stages"] += 1
        contained = len({triple for knot in supports for triple in combinations(sorted(knot), 3)})
        for rule in enum["archived_readings"]:
            assert enum["readings"][rule]["single_knot_blocks"] == contained
            stats[rule + "_block_occurrences_before_locality"] += enum["raw_blocks"]
            stats[rule + "_wholly_in_one_knot_and_excluded"] += contained
        entries = {}
        for f in row["families"]:
            for hit in f["hits"]:
                blocks = tuple(map(tuple, hit["blocks"]))
                assert blocks not in entries
                entries[blocks] = f["laws_needed"]
                distinct.add((start, blocks))
                assert len(set().union(*blocks)) == 9
                assert all(any(len(set(block) & set(knot)) >= 2 for knot in supports)
                           for block in blocks)
                stats["matched_triple_occurrences"] += 1
                for code, state in hit["six_full_stage_examples_by_output"].items():
                    assert not broken_laws(state, supports)
                    assert majority_word(state, blocks) == int(code)
                    stats["validated_allowed_word_witnesses"] += 1
                assert set(map(int, hit["six_full_stage_examples_by_output"])) == set(range(1, 7))
                restored = hit["restored_000_and_111_by_removed_law"]
                assert sorted(map(int, restored)) == f["laws_needed"]
                for index, pair in restored.items():
                    assert len(pair) == 2
                    for pole, state in zip((0, 7), pair):
                        assert broken_laws(state, supports) == [int(index)]
                        assert majority_word(state, blocks) == pole
                        stats["validated_single_deletion_witnesses"] += 1
                assert set(map(int, hit["each_input_pivotal"])) == set().union(*blocks)
                for raw, state in hit["each_input_pivotal"].items():
                    flipped = state ^ (1 << int(raw))
                    assert not broken_laws(state, supports) and not broken_laws(flipped, supports)
                    assert (majority_word(state, blocks) ^ majority_word(flipped, blocks)).bit_count() == 1
                    stats["validated_single_distinction_flips"] += 1
                assert all(not set(b).issubset(k) for b in blocks for k in supports)
                stats["block_vs_knot_locality_comparisons_on_hits"] += 3 * len(supports)
        assert entries == {tuple(map(tuple, item["blocks"])):item["laws_needed"]
                           for item in enum["readings"]["majority"]["bound_triples"]}
    stats["distinct_start_and_triple"] = len(distinct)
    replay = load("first_replay.json")
    assert replay["all fields match"]
    assert replay["replay"] == load("../post/first_hit.json")
    if not pilot:
        assert stats["distinct_start_and_triple"] == 100
        seen = set()
        for key in sorted(independent):
            for item in independent[key]["readings"]["majority"]["bound_triples"]:
                identity = (key[0], tuple(map(tuple, item["blocks"])))
                assert item["a_current_round_birth_needed"] == (identity not in seen)
                seen.add(identity)
        parity = load("parity_two_holders.json")
        totals = parity["laws by count"]
        assert all(row["partitions with any missing word"] == 0 for row in totals.values())
        assert totals["6"]["arbitrary signs"] is False and totals["6"]["all partitions"] == 2520
        stats["parity_partition_checks"] = parity["total checks of partitions"]
        assert stats["parity_partition_checks"] == 7404880
        for control in load("parity_controls.json").values():
            assert control["canonical check with raw witnesses"]["is_knot"]
            assert control["max holders"] == 3 and not control["readable block and law pairs"]
        strict = load("local_unread.json")
        strict2 = load("local_unread_verify.json")
        assert strict["signed_components_with_minimal_repeat_counts"] == strict2["component_count"] == 9418
        cases = {row["critical_word"] for row in strict["rows"] if row["cover_exists"] is False}
        assert cases == {row["critical_word"] for row in strict2["rows"] if row["cover"] is None}
        assert cases == {0, 1, 2, 8, 9, 10, 72, 73, 74}
        stats["strict_majority_critical_cases_checked_two_ways"] = len(cases)
    return dict(stats)


if __name__ == "__main__":
    begin = perf_counter()
    pilot = sys.argv[1:] == ["--pilot"]
    result = verify(pilot)
    print(f"{'Pilot' if pilot else 'Full cross-check'} in {perf_counter()-begin:.3f} seconds", result)
    if not pilot:
        (HERE / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
