# Referee report R1 · SPARE-BITS-20261208-001

The referee was an independent Claude Opus subagent working from [the brief](brief.md), with its own code: CaDiCaL 1.5.3 through pysat, cross-checked with MiniSat 2.2. It ran `gen_knob.py` (and through it `growth.py`) only as a subprocess, as a black box. The harness did not let it write this file, so the thread saved its report here; its scripts and results are in this folder, each writing a `.json` and a `.log`.

## Verdict: confirmed with fixes

The generator, all 20 knob-arm joins, and every count in `cells.json`, `bands.json` and `bands_upper.json` reproduce exactly. The headline holds within the finding's stated scope: open A461 uppers with no refusal rule, at old-third chance 7/10 or 1/2, make depth-two joins that pass all six tests on all four arms.

The fixes:
- one false spare-bits statement;
- a frozen prediction without a verdict;
- the 9/10 comparison using 35 of the 43 stored tapes;
- the post-hoc reading of step 1, which the knob tapes themselves contradict. At the same spare bits, the knob arms pay six to ten times less often per write on upper-born names than the closed arm, which supports the frozen verdict.

## 1. Generator: confirmed (`gen_check.py`)

**The code.**
- `gen_knob.py` differs from `gen_cells.py` only in passing `--chance` as `b` to `growth.generate`.
- In `growth.Held.draw`, `b` is only the chance that the third is a present name.
- The open arm never wraps the draw.
- All frozen hashes verify.

**The reruns.**
- All 128 knob tapes rerun as a black box and come out identical to the stored ones: base, accepted knots, kinds and every result counter.
- The 9/10 rerun of lower 94, seed 9, 300 births, is identical to the stored missing-cells open seed-9 tape.
- Every tape has `refused_offers: 0`, and every tape holds knots A468 would refuse: 43–72 per tape on 94 at 1/2, 76–106 at 7/10, 56–97 on 139 at 1/2, and 103–156 at 7/10.

**The knob.** Fresh births per non-repeat offer are 0.499–0.500 at 1/2 and 0.300–0.305 at 7/10.

## 2. The joins: confirmed (`sat_check.py`, `controls.py`)

**What was checked.** All 20 joins were rebuilt from the tapes and from their parents' census rows, and equal the stored records. All 20 pass:
- compatible parts, and exactly four lower causes, two from each part;
- a full panel before the write, and the exact table after;
- each cause returning the word, and each parent closing returning it;
- four-to-three for both words: one complete assignment of the originals at which the pair takes all four values before the write with the free name fixed, and three after.

All 40 parts are credited closings at their own births.

**Controls.**
- No other lower knot returns the word.
- The four-copy search fails after the write.
- The panel is not full after the write.
- MiniSat reproduces every table.

**Side checks.**
- Spare bits at the joins match the finding.
- One join, on 139 at 1/2, seed 20, birth 367, closes a pair held with an upper-born third; the rest close pairs never held.
- 39 to 125 knots wholly on the originals are present at each join.

## 3. Recounts: confirmed, with errors (`recount.py`)

**What reproduces.**
- `cells.json` (6, 4, 6 and 3 tapes) and `bands.json` on all 12 arms.
- The step-1 expectations: 13.82 and 7.00, with Poisson chances of zero 1.0·10⁻⁶ and 0.0009.
- The post-hoc recount: 1.52 and 0.15.
- Prediction 1 holds.

**Errors.**
- **The spare-bits claim.** "They stay at 25 or more through every knob tape" is false on 94 at 7/10: 6 of 32 tapes dip to 20.2, with 170 old writes below 25. The other arms' minimums are 44.5, 26.3 and 68.2.
- **Prediction 2** has no verdict. As registered, by 300 births, it fails: 1 of 16 on seeds 1–16, and 3 of 32 on all seeds. It holds only at 400 births.
- **Prediction 3** also fails at its own 300-birth horizon: 30 of 32 tapes are over 40.
- **The 9/10 comparison.** The stored 9/10 open arm on the built lower has 43 tapes, not 35: the 8 two-constituents tapes count too. Then Fisher's p is 0.030 at 7/10 and 0.074 at 1/2, and the rate bound is about one tape in fourteen.
- **Run times.** Census times were a median of 8 minutes and at most 22.

## 4. Overclaims and presentation

1. **"No written rule".** The title says it, but the lowered chance is itself a written change to A428's weighting (A470). Say "no refusal rule". A468 was replaced by another scaffold (A470), not by the registered 9/10 law, which still shows no join: 0 of 43 tapes and 0 of 8.
2. **Step 1.** The frozen verdict is presented as misleading. The post-hoc recount, though labelled and written before the knob tapes, is tested by them and fails (`posthoc.py`, `matched.py`).
   - At the closed arm's band rates, the knob arms expect 17 to 47 joins (24 to 70 counting only writes with no original), and show 3 to 7. The Poisson chance of so few is at most 0.005 everywhere.
   - At matched spare bits (25 to 60) and per write with at most one original:
     - 94 at 7/10 has 4 joins on 1,780 writes, against the closed arm's 14 on 953;
     - 139 at 7/10 has 3 on 859, against 9 on 264.
     - One-sided Fisher's p is about 2·10⁻⁴ on each lower. Tape clustering would weaken it, but a six- to tenfold gap remains.

   So spare bits alone do not decide the rate, which agrees with the frozen verdict. Not separated: the closed rule's effect on the stored readings, the reader's caps on the larger knob stages, and tape age.
3. **"The open arm pays when spare bits are kept".** The study does not separate spare bits from the knob's other effects: more fresh names, fewer knots on the originals per birth, and more upper-born operands.
4. **The freeze record.** The frozen hashes predate the first tape and verify, but the freeze commit came after the runs. `bands.py` predates the instrument, and the first `bands.json` was overwritten, so the record cannot show that step 1's rule was written before its count was seen. The rule went against the advisor's reading, so there is no sign of tuning. The pilots had no ladder run and could not have informed step 2.

## Fixes needed

1. Correct the spare-bits statement.
2. Give prediction 2 a verdict.
3. Use all 43 stored 9/10 tapes.
4. Retitle to "no refusal rule", and say that A470 replaced A468.
5. Keep the frozen step-1 verdict, present the recount as a post-hoc hypothesis, and add the knob-arm test of it, with what stays open.
6. Minor: prediction 3 at 300 births, and the census times.

## Not checked

- The census reader itself; zeros stay bounded by the stored readings (A464).
- The ladder's search on rows that did not pay.
- The complete-original sibling.
- The side split of each part's causes, since the supports are not stored.
- Tests the authors did not run: the matched true/fresh comparisons, the pinned four-to-three and the cut tests.
- The order of step 1's count and its rule.
- The 47-original lower of the four dilution tapes, taken from a stored tape rather than regenerated.
