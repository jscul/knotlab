**Confirmed with fixes.** All 53 saved stage rows and 384 named part readings reproduced. **Block for uniform rule B as a way to reach every part rooted at fixed depth.** The finite counts stand. [Counts and evidence index](counts.json)

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Rule A, original labelling | All 48 placements fail strictness | 252–287/289 needed at the top, gate passes, one shared-pair piece |
| Rule B, tied layer beneath every knot | Height 4 confirmed | 0/2,304 needed at the top, crossings 6/6, 48/48, 288/288, gate passes, one piece |
| Plain substitution and top-down copying | Both confirmed | 288/288 and 198/288 needed respectively, both pass the gate and have three pieces |
| G18 · Comparing growth laws | Obstruction learned | A fixed-height part survives every finite uniform step |

**Next step:** Research directions — No next action selected. STOP at this referee brief.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Vary the cover by parent | 2/3 | 3/3 | Find a refused state in a previously protected copy | Alternative · deferred |

**Changes to make**

1. **Block for the height-6 test.** Replace the fixed-depth question in `decision.md` lines 65–77 and direction 4. At every later finite B step, a fixed height-2 knot’s descendants form a copy of the remaining construction. Repeat an allowed state of that copy at the same lower digits in each group. Every knot then reads a satisfied knot of the copy. At height 4 the 96 descendants of (0,9,19) and (0,9,22) also stand apart together. Yet **all 12** unrestricted parts from the earlier census become restricted, including the nine omitted in the study. The paper’s operator perturbation and limit argument have no counterpart in this extension test. [Maps](structural_counts.json) · [Twelve refused states](carried_counts.json) · [Earlier suffix argument](../../TIED-COPIES-20261203-001/referee-R1/report.md) · [Paper, §§3–5](https://hexagonmath.org/pdf/2612.00240v1)

2. **Narrowing of “no knot is needed.”** In `decision.md` lines 21–35 and 57–62 specify *at the top*. Of 2,304 single deletions, **540 free their own crossing**. The crossing stays bound in 27, 42 and 48 deletions in the three sampled copies. Alone, each copy needs all 48 knots. Deleting any whole copy frees the top (48/48, originally six read). Exactly 1,152 knots are forced by the rest. Correct “one means held-pair births can grow the stage” in `tieevery.py`. The eight knots on {6,24} × {100,101} × {208,209} block orders checked after every single birth. None of their 64 states breaks exactly one, so seven already force the missing eighth. [Deletions](deletion_counts.json) · [Eight-knot check](structural_counts.json)

3. **Not a block to the placement count.** Replace “16 values, each three times” in `decision.md` line 15 with “16 rotation classes, 14 distinct counts.” Counts 257 and 259 each occur six times. The three placement samples restrict 2, 9 and 11 fresh covers, all six first-level copies each time, and 0, 1 and 1 upper Q parts (grouped by the middle distinction’s first digit). Our further test covers **all 48 placements × 1,296 labellings** of this seven-knot cover. Every one of the 6,912 classes under rotation has a spare knot, verified by a fresh deletion check. [Placements](stage_counts.json) · [Labellings](label_counts.json) · [Verification](label_verification.json)

4. **Narrowing of the controls** in `decision.md` lines 24–28 and 37–42. Same-suffix copying guarantees extension for every fresh whole copy of a uniform product. Under B, all 48 copies extend, as do their 144 inner Q parts (nine directly read). The six first-level copies and three upper Q parts are restricted. Plain substitution preserves all twelve old unrestricted parts. All 24 top-down parts read extend. Uniform relabelling preserves all 66 named B readings. Exchanging factors matches the controls’ 288 knots but changes the majority order. The top-down control’s 90 spare knots are the same 15 in each copy, accounted for by the partner sharing its first two blocks. The plain control was previously recorded. [Parts](part_counts.json) · [Paired-copy deletions](deletion_counts.json) · [Precedent](../../HELD-TIE-20261203-001/referee-R1/report.md)

5. **Not a block to reach.** In `rules.py` replace “fewest shared values” with “enough shared values.” Every complement knot retains both bits among its private or fixed shared distinctions, so the same private assignment extends every word set aside. Some retained values are redundant. All **253,952** verdicts matched the independent census. Twelve parts were unrestricted, of sizes 16 (three), 18 (six) and 20 (three). The stronger fixed-outside test found zero. [Census and counterexample](height_two_counts.json)

6. **Not a block to the triple count.** Correct the `diag4.py` introduction to 729 one-per-group triples and the height-4 plain control. Checking all 2,925 distinct triples gives exactly the tied layer’s 48 and the plain layer’s 36. [Counts](deletion_counts.json) · [Earlier projection argument](../../TAKE-UP-20261202-001/proof.md)

**How checked.** Fresh code built the stages and checked majority readings, the gate, deletions, shared-pair pieces and extensions. Neither permitted gate reader was reused. The census verified 962,736 generalisation steps. **Not run:** numerical height 6, an infinite limit, batched births, the other 45 rule A part profiles, or gate and piece counts for the additional labellings. [Construction](construction.py) · [Stage reader](read_stages.py) · [Reach](part_extensions.py) · [Raw comparisons](reconcile.py)

**Corrections:** Uniform B preserves fixed-depth parts. The finite readings stand.  
**Goals:** G18 retains the comparison of written rules.  
**Assumptions:** One-way extension under laying (A348).  
**Scaffolds:** Written rules, placement and labelling (A351).
