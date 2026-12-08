# Do credited closings keep coming on one running upper?

## Final report as sent

**Over the 47-original lower they thin out: credited closings fall from 210 between 300 and 600 names to 115 between 600 and 1,200 on twelve running uppers (ratio 0.55, lower on 11 of 12 tapes), and the reader credits no depth-two join among any tape's own births.** Under Lévy's criterion this matches finitely many closings on one history, as the advisor's prediction said; that prediction was frozen after a pilot of one of the twelve tapes (ratio 0.45 with an earlier reader). It is a computed reading, not a proof. The 139-original tape, cut at 750 names, still declines only about like one over the width. A *credited closing* is an old write whose two operands are forced equal from small sets of original names, so that it loses exactly one word and its complement on its panel, with separately necessary lower knots on each side. [Census](census/finding.md) · [Frozen instrument](instrument.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · closings on 13 running tapes | **Status:** Successful · computed, refereed (confirmed with fixes) | Pooled band ratio 0.55 over 47 originals |
| Local direction · reading closings off tapes | Continue | The reader is fast and reproduces every archived join |
| Broader exploration · unrestricted joins under A461 | Leans finite over 47 originals; open over 139 | The 139 tape stopped inside the region near its lower |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Obstruction learned | The reader credits no depth-two join among a tape's own births |

The census answers the selected direction on the 47-original lower within its reach. It does not prove finiteness, and it does not decide the 139-original lower, whose window ended before its names outgrew the lower.

**What was read.** Every accepted old write on thirteen A461 tapes under the A428 draw:
- the four stored 3,000-birth tapes on the 47-original lower and the stored 2,500-birth tape on the 139-original lower;
- eight new 3,000-birth tapes that start after the ten archived births, so that a paid depth-two join is present from the start.

The reader first had to reproduce all ten archived closings at their depths (1, 1, 2 on 47; 1, 1, 2, 1, 1, 2, 3 on 139) on the archived measured names, and it does. [Archived check](reader/archived_check.py) · [New tapes](reader/after_ten.py)

| Class, pooled over 47 originals | 300–600 names | 600–1,200 | Ratio |
|---|---:|---:|---:|
| All credited closings | 210 | 115 | 0.55 |
| Depth one, re-closing | 137 | 85 | 0.62 |
| Depth one, new (under the 100-event threshold) | 73 | 30 | 0.41 |
| Depth two | 0 | 0 | — (8 credits, all the built join of the ten-birth start) |

**Reading the ratio.**
- **Finitely many.** A fixed number of credited spellings at the next draw makes closings per fresh birth fall like one over the square of the width. The band ratio is then about a half, and the summed chance converges.
- **Infinitely many, slowly.** A number of spellings growing like the width gives a ratio near one and a slowly divergent sum.
- **Where the data sit.** The pooled 0.55 is closer to the first case than to the harmonic one. A bootstrap over tapes by the referee gives 0.44 to 0.68 for all twelve, 0.32 to 0.45 for the bare-lower four, and 0.48 to 0.79 for the after-ten eight, 16% of whose resamples lie above 0.7: on that start alone the stopping reading is not secure.
- **The frozen prediction.** The advisor gave a pooled ratio in [0.35, 0.7] for all closings and both depth-one classes, with no class bounded below, and fewer than a quarter of the first reader's depth-two credits surviving the separate-parts guard. All three parts hold; the third trivially (none survive), and the guard was not isolated from the other depth changes. The depth-one new class falls under the event threshold set before the run. The prediction was written after the advisor had read a pilot of one of the twelve tapes.

[Decision rule](instrument.md)

**Where the fall comes from.** The free name is always upper-born; the operands split the credits. With two original operands: 813, 129 and 76 credits in the three bands (ratio 0.59). With one: 286, 65 and 35 (0.54). With none: 51, 16 and 4 (0.25). Accepted old writes with two original operands fall from 256 to 176 between the two late bands while accepted births grow from 9,474 to 18,193, and about half of them are credited in both bands (0.50, then 0.43). Writes on three upper-born names grow from 3,653 to 8,274, and the share credited falls from 0.44% to 0.05%; the reader finds no candidate at all for 1.2%, 4.5% and 11.3% of them across the bands, too few to explain that fall. Why that share falls, and whether the gate's acceptance near the originals keeps falling past 1,200 names, is not measured. The eight depth-two credits are all the built join of the ten-birth start, read again on each after-ten tape: no tape credited a depth-two join among its own births, and the planted check below asks whether the reader could have seen one.

**Could the reader have seen a depth-two join?** On three after-ten tapes a second closing of the two archived parts was planted by hand: a fresh name on (49,53), then the old write (49,52,g). Cut just after the ten archived births, the reader credits it at depth two on all three tapes. Cut later (before births 57, 94, 104 and 511), it credits none, and the archived strict pipeline rejects the same planted closings at births 57, 94 and 104 too (the panel loses other words, or the word was never allowed). So the readiness the start supplied is spoiled by the intervening births, and on these cases the reader's zero agrees with the strict standard. This is a narrow check: the strict standard graded only the archived reading, and there is no positive control past 55 names, so it does not show that the reader would credit a valid depth-two join arising later. Joining two of a tape's own outputs, the advisor's second check, was not run. [Planted check](reader/planted.json) · [Strict grading](reader/planted_strict.json)

**The two starts differ.** The four bare-lower tapes give a pooled ratio near 0.39 and the eight after-ten tapes near 0.62. Both are under 0.7, but the result is not independent of the start at this precision.

**How strict the credits are.** A seeded 15% sample got two tests of the archived paid standard. Of 250 sampled credits with an original operand, 247 pass the complete-original sibling; the four-to-three test does not apply to them, as in the archived depth-one census. Of 6 with both operands upper-born, 5 pass both tests. The matched true/fresh comparisons were not run.

**What the census changed on the way.** The first reader credited far too much depth: an original operand counted as a deep part. It also missed the exact panel table. The substitution controls exposed both, and so did the advisor's review. The frozen reader counts depth by the shallower part, needs 2^d separately necessary lower knots, needs separate parts, and checks the exact table. The frozen instrument promised the full substitution controls before any tape; they did not finish (twice past their time limit on a loaded machine), and controls.json predates the frozen reader. A shorter control set, run after the census, finished 47/4, 47/8 and 47/10 and not 139/22 or the present-names part: the frozen reader credits 41 of 42, 38 of 40 and 30 of 48 at depth one, and none at depth two at 47/10, where the strict census proved none. At depth one it credits more than the strict census's lower bound of 30 and 27, so its depth-one counts are generous. [Reader](reader/closings.py) · [Controls](reader/controls_short.py)

**Not shown.** This is not a proof of finiteness, and it gives no frequency. Nothing beyond about 1,200 names is covered, nor any other lower than the two built ones, nor closings reachable only through uncredited old writes or more than 13 measured originals. The 139-original window ends at 750 names. Known mathematics: Lévy's conditional Borel–Cantelli lemma and unit propagation are standard.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Which of A461's two choices thins the closings: a third drawn among the payer's knot-neighbours against the uniform third | 3/3 · says whether stopping is the law's or the draw's (G18) | 3/3 · reader, gate and tapes exist | Replay the stored tapes logging offers and acceptances by class per 250 births, then twelve tapes with the neighbour-drawn third → pooled ratio at least 0.8, or old offers accepted below 2% | Selected · awaiting go-ahead |
| 2 | A proof under one law: every finite depth paid infinitely often | 3/3 · would close G18's open end | 2/3 · the supply race must be extended to the upper | List the steps between each archived old third and its payer and the spoiling writes of the substitute census → a third beyond two steps under every legal order, or a spoiling set that grows | Alternative · deferred |
| 3 | Can the reader see a depth-two join it did not build? | 2/3 · guards every depth statement here and in the one-history study | 3/3 · planted second closings already graded | Join two of a tape's own credited outputs with four distinct causes and no shared pair → credited at depth two, or the depth zero withdrawn | Alternative · started |
| 4 | The unread window for depth two on one history | 2/3 · supply of compatible parts (G18) | 3/3 · one reader, small windows | W = 100 on three tapes of the one-history law, read to 800 names → no depth two in 1,000 writes on three upper-born names | Alternative · deferred |
| 5 | Leftover cases: the 139 tape to 13 names per original, eight more bare-lower seeds, the full substitute controls, both strict tests on all late credits | 1/3 · fills cells | 3/3 · needs a faster reader | A reader that tests each kept support for a state, run beside the frozen one → each cell filled | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the census files), with my checks. **#1** challenges A461's third rule, which its own register entry names as the first challenge; the neighbour-drawn third is a new written rule to register. The advisor's figures on offers falling like n^−1.05 and acceptances like n^−1.5 are its arithmetic from stored checkpoints, unverified: no file holds acceptance by window, which is exactly #1's first step. **#2** is proof work and can run beside #1. **#3** started here: the planted closings agree with the strict standard; the stronger test on a tape's own outputs remains. **#4** overlaps the one-history study's window and should go to that thread. **#5** counts as one direction. Where I differ from the advisor: I would run #3's remaining step before #1, since #1 reads depth with the same reader.

**Corrections:** One Narrowing after the referee: the published record stated "no tape made a depth-two join of its own" as a fact, where it is what the reader credits; the ticket still said "depth two stops by 300 names"; and the record did not disclose that the prediction followed a pilot or that the frozen controls did not finish. [Corrections log](../../docs/CORRECTIONS.md) · [Referee report](referee-R1/report.md)
**Goals:** G17 and G18 checkpoint (obstruction learned, computed).
**Assumptions:** A464 is new (a scaffold: how closings are read off a tape). A461 and A428 are unchanged.
**Scaffolds:**
- **The lowers.** The tapes start on two built lowers (A461), and eight of them also start after a built ten-birth history. The pooled ratio is under 0.7 on both kinds of start (about 0.39 bare, 0.62 after ten births), but the two differ.
- **The reader (A464).** Its caps and derivation kinds are a reading, tested here only against the archived closings and a strict sample.
- **What should replace it.** Next-draw spellings measured directly, and a lower that keeps growing.
**Advisor:** Fable 5.2 was consulted before freezing (it corrected the decision rule to Lévy's, named the exact table and the depth rule as inflators, and wrote the prediction) and at the close (it found that the eight depth-two credits are the built join, split the fall by operand class, and wrote the directions). Its counts were checked against the census files. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
