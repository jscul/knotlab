# Credited closings thin out on running uppers over the 47-original lower

**On twelve running uppers over the 47-original lower, credited closings fall from 210 between 300 and 600 names to 115 between 600 and 1,200, a ratio of 0.55. The ratio is below one on 11 of the 12 tapes.** Under the frozen rule this reads as stopping, meaning finitely many closings on one history. No tape credited a depth-two join among its own births: the only depth-two credits are the built join of the ten-birth start, read again on each after-ten tape. None of depth three anywhere. The 139-original tape was cut at 750 names; within that window it declines only about like one over the width. These are computed readings of single histories under A461 and A428, made with a reader that is a lower bound for one-step forcing within its caps. They are not frequencies. [Frozen instrument](../instrument.md) · [Band summary](summary.json) · [Reader](../reader/closings.py)

| Tape (47 originals) | Start | ≤ 300 names | 300–600 | 600–1,200 | Ratio | Names with a support at end |
|---|---|---:|---:|---:|---:|---|
| run_47 seed 1 | bare lower | 106 | 28 | 11 | 0.39 | 1,089 / 1,134 |
| run_47 seed 2 | bare lower | 84 | 19 | 9 | 0.47 | 1,053 / 1,122 |
| run_47 seed 3 | bare lower | 88 | 15 | 5 | 0.33 | 1,054 / 1,140 |
| run_47 seed 4 | bare lower | 75 | 4 | 1 | 0.25 | 1,061 / 1,156 |
| after-ten seed 1 | ten archived births | 102 | 19 | 10 | 0.53 | 1,082 / 1,159 |
| after-ten seed 2 | ten archived births | 93 | 16 | 12 | 0.75 | 1,062 / 1,147 |
| after-ten seed 3 | ten archived births | 124 | 25 | 18 | 0.72 | 1,032 / 1,120 |
| after-ten seed 4 | ten archived births | 113 | 9 | 12 | 1.33 | 1,072 / 1,153 |
| after-ten seed 5 | ten archived births | 109 | 27 | 9 | 0.33 | 1,038 / 1,133 |
| after-ten seed 6 | ten archived births | 80 | 20 | 12 | 0.60 | 1,000 / 1,133 |
| after-ten seed 7 | ten archived births | 80 | 13 | 9 | 0.69 | 951 / 1,125 |
| after-ten seed 8 | ten archived births | 96 | 15 | 7 | 0.47 | 1,054 / 1,149 |
| **Pooled** | | **1,150** | **210** | **115** | **0.55** | |

The columns count credited closings by the number of names present when each was written.

| Class, pooled | 300–600 | 600–1,200 | Ratio | Read? |
|---|---:|---:|---:|---|
| All credited closings | 210 | 115 | 0.55 | yes |
| Depth one, re-closing (operands already shared a knot) | 137 | 85 | 0.62 | yes |
| Depth one, new | 73 | 30 | 0.41 | no, fewer than 100 events |
| Depth two | 0 | 0 | — | 8 credits, all the built join at birth 10 |

**What the ratio means.** By Lévy's criterion, closings recur forever exactly when their summed next-draw chance diverges. A fixed number of credited spellings at the next draw gives closings per fresh birth falling like one over the square of the width, so the band ratio is about one half and the sum converges. A number of spellings growing like the width gives a ratio of one and a sum that diverges slowly. The pooled 0.55 sits on the first reading. The frozen prediction placed the pooled ratio in [0.35, 0.7] for all closings and for both depth-one classes, with no class bounded below. Both parts hold, although the depth-one new class falls under the 100-event threshold for reading it. [Prediction](../instrument.md)

**The 139-original tape.** It reached 1,750 births and 750 names before its one-hour limit stopped it without writing its file. Its log gives 30, 71, 64, 57, 44, 39 and 26 credited closings per 250 births at 173 to 750 names. From 268 to 750 names the count falls by about the same factor as the width grows, which is the harmonic shape. With 139 originals, 750 names is only 5.4 names per original. It is reported apart, as the instrument says. At equal names per original the two lowers also differ: at 2.7 to 5.4 names per original, credits times names already fall on the 47-original tapes (about 7,900 to 5,300 to 3,400), while the 139-original tape stays near 19,000 to 26,600 across its window (referee). So the difference is not only one of reach. [Log](run_139_s1_b2500.log)

**How strict the credits are.**
- **Sample.** A seeded share of credits also ran two tests of the archived paid standard. The seed restarts on each tape, so the same positions were drawn on all twelve: 256 of 1,475 credits (17.4%), of which only 47 fall in the two bands that decide the ratio.
- **Original operand.** 250 of them have an original as one operand. There the four-to-three test cannot apply, as in the archived depth-one census, and 247 of the 250 pass the complete-original sibling.
- **Both operands upper-born.** Of the 6 such closings, 5 pass both tests.
- **Not run.** The matched true/fresh comparisons, the parent omissions at a common complete original and source-only reimposition were not run. The credits are therefore a reading of the paid standard, not the standard itself.
- **Demotions.** Fifteen candidates were moved from nominal depth two to depth one because they had fewer than four separately necessary lower knots.

[Strict sample](summary.json) · [Census records](.)

**Coverage and limits.**
- **Supports.** At the end of each tape, 84% to 96% of upper-born names carry a support; supports are not tested for a state, so this is an upper count.
- **What can be missed.** Closings forced only through uncredited old writes, or by more than 13 measured originals, are not seen.
- **Range.** The widths reach about 1,200 names.
- **Lowers.** Twelve of the tapes share one built lower, and eight of them also share one built ten-birth start.

**Cost.** The eight new tapes took 6 to 9 minutes each to grow, the four stored ones about 5. Each census took 10 to 20 minutes on a machine running other studies, five at a time, at one core and 4 GiB each.
