# Referee R1: STOCK-CLOSURE-20261209-001 (closed stages of the 219 native five-name parity sets)

**Verdict: confirmed with fixes.** Every computed number in the finding reproduces with my own code, on all 219 sets and both deletion orders. The closure step is right, and the closed stage is the advisor's closed cause.

One reading must be withdrawn: "Read through deletion-minimal closures, the native stock is far from a recurring pattern" is false.
- Each of the 219 facts lies inside an attachable pattern: its closed stage together with the history writes that bore its names and paid its pairs. That pattern has 21 to 89 names (median 59).
- By the refereed walk-law theorem, each such pattern recurs almost surely on histories that do not stall.

The attachability result also needs restating. No closed stage of the 219 is attachable on any entrance pair, for a simple reason: each one falls into 3 to 53 classes of knots that share no pair. So testing the bare closed stage says nothing about whether its fact recurs. If the authors keep the "far from a recurring pattern" reading, my verdict on that reading is refuted.

The scripts use my own code, plus the archived reader `growth.faithful` as a second reader. Every run was capped at 8 GiB and used one or two cores.

## 1. Recomputation (check 1)

**What I did.** `check1_recompute.py` and `rlib.py` cover all 219 sets, not only 15. They use my own stage loader, the Minisat 2.2 solver (the study used CaDiCaL), my own deletion and closure code, and my own exact reader. The stage is every write before the first one that holds a name of 200 or more. For each set and each order the script recomputes the deletion-minimal core and its closure, then checks that:
- the missed words on the full stage equal the file's eight;
- the closed stage misses exactly those eight words, and every four-name part is free;
- the closed stage is faithful by my reader and by the archived reader;
- the core is deletion-minimal: dropping any one of its knots lets a missed word back.

**Result.** Every check passes on all 438 closed stages.
- My closed stages equal the study's closed knot lists exactly, and its sizes and its choice of the smaller order all match.
- The analysis numbers reproduce:
  - 14, 50 and 86 names, and 17, 68 and 141 knots (smallest, median, largest);
  - 1 set at 14 names or fewer, 1 at 16 or fewer, and 16 at 30 or fewer;
  - the reversed order smaller on 217 sets;
  - median 50 names under law A (212 sets) and 21 under the walk law (7 sets).
- The 58 rows that the crashed frozen run printed to `run.log` match the rerun's rows exactly.

**Controls (`check1b_controls.py`).**
- All ten stages at name 200 are faithful by both readers. The closure lemma needs this premise.
- My reader agrees with the archived reader on 60 random subsets of those stages (50 faithful, 10 not).
- It also agrees on a closed stage with one implied knot removed: both readers call it unfaithful.

**Is the closure step right?** Yes. Here is the argument, by hand:
- P is faithful, so the only words P misses on a triple are the all-equal words on its written knots.
- A core C is a subset of P, so C has at least P's states. The only words C can miss on a triple are therefore the all-equal words on knots of P that lie inside C's names.
- Adding exactly those knots changes no state. The result keeps the same missed words on S, keeps every part free (it has at least P's states), and is faithful.

`closure.py` does exactly this.
- It tests 000 or 111 on each knot. That is the same test, because the laws are unchanged when every name flips.
- It skips knots with a name outside the core. This is safe, because such a name is unconstrained and cannot be forced.

In practice the step rarely acts. It adds knots for 4 of 219 sets in the order kept, and for 7 in either order. On the two such cores I read, the bare core was unfaithful, so the step matters when it acts.

**Is it the advisor's closed cause?** Yes. It is an instance of the advisor's lemma (a) in `docs/ADVISOR_HIVEMIND.md` (the PINNED-PARITY close): a set of knots that forces the fact, closed by adding every knot of the stage it implies. The lemma defines a closed cause, not a least one. "Least" is the study's own word for the smaller of two deletion-minimal closures.

## 2. Smaller closed stages (check 2)

The closure adds no names, so a closed stage has exactly its core's names. The fewest names of any closed stage therefore equals the least |N| such that P restricted to N still misses the eight words. P restricted to N means every knot of P inside N. That restricted stage is itself closed, and faithful by the lemma.

`check2_minimum.py` computes this least |N| exactly, by implicit hitting sets:
- When a candidate N lets a word back, it is grown to a maximal name set M on which the word is still allowed. Every good N must then hold a name outside M.
- An optimal hitting set (RC2 MaxSAT) that misses all eight words is a minimum.

The search finished on **all 219 sets**. Each optimum was re-read: the restricted stage misses exactly the eight words, has every part free, and is faithful by my reader. Reruns with other seeds agree on 7 of 7 sets (`check2b_reseed.py`).

| | Study (deletion-minimal, the better of 2 orders) | Exact least |
|---|---:|---:|
| Names: smallest / median / largest | 14 / 50 / 86 | 14 / 45 / 81 |
| Sets on 14 names or fewer / 16 or fewer / 30 or fewer | 1 / 1 / 16 | 1 / 1 / 20 |
| Median names, law A (212 sets) / walk law (7 sets) | 50 / 21 | 45 / 21 |

- **How far deletion-minimal is from the minimum.** The study is exact on 61 of 219 sets. The gap is a median of 3 names (6% of the study's size) and a mean of 4.6. The largest gap is 21 names, on set 57 (law A seed 2): 66 names against 45.
- **Better heuristics.**
  - Deleting whole names in 20 random orders reaches the exact least on 214 of 219 sets.
  - Deleting knots in 20 random orders beats the study's two orders on 76 sets.
- **The smallest set is exact.** For law A seed 10, {1, 10, 19, 25, 60}, 14 names is the exact least.
  - The exact least number of knots of a core, which I ran on the 16 smallest sets, is 17 for this set. So the study's 14-name, 17-knot stage is least on both counts.
  - The next smallest exact value is 19 names, on three walk-law sets: seed 1 {1, 5, 7, 10, 11}, and seed 7 {8, 22, 25, 30, 49} and {8, 22, 30, 49, 59}. The study had 21 and 24 names for the two seed-7 sets.
- **Least names and least knots are not always the same stage.** The restricted stage on the least names holds a median of 103 knots. On set 31 the least names are 19 (on 35 knots), while the least knots are 22 (on 20 names).

## 3. Attachability (check 3)

**My search.** `check3_attach.py` follows the definition in SELF-LAYER-LAW `proof.md`, part 2: (i) every prefix faithful, (ii) incidence, (iii) paid pairs with fresh or routed thirds. For each entrance pair it reports:
- whether (ii) holds;
- whether the stage can be written at all under (iii) alone. Greedy saturation decides this, since the set of writable knots only grows.
- whether the complete search over sets of written knots, with faithfulness included, finds an order.

For faithfulness I used an exact criterion rather than the archived reader. CL is faithful, so a subset Q is faithful exactly when Q forces no knot of CL inside its names that Q has not written. On 30 random subsets of each of 13 stages, this criterion agreed with both readers 390 times out of 390.

**Positive control (`check3e_positive_control.py`).** On the parity-attachment study's two 12-name full-class stages, my search finds exactly 32 and 30 attachable pairs. These are the study's pairs, and they are exactly the held pairs.

**On the sampled sets.**
- I tried every held pair on sets 7, 24 and 30 (37, 60 and 61 pairs), and the study's tried pairs on sets 16, 34, 0, 53 and 216.
- I also tried the five sets the study left undecided (58, 97, 110, 114 and 155), on the pairs it had reached.
- No pair attaches. On every pair but one, the closed stage cannot even be written under (iii). The exception (set 216, one pair) fails incidence.

**On all 219 closed stages and all held pairs (`check3d_growable.py`).**
- None can be written under (iii) from any held pair.
- An unheld pair cannot be an entrance pair at all, because the first write must hold it.
- Incidence holds on 99.4% of held pairs, and faithfulness never comes into play.

So "none of the tried pairs attaches" is right, and an exact, stronger statement holds: **no closed stage of the 219 is attachable on any entrance pair.** This also settles the five undecided sets.

**Why.** The reason is not the start knot. 86 of the 219 closed stages hold (0, 1, 2), and a pattern can begin with it on one of its pairs.

The reason is a certificate of two lines (`check3g_components.py`). Join two knots when they share a pair of names. Under (iii), every write after the first pays either the entrance pair or a pair held by an earlier write, and every knot holding the entrance pair shares that pair. So the knots of an attachable stage form a single class.
- Every one of the 219 closed stages falls into **3 to 53 classes**.
- The 16 full-class stages each form one class.

The deletion keeps only the knots that hold the fact. The writes that bore the stage's names and joined its parts through held pairs are elsewhere in the history.
- On the smallest set, the four knots on the pinned pair (1, 10) share no pair with the other 13 knots.
- Name 1 can be born only by one of those four knots, and only if that knot's other pair is the entrance pair.

So the bare closed stage is the wrong object for the recurrence question.

**Attachable patterns that hold each fact (`check3c_ancestral.py`, `check3c_tally.py`).** I started from the closed stage and repeatedly added two kinds of history writes until nothing changed:
- the write that bore each name, and the first write holding each paid pair (from the history's recorded payers);
- every write of P that a prefix forces.

Written in the history's order, this pattern is attachable on an entrance pair inside the start knot, for **all 219 sets**.
- **Checked.**
  - Every prefix is faithful by my reader, and by the archived reader on 5 sets.
  - Incidence has no violations.
  - Every write pays a held pair, with one fresh name or a routed old third.
  - The eight words are missed with every part free.
- **Sizes.** 21 to 89 names (median 59: law A 59, walk law 25) and 36 to 208 writes (median 120).
  - The smallest is walk seed 1's {1, 5, 7, 10, 11}: 36 writes on 21 names.
  - The smallest closed stage's set takes 45 writes on 27 names.
- **The whole history prefix.** The prefix up to the completing write is also attachable for all 219 (`check3b_history_prefix.py`, 12 prefixes read per set).

**Planted control (`check3f_plant.py`).** I planted three of these patterns (sets 29, 7 and 216) on walk-law exteriors (seeds 1, 3 and 4, at name 150), using the self-layering launch.
- The launch was admitted 9 times out of 9.
- All 360 pattern writes were admitted by the archived reader on the whole stage.
- On the whole stage, the image of S misses exactly the eight words with every part free, 9 times out of 9.

This matches the argument by hand. The copy meets the exterior at y and z only, and a faithful exterior allows every value of that pair. So the whole stage restricted to the copy's names has exactly the copy's states.

**Consequence.** By the refereed theorem, on a walk-law history that does not stall, each of these patterns is written infinitely often almost surely. So the five-name fact of every one of the 219 sets recurs almost surely under the walk law. The rate is not computed and is surely very small. The full-class stages recur in the same sense; they are not the only parity facts that do.

## 4. Overclaims, the deviation, the prediction

- **"Far from a recurring pattern" and "not near" the full-class stages.** The first is refuted (section 3). The second is not measured; the finding itself lists "the least knots that would make a set a full class" under Not shown.
- **"Which shows how far deletion-minimal is from minimum."** The 217 of 219 shows that the result depends on the order, not how far it is from the minimum. The distance is now known: a median of 3 names, and at most 21.
- **"Only one set has a closed stage as small as the 12-name full-class stage's size range."** 14 names is outside the full-class stages' 12 to 13 names. It is inside their knot counts, though: 17 knots against 20 to 25.
- **"Need."** In the title and the law comparison, "need" reads as a lower bound, but the numbers are deletion-minimal upper bounds. The exact needs are a median of 45 names (law A 45, walk law 21). The walk-law figure rests on 7 sets from 3 histories, with no test.
- **The deviation.** It is handled correctly and recorded.
  - The rerun ran the same functions, and its first 58 rows equal the crashed run's printed rows.
  - The deviation was committed at 21:59:02 and the first row was written 0.45 s later. This is consistent with "before the rerun" to within the clock's resolution.
  - The 10-minute and 8 GiB caps are new limits, and they are stated.
  - The five sets that failed are reported as not decided rather than as negatives, which is right. The certificate now decides them.
- **The prediction.** "A closed stage on 14 names or fewer for some set (0.45)" is correctly scored as holding, and the score is robust: set 7's exact least is 14, and no other set's exact least is below 19. The stop (16 names or fewer) is correctly not reached.

## Fixes

1. Withdraw "Read through deletion-minimal closures, the native stock is far from a recurring pattern" and "The parity facts that recur under the walk law are the full-class stages, which these sets are not near." Replace them with this:
   - Each of the 219 facts lies in an attachable pattern: its closed stage with its ancestry in the history (21 to 89 names, median 59).
   - By the refereed walk-law theorem, each such fact recurs almost surely on histories that do not stall.
   - The rate is not computed, and nearness to a full class is not measured.

   If this reading was already reported outside the session, log a correction with the verdict Block for that reading.
2. Restate attachability exactly: no closed stage of the 219 is attachable on any entrance pair, because each falls into 3 to 53 classes of knots that share no pair. Give the two-line certificate, and mark the five undecided sets as decided by it. Say plainly that the bare closed stage is not the object the recurrence theorem needs.
3. Change the title. Use the exact least (median 45 names; 14 to 81), or say "deletion-minimal" with 50. Replace "none of 25 sampled attaches on the pairs tried" with the exact statement from fix 2, or with the positive statement from fix 1.
4. Replace "which shows how far deletion-minimal is from minimum" with the measured gap: exact on 61 of 219, a median of 3 names, at most 21. Move "Minimum cores" out of Not shown, citing this report.
5. Correct "as small as the 12-name full-class stage's size range." Write instead: the only set on 16 names or fewer, whose 14 names and 17 knots are least on both counts.
6. In the law comparison, give exact medians (law A 45, walk law 21), and say the walk-law figure rests on 7 sets from 3 histories, with no test.
7. Reserve "least" for the exact minimum. Call the study's object "the deletion-minimal closed stage (the smaller of two orders)."
8. Add three items to Not shown:
   - the recurrence rate;
   - recurrence under law A, since the theorem covers the walk law only;
   - whether a copy's five-name fact keeps every part free after later writes. This is not checked, unlike the full class, whose permanence was argued.
9. Optionally, note that the closure adds knots for only 4 of 219 sets in the kept order, so the closed stage is nearly always the core itself.

## What I could not check

- **The recurrence theorem.** I checked conditions (i) to (iii) as the proof states them. I did not re-referee the theorem itself, its race bounds, or the law's offer chances.
- **The plants.** They check admission by the gate's reader and the fact on the whole stage, not the chance of the attempt.
- **Law A.** Nothing here shows recurrence under law A.
- **Least attachable patterns.** The ancestral patterns are upper bounds, not least ones.
- **Other reads.** The exact minima are over subsets of the stage at name 200, the study's read. I did not search for a closed cause that uses writes after name 200.
- **Least knots.** I found the exact least number of knots only for the 16 smallest sets. On some medium sets the search stalled inside a single hitting-set call, so I ran it only where it finishes.
- **Permanence.** I did not check whether the five-name fact of a planted or native copy keeps every part free after later writes.
- **The authors' search.** I did not run `attach.py` or reproduce its out-of-memory crash. I only showed that the pairs it crashed on are not attachable.
- **The start of the rerun.** I know the order of the deviation commit and the rerun's start only to the second.
