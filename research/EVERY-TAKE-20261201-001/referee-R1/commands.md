# Rerunning the referee checks

Run from the repository root. All paths below point inside the referee folder except the recorded inputs and the repository interpreter. The original files in `out/` remain inputs. Scientific checks in this review import the recorded growth engine and fresh referee code. They read earlier control data where indicated. Set both thread limits even when running only one process.

```sh
d=research/EVERY-TAKE-20261201-001/referee-R1
py=.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -c 0
```

## Archive, growth and weighting

```sh
(ulimit -v 1200000
 "$py" -B "$d/record_audit.py" --limit-per-file 8
 "$py" -B "$d/record_audit.py" --output "$d/record_counts.json"
 "$py" -B "$d/opportunity.py" --limit-per-file 8
 "$py" -B "$d/opportunity.py" --save
 "$py" -B "$d/selected_starts.py"
 "$py" -B "$d/covered_histories.py" --starts 18
 "$py" -B "$d/covered_histories.py" --out "$d/covered_histories.json"
 "$py" -B "$d/newest_controls.py" --limit 1
 "$py" -B "$d/newest_controls.py" --out "$d/newest_controls.json"
 "$py" -B "$d/prior_search.py")
(ulimit -v 1572864
 "$py" -B "$d/weights_audit.py"
 "$py" -B "$d/replay_names.py"
 "$py" -B "$d/replay_stages.py")
```

Each original take tuple, resulting stage hash and stored law list is checked during regrowth. The stage archives group identical ordered laws and retain references to every occurrence. [Weighting and replay details](weights_method.md)

## Strict triples, signs and upper readings

```sh
bash "$d/recount_run.sh"
compact="$d/recount_rerun/inventory.jsonl.gz"
signs="$d/recount_rerun/signs.jsonl.gz"
(ulimit -v 1550000
 "$py" -B "$d/four_without_sign.py" "$compact" --limit 10
 "$py" -B "$d/four_without_sign.py" "$compact" --out "$d/four_counts.json"
 "$py" -B "$d/carrier_starts.py" "$compact" --limit 3
 "$py" -B "$d/carrier_starts.py" "$compact" --output "$d/carrier_starts.json")
bash "$d/crossing_replay.sh" "$signs"
bash "$d/actual_replay.sh" "$d/crossing_stored_inventory.jsonl.gz"
```

The delivered compact inventory and expanded sign inventory are [the scheduled stages](recount_inventory.jsonl.gz) and [the sign-positive stages](recount_sign.jsonl.gz). The lower recount compiles its own search library, checks positive and negative controls, and compares its independent counts to the archive. The crossing program uses actual identities from the resulting rosters and counts each compatible family once. The actual-state programs evaluate raw not-all-equal laws and nested majority readings. The sign-free four check requires two disjoint pairs, each sharing two whole blocks and differing on disjoint third blocks. A genuine four without a sign must have this form by the earlier crossing argument. The faithful-carrier check exhibits a sufficient needed set that holds all nine distinctions, includes a birth, and permits each needed law's full local relation. [Lower method](recount_method.md) · [Crossing method](crossing_method.md) · [Actual-state method](actual_method.md)

The pattern, omitted-start and additional nine-block checks have their own fixed controls, selections, memory limits, timing records and replay commands. Use their commands in sequence. [Paired-birth and onset checks](pattern_method.md) · [Omitted starts](omitted_report.md) · [All-eight-word checks](top_method.md)

## Terminal and censored histories

```sh
(ulimit -v 1700000
 "$py" -B "$d/early_stop.py" --cross --per-arm 4 --output early_cross_pilot.json
 "$py" -B "$d/early_stop.py" --cross --output early_cross_counts.json)
(ulimit -v 1800000
 "$py" -B "$d/timeout_reads.py" --limit 2 --out "$d/timeout_pilot.json"
 "$py" -B "$d/timeout_reads.py" --first 2 --wall 2600 --out "$d/timeout_counts.json")
(ulimit -v 1900000
 timeout --foreground 150 "$py" -B "$d/timeout_strict.py" --reverse --case 1 --out "$d/timeout_strict_pilot.json"
 timeout --foreground 150 "$py" -B "$d/timeout_strict.py" --reverse --case 0 --out "$d/timeout_case_0.json")
```

The terminal run adds the last stage of a completed history only when no scheduled round was read. The censored run interleaves the 52 timed-out departures by ascending census entry and ascending within-start history number, with a 130-second limit per case. The first two cases supplied the timing pilot. The remainder has a separate 2,600-second cap. Its observed prefix and per-case timeouts can vary with host load. The last command in the example retries the first difficult case with reversed names and omits the deletion queries. It reached its own limit before returning a certified inventory.


The final supplement reads the raw stage immediately preceding every saved disjoint-block stage. The selection depends only on the archived event and stage references. It reads every distinct predecessor in lexicographic order of its first reference, with an 80-second per-case limit. The first four cases took 6.55 seconds together. All 153 remaining cases finished inside the declared 1,500-second cap. These are separate stage reads of the same histories.

```sh
(ulimit -v 1900000
 "$py" -B "$d/predecessors.py" --limit 4 --out "$d/predecessor_pilot.json"
 "$py" -B "$d/predecessors.py" --first 4 --out "$d/predecessor_counts.json"
 "$py" -B "$d/supplement_counts.py" --out "$d/supplement_counts.json")
```
