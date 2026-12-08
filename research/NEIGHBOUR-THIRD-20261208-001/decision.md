# Does drawing the old third among the payer's neighbours keep closings coming?

## Final report as sent

**On the point estimates it slows the thinning but does not stop it: with the old third drawn among the payer's neighbours, credited closings on twelve running uppers over the 47-original lower fall from 430 between 300 and 600 names to 303 between 600 and 1,200 (ratio 0.70), against 0.55 under the uniform third.** On the bare lower the difference is largest (0.60 against 0.39) and borderline (exact tape test p = 0.029, per-credit test p about 0.12); after the ten archived births it is not resolved (0.76 against 0.62); pooled it is borderline (p 0.05 to 0.08). The pooled ratio sits between the frozen thresholds, so the rule licenses neither "the thinning is the uniform draw's" nor "the third is not the cause". No tape credits a depth-two join of its own. Computed, single histories, referee pending. [Finding](finding.md) · [Frozen instrument](instrument.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · closings under the neighbour third | **Status:** Inconclusive by the frozen rule · computed, referee pending | Pooled 0.70, between the thresholds 0.7 and 0.8 |
| Local direction · changing the draw of the third | Narrowed | The draw may change the rate, not the direction; the after-ten start is not a sample of this draw |
| Broader exploration · what makes closings recur | Searching | Neither draw reaches the harmonic band within 1,200 names |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Obstruction possibly partly the draw's (computed, borderline) | Depth two still absent under both draws |

The neighbour third does not stop closings thinning. Part of the uniform census's fall may belong to the draw rather than the law: on the bare lower the ratio rises from 0.39 to 0.60 (borderline), and the level of credits per offer on an original pair rises two- to fourfold, partly by construction, since every neighbour old write has two pairs already sharing a knot. Even so, both draws stay below the harmonic band, and neither produces a depth-two join.

**What was run.**
- **Tapes.** Twelve tapes under A465, the neighbour weighting registered beside A428. Four grew from the bare lower and eight after the ten archived births, 3,200 births each, reaching 1,106 to 1,170 names.
- **Reading.** Each tape was read with the frozen closing reader (A464).
- **Baseline.** The four stored uniform tapes were regenerated with the same offer log. The uniform rule reproduces them exactly.

[Simulator](third_sim.py) · [Census](census)

| Tapes | Neighbour third | Uniform third |
|---|---|---|
| Bare lower | 144 → 86 (0.60) | 66 → 26 (0.39) |
| After ten births | 286 → 217 (0.76) | 144 → 89 (0.62) |
| All twelve | 430 → 303 (0.70) | 210 → 115 (0.55) |

**The frozen prediction.** Four parts hold:
- the pooled ratio lies between 0.4 and 0.85;
- it is at most 0.8;
- the two-original class stays within 0.2 of 0.59 (0.66);
- new credits fall, and in fact nearly vanish, but by construction: under the neighbour draw an old knot has two of its pairs already held. The advisor notes it should have seen this before freezing.

The fifth part fails: the neighbour draw does not triple the accepted writes on three original names. It matches the uniform draw up to 300 names and adds a handful later.

**Not shown.** No recurrence or finiteness under either draw, no other lower, no widths past about 1,150 names, and no reader other than A464.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Free uppers over the two-constituent 94-original lower, uniform third, with and without upper knots wholly on the originals | 3/3 · the only route here to a first native depth two | 3/3 · the lower exists in the records | A hand join through the reader at caps 12 and 48 and one timed window, then eight tapes per arm → a depth-two credit joining the constituents, confirmed independently, or none on eight tapes with at least 100 writes on outputs of different constituents | Selected · awaiting go-ahead |
| 2 | What stops a reading being paid: the offers, the gate, or the reading's own word | 2/3 · says whether recurrence needs a new law or only new readings | 3/3 · no new tape; the census rows hold it | Accepted → credited → first failing test by class from the stored old-write rows; the first birth at which each credited word has no state; distinct readings by band → live readings constant over the last two checkpoints, or still falling at 1,100 names | Alternative · deferred |
| 3 | One law for both: the base keeps growing while the upper writes | 3/3 · the candidate law for joins at every depth recurring | 2/3 · needs a growing-reading reader and a registered mixing chance | After #2, four tapes read as the base grows → credits per 100 fresh base names level within a factor 1.5 over two doublings, or falling | Alternative · deferred |
| 4 | Can neighbour moves alone pay a join of two separate parts? | 2/3 · tests the draw's reach | 2/3 · bounded search | From two depth-one closings sharing an operand on bare seed 1, search the neighbour-legal sequences within six further births → one confirmed depth-two credit, or every sequence failing, tabulated by test | Alternative · deferred |
| 5 | Leftovers: counting tests in the record, offers banded by names at the offer, the 31 near-misses at cap 48, the carried items of the regrade study | 1/3 | 3/3 | Each item filled | Alternative · deferred |

These are the advisor's directions and ratings, merged with its directions from the regrade study and checked against the records. **#1** is the only route here to a native depth two. The neighbour draw cannot serve as its arm, because every write it makes joins names that share a knot with a common name, so it can never join two parts that share no name. The rule against upper knots wholly on the originals is a new scaffold that challenges A461's "keep the lower fixed". **#2** is cheap and can run beside #1; it decides whether #3 is needed. **#3** challenges A461's joint-law clause. **#4** is new tonight. **#5** counts as one. The advisor's credences: a depth-two credit joining the constituents in #1, about 0.4; in #2, at least half of the late two-original credits repeating an earlier reading, about 0.65. I agree with the order.

**Corrections:** One Narrowing after the referee: the significance of the bare-lower difference was reported as "not significant" where the frozen tape test gives p = 0.029 (borderline), and three entries stated the difference as established; also the new-credit count and one false reason. [Corrections log](../../docs/CORRECTIONS.md) · [Referee report](referee-R1/report.md)
**Goals:** G17 and G18 checkpoint (the obstruction is partly the draw's, computed).
**Assumptions:** A465, the neighbour third, is new as a named weighting beside A428. A461's first registered challenge has now been run, and its result is mixed.
**Scaffolds:**
- **What was varied.** This study tests A461's draw of the third under a second choice (A465). The rate of thinning differs on the point estimates, borderline in significance, so part of the earlier result may be about the draw.
- **What was not varied.** The built lower and the reader (A464). The ten-birth start is not a sample of A465, since its archived old births are not neighbour moves, so the bare-lower tapes are the clean test.
**Advisor:** Fable 5.2 reviewed this design before freezing, together with the regrade study (it chose the 'either' neighbour rule and wrote the prediction). At the close it confirmed the counts, corrected five statements in the finding (the new-credit count, the significance of the bare-lower difference, the offer-log faults, the unscripted differences file, and the after-ten start not being a sample of this draw), and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
