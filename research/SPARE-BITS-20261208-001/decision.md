# Do spare bits decide where depth-two joins form?

## Final report as sent

**No, not alone; but the question found depth-two joins on open uppers with no refusal rule.** With the old-third chance lowered from A428's 9/10 to 7/10 or 1/2 (scaffold A470), open A461 uppers make depth-two joins on their own births. The joins pass the ladder's six tests and the separate recheck, and appear on 3 to 6 of 32 tapes on both the built 94-original lower and the grown 139-original lower. The referee's code rebuilds all 20. Spare bits do not set the rate: at equal spare bits the closed arm pays six to ten times as often per write on upper-born names (p about 2 × 10⁻⁴ on each lower). The frozen step-1 count also refused the explanation: the 9/10 open arm should have had 13.8 and 7.0 joins and had none. The registered 9/10 still shows no join on 43 + 8 tapes, but that is consistent with a low rate. Computed, refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · spare bits as the variable, with the chance as a knob | **Status:** Partially successful · computed, refereed (confirmed with fixes) | The knob makes joins without a refusal rule; spare bits fail as the variable |
| Local direction · depth two read off running uppers | Continue | 51 joins now on seven arms; the knob acts at the full-panel rung |
| Broader exploration · native depth two | Narrowed | No refusal rule is needed, only a weighting different from A428's 9/10; the registered chance remains untested at its rate |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Capability gained (computed) | Depth-two joins on open uppers on their own births (G18); their rate depends on the weighting, not on spare bits alone (G17) |

**What was run.**
- **Step 1.** The stored arms were tabulated by spare bits (the names present minus log₂(4/3) per knot present), and the open arm's expected joins were set at the closed arm's band rates.
- **Step 2.** 128 open tapes at old-third chance 7/10 and 1/2 on both lowers, read with the frozen reader, the pairing ladder and the recheck.

The generator at 9/10 reproduces the stored open tape, and the referee reran all 128 tapes identically. [Generator](gen_knob.py) · [Bands](bands.py)

| Arm, 94-original lower, births up to 300 (advisor's count) | Tapes | Writes on three upper-born names | Rows at nominal depth two | With a full panel | Joins |
|---|---:|---:|---:|---:|---:|
| closed 9/10 | 35 | 275 | 126 | 56 | 18 |
| open 9/10 | 35 | 89 | 15 | 0 | 0 |
| open 7/10 | 32 | 94 | 38 | 6 | 4 |
| open 1/2 | 32 | 150 | 23 | 8 | 3 |

The knob acts at the full-panel rung: the open arms have similar numbers of opportunities, and differ in whether the word still has a state before the write. On 94 at 7/10, full panels stop at birth 206 while spare bits stay between 23 and 49. So spare bits rise with fresh names without freeing anything on the originals.

**The frozen predictions.** The advisor's full-panel prediction on closed rows holds. Its other two fail: a join on 2 of 16 tapes by 300 births, and at most 40 knots on the originals a tape. The frozen step-1 rule also went against its reading.

**Next step:** Research directions. The coordinator picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | One law alone, from one knot, at chance 3/10 and 1/2, read against its first names | 3/3 · removes the stopped lower and asks whether the law makes its own ready start (G18) | 3/3 · make 0.9 a parameter of the one-history grower and probe | One seed each to 1,000 births → the first actual ready write, or none at 30 checkpoints | Alternative · deferred (overlaps the one-law thread) |
| 2 | What closes the panels | 2/3 · names the clock behind the rate (G17) | 3/3 · stored rows | The 56 late rows of 94 at 7/10: is the panel full without the free name, and which births remove the word; then the closed rule at 7/10 as the intervention → one clock orders six arms, or five fail | Alternative · deferred |
| 3 | The missing controls: 9/10 open on seeds 1–32 at 400 births on both lowers; chances 0.8 and 0.6 on 94 | 2/3 · the registered chance's own rate | 3/3 | The 139-original arm first → the arms read | Alternative · deferred |
| 4 | A join's output one layer up, on the 19 tapes with a join | 3/3 · compounding (G18) | 2/3 | List the later writes holding each join's free name → none on 19 tapes | Alternative · deferred |
| 5 | The 47-original lower at 1/2 | 2/3 · a lower of one constituent | 3/3 | `gen_knob.py --lower 47`, 32 tapes → read | Alternative · deferred |
| 6 | The 1/2 tapes on to 1,000 births | 2/3 · whether joins stop or go on (G17) | 2/3 | Ladder only writes on three upper-born names → joins stop or do not | Alternative · deferred |
| 7 | Ladder all 831 writes on three upper-born names; the archived comparisons on the 20 joins | 1/3 | 3/3 | The 624 not laddered → done | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks:
- **Its explanation.** Its finding that spare bits do not carry the joins agrees with the referee's independent matched test (six- to tenfold at equal spare bits). Its table above is its own count, unverified by me.
- **Its new stand-in.** It proposes, after the fact, a count on the originals alone: originals minus 0.415 times the lower knots and upper knots wholly on the originals. Full panels appear above about 16. That is unverified, and the advisor itself says it is not the whole variable, since it is constant on the closed arms.
- **#1 overlaps the other thread's one-law study**, which already finds ready joins at about one in a million per write. I would hand it there.
- **#3 is the cheapest way** to give the registered 9/10 its own rate. #2 is cheap and comes before #1's predictions are frozen, as the advisor says.
- **Where I differ.** I would run #3 first, because it decides whether the registered law itself pays, which is what A470 stands in for.

**Corrections:** One, Not a block. The missing-cells close offered the advisor's spare-bits reading as an intuition: "the closed rule matters because it keeps spare bits for the upper". This study refutes it as an explanation, since at equal spare bits the closed arm pays six to ten times as often. [Corrections log](../../docs/CORRECTIONS.md)
**Goals:** G18 and G17 checkpoint: capability gained (computed).
**Assumptions:**
- **A470 is new:** the old-third chance lowered from 9/10, a scaffold. It replaces A468 as the scaffold under which open uppers make joins.
- **A428 is challenged:** its 9/10 is not shown to fail.
- **A461 and A464** are unchanged.

**Scaffolds:**
- **The chance (A470).** The result is about the law under a changed weighting, not under the registered one. #3 would test the registered chance itself.
- **The stopped lowers.** Both lowers stay stopped; #1 removes them.
- **The reader (A464).** Every zero is bounded by its stored readings.
- **What should replace them.** A law that makes its own ready start would replace both the chance and the stopped lower.

**Advisor:** Fable 5.2 designed this study at the missing-cells close. At this close it:
- found that the knob acts at the full-panel rung and that spare bits rise without freeing the originals;
- proposed a count on the originals as a post-hoc stand-in;
- related the stored zero to the other thread's rate of about one in a million;
- scored its predictions (one held, two failed);
- wrote the directions.

[Hivemind](../../docs/ADVISOR_HIVEMIND.md)
