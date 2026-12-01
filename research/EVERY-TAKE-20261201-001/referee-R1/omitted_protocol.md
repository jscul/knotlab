# One-take departures on the eight omitted starts

The study did not run any one-take departures from eight five-knot census entries whose newest-choice history grows a sign. Those entries are 1565, 1751, 1754, 1804, 1866, 1868, 1991 and 3244. This referee extension asks whether round 12 of a departure on those entries supplies four compatible crossing triples through a sign or binds one layer up. It uses the registered meeting rule and reads the round-12 stage under the same strict-triple and free-reading criteria. An actual-state reading is a separate test.

The sampling frame is all single alternative takes available on each full round-12 newest-choice history. A candidate replaces that one take and chooses the newest eligible distinction on every other take, including after the departure. Partition each start's candidates by the round of departure in bands 1–5, 6–8, 9–10 and 11–12. Within each start and band, rank by SHA-256 of the ASCII string `every-take-omitted-r1-20261201/<census index>/<take index>/<alternative index>`, using zero-based take and alternative indices. Use the same quota of up to three per band on each start, set from end-to-end timing before selecting the full run. Visit the first available candidate of every start and band before taking a second, and the second before taking a third. Within each quota pass visit bands in ascending round and starts in ascending census index. Compare candidate meeting patterns with the newest-choice control and already selected stages, ignoring knot and distinction names. Skip isomorphic round-12 stages within a start and record each skipped candidate. Send an early stop or a reader rejection to the results as an unread case with its reason. A newest-choice round-12 control is included for each start, outside the departure sample. Choices use only the departure metadata and meeting-pattern equivalence, without signs, strict readings, or upper-layer outcomes.

The primary observations are the number of exactly read round-12 stages with a sign, with two disjoint sign-bearing blocks, with at least four compatible crossing triples through a sign, and with a binding on otherwise free readings. Retain the maximum size through a sign and the denominators. An actual-state search may use a stated smaller population and should report its own coverage and verdict. Controls check agreement with the earlier newest-choice recount. A fourth compatible triple or a binding on the omitted starts changes the original sampled result, while another finite absence extends only the tested population. Unselected and unfinished cases remain unread. No estimate for the full omitted population follows from this stratified selection with meeting-pattern deduplication.

Use one reader process at a time, one OpenMP and BLAS thread, and a 1.5 GB address-space limit per process. Time growth separately, followed by a small end-to-end timing on the same configuration. Stop when the balanced sample and its controls finish, a resource limit cuts the planned prefix, or an independently checked positive needs escalation to the lead. Keep raw results and timing in this directory.

The initial timed late departure on census entry 1565 exceeded the address-space limit after 18.83 seconds with peak RSS of 1,154,560 KiB. The exact reading of the seven smaller entries was prioritized at three per band, with a nine-minute total cap and case limits of up to 60 seconds. This preserved the prepared order within those entries. An earlier six-case timing used the initial independent reader and completed in 70 minutes 55 seconds. Its three controls agree with the archived counts. Its three repeated departures agree with the faster reader on stage hash, strict triples, sign counts, maximum through a sign and bindings. One additional process was allowed while the slower timing was in flight, with the same per-process cap and a 3 GB combined cap. A lower-memory exact reading completed the prepared 1565 departures (45,3) and (70,7) in 34.6 and 29.1 seconds. These timings selected a 400-second cap for the other ten already-chosen 1565 departures, still capped at 60 seconds per case. [Earlier six-case timing](omitted_pilot.jsonl)

For a wide departure with an unfinished full reading, attempt directly verifying seven explicit rosters from the earlier newest-choice controls on the same census entry. Read all eight majority words on the actual states of the departure, using verified complements, and check ambiguity against each raw law. This can witness a strict triple or a sign on the wide stage. A maximum from this restricted roster set is a lower bound on the full stage's maximum.

## Replay commands

Run from the repository root after building the independent lower reader. The output paths below are fresh replay paths.

```bash
d=research/EVERY-TAKE-20261201-001/referee-R1
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$d/omitted_probe.py" plan --quota 3
bash "$d/omitted_run.sh" "$d/omitted_replay_departures.jsonl" 540 \
    --departures-only --quota 3 --start 1751 --start 1754 --start 1804 \
    --start 1866 --start 1868 --start 1991 --start 3244
bash "$d/omitted_run.sh" "$d/omitted_replay_1565_narrow.jsonl" 65 --departures-only --case 1565:45:3
bash "$d/omitted_run.sh" "$d/omitted_replay_1565_wide.jsonl" 65 --departures-only --case 1565:70:7
bash "$d/omitted_run.sh" "$d/omitted_replay_1565_remaining.jsonl" 400 \
    --departures-only --quota 3 --start 1565 --skip-case 1565:45:3 --skip-case 1565:70:7
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$d/omitted_1565_witness.py" \
    --case 33 2 --case 45 3 --case 63 4 --case 70 7 --case 26 3 --case 40 5 \
    --case 68 5 --case 77 6 --case 12 6 --case 44 4 --case 58 4 --case 82 5
env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$d/omitted_probe.py" \
    distinct "$d/omitted_plan.json"
```
