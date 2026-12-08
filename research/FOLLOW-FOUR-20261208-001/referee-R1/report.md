# Referee report R1: FOLLOW-FOUR-20261208-001

The census is exact for what it reads. Every stored row is correct, my brute force agrees with it on twelve sets of names, and the frozen decision recomputes to the same numbers.

The "no full parity class" headline holds far more widely than the finding claims. A whole-stage check (item 4) finds no forced exclusive-or of any set of names on any stage of the 16 census histories or of 8 more walk-law histories, at every read through the last birth. So there is no four-name full class anywhere in these histories, inside or outside the windows.

The fixes concern the second headline ("the facts sit on the first hundred names"), which is true only of sets lying wholly inside one window, plus several numbers and descriptions.

My code imports nothing from the authors' scripts. I ran `stock.py` once as a black box, on the control stage only. I used Glucose 4 rather than the census's CaDiCaL, so the solver is independent too. Every run was capped at 8 GB on one core; the longest took 170 seconds.

## 1. The exactness argument

**By hand, it holds.**
- **One parity.** A not-all-equal stage is unchanged when every name is flipped, so a set's missed words come in flipped pairs. If every three-name part is free, no two missed words can differ in exactly one letter. An even word and an odd word differ in one letter or in three, and in the second case the flip of one differs from the other in one letter. So the missed words are all even or all odd.
- **One lot.** Each parity has four flipped pairs of words. Any two of them make up exactly one lot of one pairing: there are six such choices, and three pairings times two lots of each parity also make six. So:
  - a two-pair fact misses one lot;
  - a three-pair fact misses three lots, one in each pairing;
  - a full class misses both lots of its parity in every pairing.
- **Every fact is caught.** Pinning one pair of the missed lot's pairing forces the exclusive-or of the other pair. It forces neither name of that pair, because the three-name part they form with the pinned pair is free. By the flip, pins at (0, 0) and (0, 1) are enough.
- **Exactness does not depend on the samples.** In `ties`, a name that stays constant across the samples is checked by SAT, and it ends up either forced or given a state with its other value. Two unforced names with a forced exclusive-or always land in one group, and every candidate is verified by SAT. So the candidate list is complete however poor the samples are; the samples only save SAT calls.

**By my own brute force.** For each chosen set of names I read every four-name set whose three-name parts are free. A word counts as missed only after a SAT call for it is refused. I then compared the result with the census rows on the same names.

| History, read, names | Two-pair / three-pair facts | Reached by the census | Matched exactly |
|---|---|---|---|
| Law A seed 0, 200, names 0–39 (the authors' run) | 76 / 2 | 78 | 78, and equal to the authors' brute force |
| Walk seed 1, 200, names 0–39 (the authors' run) | 299 / 58 | 357 | 357 |
| Law A seed 6, 600, names 0–39 | 403 / 0 | 403 | 403 |
| Walk seed 3, 400, names 0–39 | 437 / 23 | 460 | 460 |
| Walk seed 7, 600, names 0–39 | 323 / 38 | 361 | 361 |
| Law A seed 9, 600, names 105–164 | 1 / 0 | 1 | 1 |
| Walk seed 3, 600, names 100–159 | 1 / 0 | 1 | 1 |
| Law A seed 2, 600, names 300–359 | 0 | 0 | none to match |
| Law A seed 2, 400, names 70–129 (across cohorts 0 and 1) | 1 / 0 | 1 | 1 |
| Walk seed 8, 600, names 70–129 (across cohorts 0 and 1) | 0 | 0 | none to match |
| Law A seed 8, 600, the 60 names reached first from name 450 through shared knots | 11 / 0 | 8 | 8; 3 not reached |
| Walk seed 9, 600, the same construction | 59 / 0 | 36 | 36; 23 not reached |

- **Agreement.** Every set the census's coverage reaches was in the census with the same missed words. No census row was missing from my reading, and no unreached set was in the census.
- **The unreached sets cross a cohort boundary.** Examples are {30, 50, 159, 296} under law A and {1, 4, 7, 105} under the walk law.
- **Structure.** Over all these runs I read 3,870,395 sets and found 64,643 one-pair facts besides the ones above. None mixed parities, every two-pair fact missed exactly one lot, and no set missed four pairs.
- **The authors' brute force.** Its bank of sampled states did nothing. CaDiCaL ignores `set_phases` when `solve()` gets no assumptions: I measured 1 distinct state in 200 draws, against 64 in 64 under a pin. So `brute.py` read all 91,390 sets in full by SAT. Its result is exhaustive and stands; only its description is wrong.

## 2. Stored rows rechecked with my own SAT code

I rechecked all 60,652 stored rows, not just 40. For each row I recomputed the missed words, the number of pairs, the class, whether every part is free, and the in-window flag. There were no mismatches. The rows include:
- 3,165 three-pair rows, two of them of class (0, 2, 2);
- all 14,542 wide row entries that reach outside their window;
- the 23 in-window rows in later windows.

A structural pass over every row also holds:
- every row's missed words are of one parity and come in flipped pairs;
- two-pair rows miss one lot and three-pair rows miss three;
- the recorded pins equal the lot's pins for in-window rows, and are the in-window part of them for wide rows;
- every pin lies inside its window.

## 3. The frozen decision and the checks

**The decision.** I recomputed it with my own exact permutation over all 12,870 splits. The counts per history are identical to `analysis.json`.

| Cell | Difference (walk minus law A) | p | Verdict |
|---|---:|---:|---|
| Cohort 0 at read 200 | +0.0489 | 0.8738 | not separated |
| Later cohorts at read 600 | +0.2291 | 0.5040 | not separated |

**Lives.** I followed the same 28,338 in-window sets. None ended, none lost a pair, 45 gained a third pair, and none reached four. This matches the finding.

**Known answers.**
- The frozen check passes, 285 of 285. But it covers only the 101 of the 729 16-to-12 sets that lie inside one cohort. The other 628 reach past cohort 0: 338 hold one later name, 212 two, 70 three and 8 four.
- I extended the check to all 729 sets:
  - 598 are reached by law A's wide coverage, and they are present at all 1,131 later reads where they should appear;
  - 131 (18%) are never reached, because each pair of their missed pairing straddles two cohorts, and none of them is in the census;
  - none was ended by a written knot.

**Other checks.**
- **Control.** My code reads the advisor's step-to-four stage as {0, 1, 2, 3} missing all eight even words, with every part free. `stock.py`, run as a black box, lists it as a full class tied both ways with 12 pin entries. No record of this control exists in the study folder.
- **Pin entries.** Two-pair rows have 2 entries and three-pair rows have 6, as reported.
- **Assertions.** All 192 jobs wrote their output, and the assertions run before the write. No pin was refused and no set was tied both ways.
- **Conditioning.** The seed lists are right. 20 of the 36 walk histories stalled at three births. The 8 law-A histories are the 8 of 17 stored that did not stall, at 9/10 (`grow.py` line 99).
- **Frozen hashes.** All six match.
- **Stages.** In every stage I built, names are born in rising order and the cut falls exactly at the birth of the read name.
- **Deviation timing.** `deviation.md` was last written at 14:37:19.24 PST. The first walk-law job started 0.2 seconds later, and the commit followed at 14:37:23. The stamp "22:40 UTC" in the file is about three minutes late.
- **The deviation itself.** The narrow and wide runs must give the same in-window stock, and this follows from the exactness argument, not only from the 214 = 214 trial: an in-window set's missed pairing has both pairs inside the window.

## 4. What the headlines cover, and what lies outside

**What the census reads.**
- **Law A (run wide).** A set is read when some pairing whose lot it misses has a pair inside one cohort. A full class misses lots in every pairing, so it is read whenever any two of its names share a cohort.
  - At read 200 there are only two cohorts, so this covers every possible full class on the whole stage. The finding does not say this.
  - At reads 400 and 600 it misses only full classes whose four names lie in four different cohorts.
  - For two-pair facts it misses those whose missed pairing straddles cohorts, about 18% of the 16-to-12 sets.
- **Walk law (run narrow).** Only sets wholly inside one cohort are read.

**A whole-stage check finds no forced parity anywhere.**
- **The method.** A full class on four names means their exclusive-or takes one value in every state. The exclusive-ors a stage forces are exactly those orthogonal to every difference of two states (the literature's affine hull). I gathered states, reduced their differences by elimination over two values, and tested each remaining vector by SAT, asking whether some state gives that exclusive-or its other value.
- **The result.** I ran it on:
  - the 16 census histories and the 8 other walk histories that did not stall (seeds 11, 14, 16, 17, 21, 24, 31, 33);
  - at reads 200, 400 and 600, at the last name, and on every stored knot.

  In all 120 stages the differences of states span every name, so no exclusive-or of any set of names is forced. A shorter part of a history allows every state the whole history allows, so none is forced there either. There is therefore no four-name full class, and no parity check of any width, at any stage of these 24 histories, through 3,000 births under law A and 1,600 under the walk law.
- **Controls.** The step-to-four stage alone gives exactly {0, 1, 2, 3}. When I planted it on fresh names 200–207, tied into law A seed 0's stage, the method returned exactly {200, 201, 202, 203}.
- **Limit.** This covers these histories only. Other seeds, other laws and longer growth remain the parked PARITY-STAGE question.

**"The facts sit on the first hundred names" holds only for sets wholly inside one window.**
- **Law A at read 600.** The census found 17,896 distinct sets:

  | Names of 100 or more | Share of sets |
  |---|---:|
  | None | 52% |
  | One | 37% |
  | Two | 9.4% |
  | Three | 1.4% |
  | Four (68 sets) | 0.4% |

  Of the 68 sets with all four names at 100 or more, only 5 lie inside a later window; 63 cross a window boundary.
- **The walk law** was not read across windows. In my reading of 60 names around name 450 on walk seed 9, 23 of 59 two-pair facts cross a boundary.
- **Within cohort 0**, the facts gather on the earliest names: at read 600, 47–48% have all four names below 40, under either law.
- **Three-pair facts** do lie only in cohort 0 wherever the census reads, wide rows included.

**Predictions.** I rescored all eighteen and agree with every outcome.
- The (2, 2) share is higher under the walk law at every read: 68% against 54% at read 200, 60% against 45% at 400, and 58% against 42% at 600.
- The later-window predictions are scored on in-window counts. That matches their wording, but at read 600 those counts hold only 5 of law A's 68 sets lying wholly on later names.

## Fixes

1. **Second headline.** Restrict "the facts sit on the first hundred names" to sets wholly inside one window. Add law A's numbers at name 600 (52% / 37% / 9.4% / 1.4% / 0.4%; 68 sets wholly on later names, 63 of them across a window boundary). Say that the walk law's cross-window facts were not read.
2. **"Every later window, at every read, holds 0 to 7"** is wrong. The most in any later window is 4. The 7 is walk seed 8's later windows at reads 400 and 600 added together, which counts three sets twice.
3. **"Every set with a pair inside a window: 14,542 more kept sets"** needs two corrections.
   - The census reads only sets one of whose missed pairings has a pair inside one cohort; 131 of the 729 known 16-to-12 sets are not read.
   - 14,542 counts row entries. They are 13,516 distinct sets per history and read, and 8,592 distinct per history.
4. **Remove or relabel "357 against 78".** It compares one history of each law, and law A seed 0 is the lowest of the eight. On other histories I read 403 (law A seed 6), 460 (walk seed 3) and 361 (walk seed 7) on the first 40 names.
5. **State the coverage of "no full class".** Law A at read 200 covers the whole stage. Law A at reads 400 and 600 covers every set with two names in one cohort. The walk law covers only sets inside one cohort. Once the authors replicate the whole-stage check, it can be cited for "none at any stage of these histories".
6. **Faithfulness.** "Every stage read is faithful" was checked only for pinned pairs inside one cohort, and under the walk law only for forced names inside the window.
7. **Known answers.** Say that the frozen check covers 101 of the 729 16-to-12 sets, and add the extended result (598 reached and present at all 1,131 reads; 131 not reached).
8. **Store the step-to-four control's output** in the study folder. At present no file backs the finding's claim; my rerun confirms it.
9. **Sampling descriptions.**
   - The instrument and the `stock.py` docstring say "192 sampled states", but the jobs used 64.
   - The timing check "64 gave the same sets as 192" is expected whatever the samples are, since the list is exact either way.
   - `brute.py`'s bank had no effect, though its result is still exact.
10. **Deviation stamp.** It should read 22:37:19 UTC, not 22:40.
11. **Cost line.** Law A's windows took 95 to 1,598 seconds each (16.4 core-hours in all). The walk law's took 29 to 181 seconds (1.9 core-hours).

## What I could not check

- Whether any walk-law job ran wide under the frozen job list before the cut and was then overwritten. `out/run.log` says only "Terminated", and the narrow runs rewrote each job's log.
- The pre-freeze trial "214 and 214", which has no record. The equality holds by the argument in item 3.
- Faithfulness for pairs across cohorts, or for whole stages.
- That the histories were grown by the laws as stated. I checked only the stored parameters, not the growth code.
- The completeness of the 16-to-12 census, which this study uses as known answers.
- The advisor's other hand results, such as the least number of names a full class needs on a faithful stage.
- The whole-stage check never needed a SAT refusal on a real stage, since every stage reached full rank. It rests only on the states found being genuine states of the knots.
