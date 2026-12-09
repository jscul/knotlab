# Referee report R1 · PINNED-PARITY-20261209-001

I worked as an independent referee from the brief. I wrote my own code (`rcore.py`: the Glucose4 solver, my own fully reduced GF(2) elimination and my own parity encoding) and imported nothing of the authors'. I did not run `pinned.py`; I compared my own results with the authors' stored outputs (`out/*_r200.json`). Every run used one core, ran under `prlimit --as=8589934592`, and finished in under 20 minutes. My compute came to about 1.1 core-hours. That includes four first census runs that I stopped after 13 minutes and replaced with a faster method that gives the same exact space.

## Verdict: confirmed with fixes

The computation holds exactly:
- **Every pin agrees.** I recomputed the forced space under all 158,400 pins (16 histories, every pair of names 0 to 99, both signs) with my own code. It agrees with the stored census on every pin. The positive pins are the same, and on each one dim V, dim W, extra, least width, tied-class count and the full width distribution match.
- **The study's own checks hold.** The forced-name assertion holds on all 158,400 pins. The negative control reads 0 on all 2,610 positive pins.
- **The 33 sets hold.** All 33 recorded five-name sets are confirmed as stated.

The fixes concern the counts and what the finding may say:
- **The headline count is too low.** Counting every choice gives 56 pinned parities with every part free, made of 219 distinct five-name sets on 45 pins, not 33. They lie on the same 7 of 8 law-A and 3 of 8 walk-law histories.
- **One prediction is scored with the wrong number.** "Every least-width set is implied by its parts" fails on 378 graded sets, not 33.
- **"Almost all are implied by their parts" is too broad.** It holds for sets of six or more names but not for five-name sets.
- **The kinds comparison joins two different forms.**
- **"Often" names no weighting.**

## Fixes

1. **Correct the headline count.** Report 33 sets (29 + 4) as the frozen grading's count. Add the full count from my enumeration: 56 pinned parities with every part free (52 under law A, 4 under the walk law), on 45 pins. They consist of 219 distinct five-name sets (212 and 7), on the same 7 of 8 and 3 of 8 histories. Say why the grading saw fewer: it took only the least name of each tied class, and at most four parities per pin. Change the title and the prediction's outcome ("holds (33)") to match.
2. **Correct the scoring of "every least-width set is implied by its parts".** It fails on 378 graded sets (331 under law A, 47 under the walk law), not on 33. Of these, 33 have every part free and 345 have a part that is constrained.
3. **Qualify "almost all are implied by their parts" and "most are made of smaller facts".** These hold for graded sets of six or more names, where only 18 of 1,655 are not implied. They do not hold for five-name sets. Among those, 360 of 1,539 graded sets (23%) are not implied. Over every choice of names for the width-3 parities, 2,374 of 4,580 (52%) are not implied. Give these counts with their weighting.
4. **Separate the two forms of the parity check.** The census's sets are the five-name form (groups 1, 1, 1, 2, check weight 4). The kinds study found that form only once (open 94 seed 11). Its other three checks are six-name sets (groups 1, 1, 2, 2), which a single pin cannot show by itself. Replace "That kind was found 4 times by sampling ... here it is counted exactly" with a statement about the five-name form, and give the count as 219 sets or 56 parities.
5. **Name the weighting or drop "often".** For example: "on all 16 histories some pin forces a wider parity; 2,610 of 158,400 pins do (1.6% under the uniform weighting over pins of names 0 to 99)".
6. **Label the set counts.** "Distinct least-width sets" (2,294 / 900), "implied by their parts" and "every part free" count graded sets only: the least name of each tied class, at most four parities per pin. 151 least-width parities were left ungraded. "Exact for the pins read" applies to V, W, extra and least width, not to the set counts.
7. **Move births out of "Not shown".** None of the 33 sets, and none of all 219, was made by one write. Each was assembled over 2 to 4 births. The completing knot holds a name of the set in 12 of the 33 (70 of the 219). The table in section 1 gives each set's births.
8. **Fix `analyse()` before reusing it.** Its leading-bit reduction is not canonical and can split tied names (`check5_reduce.py`). It never acted on any of the 158,400 pins here, so this is not a correction of the results.
9. **Put the pre-freeze checks on record, or say they are not.** The brute-force check on 1,523 small pins and the 100-pair timing run are described only in the instrument and the advisor's log (`docs/ADVISOR_HIVEMIND.md`). No script or output for either is in the study folder.
10. **Give distinct sets by history, as the instrument's decision asked.** The finding gives them only by law. The per-history graded counts are:
    - **Law A:** A_s0 301, A_s2 347, A_s6 355, A_s8 298, A_s9 239, A_s10 300, A_s15 274, A_s16 180.
    - **Walk law:** W_s1 97, W_s3 177, W_s4 90, W_s6 57, W_s7 202, W_s8 135, W_s9 68, W_s10 74.

## What I could not check

- **The control stage's faithfulness and grown order.** These depend on definitions outside this study. I checked only its reading and its negative control.
- **The pre-freeze checks.** Neither the brute-force check on 1,523 small pins nor the 100-pair timing run is on record in the folder.
- **Name 600.** The study did not run it, so there was nothing to check.
- **Pins with a name outside 0 to 99, and other read points.** The stage at name 200 is the history's prefix before the first knot naming 200. It leaves out the 81 to 163 later knots on names below 200, and those could force more.
- **The least set of knots each fact needs.** I traced only the birth at which each missed pair first falls, and the knot at that birth.
- **The negative control's premise.** That two-name conditions force only single names and pairs was checked by computation (2,610 of 2,610), not proved.
- **`pinned.py` itself.** I did not run it. I compared its stored outputs with my own recomputation.

## How it was checked

- **The exact space.** `rcore.py` computes V as the set of vectors orthogonal to every difference of pinned states. It first collects a sample of pinned states. It then checks each remaining candidate vector by SAT with a parity constraint until every one is proved constant.
- **Two ways of collecting states.** One draws fresh states for each pin. The other draws a pool of states once per history and flips and filters them to meet each pin. Both are exact, and on the 3,138 pins that both computed, the two spaces are identical.
- **W and the widths.** These come from a canonical basis of V. dim W is computed both as a rank and by the formula, and the two agree. The widths are the full enumeration of V / W.
- **The census.** `check2_census.py` read all 158,400 pins. It regraded every one of the authors' 3,354 graded entries. For every pin of least width 3, it also graded every choice of names for every width-3 parity: 4,580 distinct five-name sets.
- **The sets.** `check1_sets.py` checks each four-name part directly by SAT. It reads each set with my own implementation of the kinds study's `structure()` definition, and traces the birth at which each missed pair of words falls.

## 1. The 33 recorded sets (`check1_sets.py`, `check1_sets.json`)

All 33 hold as stated:
- Each misses exactly 8 words.
- Every four-name part and every three-name part has all its words.
- Under the pin, the exclusive-or of the other three names takes one value. Under the flipped pin it takes the other.
- The missed words are exactly the pin's sign together with the wrong parity on the other three names.
- None is implied by its parts.

The canonical knotlab check reads three of the projected relations as knots (`check8_knotlab.log`, `is_knot: true`).

**Births.** A pair of words falls at the first birth whose stage has no state with that word; birth i is the i-th accepted knot after the start knot.
- **Distinct births.** None of the 33 was made by one write. Two sets were assembled over 2 distinct births, 10 over 3, and 21 over 4.
- **Spread.** Within a set, the births lie 5 to 463 apart (median 205). The sets were completed at births 150 to 519 (median 375).
- **The completing knot.** It holds a name of the set in 12 of the 33. In 2 sets, none of the four knots that made the pairs fall holds a name of the set.
- **Before name 100.** Six sets were complete before name 100 was born.

| History | Set | Pin | Pair births | Completing knot | Holds a name of the set |
|---|---|---|---|---|---|
| A_s0 | 2, 8, 9, 12, 59 | 2 = 59 | 133, 133, 133, 278 | (24, 92, 97) | no |
| A_s0 | 2, 8, 10, 15, 66 | 15 = 66 | 153, 153, 244, 254 | (23, 25, 45) | no |
| A_s0 | 5, 7, 12, 17, 70 | 5 ≠ 12 | 211, 246, 366, 405 | (12, 63, 70) | yes |
| A_s0 | 5, 9, 12, 15, 78 | 5 = 78 | 202, 292, 341, 436 | (15, 28, 114) | yes |
| A_s0 | 6, 9, 16, 22, 29 | 6 ≠ 22 | 148, 191, 326, 404 | (31, 84, 141) | no |
| A_s0 | 9, 18, 19, 54, 85 | 54 = 85 | 263, 293, 426, 426 | (47, 54, 85) | yes |
| A_s0 | 13, 18, 22, 50, 76 | 22 = 76 | 234, 326, 449, 482 | (99, 160, 173) | no |
| A_s10 | 1, 10, 19, 25, 60 | 1 = 10 | 191, 201, 213, 237 | (21, 48, 68) | no |
| A_s10 | 2, 8, 13, 21, 29 | 13 = 29 | 168, 172, 262, 394 | (43, 88, 114) | no |
| A_s15 | 1, 7, 9, 20, 26 | 20 = 26 | 112, 112, 131, 396 | (51, 67, 99) | no |
| A_s15 | 4, 11, 20, 25, 44 | 4 = 44 | 197, 197, 258, 378 | (10, 28, 51) | no |
| A_s16 | 4, 9, 29, 34, 99 | 4 = 34 | 265, 274, 386, 519 | (54, 72, 195) | no |
| A_s16 | 4, 13, 22, 24, 37 | 4 ≠ 24 | 87, 164, 210, 269 | (18, 37, 43) | yes |
| A_s16 | 7, 15, 26, 42, 77 | 26 = 42 | 209, 228, 340, 358 | (50, 54, 77) | yes |
| A_s16 | 8, 11, 15, 28, 30 | 15 = 28 | 163, 179, 295, 296 | (6, 73, 102) | no |
| A_s2 | 0, 13, 14, 24, 38 | 14 = 38 | 83, 83, 100, 295 | (38, 46, 111) | yes |
| A_s2 | 1, 13, 24, 35, 72 | 13 = 72 | 231, 231, 231, 236 | (9, 29, 72) | yes |
| A_s2 | 9, 11, 33, 64, 81 | 64 = 81 | 290, 388, 439, 499 | (9, 47, 122) | yes |
| A_s2 | 12, 33, 37, 39, 45 | 37 ≠ 39 | 151, 268, 478, 502 | (31, 48, 139) | no |
| A_s6 | 0, 6, 8, 10, 12 | 10 ≠ 12 | 18, 40, 40, 230 | (28, 76, 83) | no |
| A_s6 | 1, 2, 12, 54, 93 | 54 = 93 | 282, 306, 318, 375 | (23, 28, 46) | no |
| A_s6 | 1, 3, 13, 17, 43 | 1 ≠ 43 | 154, 158, 271, 313 | (24, 67, 85) | no |
| A_s6 | 1, 4, 5, 17, 43 | 1 ≠ 43 | 154, 271, 313, 374 | (3, 4, 11) | yes |
| A_s6 | 1, 8, 13, 14, 46 | 1 = 46 | 123, 145, 173, 194 | (16, 36, 52) | no |
| A_s6 | 3, 6, 9, 13, 18 | 6 = 18 | 51, 51, 105, 150 | (18, 36, 45) | yes |
| A_s8 | 0, 12, 15, 22, 23 | 0 ≠ 23 | 88, 134, 168, 301 | (8, 50, 54) | no |
| A_s8 | 0, 29, 42, 53, 57 | 29 = 42 | 211, 321, 328, 437 | (30, 50, 76) | no |
| A_s8 | 5, 23, 25, 29, 34 | 29 = 34 | 100, 159, 159, 401 | (30, 76, 92) | no |
| A_s8 | 30, 38, 46, 73, 81 | 30 = 38 | 311, 311, 328, 437 | (30, 50, 76) | yes |
| W_s1 | 1, 5, 7, 10, 11 | 1 = 5 | 16, 23, 51, 479 | (8, 34, 167) | no |
| W_s7 | 0, 3, 15, 21, 22 | 0 = 3 | 76, 159, 431, 484 | (31, 35, 86) | no |
| W_s7 | 8, 22, 25, 30, 49 | 22 = 49 | 158, 158, 265, 363 | (33, 59, 63) | no |
| W_s9 | 2, 8, 13, 15, 29 | 13 = 15 | 48, 115, 139, 180 | (8, 15, 73) | yes |

**The full count (`check2_census.py`, `check6_facts.py`).** A five-name set with every part free and a parity forced under its pin is always a width-3 parity at a pin of least width 3. A forced name or a tied pair inside it would constrain a four-name part. So enumerating every such parity with every choice of one name per tied class counts all of them exactly, and no parity was skipped.
- **Sets.** 219 distinct sets have every part free: 212 under law A and 7 under the walk law. All 33 recorded sets are among them.
- **Rechecked.** All 219 were rechecked by direct SAT on their parts. Each misses 8 words, has every part free, forces the parity under its pin, is not implied by its parts, and reads as a check with groups 1, 1, 1, 2 and weight 4. 129 are under a = b and 90 under a ≠ b. None was made by one write, and the completing knot holds a name of the set in 70.
- **Facts.** Grouped by pin and by parity modulo W, the 219 sets are 56 distinct pinned parities on 45 pins: 52 under law A and 4 under the walk law. In 37 of the 56, every choice of names is free. One parity (A_s6, 10 ≠ 12) has 84 choices.
- **By history.** A_s0 has 13 facts, A_s2 10, A_s6 8, A_s8 8, A_s15 5, A_s10 4, A_s16 4 and A_s9 0. Under the walk law, W_s7 has 2, W_s1 1, W_s9 1 and the rest 0.
- **Why the grading saw 33.** The frozen grading reached 33 of the 56 parities, one set each. Of the other 23, 12 have a first choice whose parts are not all free. The remaining 11 lie beyond the four parities graded per pin; for example, A_s15 with 2 = 11 has 20 choices, all free.

## 2. The forced space under a pin (`check2_census.py`, `census/`)

The brief asked for at least 30 pins. The pooled method took about 3 ms a pin, so I recomputed all 158,400.
- **Positive pins.** All 2,610 positive pins match their stored row on every field compared, including the full width distribution.
- **Zero pins.** All 155,790 pins with no stored row read extra 0.
- **Coverage.** The pins cover extra 1 (1,923 pins), extra 2 (366), every value up to 12, and 16. They cover every least width from 3 to 10.
- **Least sets.** Every stored least set lies in V and has the stored width.
- **Forced names.** Under a = b they are exactly a, b and the thirds of the knots on (a, b); under a ≠ b they are a and b. This holds on all pins.
- **The control stage.** Under 0 = 1 the forced names are 0 to 4, extra is 1, least width 3, and T = {5, 6, 7}. The set {0, 1, 5, 6, 7} misses 14 words, has a constrained part and is implied by its parts. The negative control reads 0. Under 0 ≠ 1, extra is 0.

**A latent defect in `analyse()` (`check5_reduce.py`).** `analyse()` groups names by `reduce(1 << i, basis)`. That reduction acts on the leading bit only, against a basis that is not kept fully reduced, so tied names can land in different groups. On V = span{e0, e2 + e3} it splits names 2 and 3 and reports extra 1 where the truth is 0. It never acted in this census. A split always produces a width-2 quotient vector, and no least width of 2 appears. My canonical recomputation also matches every row.

## 3. The tallies (`check3_tallies.py`, `check7_negctrl.py`)

Every number in the finding's table matches both the stored outputs and my census:

| | Law A | Walk law |
|---|---:|---:|
| Positive pins | 1,738 | 872 |
| a = b / a ≠ b | 980 / 758 | 516 / 356 |
| Extra 1 / 2 / 3 or more | 1,147 / 287 / 304 | 776 / 79 / 17 |
| Least width 3 / 4 / 5 or more | 788 / 775 / 175 | 491 / 338 / 43 |
| Distinct graded sets | 2,294 | 900 |
| Implied by their parts | 1,963 | 853 |
| Not implied by their parts | 331 | 47 |
| Every part free | 29 | 4 |

These also match:
- the largest extra (16 under law A, 5 under the walk law);
- the least-width ranges (3 to 10 under law A, 3 to 8 under the walk law);
- 1,113 pins of least width 4;
- 1,496 against 1,114 pins under a = b and a ≠ b;
- zero forced-name mismatches;
- the negative control, which I recomputed independently: 2,610 of 2,610 read 0;
- 23.7 core-hours.

`grade()` is sound: I regraded all 3,354 entries and agree on every one. The wrong figures are the not-implied count (378, not 33) and the scope of "almost all". The finding also omits that the set counts depend on the grading's choices (fixes 2, 3 and 6).

## 4. The kinds study's parity check

The kinds study's four checks come in two forms:
- **The five-name form.** My own implementation of `structure()` reads all 219 sets as kind "check", with groups 1, 1, 1, 2, check weight 4, and missed words forming an affine set of dimension 3. This is the same reading as one of the kinds study's four checks, open 94 seed 11 (`research/KINDS-UP-20261208-001/recount_checks.json`).
- **The six-name form.** The kinds study's other three checks (closed 94 seed 15, open 94 seed 10, law A seed 9 at name 300) are six-name sets with groups 1, 1, 2, 2. A single pin cannot show this form by itself, since fixing one of its pairs leaves a disjunction rather than a forced parity.

The overclaims are fixes 1, 4, 5 and 6. In the predictions table, every outcome is scored correctly except two: "every set implied" fails on 378 sets, and "a set with every part free" holds with 56 parities or 219 sets. The control's faithfulness was not checked.

## Files

All in `research/PINNED-PARITY-20261209-001/referee-R1/`:
- **Core code:** `rcore.py`.
- **The 33 recorded sets:** `check1_sets.py`, with `check1_sets.json` and `.log`.
- **All 219 sets, with births:** `check1_sets_all.json` and `.log`.
- **The full census:** `check2_census.py`, with `census/census_A.json`, `census/census_W.json` and their logs.
- **The tallies:** `check3_tallies.py`, with `check3_tallies.json`.
- **The `analyse()` defect:** `check5_reduce.py`, with `check5_reduce.log`.
- **The 56 facts:** `check6_facts.py`, with `check6_facts.json` and `.log`.
- **The negative control:** `check7_negctrl.py`, with `check7_negctrl.json` and `.log`.
- **The knotlab check:** `check8_knotlab.sh`, with `check8_knotlab.log`.
