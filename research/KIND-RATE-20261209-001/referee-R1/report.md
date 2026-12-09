# Referee report R1: KIND-RATE-20261209-001

The harness refused the referee's write of this file, so the thread saved this report from its reply. The referee's scripts and outputs are in this folder.

**Verdict: confirmed with fixes.** Every number in `analysis.json` and `finding.md` reproduces. My own reader uses a different solver and sampler, and grades each candidate five-name set against all 40 (class, pin) patterns. It agrees with the stored rows set for set, with class and pin, on 98 regrown histories: 392 reads and 519 listed sets, with no set found by only one reader. The other checks also agree:
- Regrowing all 720 seeds gives the same stalls, births and read stages.
- The known answer holds with my reader: 219 of 219 native sets at read 200, with the same class and pin, plus exactly the 12 extra sets, all pinned on a name of 100 or more.
- My re-read of all 219 native sets at names 400 and 600 matches the study's.
- The intervals, Fisher's test, the class tallies and the scoring of the predictions are right.

The fixes concern one gap in the reader and several sentences that claim more than the study shows. The gap means the reader is not exact by construction, although it lost no set where I checked.

## Fixes

1. **The reader is not exact by construction: a set that fails under one pin is never graded under its own pin.**
   - In `rate_by_size.py` (lines 90–92 and 100–103), `found` and `other` are keyed by the five names alone.
   - Suppose a five-name set is first a candidate under a pin that is not its own. It is graded only in that pin's two orders, fails, and goes into `other`. When the loop later reaches the set's own pin, the set is skipped.
   - My `patterns.py` shows that on the 24 words of a kind set, no other pin and relation has a constant parity. So this needs a sampling coincidence: every sampled state with that relation falls on one side of a parity that is not forced.
   - It does happen. At law-A seed 7,000,300, read 150, my reader logged the set {16, 18, 24, 38, 101} (eq_same, pin (38, 101)) as a candidate under the earlier pin (18, 24), with 18 ≠ 24, on 81 sampled states. A reader with the study's skip rule and my pool would have lost that set.
   - The study's own read of that history does list the set, so no count changes on the 98 histories I checked.
   - The direct reads cannot catch such a miss if it happens at every read of a history, because they only re-read sets that some read listed.
   - The fix: either qualify "exact" (for example, "exact except for one skip rule; an independent reader found it lost no set on 98 histories and on the 16 stored histories at read 200"), or, in any rerun, grade a failed set against all 40 patterns or key `other` by (set, pin).

2. **"Every set found anywhere is read directly at every size, and no read missed a set that held the kind" (finding, "The reads") overstates what the direct reads show.** They show that no set listed at one read of a history was missed at another read of the same history. They say nothing about a set that no read listed. The claim is supported by the direct reads, the 219-set known answer and the referee's independent reads taken together, and the finding should say that.

3. **The scoring row "A set missed through a pin with too few sampled states: did not occur (no direct read found a missed set)" gives the wrong reason.** The right reason is that after the top-up, no (pair, relation) had fewer than 16 sampled states. The least count (`least_rows`) was 16 under law A and 19 under the walk law. So no pin was skipped, and that route to a miss was closed. The direct reads could not have shown it (fix 2).

4. **"From none at 40 names" (finding, "What this adds") should not read as a zero rate.** Before the freeze, timing history law-A seed 5,000,002 held 3 kind sets at 40 names (births 97). That seed is outside the frozen range, and my reader confirms the 3 sets at that read. The frozen sample's 0 of 202 is an upper bound of 1.8% (two-sided 95%), not a zero. Write "under 2% at 40 names" and mention the pre-freeze history.

5. **"A fact a run meets once a history has grown to some 70 to 150 names, under either law" overstates the walk law.** Under the walk law, 41 of 219 growing histories (19%, interval 14 to 25%) hold the kind at 150 names. "Most histories by 150 names" is true only of law A. Under the weighting of these growers, about one walk-law growing history in five holds it at 150 names.

6. **"Though by different causes than its least stage" is not shown here.** The finding's own "Not shown" section says the causes of the sampled sets were not read. The one result on causes is FIVE-LEAST's: none of 14 histories formed the kind through a least stage, at birth 60. My regrowth of the 202 growing law-A histories gives a median of 26 names at birth 60 (range 16 to 34), which agrees with FIVE-LEAST's "about 25". That result therefore says nothing about the 70 to 150 names read here. Remove the clause or mark it as an open question.

7. **The two laws are compared at equal names, not at equal knots.** The walk law writes fewer knots per name. In the stored rows, the median births at 150 names are 360 under the walk law against 406.5 under law A, and at 100 names 234 against 272.5. So "later" for the walk law is measured in names, and part of the gap could come from fewer knots. The gap at 150 names (72% against 19%) is large enough that the conclusion probably stands, but one sentence on the measure is needed.

8. **Holding the kind is not monotone in size, and the finding does not say so.** For law A, `first_size_with_kind` sums to 147, but only 146 histories hold the kind at 150 names. Three law-A histories lose it between reads:
   - seed 7,000,156 holds it only at 100 names;
   - seeds 7,000,180 and 7,000,307 hold it at 70 names, not at 100, and again at 150.

   The "Endings" paragraph covers sets that end, not a history losing the kind entirely. Add a line.

9. **Minor points.**
   - `analysis.json` reports the upper median of sets per holding history. For the walk law at 70 names that is 2, where the true median is 1.5. The finding does not quote that cell.
   - The cost line "6.5 core-hours" is the rate jobs alone (23,353 s). The 16 control jobs and the re-read add a little more.

## What I checked

**1. The rates.**

I regrew 98 growing histories with the frozen growers, one law per process: `grow_chance.grow(seed, 650, 0.9)` and `grow_walk.grow(seed, 650, 0.9, 0.5)`. They were:
- 30 law-A and 30 walk-law seeds drawn at random from the growing seeds (`random.Random(20261209)`);
- 14 more law-A and 24 more walk-law seeds chosen among histories that hold the kind, so that the walk law's few sets are covered.

At each of 40, 70, 100 and 150 names, my reader (`ref_rate.py`) worked as follows:
- It samples 600 states with Glucose4 under random phases.
- For every pair and relation, it tops up to at least 24 states by solving under that relation. Where it finds none, it requires an UNSAT solve.
- It takes every triple whose exclusive-or with the pinned name a is constant on those states: first a 64-state hash, then a check on all the states.
- It grades each candidate five-name set once, from its own 32 words under Minisat22, against all 40 (class, pin) patterns. I wrote the patterns from the class rules, not from the study's code.

Results:
- Each of the 392 reads lists exactly the stored sets, with the same class and pin, neq orientation included (49 neq set-reads).
- The read stage is the same in births, names and knots.
- My direct reads give 24 words for every listed set at each read where it is listed.

Regrowing all 360 seeds per law (`check_growth.py`) reproduces:
- the 158 and 141 stalled histories, all stalled after 3 births (4 names);
- the 202 and 219 growing histories, all to 650 births;
- the stored read stage at every size for every seed.

The read stage is the right one. It is the longest prefix with at most N names, and every read has exactly N names. Names are born in order, so it is the same stage as "just before name N is born" (0-based) in `native.py` and `native_last.py`. It is the last stage with N names, as the instrument states.

**2. Exactness.**
- **The row guard.** It works as described. The least count after the top-up was 16 under law A and 19 under the walk law, so no (pair, relation) was skipped and no pair was ever forced equal or opposite.
- **Tied names.** These are handled: every name with the same normalized column is enumerated as a third name. The advisor's case shows up as one parity giving several sets. Walk-law seed 1's two ended sets, {1, 5, 7, 10, 11} eq_same and {1, 5, 10, 11, 42} eq_opp, are one parity: under 1 = 5, names 7 and 42 are forced opposite at reads 200 and 600 (`one_parity_ws1.py`).
- **Both neq orientations.** Both are tried, and the eq classes are symmetric in their pair (`patterns.py`).
- **No set carries two labels.** The 40 patterns are distinct.
- **The one gap** is the skip rule in fix 1.
- **The known answer.** My reader on all 16 stored histories at read 200 (`ref_control.py`) finds all 219 native sets with the census's class and pin. On every history it lists the same number of sets as the study's control, 231 in all. The 12 sets beyond the census all have a pin on a name of 100 or more: 3 on law-A seed 0, 8 on seed 2 and 1 on seed 8.

**3. The native re-read.** I re-read all 219 sets, not just 20, at names 200, 400 and 600 with my own solver and patterns (`ref_native.py`).

| Name | Law A (212 sets) still at 24 words | Walk law (7 sets) still at 24 words |
|---|---|---|
| 200 | 212 | 7 |
| 400 | 205 | 7 |
| 600 | 205 | 5 |

- At 200, every set also has the census's class and pin.
- Every set that ends has 22 words, and every count agrees with `native_last.json`.
- The finding describes the ended sets correctly: one on law-A seed 0, six on seed 16 that all contain {11, 15, 28}, and two on walk-law seed 1 that are one parity.

**4. Statistics and wording.** I recomputed everything from the stored rows with my own code (`ref_stats.py`).

- **Shares and intervals.** All shares reproduce, as do the Clopper–Pearson intervals. I computed them by bisection on binomial tails rather than from the beta form. For example, 33/202 gives 11.5% to 22.2% and 41/219 gives 13.8% to 24.5%.
- **Fisher's test.** The two-sided p at 150 names, computed in exact integers, is 1.6177 × 10⁻²⁹.
- **Class tallies.** The tallies by set, by history and by pin all reproduce.
  - Law A at 150 names: eq_same in 123 histories, eq_opp in 121 and neq in 44. neq is 120 of 1,259 sets (9.5%), and eq pins are 438 of 495 (88.5%).
  - Walk law at 150 names: 27, 20 and 11 histories.
- **Medians.** The medians quoted in the finding are true medians.
- **Endings.**
  - Under law A, 10 of 80 sets end between 70 and 100 names and 24 of 327 between 100 and 150. That is 34 of 407 (8.35%), and each of the 34 reads 22 words directly.
  - Under the walk law, none of 14 sets ends.
  - The new sets are 257 of 327 at 100 names and 956 of 1,259 at 150.
  - No set reads 24 words at a read where it is not listed, and no direct count rises along a history.
- **What can end.** The finding words this correctly. Allowed words only shrink as knots are added, so the pinned parity cannot end; only "exactly 24 words" can.
- **Scoring.** Every row of the predictions table is scored correctly. Two rows hold only just: law A at 70 names (16.3% against a floor of 16%) and the walk law at 150 (18.7% against 18%). "Under 2 sampled states" is rightly left undecided. The reason given for "a set missed through it" needs fix 3.
- **Frozen files.** They match `frozen.sha256`.

## What I could not check

- I did not run the study's reader or replay its random sampling. So I cannot say how often its pool met the coincidence in fix 1. I can only say that its output matched an independent exact reader on 98 histories and on the 16 at read 200.
- My reads cover 98 of the 421 growing histories: 44 of 202 under law A and 54 of 219 under the walk law. For the other 323, I checked the growth and the read stages, not the sets.
- The sampled-state counts before the top-up were not stored, so the prediction "some (pair, relation) has under 2 sampled states at 150 names" cannot be scored.
- I did not check whether the walk law's lower share holds at equal knots (fix 7), the rate past 150 names, or the causes of the sampled sets.

## My files

All are in this folder:
- **`patterns.py`**: builds the 40 (class, pin) patterns and checks that they are distinct, that no wrong pin has a constant parity, and that every part is free.
- **`ref_rate.py`**: the independent exact reader on regrown histories. The two random runs used it before I added the wrong-pin log, which does not change the reads. Its outputs:
  - `ref_A_random30.json` and `ref_walk_random30.json`: the 30 random seeds per law.
  - `ref_A_holding14.json` and `ref_walk_holding24.json`: the seeds chosen because they hold the kind.
  - `ref_A_timing5000002.json`: the pre-freeze history with the kind at 40 names.
  - `ref_A_diag7000300.json`: the wrong-pin coincidence in fix 1.
- **`compare.py`**: the history-by-history comparison with the stored rows.
- **`check_growth.py`**, with `growth_A.json` and `growth_walk.json`: all 720 seeds regrown.
- **`ref_control.py`**, with `ref_control_1.json` and `ref_control_2.json`: the known answer at read 200.
- **`ref_native.py`**, with `ref_native.json`: the re-read at 200, 400 and 600.
- **`ref_stats.py`**, with `ref_stats.json`: the tallies, intervals and tests.
- **`one_parity_ws1.py`**: the check that walk-law seed 1's two ended sets are one parity.
- Logs sit beside each output.

Every run was capped with `prlimit --as=8589934592`, used one core and took under 20 minutes. At most two ran at a time. I edited no other file, committed nothing, and removed my scratch directory and `__pycache__`.
