# Referee report R1: READY-DEPTH-TWO-20261208-001

*Saved by the study's thread from the referee's final message (a background Claude Opus subagent at extra-high effort; a
first attempt was cut off by a network error and this one reran it), unchanged in substance. Its scripts, results and logs
are in this folder. It imported none of the author's modules; the author's code ran only as a black box, to supply the
frozen reader's parts and verdicts and, in a separate process, to dump the archived 47/139 sources
(`extract_control.py`). Its readiness test is `rtest.py` (Minisat22), with the earlier attempt's loader and whole-stage
gate (`rlib.py`, `replay.py`), read before reuse. Every run was capped at 8 GB, two cores, under 30 minutes.*

## Verdict: confirmed with fixes

Every computed claim reproduces, and no write the test accepts should have been refused. The fixes are scope and wording,
and one finding narrows the "persist" reading: a ready write can appear and disappear between checkpoints.

## Claim 1 — ready writes are real under the stated test: confirmed

13 ready records (12 distinct writes) on four readings (`claim1.py`, `claim1_main.json`): A seed 6 (174,201,267) at birth
552 and (106,133,610) at 1,379; A seed 2 W = 100 (193,419,604) at 1,372; A seed 2 W = 200 (207,219,450) at 740,
(362,391,414) at 987, (255,641,726) at 1,481, and the three records at birth 2,221 the author's verification never reached:
(229,544,1048), (252,638,1035), (362,414,771); B47 (124,174,408) and (172,176,360) at 843, (103,258,525) at 1,406,
(103,258,698) at 2,811. Every step passes on all 13: each part's closing knot on the tape at its birth and both readings
live; separate parts; the joined reading J equals the claimed word; a legal offer (one held pair, outputs never held
together); (J, g) allowed before and lost after, prime; the panel full before and losing exactly the word and its
complement after; the claimed causes separately necessary with the crossing; the exact whole-stage gate admits it. Extra:
omitting either part's closing knot frees its own output while the other holds; each output's upper ancestry is its own
closing knot, never shared. Gate validation against the law's own decisions on seed 2 at stages of 1,670 to 2,794 births
(up to 1,065 names, `gatecheck_A_s2.json`): all 6 word-scan refusals and both fan refusals refused, all 5 accepted old
offers admitted; the earlier attempt's seed 6 check agreed 30/30. All 58 records and all 36 distinct writes are now
verified: 55 by the author, the last 3 here.

## Claim 2 — the zero elsewhere: confirmed

A seed 8 checkpoint 5 (birth 1,366): 300 parts, 293 live, 42,778 pairs, 31 compatible, 376 legal offers, 0 ready, all
equal to the author's; every pair-level failure count equal; offer-level counts equal except two offers failing two panel
conditions at once and labelled by order (24/5 against 22/7, same total). A seed 6 checkpoint 2 (birth 552): every tally
identical; ready set {(174,201,267), (174,201,313)}, chance per draw 3.807e-6. Every actual write (P4), five readings
(`actual_check.py`): the same 959 writes, 3 reaching a compatible pair, 0 ready.

## Claim 3 — the expected draws: confirmed, with a narrowing

The raw-draw replay reproduces `rawdraws/` and the stored totals for A seeds 2, 6, 8 and B47 seed 1. Held pairs, width
and chance per draw are equal at all 50 checkpoints (1.3e-7 to 3.8e-6). Expected draws (`claim3.json`), next stretch (the
author's convention) / previous stretch: A2 W100 0.00046 / 0.00049; A6 0.00751 / 0.00761; A8 0 / 0; A2 W200 0.00961 /
0.00974; B47 0.00752 / 0.00771. Pooled statements reproduce: 2,627,220 pair tests, 65.2% / 10.6% / 15.3% / 6.2% by
failure, 2,853 compatible; 58 records at 20 of 50 checkpoints, 36 distinct writes on 13 output pairs; each write's ready
checkpoints consecutive on the grid.

Narrowing: readiness comes and goes between checkpoints (`enum_*_b*.json`). A seed 6 birth 690: ready set
{(106,133,354), (174,201,313)}, chance 2.8e-6; neither neighbouring checkpoint (552 or 827) sees (106,133,354), and
(174,201,267) has already stopped being ready. A seed 6 birth 1,517: {(106,133,610)}, 3.9e-7, consistent with its
neighbours. A seed 8 birth 1,502: none. "Ready writes persist" holds only on the checkpoint grid; the expected counts are
grid estimates, not bounds in either direction; their size holds (all three samples within the checkpoint range).

## Claim 4 — the reader's verdicts: confirmed on 4 writes at 2 checkpoints

Black-box reader runs (`reader_spot.py`): A seed 6 to birth 552, (174,201,267) and (174,201,313) credited depth 2; B47 to
birth 843, (124,174,408) not credited, (172,176,360) credited depth 1 at nominal depth 2; all four match `verified/`, and
the reader's credits up to those births equal `parts/` exactly (148 and 247). All 16 depth-one verdicts have nominal depth
2 with the same operands and output as the ready write; for (172,176,360) the reader credits a smaller word {4:0, 6:0,
23:1, 71:1} plus 360 with causes [5, 113], where the study's word is J = {4,6,8,18,24} = 0. The advisor's bucket
explanation holds on this case (`reader_bucket_B47_843.json`): part P's credited reading {4,6,8,18} for output 176 never
enters the twelve-slot bucket, even at birth 212 when it is credited (the bucket holds only supports of 2–3 letters); part
Q's {4,6,24} is present.

## Claim 5 — positive control: confirmed

With its own test and parts from the black-box reader (`control_check.json`), the archived writes 47/10 (49,52,53), 139/10
(141,144,145) and 139/20 (148,151,152) are ready; tallies match `control.json` (1, 1 and 18 records; 14 distinct writes at
139/20). 139/22 not run.

## Claim 6 — negative controls: the test refuses them

Pairs refused only for separateness, pushed through every other step: none passes (244 writes at seed 6 checkpoint 2, 731
at seed 8 checkpoint 5); they fail as not prime, output already held, too few causes or the panel. Non-prime words whose
prime sub-word keeps one part's letters: all refused at step 4 (27, 66 and 36 writes). A stage without either part's
closing knot: the word is no longer lost, refused (13/13). Not built: a control that an unpaid join fails. A lead for the
paid grading: all 58 ready records have parts whose readings share 1–3 measured originals; the archived paid joins do too
(two each, `control_overlap.json`), so sharing does not block payment, but the parent-at-common-original comparison bears
on every ready write.

## Claim 7 — overclaims (the fixes)

1. "Reader-free test" (decision table, Goals line, goals checkpoint row): the parts are the reader's credits (A464); say
   "reader-free given the reader's parts".
2. "The reader misses most of it" / "misses 31 of 34": on 16 of the 31 the reader credits the same operands and output at
   nominal depth 2 but grades depth 1 under a smaller stored reading; 15 are uncredited. These are probes; no ready write
   was drawn, so the reader never missed an actual one.
3. "Expected draws over a whole history": the 3,000-birth tape (about 2,500–2,800 births after the base) on the checkpoint
   grid; whether the infinite history draws one is the open question.
4. "Lower bound for the test": only in the sense of admitting more parts; with readiness changing within a stretch the
   counts are grid estimates.
5. "So depth two was missing from the earlier censuses because it is rarely offered" needs "for this class of parts,
   under A461".
6. Goals row "36 distinct writes … each verified with a second solver": 34 as written; 36 only with this check.
7. P6 "Holds … degenerate on seed 2 at W = 100": not met as worded (degenerate).
8. `probe.py`'s docstring is stale (step 4 describes a prime sub-word with letters from both parts; step 6 omits the
   crossing); the frozen code and contract require T = J and the crossing.
9. "Ready" and "paid" are kept apart throughout.

## Not checked

Two between-checkpoint samples (A seed 2 W = 200 birth 1,605; B47 birth 1,546) were stopped by the 1,700 s cap at a
machine load near 23. Reader verdicts spot-checked at 2 checkpoints (4 writes), the bucket explanation on 1 write. The seed
6 raw-draw replay and its gate check to birth 1,062 were reused from the cut-off first attempt. Not attempted: paid
grading, the depth-three control at 139/22. Scope: the test admits only present thirds; a fresh third is a legal offer only
when a compatible pair's outputs are already held together, which happened for 1 compatible pair in the six stages
enumerated (A seed 6 birth 1,517) and for no ready write.
