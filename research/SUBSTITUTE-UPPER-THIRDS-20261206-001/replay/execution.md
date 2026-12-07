# Execution record

The population is the 1,110 legal old thirds in the previously checked menu and ten intended controls. The source menu is bound by SHA-256 `5ed5ec435c0ea1ae54624ba6b1fa7d08498c82603999301138a31f99530c5858`. Each replay changed exactly one old third on its prescribed payer. The actual lower and all other upper writes retained their identities and order. [Frozen instrument](../instrument.md)

The physical phase completed 1,120 rows in 1.86 seconds. It wrote `physical.json.gz` with the changed spells, literal chronology, both signs at a refused gate, and the square-eligibility analysis for the preserved two-constituent split. All ten intended full signed controls also completed as a separate pilot in 2.35 seconds.

The first signed phase adjudicated all 1,120 rows and printed its terminal checkpoint after 352.12 seconds. The 3 GiB address-space limit interrupted serialization of the combined in-memory JSON list. The run wrote no signed ledger. Its printed counts were 33 causal paid rows, ten intended controls, 19 constituent-isolation refusals, two physical suffix refusals, 141 exclusions for the directional square with the specified split, and 915 other fixed-catalogue negatives. These were provisional until recorded by the recovery.

The recovery replays the same cases and graders, reads the already completed physical receipt, holds at most eight outstanding jobs and writes one compressed JSON line at a time. It preserves the native and signed horizons. Replay from the repository root with the project environment and one thread per numerical library.

```sh
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 timeout 50m \
  prlimit --as=3221225472 -- .venv/bin/python -B \
  research/SUBSTITUTE-UPPER-THIRDS-20261206-001/replay/run_fixed_suffix.py \
  --workers 4 --phase all
```

The distinct physical and signed phases use `--phase physical` and `--phase signed`.

The recovery finished all 1,120 rows in 625.78 seconds and wrote [the per-row index](signed_index.json) and [summary](summary.json): 33 causal paid substitutes, ten intended controls, 141 exclusions of the directional square for the archived split, 19 constituent-order refusals, two physical suffix refusals and 915 fixed-catalogue negatives. The full signed ledger `signed.jsonl.gz` (114 MB) is above the repository's 50 MB limit and stays local; the command above regenerates it.
