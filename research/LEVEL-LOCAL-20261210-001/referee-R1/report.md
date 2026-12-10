# Referee report R1: LEVEL-LOCAL-20261210-001

**Verdict: refuted as headlined; the computed numbers are confirmed.** My own readers reproduce every quantity I rebuilt exactly. Two of the headline's three readings fail under the controls below:
- "gains shrink mainly because the set fills up";
- "the hidden information sits in the knots within one step and on the first names".

The third reading, that steps apart take too few values here to read locality by, stands with a wording fix. A replacement headline I would confirm is under Required fixes.

All counts are under these growers at 9/10, with bits in support and equal weight on a set's words, as in the study.

## What I rebuilt, and how

My scripts and outputs are in `referee-R1/`. None imports `levels.py`, `locality.py`, `analyze_ll.py` or the emergent-rate study's `windows.py`.

- **Word reader** (`rr.py`):
  - It first removes every knot that holds a name outside the set which no other knot holds. This leaves the set's words unchanged.
  - It then branches on the set's 16 names, one SAT call per branch that leaves the last witness.
  - It uses Glucose 4, not the authors' CaDiCaL with blocking clauses.
  - One count, A_0 with names 10–19's knots deleted, is 65,532 words both by my reader and by CaDiCaL with blocking clauses.
- **Stopping writes** (`a2_forward.py`): a forward pass, not bisection.
  - Every word gets a full witness state, and the knots are added in birth order.
  - A fresh birth extends every witness by setting the new name so its knot holds. This shows the newborn lemma by construction.
  - At an old write, a witness that ties the write's three names is first repaired by flipping one of those names outside the set. Failing that, a SAT call under the word's literals decides.

Every run was capped at 8 GB, ran under 20 minutes, and used at most two processes.

## Numbered findings

**1. Every count reproduces exactly.**

- **A1:**
  - All 416 word counts on the 32 law-A histories match: the sets from 75, 100, 150 and 300 at 150, 300, 600 and 1,200 names, against `out/a1_A_*.json` and the emergent-rate study's `win_A_*.json`. Births per size match too.
  - From my grid, the within-doubling correlations reproduce: median −1.0 and −0.8, negative on 29 of 32 at each doubling.
  - So do the stage ratio (13 histories, median 0.902, interval 0.791–1.075) and the matched-age medians.
  - Pairs see nothing in any of the 948 stored windows, so "total" equals the bits hidden from pairs.
- **A2:**
  - Every old write matched the stored record: birth, half, whether it holds a set name, oldest name, steps apart from the set, and words stopped.
  - That is 14,168 old writes in 11 runs:
    - names 100–115 on 6 law-A histories (A_0, A_10, A_15, A_7000003, A_7000017, A_8);
    - names 150–165 on 3 (A_0, A_10, A_7000017);
    - names 100–115 on 2 walk-law histories (W_8000000, W_8000003).
  - The words alive at the middle and last reads equal fresh enumerations.
  - All 1,512 counts of words stopped are even.
  - The per-write bits add exactly to each gain, on all 32 law-A histories from the stored records.
  - My tally of the stored records reproduces `analysis.json`'s A2 block: 488.5 and 970.2 old writes, 81.12 and 85.78 stopping writes, 0.01367 and 0.00793 bits per stopping write, top five 39% and 35%.
- **B:**
  - On A_0, A_10, A_7000017, W_8000000 and W_8000003 at 1,200 names (names 100–115), my values equal the stored ones for:
    - the steps-apart profile;
    - the most steps to any name (3, 3, 3, 4, 4);
    - the bits kept within each number of steps;
    - the bits kept without the first names' knots.
  - My random deletions, with my own seeds, fall in the same range as the stored ones.
- **B1:**
  - The summed steps apart of all 711 relations' member sets on those five histories equal the stored values.
  - With my own draws, the band-matched shares on the three law-A histories are 0.60/0.58, 0.56/0.60 and 0.51/0.56 at 600/1,200 names. The stored values are 0.60/0.60, 0.58/0.63 and 0.49/0.55.

**2. A1: "mainly because the set fills up" is not supported. The stage's share can be resolved, and it is at least as large as the filling's.**

*a. The frozen stage estimator covers a selected minority of histories.* It divides names 100–115's last gain by the previous doubling's gain at the same starting bits, read between that doubling's sets. That reading exists on only 13 of 32 law-A histories. All 19 others drop out for one reason: names 100–115 at 600 names already hide more than every set at 300. So the interval (0.79–1.08) comes from histories where that set filled slowly, and its width shows the test's low power, not the absence of an effect.

*b. The instrument's own matched design resolves the stage's share.* The instrument says A2b's set (names 150–165, read from 600 names) "holds about as many bits at 600 as the first at 300, so it separates stage from starting bits". The finding never makes that comparison. On the grid (law A, median starting-bit difference −0.06), against names 100–115's gain over 300→600:

| Comparison | Histories | Median ratio | 95% bootstrap interval | Below 1 on |
|---|---:|---:|---|---:|
| Names 150–165's gain over 600→1,200 | 32 | 0.80 | 0.70–0.88 | 25 |
| Same, only where names 150–165 start no higher (filling then favours them) | 17 | 0.86 | – | – |
| Names 300–315 over 600→1,200, against names 100–115 over 150→300 (both start near 0.45 bits, two doublings apart) | 32 | 0.41 (0.64 per doubling) | – | 30 |

*c. One model over all 288 cells* (gain against starting bits and the doubling, with a constant per history):
- The gain falls 0.17 bits per bit already hidden and 0.40 bits per doubling.
- Leaving out any one set, the doubling's term stays between −0.29 and −0.49.
- On the log of the gain, the factors are ×0.88 per bit and ×0.68 per doubling.
- Using only cells with at least 1 starting bit, they are ×0.79 per bit and ×0.78 per doubling; with at least 2, ×0.76 and ×0.78.
- Names 100–115's own last shrink (median ratio 0.64) splits as about ×0.68 from the stage and ×0.87 from its starting bits.
- The advisor's own split on A_0 before the freeze was also comparable: ×0.88 from the stage and ×0.82 from starting bits.

*d. The within-doubling correlation cannot tell starting bits from age.*
- Within one doubling, the sets' starting bits rank in the same order as their ages on 25 and 22 of the 32 law-A histories.
- On the 18 pairs where the two orders disagree, the gain follows starting bits on 9 and age on 9.
- So "a set that already hides more gains less" is a fair description, but "fills up" is only one reading of it.
- The sets hold under 5 of at most 15 bits (law-A medians), so "filling up" also suggests a ceiling the data do not show.

*e. The matched-age comparison is not neutral either.* At equal ratios of age, later sets start with fewer bits (2.03, 1.42, 0.43) yet gain less (1.51, 1.31, 1.02). Within a stage the lowest-bit set gains most, so this comparison points to a stage effect. The finding calls it mixed and sets it aside.

*f. Other rules.*
- **Walk law:** by the frozen rule, the filling verdict does not fire (negative on only 9 and 8 of 16). On its stored grid my model gives −0.04 bits per bit and −0.28 per doubling, and its A2b pair gives 0.79 (0.54–0.97). For the walk law the data point to the stage, against the headline.
- **Arm D:** the finding reports 11 of 12 negative at the last doubling. It omits that at 300→600 only 5 of 12 were negative (median +0.5). Its A2b pair is 0.48 (0.38–0.89).

For law A, the frozen rule licenses two things: "a set's own filling slows it too" (29 of 32, at least two thirds), and "the interpolation test does not resolve the stage's share". "Mainly" goes beyond both. The sentence "Whether a larger stage also hides less per doubling is not separated at these sizes" is contradicted by (b) and (c), though those were not frozen.

**3. A2's own numbers stand, but the finding leaves out A2's steps-apart tally, which bears directly on Part B.**

Law A, names 100–115, all 32 stored histories (they match mine exactly on 6). Each cell gives the share of old writes / of stopping writes / of bits:

| Steps from the set, just before the write | 0 | 1 | 2 |
|---|---:|---:|---:|
| 300→600 | 9.1% / 17.6% / 36% | 64% / 64% / 52% | 27% / 18% / 12% |
| 600→1,200 | 5.6% / 10.5% / 20% | 57% / 59% / 57% | 38% / 30% / 23% |

- For names 150–165 (A2b), writes two steps away carry 25% and 29% of the bits.
- By bits, writes on the set are enriched about 3.6- to 4-fold. Writes one step away carry about their share. Writes two steps away are depleted (0.4- to 0.6-fold) but still carry a fifth to a quarter of a late doubling's gain.
- That is weak locality, in line with B1's "only slightly closer", not "the hidden information sits within one step".

Smaller points:
- "Carry about a third of the bits" is 36% in the first doubling and 20% in the second.
- "Rare (1.2% and 0.3%)" are shares of the stopping writes, pooled over histories. That weighting should be named.

**4. B: the study's random deletion is not a fair control. Most of the gap between near and random knots is explained without steps apart.** The brief's suspicion is right, and it is not the only confound:
- A uniform random deletion removes about 23% of the set's own knots and of the first ten names' knots. The deletion by steps never removes either.
- The knots more than one step away are mostly the youngest: 68–80% of them lie in the later half of the birth order on all five histories.

Share of names 100–115's bits kept at 1,200 names (mean of 4 draws), for deletions of as many knots as lie more than one step away:

| Deletion | A_0 | A_10 | A_7000017 | W_8000000 | W_8000003 |
|---|---:|---:|---:|---:|---:|
| The knots more than one step away (the study) | 0.75 | 0.73 | 0.92 | 0.74 | 0.87 |
| Random, uniform (the study's control) | 0.15 | 0.05 | 0.31 | 0.18 | 0.24 |
| Random, sparing the set's own knots | 0.26 | 0.17 | 0.50 | 0.41 | 0.54 |
| Random, sparing the set's own knots and names below 10 | 0.40 | 0.16 | 0.57 | 0.44 | 0.65 |
| Random, as many from each tenth of the birth order | 0.58 | 0.51 | 0.83 | 0.57 | 0.78 |
| Random, birth-matched and sparing the set's own knots and names below 10 | 0.67 | 0.62 | 0.88 | 0.70 | 0.85 |

- Against the last control, the deletion by steps keeps only 0.02–0.12 more of the bits. That is positive on all five histories, so a small locality in steps apart beyond age survives.
- The gap the finding reads (0.79 against 0.12 in law-A medians) is mostly the control's design.
- Deleting the far knots costs a fifth of the bits or less: law-A medians keep 79% and 85% at 1,200 and 600 names. That agrees with finding 3.
- Under the standing rule on scaffolds, the claim changed materially under another choice of the "random deletions as the control" scaffold. As worded, it is about that scaffold, not the model.

**5. B: the first ten names are not special. Old names with many knots matter as a group.** The study deletes every knot on a name below 10. I deleted the knots on each block of ten consecutive names from 0 to 99 (`groups.py`), and the knots of the ten names with the most knots outside names 0–9 and the set.

Bits of names 100–115 kept at 1,200 names (knots deleted in brackets):

| Deletion | A_0 | A_10 | A_7000017 | W_8000000 | W_8000003 |
|---|---|---|---|---|---|
| Names 0–9 (the study) | 0.14 (355) | 0.31 (417) | 0.00 (407) | 0.25 (573) | 0.04 (577) |
| Names 0–9, sparing knots on a set name | 0.15 | 0.31 | 0.01 | 0.29 | 0.34 |
| As many random knots (the study's control) | 0.46 | 0.27 | 0.50 | 0.32 | 0.41 |
| Names 10–19 | 0.00 (548; 355 of them at random: 0.035) | 0.05 (393) | 0.16 (417) | 0.13 (575) | 0.40 (533) |
| Names 20–29 | 0.24 (273) | 0.05 (367) | 0.14 (367) | 0.34 (442) | 0.34 (422) |
| The ten busiest other names | 0.00 (614) | 0.00 (585) | 0.00 (568) | 0.00 (706) | 0.14 (806) |

- On A_0, A_10 and W_8000000, names 10–19's knots take more of the bits than names 0–9's, at an equal or smaller count.
- On A_10, five other blocks of ten (10–19, 20–29, 30–39, 40–49, 60–69) are each more decisive than names 0–9.
- Deleting names 0–9's knots costs no more than as many random knots on A_10 (0.31 against 0.27), and only a little more on W_8000000 (0.25 against 0.32).
- On W_8000003, most of the first names' effect comes from the 33 knots of the set's own that also hold a first name: sparing them keeps 0.34, not 0.04.
- The data show a gradient over the oldest few dozen names, not something special about the first ten. This fits A2: writes holding a name below 10 are not enriched among the stopping writes.

**6. B: smaller points.**
- *The first 16 names.*
  - "Keep at least 99.7% of their bits" is the median (law A, 1,200 names); the least is 97.8%.
  - The study's random control also keeps 94–98% for this set (law-A medians at 1,200 and 600 names), so there is no contrast worth reading.
  - Losing their bits without the first names' knots follows because those knots are mostly the set's own 31. The finding says so, but this set should not be cited as support for "on the first names".
- *The stop rule (B).* Its condition was that every set lies within 3 steps of the whole stage, and it did not hold.
  - Names 100–115 reach 4 steps on 5 of 32 law-A histories and on 15 of 16 walk-law histories at 1,200 names.
  - The finding adopts the verdict anyway, with "3 or 4".
  - In substance this is fair: on my two walk-law histories only 6 and 3 of 1,200 names lie 4 steps away, and about two thirds of all names lie exactly 2 steps away. But the departure from the frozen condition should be said.
- *Walk-law B1.* It rests on 1–6 relations per history at 600 names (11 histories) and 1–23 at 1,200. Its 0.66–0.77 is weakly based.
- *B1's "degree-matched".* The text says "about as many knots" and "knots per name", but `locality.py` matches the number of co-knotted names. Matching on knots instead gives 0.47–0.57 on the three law-A histories, close to the code's match (0.48–0.58). The text should say what the code does.

**7. Prediction scoring.**
- **B, band-matched farther, 0.60–0.80 at both sizes.** At 1,200 names the median is 0.5987, below the range; it was scored as held after rounding. Score it missed at 1,200 and held at 600 (0.602), or say "at the boundary".
- **A2, words stopped (3,500–7,000 and 1,200–2,600).** The finding calls this "not tallied", but it follows from the stored files: law-A per-history medians are 5,589 and 1,581. Both are held. Score them.
- **The stage ratio (0.75–0.95), held at 0.90.** This rests on the 13 selected histories of 2a. Say so beside the score.
- All the other scores I checked reproduce:
  - the matched gains and their ratios;
  - the walk-law and arm-D ratios;
  - 29 of 32;
  - A2's shares and enrichments;
  - the most-steps counts;
  - least steps equal to "every knot kept" on 20 of 32;
  - the knots and bits kept within one step.

**8. The deviation is consistent with the record.**
- The job order (a1, a2, a2b, b per history, law A first) means no arm-D or tree-start Part B result existed when the run was cut at 45 of 288 jobs. The cut was for time, not results.
- The timing estimate for Part B missed because the random-deletion controls were added after the timing. The deviation says so.
- The finding correctly calls the arms not run "not a negative".

**9. Wording.**
- **The title's "too short to be a distance".** It leaves "distance" unqualified, against the standing rule. Say "steps apart take only three or four values here, too few to read locality by".
- **"Radius" and "eccentricity".** They appear in the scoring list without a gloss. Use "within r steps" and "the most steps from the set to any name", giving the literature's word once at most.
- **"Fills up".** It suggests a ceiling (2d).
- **"Rare".** It needs its weighting (3).
- **"Knots per name".** It should be "co-knotted names" (6).
- **"Bond distance".** It remains in the frozen instrument and the code comments. This is already logged in `docs/CORRECTIONS.md` (2026-12-10), and the finding uses "steps apart" correctly.
- I found no words from a two- or three-dimensional space for the program's objects in the finding.

## Required fixes

1. **Part A's headline and verdict.** Replace "mainly because it fills up". For example: "Within a stage, a set that already hides more gains less (law A on 29 of 32 histories; arm D at the last doubling; not the walk law). At equal starting bits the larger stage gains less too: in the instrument's matched pair, names 150–165 gain 0.80 of names 100–115's previous-doubling gain (0.70–0.88, all 32 law-A histories). The two effects are of comparable size. The frozen interpolation test, readable on 13 of 32 histories, did not resolve the stage's share."
   - Mark the matched pair and the model as readings made after the freeze.
   - Say that within a stage, starting bits and age go together (2d).
2. **The stage ratio and arm D.** Report that 19 of 32 histories are excluded from the stage ratio by construction. Report arm D's 300→600 correlation (5 of 12 negative, median +0.5).
3. **Part B's headline and closing paragraph.** For example: "Deleting the knots more than one step from names 100–115 costs about a fifth of their bits, and as many random knots cost most of them. But the far knots are mostly the youngest. As many random knots of the same ages, sparing the set's own knots and the first ten names', cost only a little more (0.62–0.88 kept, against 0.73–0.92, on five histories). The set's bits depend heavily on the knots of the oldest, busiest names as a group, not on the first ten in particular."
   - Drop "That is locality in what the knots carry".
4. **A2's steps-apart tally.** Report it (3), including that writes two steps away carry a fifth to a quarter of a late doubling's bits.
5. **"At least 99.7%".** Change it to a median with its least value, and add that the first 16's random control keeps 94–98%.
6. **The frozen stop rule (B).** Say its condition did not hold (some sets reach 4 steps), and give the share of names 4 steps away.
7. **Scoring.** Rescore band-matched at 1,200 names. Score the words-stopped cell. Note the 13-history basis of the stage ratio.
8. **Walk-law B1.** Say how few relations it rests on.
9. **Wording**, as in finding 9. Also write 36% and 20% instead of "about a third", and describe B1's degree match as co-knotted names.
10. **Scaffolds.** Record that the deletion control was tested under other choices, and that the claim changed. The other choices were matching on birth order, sparing the set's own and the first names' knots, and deleting other blocks of ten names.

## What I could not check

- **Part B for arm D and the tree start.** The study did not run them, and neither did I.
- **The scope of my Part B controls and block deletions.** They cover only 1,200 names, names 100–115, five histories and 4 draws per random control. They are not at 600 names and not for the first 16. Their medians are indicative, not intervals.
- **A1 for the walk law and arm D (2f).** Those numbers come from the authors' stored grid. My exact recount covered law A only, all 32 histories.
- **A2 for arm D and the tree start.** I rebuilt A2 on 11 runs (6 + 3 law-A, 2 walk-law). For arm D and the tree start I checked only that the stored per-write bits add to the gains.
- **B1 beyond five histories.** I rebuilt it on 5 histories only.
- **The inputs.** I took the late-kinds relation reads (`read_big_*.json`) and the stored histories, including the growers, as given.
- **My own models.** The linear and log models are my readings, with a constant per history. They are not frozen tests.
- **A finer control for the remaining locality.** The residual of 0.02–0.12 is measured against the birth-matched, sparing control. I did not test a control that matches age, busy-name membership and whether a knot survives the removal of knots holding a name no other knot holds, all at once.
