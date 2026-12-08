# Does the depth-two join survive a different lower and a different rule?

## Final report as sent

**It survives a different lower: under the closed rule, depth-two joins passing the ladder's six tests appear on the 139-original lower, which the law grew, on 5 of 8 tapes.** On the built 94-original lower they appear on 13 of 35 further tapes by 300 births. Under the span rule they appear on 1 of 8 tapes, and those tapes do write knots wholly on the originals. Among pairings of a capped reader's stored readings none appear on the open arms: 0 of 35 tapes, and 0 of 8 on the 139-original lower, added after the first results. Equal births are not equal opportunity there. The open upper spends a third of its births on knots among the originals and stores fewer readings, so the join is not shown to need the closed rule. The 47-original lower alone has none on 8 tapes (undecided). The complete-original sibling fails for 3 of the 30 joins. Computed; refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · the depth-two join on other lowers and rules | **Status:** Successful · computed, refereed (confirmed with fixes) | Joins on a grown lower (5 of 8) and under a second rule (1 of 8); none on the open arms read |
| Local direction · depth two read off running uppers | Continue | 31 joins on four arms, a rule-separated contrast, and a candidate variable (spare bits) |
| Broader exploration · native depth two | Narrowed | Not tied to the built lower; still under written rules, on stopped lowers |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed) | Depth-two joins recur across seeds and lowers on their own births (G18); their rate depends on the rule (G17) |

**What was run.**
- **Tapes and reading.** Eight tapes each of three new cells (closed 47, closed 139, span 94), 35 more seeds each of closed and open 94, and eight open 139 tapes added after the first results. Each was read with the frozen reader, then the pairing ladder, then the separate recheck. The generator reproduces the stored closed seed-1 tape exactly.
- **Cut.** The batch was cut at its two-hour limit: seeds 44 to 64 were not run, and the 139-original censuses stopped at 75 minutes.

[Generator](gen_cells.py) · [Reading](read_cells.py)

| Arm | Tapes with a join | Rows at nominal depth two | Fisher against its open arm |
|---|---:|---:|---|
| Closed 94, seeds 9–43 | 13 of 35 (12 with the sibling) | 126 | 3 × 10⁻⁵ |
| Open 94, seeds 9–43 | 0 of 35 | 15 | — |
| Closed 139 (grown) | 5 of 8 | 53 | 0.013, post hoc |
| Open 139 (added) | 0 of 8 | 30 | — |
| Span 94 (A469) | 1 of 8 | 46 | 0.19 against open 94 |
| Closed 47 | 0 of 8 | 39 | undecided |

**The frozen predictions.** Nine of fifteen fell on the right side of a half; the mean squared error is 0.25, no better than a coin (the advisor's own scoring). The misses were systematic: the advisor underrated how often the closed arms pay, and overrated how much the joins need both constituents. The full table is in the finding.

**An intuition, not evidence.** The advisor counts *spare bits*: the names minus about 0.415 per knot, where 0.415 = log₂(4/3) is the bits a not-all-equal knot removes if knots were independent. That is the first-moment count of the random-constraint literature (Achlioptas and Moore on not-all-equal satisfiability). What it adds here is a clock for when joins can still form. Checked against the records: 29 of the 31 joins, birth 96 included, arise while it is at least 16 (range 7 to 56). By the advisor's count it runs down to about zero by birth 300 on the open tapes, which spend it on the originals, and stays above 16 on the closed tapes. Read this way, the closed rule matters because it keeps spare bits for the upper, not because it keeps the upper off the originals. Within an arm the count is nearly a clock, so only the arm contrasts test it. *Corrected after the close:* the spare-bits study tested this reading and it fails as an explanation. At equal spare bits the closed arm pays six to ten times as often per write on upper-born names, and on open uppers with a lowered old-third chance, full panels stop while spare bits stay high. [Spare bits](../SPARE-BITS-20261208-001/finding.md)

**Next step:** Research directions. The coordinator picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Spare bits as the variable, with A461's old-third chance as its knob | 3/3 · would replace the written rules by a quantity of the law (G18, G17) | 3/3 · stored rows, and one argument of the generator | Tabulate stored rows and joins by band of spare bits; then the open arm at chance 0.5 and 0.7 on the 94- and 139-original lowers, 16 seeds of 300 births → a join on at least 2 open tapes, or none while spare bits add nothing to births on the stored rows | Alternative · deferred |
| 2 | The open arm read fairly | 2/3 · decides whether the open zero is the arm's or the reader's | 3/3 | A ladder over every write with stored readings, the reader's own depth-two readings through the parent omissions, open 94 to 600 births, and the base widened by the upper's knots among the originals → one join on an open tape, or none with at least 100 rows laddered | Alternative · deferred |
| 3 | A depth-two output one layer up, on the 31 joins | 3/3 · compounding of newness on a tape's own births (G18) | 2/3 · needs the joins' pairings as readings | List every later write holding a join's free name with another output; ladder at depth three with the join as a part → one passing, or none with first failing rungs tabulated | Alternative · deferred |
| 4 | The join inside one constituent | 2/3 · whether a 47-original lower can carry one | 3/3 | The two constituent-A joins as their births alone on the 47-original lower; then 32 more closed 47 seeds of 150 births → pass, or a named failing test | Alternative · deferred |
| 5 | One law on one history that keeps spare bits | 3/3 · removes the stopped lower (A461) | 2/3 | After #1: the upper law alone (A467) at a chance that keeps spare bits from falling, read by prefixes (A466) with the ladder → depth two at two prefixes of one history, or none on eight | Alternative · deferred |
| 6 | A reader with no book (lost words by solver) | 2/3 · would make every zero about the tapes | 2/3 | For each old write on two upper-born names → reproduce the 31 joins, then run on the open tapes | Alternative · deferred |
| 7 | The closed rule on the 376-original lower | 2/3 | 1/3 · reader cost | Time 100 births first | Alternative · deferred |
| 8 | Leftovers: the least knots that tie (108, 121) at closed seed 21 birth 260; joins counted by pair of outputs; the matched true/fresh comparisons | 1/3 | 3/3 | Each filled | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks against the code and records:
- **Spare bits.** Its figure of 29 of 31 joins at 16 or more spare bits is correct when recomputed from the tapes (range 7.1 to 55.6, against its 6.7 to 55.2).
- **The two counterexamples.** The span cell's knots on the originals, and the two joins wholly inside constituent A, were found independently by the referee.
- **The open arm's expected count.** Its estimate of about 2.6 paying open tapes under a square law is its own arithmetic, unverified.
- **#1 is the cheapest test** that could turn A468 from a scaffold into a statement about the law. It needs only the generator's existing chance argument.
- **#2 and #6 may overlap** the other thread's reader-free test of depth-two readiness, so I would hand them there.
- **Where I differ.** I would run #4's first step (minutes) beside #1, since it settles the 47-original reading cheaply.

**Corrections:** None to earlier records. The finding was rewritten before it left the session, after the referee and the advisor refuted its first headline ("only when the upper keeps off the originals").
**Goals:** G18 and G17 checkpoint: capability gained (computed).
**Assumptions:**
- **A469 (the span rule) is new**, a scaffold, and is tested here. It is a different rule from A468, not a narrower one.
- **A468's history** records the test on other lowers.
- **A461, A428 and A464** are unchanged.

**Scaffolds:**
- **The built lower.** The join survives replacing it by the grown 139-original lower, so the result is about the model under the rule, not about the built lower.
- **The closed rule (A468).** Joins appear under it and under A469, and none on the open arms read. That is not shown to be a need: opportunity is unequal and the reader's book is smaller there. Direction #1 would test it by a quantity of the law.
- **The reader (A464) and its stored readings.** Every zero is bounded by them.
- **Seeds and cuts.** These are recorded as deviations.

The model is expected to replace both written rules: a law that keeps spare bits for the upper would replace them, and a lower that keeps growing would replace the stopped lower.

**Advisor:** Fable 5.2 designed this study at the two-constituents close. Before any result, it added predictions at the pairing study's close. At this close it:
- refuted the first headline from the span cell;
- found the unequal opportunity of the 94-original arms and the reader's narrower ladder;
- found the two joins inside one constituent;
- proposed spare bits as the variable;
- scored its predictions (nine of fifteen on the right side of a half);
- wrote the directions.

[Hivemind](../../docs/ADVISOR_HIVEMIND.md)
