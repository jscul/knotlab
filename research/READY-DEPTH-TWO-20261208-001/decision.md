# Is a depth-two join ever ready at one write?

## Final report as sent

**Yes, sometimes, and the law almost never draws it. On free histories read against their own first names, writes that would join two depth-one parts into a depth-two join are ready at 1 to 7 of 10 checkpoints on four of five readings, but the chance of drawing one is about one in a million per draw, and no history drew one.** Expected draws over a whole history: 0.0005 to 0.0096 for this class of parts. The reader of direction 1 credits depth two on only 3 of the 34 verified ready writes. So depth two was missing from the earlier censuses because it is rarely offered, and also because the reader misses most of it when it is. Computed; "ready" is this study's seven-step test, not the full paid standard; referee pending. [Finding](finding.md) · [Contract](preregistration.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · ready writes at 50 checkpoints | **Status:** Successful (computed) · referee pending | 36 distinct ready writes on 13 pairs of parts; 55 of 58 records verified independently; none drawn |
| Local direction · depth two under A461's weighting | Obstruction learned: unoffered, partly unread | About 1e-6 chance per draw; the reader credits 3 of 34 |
| Broader exploration · compounding on one history | Open | Whether depth two is drawn infinitely often depends on how the ready set grows with the base |
| G18 · comparing growth laws; G17 · typical and rare meeting patterns | Capability gained | First reader-free test that sees depth-two joins on free histories, with a positive control |

A *ready* write is one the law could make at that moment (an unheld triple holding a held pair) that joins the outputs of two live, separately grown depth-one closings: their readings, set so both outputs are equal, merge into one reading that, with the write's third name, is a prime word lost by the write on a panel losing exactly that word and its complement; two of each part's own lower knots are separately necessary; and the law's gate admits it. *Chance per draw* is the law's own: a uniform held pair, then the third with chance 9/10 over the width. [Glossary](../../publication/knotlab/INTUITIONS.md#glossary)

**What was measured (computed).** Law A seeds 2, 6, 8 at a base of 100 names; seed 2 at 200; the two-law tape B47 seed 1 at 100; ten checkpoints each, read to the tape's end:

| Reading | Checkpoints with a ready write | Distinct ready writes | Pairs of parts | Expected draws, whole tape | Reader: depth 2 / 1 / none |
|---|---:|---:|---:|---:|---|
| A seed 2, W = 100 | 1 of 10 | 1 | 1 | 0.0005 | 0 / 1 / 0 |
| A seed 6, W = 100 | 5 of 10 | 6 | 2 | 0.0075 | 3 / 0 / 3 |
| A seed 8, W = 100 | 0 of 10 | 0 | 0 | 0 | — |
| A seed 2, W = 200 | 7 of 10 | 17 | 7 | 0.0096 | 0 / 11 / 4 (15 verified) |
| B47 seed 1, W = 100 | 7 of 10 | 12 | 3 | 0.0075 | 0 / 4 / 8 |

Every verified ready write passes a second solver, frees its own output when its closing knot is omitted, and has parts whose upper ancestry is one knot each, never shared. None of the 959 actual writes on three newer names was ready. The archived depth-two joins pass the same test (47/10, 139/10, 139/20); the depth-three control at 139/22 did not finish and was not run. [Per-checkpoint table](analysis.json) · [Verification](verified/)

**Not shown.** No paid-standard grading (sibling, four-to-three, parent cut, matched comparisons) of the ready writes, and no control that an unpaid join fails the test. Parts are only the reader's credited closings and their direct outputs, so ready counts and expected draws are lower bounds for the test. Readiness was counted at checkpoints, not at every birth. Five readings of four histories; no frequency or almost-sure statement.

**Known mathematics.** The expected count is a first-moment sum; the intuition below uses the first Borel–Cantelli lemma (Lévy's conditional form). What this adds: the reader-free readiness test and its numbers.

**Next step:** Research directions — selected: #1 (the coordinator's #2, started next in this thread), with #2 and #4 alongside as the advisor suggests.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The A454 law alone, as a probe restricted to its own menu of offers | 3/3 · first comparison of two laws on compounding with nothing prescribed | 2/3 · legality script and a menu change to the probe | Legality of the ten archived births under A454; count names co-knotted with both outputs on the checkpoints in hand; reader census of one A454 history at W = 47; the probe with A454's close as the only legal old write → a ready legal close (write it, grade it), or none at ten checkpoints with the first failing condition tabled | Selected · starting |
| 2 | Ready count against the base: does the ready set grow with W? | 3/3 · decides finitely or infinitely often on one history | 3/3 · tapes and probe exist | Seeds 2, 6, 8 at W = 50 and 150 → expected draws at three bases | Alternative · alongside |
| 3 | One layer up: supply two ready writes at one stage and continue | 3/3 · a first free depth-three | 2/3 · hand-supplied writes, chances stated | Seed 2, W = 200, checkpoint 7: write two ready writes with disjoint parts; ten continuations of 500 births → a ready depth-three write, or none with each part's life tabled | Alternative · deferred |
| 4 | Exact whole-tape count, calibrated at depth one | 2/3 · replaces ten-point sums by exact totals | 3/3 · readiness only switches off between gate checks | Each pair once at the later credit, each third once, bisect the end; predicted against actual depth-one credits per stretch | Alternative · alongside |
| 5 | Grade the 36 ready writes by the paid standard, with a negative control | 2/3 · turns "ready" into "paid" or not | 3/3 · `checks96` exists | Seven W = 100 writes first → each graded | Alternative · deferred |
| 6 | A reader that keeps the credited reading and refuses merges with no state | 2/3 · the reader misses 31 of 34 | 3/3 · about eight lines | The 36 writes and the archived ten as acceptance set | For direction 1's thread (A464) |
| 7 | Many short tapes with the actual-write test only | 3/3 · would catch a drawn depth two | 2/3 · about 200 tapes per expected event | Wait for #2 to pick the base | Alternative · deferred |
| 8 | Leftovers | 1/3 | 3/3 | The three unverified W = 200 records; failures split by held or unheld output pair | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, reading the records); my check of each follows. **#1** is the coordinator's next step; the advisor's legality count (7 of the 10 archived births are not A454 moves) and its point that no ready write here has its outputs held together (checked: 0 of 58 records) both say A454's local close may rarely reach separate parts, which is what #1 measures. **#2** is the cheapest test of the intuition below, and **#4** checks the expected-count arithmetic where events do occur (the advisor reproduced the arithmetic term by term). **#5** is needed before "ready" can be called paid. **#6** belongs to direction 1's thread: the reader is frozen and other censuses rest on it. Where I differ: none on the order; I would rate #7's payoff 2, since it measures the same rate the expected counts already estimate.

**Intuition, not evidence.** Each ready write is one slot among about 5n² (a held pair and a third), so its chance per draw is of order 1/n². With a base fixed, the ready set stayed small (at most 6 at a checkpoint), and Σ 1/n² converges: by the first Borel–Cantelli lemma depth two would be drawn only finitely often on one history, a coupon count. If the base moves with the history, live parts grow like the base and compatible pairs like its square, and the chance per draw need not fall: a birthday count, drawn infinitely often. Direction #2 tells the two apart (expected draws go like 1/W in the first reading and like W in the second).

**Corrections:** One Narrowing, logged: in this thread I told John early that the first checkpoint had 8 ready writes; under the frozen test it has none (the pilot counted each write twice, once per sign, and accepted prime sub-words and parts not separated), and I later called the joins "payable" and said the reader sees "about half": the test is not the paid standard, and over all verified writes the reader credits 3 of 34. [Corrections log](../../docs/CORRECTIONS.md)
**Goals:** G18 and G17 get this checkpoint (capability gained: a reader-free readiness test with a positive control).
**Assumptions:** New A468 (call a write ready when it joins two live credited readings into a prime lost word). A464 (the reader) supplies the parts; A466 and A467 are swapped once each.
**Scaffolds:** The base (A466): W = 100 swapped for 200: ready writes persist, more of them. The start (A467): law A swapped for the stored A454 lower (law B): ready writes persist. The parts (A464 credits and their direct outputs) and the readiness test (A468) were not swapped; the paid standard and a reader-free census of parts would replace them. One upper weighting (A428/A461) throughout; direction #1 changes it.
**Advisor:** Fable 5.2 twice: before the freeze (it found the sign doubling and the prime sub-word loophole, and asked for the cause crossing, separation checks and a positive control, all adopted) and at the close (it wrote the directions above, checked the expected-count arithmetic, found the output-pair counting bug, fixed, and named the reader's misses). [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
