# Depth two is ready but not drawn

**On free histories read against their own first W names, a depth-two join is sometimes ready at a single write, and the
law almost never draws it.** At 50 checkpoints on five readings of four histories, four readings had ready writes at
some checkpoint (two of the three registered main histories): 36 distinct writes on 13 pairs of depth-one parts. A ready write joins the live readings of two separately grown depth-one
closings into a prime lost word on a full panel, with two separately necessary lower knots on each side, and the law's gate
admits it. Under the law's own weighting the chance of drawing one is about one in a million per draw, and the expected
number drawn over each 3,000-birth tape, estimated on the checkpoint grid, is 0.0005 to 0.0096 for this class of parts
(joins of two credited outputs). No write any history actually made was ready. Asked about the 34 ready writes the author verified, the reader of
direction 1 credits depth two on 3, depth one on 16 (the same operands and output, graded under a smaller stored reading)
and nothing on 15; these are probes, and no ready write was ever drawn. "Ready" is this study's seven-step test, not the
paid standard: its sibling, four-to-three, parent-cut and matched comparisons were not run. Computed; the probability
statement is an expectation, not a proof. Refereed, confirmed with fixes ([report](referee-R1/report.md)).
[Contract](preregistration.md) · [Per-checkpoint table](analysis.json)

## What was run

- **Histories and bases.** Law A (the A461 upper alone from one knot) seeds 2, 6, 8 at a base of the first 100 names;
  seed 2 at 200 (second choice of base); the stored 47-original law-B tape, seed 1, at 100 (second choice of start). Each
  read to its end (about 2,500 to 2,800 births after the base, to about 1,150 names).
- **Parts.** Every credited closing of direction 1's frozen reader on the whole tape (`parts/`), with its output, its
  reading (the lost word's measured letters, forcing the output) and its two lower causes; only parts whose reading still
  has a state count.
- **The test** (`probe.py`, frozen after the advisor's review): separate parts (different outputs, disjoint causes,
  neither output an operand of the other closing or born on it); one sign (reversing every name changes no answer); the
  joined reading J has a state and a full panel; a legal offer (out_P, out_Q, g) with g born after the base, not refused
  by the gate's lookup, (J, g) allowed before; J with g is itself the prime lost word after the write; the panel loses
  exactly the word and its complement; two of each part's own causes are separately necessary, each freeing its own output
  while the other holds; the whole-stage gate admits the write.
- **Checkpoints.** Ten per history at equal spacing; before every actual old write on three upper-born names, the same test
  on that write. The chance per raw draw of a ready write is Σ (held pairs in it)/P · 9/10 · 1/n; the expected count in a
  stretch multiplies it by the raw draws there (`rawdraws/`), assuming a ready write stays ready through the stretch.

## Results (computed)

| History | Checkpoints with a ready write | Distinct ready writes | Pairs of parts | Chance per draw at a checkpoint | Expected ready draws, whole tape | Actual writes tested / ready |
|---|---:|---:|---:|---|---:|---|
| A seed 2, W = 100 | 1 of 10 | 1 | 1 | 4.6e-7 | 0.0005 | 185 / 0 |
| A seed 6, W = 100 | 5 of 10 | 6 | 2 | 4.7e-7 to 3.8e-6 | 0.0075 | 166 / 0 |
| A seed 8, W = 100 | 0 of 10 | 0 | 0 | 0 | 0 | 193 / 0 |
| A seed 2, W = 200 | 7 of 10 | 17 | 7 | 4.8e-7 to 2.6e-6 | 0.0096 | 206 / 0 |
| B47 seed 1, W = 100 | 7 of 10 | 12 | 3 | 1.3e-7 to 2.1e-6 | 0.0075 | 209 / 0 |

On the checkpoint grid ready writes recur: on seed 6 the parts (174, 201) are ready at two checkpoints and (106, 133) at
three, with the third changing; every write's ready checkpoints are consecutive. Between checkpoints readiness comes and
goes: at birth 690 on seed 6 the referee found (106, 133, 354) ready, seen at neither neighbouring checkpoint, after
(174, 201, 267) had stopped being ready. No ready write has its two outputs already held together.
Pooled over the 50 checkpoints, 2,627,220 pair tests (a pair of live parts at a checkpoint) were made: 65% of joined
readings are impossible on the base's own knots and 11% through later births, 15% have a joined panel that is not full, 6%
clash on a name; 2,853 pair tests are compatible, and of the offers on those 58 ready records pass every step. Only 3 of
the 959 actual writes tested reached a compatible pair.

**Every ready write checked out independently** (`verified/`: 55 of the 58 records, 34 of the 36 distinct writes; the
last three records at W = 200, not reached before that run's time limit, were verified by the referee): a second solver confirms each condition;
omitting a part's own closing knot frees its output while the other holds; each output's upper ancestry (upper knots whose
omission alone frees it under its own reading) is one knot, its own closing, and the two never meet. So every ready part
is a closing of two names forced by the base alone, one class of part.

**The reader.** Asked (`probe`) about the 34 verified distinct ready writes, the reader credits depth two on the three writes
of the pair (174, 201) on seed 6, depth one on 16 and nothing on 15. So the reader can see a depth-two join on a free
history but credits few of the ready writes it is asked about. The advisor traces the misses to its support bucket: after
a credit it stores merged readings of the operands, many with no state, and the credited reading is pushed out of the
twelve slots (checked by the referee on one write, B47 birth 843: part P's credited four-letter reading never enters the
bucket, which holds only two- and three-letter supports; the reader is direction 1's).

**Positive control.** On the archived paid histories the archived depth-two writes are ready under the same test (47
originals, birth 10; 139 originals, births 10 and 20). The depth-three join at 139/22 ran over three hours without
finishing and was stopped: not run. `control.json`.

## What this does not show

- The parts are the reader's credited closings and their direct outputs; names forced from an output through later fresh
  births, and readings the reader never credited, are not parts here (so the test is reader-free only given these parts),
  and more parts could only add ready writes.
- The test omits the paid standard's sibling, four-to-three, parent-at-common-original and matched fresh comparisons.
- The expected counts assume readiness lasts through the stretch after a checkpoint; it does not always (the referee's
  sample at birth 690), so they are estimates on the grid, not bounds; readiness was not tracked birth by birth.
- Five histories, one upper weighting, 3,000 births each. No frequency or almost-sure statement.

## Predictions

| # | Outcome |
|---|---|
| G | Holds: the archived depth-two writes are ready (47/10, 139/10, 139/20) |
| P1 | Holds (0), but seen before freezing: not confirmatory |
| P2 | Holds: ready writes at 20 of the 50 checkpoints |
| P3 | Holds on all five readings (0.0096 at most) |
| P4 | Holds: none of 959 actual writes tested was ready; only 3 reached a compatible pair, so P4 adds little to P3 |
| P5 | Holds: depth two on 3 of 34 verified distinct ready writes |
| P6 | Holds on seed 6 and on seed 2 at W = 200 (no ready write at checkpoint 10, peak 2.6e-6 at checkpoint 4); not met as worded on seed 2 at W = 100 (degenerate: its only ready write is at checkpoint 5, and 0 at checkpoint 10 against 0 at checkpoints 1 to 3 is not below a quarter) |

## Records

`probe.py`'s docstring is stale: its step 4 describes a prime sub-word with letters from both parts, and its step 6 omits
the crossing. The frozen code and the contract require the joined reading itself and the crossing, and the referee's own test
agrees with the code. The referee also found that every ready record's parts share one to three measured originals, as the
archived paid joins do (two each), so the paid standard's parent-at-common-original comparison bears on every ready write.
