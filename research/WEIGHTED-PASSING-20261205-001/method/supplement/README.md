# Supplemental adjudication of separate formation

The frozen grader established 386 repetitions and left 13 of 399 weighted first-hit occurrences unresolved. The supplement certifies the remaining 13 as repetitions. The observed A347 weighted fraction is therefore **0%** at each passing depth under each sampling method. The 13 comprise one defensive second passing, two stratified first passings and ten stratified second passings. Cloning and family-level sampling uncertainty still apply to estimates about unobserved trajectories. Every comparison uses the original first hit, its exact weight and its actual earned pair. [Frozen grader](../../grading/protocol.md) · [Full input index](../../grading/unresolved.json.gz) · [Issued receipts](production.json.gz)

## A short obstruction covering all 13

Let the closing knot be `(a,b,c)`, with grown candidates `a,b` and remaining participant `c`. Suppose a genuinely lost measured word contains both `a,b`. Take any full state realizing that word immediately before the closing. It violates the new knot, since otherwise it would still realize the word afterward. Thus `a=b=c=t`. The measured word itself fixes `a=b=t`. Every aligned withdrawal keeps the closing and fixes `c` to the same value. Returning that word would set all three participants equal. This is impossible regardless of which earlier writes the withdrawal removes. Global exchange of the two signs gives the other obstruction.

For example, the closing at birth 65 in stratified family 3 was `(6,29,39)`. Its word `0101` on `(1,39,15,29)` forces `39=29=1`. The intact witness has `6=1`. Keeping that value and the closing makes the requested aligned withdrawal impossible. All 13 cases satisfy this criterion on both signs. The signed receipt contains concrete preclosing states, checks against the opposite third, and tests with just the retained closing. [Direct checks and calibration](checked.json.gz)

The archived positive at birth 68 measures one graded output, 39 of `(39,44)`. The positive at birth 80 measures neither 33 nor 40, and measures the remaining closing participant 48. The supplemental solver recovers both positives without fixing their histories in advance. Replaying the particular frozen positive histories passes the ordinary grade and fails both stronger predicates at those same histories. Those fixed-history checks do not exhaust other possible histories at birth 80.

## Exact computation

The search chooses two disjoint sets of recorded earlier writes. Each includes its output’s actual introduction, retains all earlier introductions it uses, and pays every write with its actual recorded pair in that part. Introduced names of the two parts are disjoint. A prior actual write using a grown name of each part forbids that coloring.

Four complete copies of the preclosing state witness the four output pairs. Two copies retain the actual closing and omit the respective part. The fixed setting across all six copies is selected by the coloring itself. It includes names in both parts, measured names outside both, and the remaining closing participant. The lost word is pinned in the equal preclosing corner and both withdrawals. The other preclosing corners survive the closing. The stronger hypotheses separately add the two measured-product equalities per private measured name, or require the same values on all original names. Sign complementation supplies the other measured word. A positive also replays the frozen isolated-prefix checker and the original six-state witness checker. [Encoding](solve.py)

Connectivity is checked against the real grown incidences and earlier donors of each pair absent in the lower roster. A selection detached from its required introduction has to add a boundary write to connect it. A failed isolated native prefix can also yield a certified clause. If a subset of its selected laws precludes equality on an unwritten triple whose three names are present, a valid part must omit a forcing law or required introduction, or write that triple. The negative verifier reconstructs every such clause before replaying the final proof. All 39 issued formulas reached the empty clause by ordinary unit propagation directly on the initial formula. No coloring exclusions, conflict limits, or resource cutoffs entered those decisions. [Connectivity](connectivity.py) · [Proof replay](proof_check.py)

## Reproduction

From the repository root on the project Python environment, this command rechecks the frozen dependency bytes and raw occurrence identities, reconstructs all 39 formulas, replays the logged unit proofs and confirms the exact occurrence weights.

```sh
work=research/WEIGHTED-PASSING-20261205-001
prlimit --as=3221225472:3221225472 -- taskset -c 0 .venv/bin/python -B "$work/method/supplement/verify.py" "$work/grading/unresolved.json.gz" "$work/method/supplement/production.json.gz"
```

Production took 2.89 seconds on one logical CPU under a 3 GiB address-space cap, with a 240-second limit per pair and a 3,000-second total limit. The separate recurrence of both historical positives, all 26 signed physical checks, and the synthetic connectivity and proof tests can be reproduced with the following commands. The output path for the optional replay must be new.

```sh
.venv/bin/python -B "$work/method/supplement/calibration.py" --index "$work/grading/unresolved.json.gz" --production "$work/method/supplement/production.json.gz" --output /tmp/weighted-passing-signed-check.json.gz
.venv/bin/python -B "$work/method/supplement/connectivity.py"
.venv/bin/python -B "$work/method/supplement/proof_check.py"
```

The full input index has SHA-256 `34dfd5abc26b9f16299954e10440596ac1e84bab79ea72cffa412e23c27d6be9`. The issued production file has SHA-256 `649a770609e579741f0c3d49de099f7f31eefb6a622ae598a6a09607386efade`. The checked calibration has SHA-256 `b0d17674e42e95ae75dc83c019c2a262cb8614144c1385e0a7f584cc34724dc1`.
