# Replaying the full-original cases

| Original roster | Issued matches | Paid witnesses | Exact refusals | Bounded misses with an unopened tail |
| --- | ---: | ---: | ---: | ---: |
| Stream 0, 51 names | 15 | 1 | 14 | 0 |
| Stream 0, 81 names | 70 | 10 | 32 | 28 |
| Stream 2, 80 names | 796 | 203 | 475 | 118 |
| Total | 881 | 214 | 521 | 146 |

The 214 paid witnesses use 214 distinct chronological written-knot histories on their original rosters. Their measured widths are 10, 11, 12, 13 and 14, with counts 18, 79, 96, 20 and 1. All 214 pass the stronger hidden-return grade and the separate fixed-original four-to-three comparison on both signs. The strict extra check was needed for three saved witnesses and succeeds at each of their published sibling originals. After excluding the shared original from the co-occurrence count, 170 witnesses have a minimum of one step and 44 have two. The 42 zero-step cases all have an exact paid-family refusal. [Final rollup](rollup.json.gz) · [Sealed zero-step summary](../paid_zero/zero_step_summary.json)

The 881 inputs are the independently issued full-original matches from the completed sample. The older-word index tests both retained A closing exclusions against the full top-original projection. It supplies 406 whole-template exclusions. The paid prefilter separately checks the proper projections of each A parent's older all-original reading. If one is already constrained on the lower, adding either the earlier closing or its later replacement cannot free it. This gives 73 additional exclusions on the nonzero-step cases. The 42 remaining zero-step cases on the 80-name roster have their separate paid replay. The three other queues contain 1, 38 and 321 cases on the 51-, 81- and 80-name rosters respectively. [Retained older words](../retained_originals.json.gz) · [Paid prefilter](prefilter.json.gz) · [Fixed shards](shards.json.gz)

The first five shards exercise the unmodified C parent and top searches. They completed 55 cases in 881 wall seconds with 12 workers, including 22 paid positives. The later option to demand paid parents only as needed retains the C top order. C sorts candidate parent pairs by increasing sum of their two eligible ranks, then by their left rank. At each pair it sorts the legal forms by serial order and the last two offers. The replay requests the same parent ranks in that order with the same trial caps. The first verified top therefore remains the first. Each winning receipt counts the still unopened parent spellings within the raw bound and whether additional spellings were present beyond it. A case with no paid top drains the two parent searches so its bounded counters keep their ordinary meaning. Exact chronological prefix and table caching reuse earlier answers only when their inputs are identical. [First five shards](first-five-shards.jsonl) · [Cache equality checks](prefix-calibration.json) · [Ordered replay calibration](ordered-calibration.json)

The cap is a description of the paid search. A bounded negative can leave parent or top spellings open. A positive includes both complementary words, complete originals, the legal paid history, eight separate lower omissions, two earlier parent omissions and matched true/fresh comparisons. The same-original sibling and the four-to-three comparison each retain their own original inputs.

The remaining 305 cases completed in 1,811 wall seconds with 20,534 CPU seconds across the 12 workers. Peak recorded resident memory was 108,808 KiB per worker. Use the remaining-shard journal's per-case CPU times and the supervisor wall time for scaling. The lower-level C timer in that run ends before the final drain of unopened parent spellings on a miss. The wrapper now also reports the full elapsed time on reruns. [Remaining shards](remaining-shards.jsonl)

For paid witnesses whose saved lower returns change another hidden name, MiniSat checks both signs with the actual upper history. An intact before state and its intact sibling share every original value. Eight further copies each omit one original knot, keep the lost word and the crossed parent outputs, and require exactly their designated hidden value to reverse. The first query keeps the published sibling original. A second query can choose a different original for the intact sibling pair. Returned strict states are lifted into the paid true, fresh and nested comparisons for their cut. This augments the saved witnesses, including their separate four-to-three inputs.

```bash
family=GROWN-LOWER-SUPPLY-20261206-001D/GROWN-LOWER-SUPPLY-20261206-001D-E001_older_words
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "experiments/$family/paid_batch.py" run \
  --plan "artifacts/$family/paid_native/shards.json.gz" \
  --plan-sha256 68a325f508145ee89f376afdd46f0550baa045d9bf58dd27a06ae9642e3bf923 \
  --destination "artifacts/$family/paid_native" \
  --shards 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 \
  --jobs 12 --prefix-cache --ordered-stop \
  --journal "artifacts/$family/paid_native/remaining-shards.jsonl"
```
