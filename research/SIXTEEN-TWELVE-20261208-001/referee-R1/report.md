# Referee R1: SIXTEEN-TWELVE-20261208-001 (16 words to 12 at one write)

The harness would not let me write `report.md`, so the full report is here and nowhere else. Every other output is in `research/SIXTEEN-TWELVE-20261208-001/referee-R1/`. I committed nothing, edited no other file, and stopped only my own wait loops.

**Verdict: confirmed with fixes.**

Every computed result reproduces with my own code except one, and that one changes two headline numbers by one. Part 2's census is not exact: `perwrite.py` at its frozen settings misses one set.
- **The missed set.** On one law 9/10 seed 16, the write (2, 26, 65) takes {2, 28, 54, 65} from 16 words to 12, class (0, 2), every three-name part free. That write is index 161 in `out/A_c0.9_s16.json`, or birth 162 counting births from one. The missing words are 0000, 0110, 1001 and 1111 in sorted order. The set is not in the authors' list.
- **Corrected totals.** The two-name census holds 771 sets, 389 of class (0, 2). The one law 9/10 arm holds 729 sets, 363 of class (0, 2).
- **What stands.** All other counts reproduce. So do the mechanism sentence, the claim that the form allows only (0, 2) and (1, 1), Part 1's 121 sets and 242 falls, the three one-knot sets and the controls.
- **What needs rewording.** The B394 section runs together the two one-write changes in B394's example and overreads the result. The correction entry misquotes the instrument.

## Fixes

1. **The Part 2 census is not exact. Correct 770 to 771 and 388 to 389.**
   - **Cause.** Lines 83–84 of `perwrite.py` drop every name that takes one value in all 192 samples of Q, without proving it forced. A pair tied by a forced exclusive-or is lost whenever one of its names stays constant across the samples. Sampling plus SAT verification makes the list sound, not complete.
   - **At the missed write.** Name 28 takes the value 1 in only 25 of 4,000 random-phase CaDiCaL samples of Q. So 192 samples miss that value about 30% of the time ((3975/4000)^192 ≈ 0.30).
   - **Black-box confirmation.** I ran `perwrite.py` as a black box on this history to 170 births. At the frozen settings (192 samples, seed 1) it misses the set; with 1,000 samples, or with seed 2, it finds it.
   - **Elsewhere.** On open 94 seed 13, 5 of 663 pair readings had a name that was not forced but stayed constant in all 192 samples. On one law 9/10 seed 0 to 400 births it was 10 of 738. None of those names was tied to another, so nothing was lost on those two stages.
   - **Text to correct:**
     - the headline (770, 388);
     - the 9/10 row of the Part 2 table (728 → 729, 362 → 363);
     - "Part 2 has 388", twice in the predictions table;
     - the B394 bullet ("388 times");
     - the correction entry ("770 sets … 388").
   - **The word "exact".** In the finding, replace "exact" and "candidates come from sampled states and each is verified by SAT" with a real basis for exactness: either prove each constant name forced with one SAT call, or cite this census. The instrument's "so the list is exact for this form" is frozen, so the finding should say it was wrong.
   - **A correction may be due.** The figures are already quoted in the uncommitted correction entry. If they have reached the owner, log a correction.
   - **Unchanged.** The rate at 9/10 is still about one in 11 old writes. The later-born count (628) and the first-change range (15 to 98) do not change.

2. **B394's example has two one-write changes; say which one each sentence means.** My truth table of the supplied example (`proof.md`, "Sharpness of the two-slot projection argument") finds exactly two four-name sets that go from 16 words to 12 at one write with parts free. Both are of class (0, 2):
   - (r, s, c, y) changes at the mark (z, w, m), a knot holding none of its names, through the supplied six-name relation.
   - The target (r, s, h, k) changes at the closing (h, k, y), a knot holding two of its names.

   Before the closing, the example implies "h = k and r = s force y = h". That is exactly the finding's mechanism sentence, with (a, b, t, c, d) = (h, k, y, r, s). So Part 2's form is the form of the example's closing step, not of its mark. Three statements need rewording:
   - **"In B394's example the change comes at a knot holding none of the set's names."** This is true only of (r, s, c, y). Name that set, and add that the target's own change is in Part 2's form.
   - **"A (0, 2) reading made at one write is that relation's lower half … 388 times in the two-name form."** This runs the two changes together. The lower relation's change sits at a knot holding none of the set's names, and that form is not found. What the law makes natively is the closing's form.
   - **"The lower half grows natively in one form."** This overreads. The native changes also differ from the example's closing in age:
     - In none of the 771 sets were both write names in the set born within five births before the write. In B394's example, h and k are born one and two births before the closing.
     - In 744 of the 771, the older of the two write names was born more than 100 births earlier, or is an original or start name.

   A (0, 2) table on four names was already native before this study: 28 of the 121 sampled sets, including the three named ones, though each was made over two knots. Suggested wording: "the law makes B394's (0, 2) table at one write natively, in the form of the example's closing step (a write holding two names of the set, after a five-name fact), almost always on long-present names; the form of the lower step, a (0, 2) change at a knot holding none of the set's names, is not found, and B394 in its own terms was not run."

3. **The correction entry misquotes the instrument.**
   - **The quote.** The entry quotes "a four-name reading could change from 16 allowed words to 12". The frozen instrument says "a four-name reading changed from 16 allowed words to 12". Quote it exactly.
   - **The last sentence.** It says "common" with no weighting and cites 770 and 388; correct it as in fixes 1 and 4.
   - **Where the instrument's sentence came from.** The entry could add that the earlier record's searches on two recorded marks found no qualifying change in the exclusive-attribution form (decision.md, "One reading").
   - I agree with its verdict, Not a block.

4. **Name a weighting for "often" (title) and "common" (correction).** Neither word names one. Per old write on the stored stages, the rate is about one in 11 at one law 9/10, one in 60 on open 94, one in 356 at one law 1/2 and one in 1,753 on closed 94.

5. **"A factor of 150" is about 160.** 1,753 against 8,095/729 = 11.1 gives 158 (157.6 with the authors' 728).

6. **Birth numbers.** The finding's "birth 173" and the instrument's "births 173 and 206" are zero-based indexes into the stored accepted list. Elsewhere the record counts births from one: the guard reads birth b as upper[b − 1], and the advisor's "142nd accepted knot (19, 20, 48)" is index 141. In that count, the write (49, 75, 114) is birth 174. State the convention.

7. **The Part 2 control was never run by the scripts.**
   - **The gap.** The instrument says the controls are "asserted in the scripts" and that Part 2 finds both seven-knot sets. Only `births.py` asserts its controls; `perwrite.py` has none, and no output in the study shows one run.
   - **My run.** I ran `perwrite.py` as a black box on the seven knots (start (0, 1, 2), then six births). It lists {0, 1, 3, 6} and {1, 3, 4, 6}, class (1, 1), at the seventh knot, and both of my censuses agree.
   - **The fix.** The claim is true. "The controls held" should say the Part 2 control was checked by the referee, or the study should add the run.

8. **Smaller points.**
   - **The ninth prediction.** It named open 94 tapes. The added "holds on all 8 one-law 9/10 histories" falls outside it and should be marked as an aside, so it does not read as partial credit.
   - **The five-name fact.** It holds before the write for all 388 listed (0, 2) sets, and by the reduction for the missed one. In 14 of the 9/10 arm's (0, 2) sets, the four-name fact "c = d force t = a" already holds before the write, so the five-name fact is not always irreducible. This is a sharpening, not a correction.

## What I checked, and how

All the code is mine. It uses MiniSat 2.2 through pysat; the authors use CaDiCaL and the guard uses Glucose. I imported none of the authors' modules and ran `perwrite.py` only as a black box where stated. The hashes of all eight frozen files match `frozen.sha256`.

**1. Part 2 soundness** (`check_rows.py`)
- I rechecked all 770 kept rows, not a sample of 40, covering every arm and both classes.
- At each row I checked six things:
  - the write is the stored one at that index, and its three names are present before it;
  - the set holds exactly the row's two names of the write;
  - all 16 words have a state before the write;
  - exactly the row's four words have none after it, and they form two complementary pairs;
  - every three-name part has all eight words after;
  - the signed class matches.
- All 770 pass. The old writes recount to 1,753, 1,798, 8,095 and 3,911.

**Why the reduction is right.** Let P be the stage before the write (a, b, t), and let S = (a, b, c, d) with t outside S.
- **Which words can go.** The write removes a word on S exactly when every state of P with that word has a = b = t. A word with a ≠ b is never removed.
- **The a = b = 0 half.** Such a word is removed exactly when Q = P with a = b = 0 and t = 1 has no state with its values of (c, d). A not-all-equal stage is closed under complement, so the a = b = 1 half loses exactly the complements.
- **The condition.** A set that is full before loses exactly two pairs with every part free exactly when Q excludes two values of (c, d) that share no value of c or of d. If the two values shared one, say c = 0, then Q would force c = 1, and the part {a, b, c} would lose 000. So the condition is that Q forces c xor d and forces neither c nor d, plus "full before", which `perwrite.py` checks.
- **The classes.** If Q forces c ≠ d, the missing words are a = b with c = d: class (0, 2). If Q forces c = d, they are a = b with c ≠ d: class (1, 1). A (2, 2) set cannot arise, because the only weight-two words with a = b form a single complementary pair.
- **In the data.** On all 770 rows, Q forces exactly one exclusive-or value and neither name, and the class matches.

**2. Part 2 completeness** (`complete.py`, `run_all.py`)
- **Method X (exact, uses the reduction).** It refines a partition with models until every forced name and every member of an exclusive-or class is proved by an UNSAT call; it skips no name.
  - I ran it on all 32 stages, about seven minutes in all.
  - It agrees with `perwrite.py` on 31 stages, including the old-write counts.
  - On one law 9/10 seed 16 it finds one extra set, the one in fix 1. The totals are 771 and 389 (`tally_x.json`).
- **Method D (definition only, no reduction).** For each sector of (a, b) after the write, it builds the exact table of every pair of other present names, the write's third included. It proves every pair value that no model shows with an UNSAT call, then keeps sets by the definition. It agrees with method X and with `perwrite.py` on every stage it reached:
  - all 16 tapes of 94;
  - one law 1/2 seeds 0 to 6;
  - the seven-knot stage;
  - one law 9/10 seed 0 to 200 births;
  - one law 9/10 seed 16 in full (997 old writes). There it finds 64 sets, the same 64 as method X. The authors list 63; the one difference is the missed set.
- **The brief's premise.** The brief says the sampler could miss an equivalence only if verification were wrong. That is not right: an equivalence is lost whenever one of its names is constant in every sample, which is what happened on seed 16 (`missed_row.json`, `sampler_gap.json`).

**3. Part 1** (`part1.py`)
- **Population.** 18 rows plus 103 makes 121. After I normalised the two studies' different stage names, no set appears twice and none appears at two read points, so there are 121 distinct sets. Each is an implied knot missing exactly its recorded words.
- **Falls.** I found the falls of all 484 missing words by a linear incremental scan, and checked that every word's complement falls at the same knot. Every field matches `births.json`.
- **Counts.**
  - Classes: 28 (0, 2), 34 (1, 1), 59 (2, 2).
  - Three sets change at one knot. The other 118 change at two knots, including all 28 of class (0, 2) and the three named sets.
  - Falls: 105 at knots holding two of the set's names, 49 holding one, 88 holding none; 125 inside the lower.
  - The one-knot sets each have 16 words before their knot and 12 after, with parts free.
- **Controls.**
  - The founder fixture is class (2, 2). Its two pairs fall at its third and fourth knots, with 14 words before the fourth.
  - The seven-knot stage's two sets fall together at the seventh knot, class (1, 1).
- **Agreement between the parts.** Of the 121, only {0, 15, 20, 35} appears in a Part 2 list, and at the same write (15, 35, 48).

**4. The finding's claims**
- **Part 2 table.** The other counts, the ranges and the later-born counts reproduce.
- **Costs.** The total is 1,039.5 seconds, about 17 minutes, as stated.
- **Mechanism sentence.** It holds on all 388 listed (0, 2) sets.
- **"The form allows only (0, 2) and (1, 1)."** This is proved above.
- **B394 framing.** See fix 2; the truth table is in `b394_example.json`.
- **Predictions.** All nine are scored correctly, and the corrected count changes none of them.

## What I could not check

- **The law's gate:** whether every stored write was accepted under its law. I took the accepted lists as given.
- **Freeze order:** whether the advisor's predictions were frozen before the timing pilots. The records do not show the order.
- **The sampled population:** the probe weighting behind the 121, and whether the stored samples are complete. I checked only that each stored set is what it says.
- **Outside the form:** sets holding one name of the write or none, and B394 in its own terms. The study did not run either.
- **Method D's reach:** one law 1/2 seed 7 and the 9/10 histories other than seed 16. The 20-minute cap stopped the run; method X covers them.
- **The `exactness/` folder:** it appeared in the study during this review (files written 12:27 to 12:30). I did not review it.

All files are in this folder. The main ones are `missed_row.json` (the missed set), `census_X_summary.json` and `tally_x.json` (the exact census), and `b394_example.json`.
