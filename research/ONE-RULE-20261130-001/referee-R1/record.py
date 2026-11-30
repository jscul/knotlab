"""Audit the frozen files, archive coverage, prediction scoring and earlier records."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
CENSUS = ROOT / "research/FORBID-EDITS-20261126-001/starts.json"
EARLIER = ROOT / "research/CHAIN-STEP-20261127-001/out"
FREEZE = "aeb09409b9"
CLOSE = "51199e859c"
QUERIES = [
    "block majority not-all-equal disjoint growth birth",
    "signed majority overlapping chains not-all-equal",
    "fixed arrangement clauses growth one layer disjoint agreements",
    "strict carriers two places one knot",
    "parity three readings on disjoint blocks",
]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def stages(rec):
    return {(int(str(rec["start"]).split()[-1]), row["round"]):
            (row["knots"], row["distinctions"]) for row in rec["rounds"]}


def counts(items):
    return dict(sorted(Counter(items).items()))


def run(pilot):
    starts = json.loads(CENSUS.read_text())
    ids = list(range(len(starts)))
    pilot_ids = set(random.Random(1).sample(ids, 10))
    first_sample = set(random.Random(20261128).sample(sorted(set(ids) - pilot_ids), 1000))
    used = first_sample | pilot_ids | {420}
    second_sample = set(random.Random(20261130).sample(sorted(set(ids) - used), 600))
    intended = sorted(random.Random(20261131).sample(sorted(set(ids) - used - second_sample), 1000))
    previous = {}
    previous_ids = set()
    for path in sorted(EARLIER.glob("cs_*.jsonl")):
        for line in path.read_text().splitlines():
            record = json.loads(line)
            previous_ids.add(int(record["start"].split()[-1]))
            previous.update(stages(record))
    assert previous_ids == set(intended)
    planned_stages = {key for key, (_, size) in previous.items() if 1 <= key[1] <= 3 and size <= 22}
    result = {"freeze": FREEZE, "close": CLOSE, "frozen_hashes": {},
              "source_files_changed_between_freeze_and_close": [
                  s for s in git("diff", "--name-only", FREEZE, CLOSE).decode().splitlines()
                  if s.endswith((".py", ".jsonl", "/starts.json")) and
                  not (s.startswith(str(STUDY.relative_to(ROOT)) + "/out/"))],
              "sample_seed": 20261131, "census_starts": len(ids), "sample_starts": len(intended),
              "sample_verified_against_earlier_archive": True,
              "planned_eligible_stages_by_round": counts(t for _, t in planned_stages),
              "planned_starts_with_eligible_stage": len({s for s, _ in planned_stages}),
              "sample_by_number_of_start_knots": counts(starts[s][0] for s in intended)}
    # Catalogue the stock-take's general statement about complement reversal
    # with the output names fixed. Individual changes of sign permute the four.
    labeled = []
    for flags in range(1, 255):
        words = {i for i in range(8) if flags & (1 << i)}
        if {7 ^ i for i in words} == words and all(
            len({(i & (1 << a), i & (1 << b)) for i in words}) == 4
            for a, b in combinations(range(3), 2)
        ):
            labeled.append(sorted(set(range(8)) - words))
    result["missing_words_of_complement_invariant_ternary_knot_relations"] = sorted(labeled)
    assert sorted(labeled) == [[0, 7], [1, 6], [2, 5], [3, 4]]
    result["criterion_and_precedents_at_freeze"] = {
        "same_rule_A332": b"### A332 " in git("show", FREEZE + ":docs/ASSUMPTIONS.md"),
        "further_layer_with_signed_majority_already_known":
            b"signed majority" in git("show", FREEZE + ":research/TWO-UP-20261130-001/referee-R1/report.md"),
        "six_knot_construction_already_known":
            b"six knots (a1 b1 c1)" in git("show", FREEZE + ":docs/ADVISOR_HIVEMIND.md"),
    }
    assert all(result["criterion_and_precedents_at_freeze"].values())
    for line in (STUDY / "frozen.sha256").read_text().splitlines():
        digest, name = line.split()
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest
        assert sha256(git("show", FREEZE + ":" + name)).hexdigest() == digest
        assert sha256(git("show", CLOSE + ":" + name)).hexdigest() == digest
        result["frozen_hashes"][name] = digest
    archived_sets = {}
    for rule in ["maj", "par"]:
        finished = set()
        examined = {}
        chunk_lengths = []
        archived_examples = 0
        for chunk in range(1 if pilot else 12):
            lines = (STUDY / "out" / f"{rule}_{chunk}.jsonl").read_text().splitlines()
            records = [json.loads(line) for line in lines]
            chunk_ids = [record["start"] for record in records]
            assert chunk_ids == intended[chunk::12][:len(records)]
            chunk_lengths.append(len(records))
            for record in records:
                s = record["start"]
                assert s not in finished
                finished.add(s)
                assert stages(record) == {key: value for key, value in previous.items()
                                          if key[0] == s and key[1] <= 3}
                for row in record["rounds"]:
                    key = (s, row["round"])
                    assert bool(row.get("read")) == (key in planned_stages)
                    if key in planned_stages:
                        examined[key] = row
                        archived_examples += len(row["examples"])
        ranked = sorted(intended.index(s) + 1 for s in finished)
        hit = {key for key, row in examined.items() if row["bound triples"]}
        actual = {s for s, _ in examined}
        prefix = next((i for i, s in enumerate(intended) if s not in finished), len(intended))
        result[rule] = {
            "completed_per_chunk": chunk_lengths, "completed_starts": len(finished),
            "largest_completed_index": max(finished), "largest_completed_sample_rank": max(ranked),
            "leading_unbroken_sample_prefix_length": prefix,
            "gaps_before_largest_completed_rank": max(ranked) - len(ranked),
            "completed_by_number_of_start_knots": counts(starts[s][0] for s in finished),
            "completed_without_an_eligible_stage": len(finished - actual),
            "completed_without_a_funded_round": sum((s, 1) not in previous for s in finished),
            "completed_funded_but_all_stages_above_cap": sum((s, 1) in previous for s in finished - actual),
            "eligible_starts_read": len(actual),
            "completed_starts_with_at_least_one_hit": len({s for s, _ in hit}),
            "stages_read": len(examined), "read_by_round": counts(t for _, t in examined),
            "hit_stages": len(hit), "hit_stages_by_round": counts(t for _, t in hit),
            "hits_by_round": {t: sum(row["bound triples"] for (_, u), row in examined.items() if u == t)
                              for t in (1, 2, 3)},
            "hits": sum(row["bound triples"] for row in examined.values()),
            "with_a_birth": sum(row["with a birth needed"] for row in examined.values()),
            "different_starts_with_hits_by_first_hit_round": counts(min(t for u, t in hit if u == s)
                                                                     for s in {u for u, _ in hit}),
            "archived_examples": archived_examples,
            "eligible_sample_stages_not_read": len(planned_stages - examined.keys()),
            "sample_starts_without_completed_record": len(set(intended) - finished),
        }
        archived_sets[rule] = set(examined)
    result["paired_read_stages"] = len(set.intersection(*archived_sets.values()))
    result["read_only_by_majority"] = sorted(archived_sets["maj"] - archived_sets["par"])
    result["read_only_by_parity"] = sorted(archived_sets["par"] - archived_sets["maj"])
    result["earlier_work"] = {}
    for query in QUERIES[:1] if pilot else QUERIES:
        command = [sys.executable, "-B", "scripts/track.py", "objects", query, "--exclude",
                   STUDY.name, "--until", "2026-11-30", "--limit", "8", "--json"]
        found = json.loads(subprocess.check_output(command, cwd=ROOT))
        result["earlier_work"][query] = {group: [row["id"] for row in found[group]]
                                         for group in ("index", "other_epics")}
    return result


if __name__ == "__main__":
    begin = perf_counter()
    pilot = sys.argv[1:] == ["--pilot"]
    result = run(pilot)
    print(f"{'One chunk per rule and one index query' if pilot else 'Full archive and index queries'}"
          f" in {perf_counter() - begin:.3f} seconds")
    if not pilot:
        (HERE / "record.json").write_text(json.dumps(result, indent=2) + "\n")
