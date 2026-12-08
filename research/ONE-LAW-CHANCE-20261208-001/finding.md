# One law alone shows no depth-two join in 48 histories, at any chance tried

**When one law grows everything from the single knot and each history is read against its own first 100 names up to name 500, no depth-two join appears at any old-third chance tried.** There are 16 histories each at the registered 9/10, at 1/2 and at 3/10. The pairing ladder finds none. The reader credits depth two once, at 1/2, seed 5, birth 545, and that write passes the six tests, but it is not a join: one of its two parts is not a credited depth-one reading. By the frozen rule no arm pays, so whether joins are about the model or the weighting is not separated. The design was weak for that question. Calling the joins "about the weighting" needed at least 5 of 16 against none, and at the rates of the stopped-lower arms, 2 of 16 would have appeared only with chance 0.45 to 0.83. So the zeros are weak evidence, and every one is bounded by the reader's stored readings (A464). All of this is computed on single histories. [Instrument](instrument.md) · [Counts](cells.json) · [The credit at 545](reader_join.json) · [Referee](referee-R1/report.md)

| Chance | Histories | Births read after name 100 | Lower at 100 names | Rows at nominal depth two | No full panel | Joins |
|---|---:|---|---|---:|---:|---:|
| 9/10 (registered) | 16 (3 cut at 45 minutes, at 455–472 names) | 950–1,113 | 243–333 knots | 89 | 84 | 0 |
| 1/2 | 16 | 669–743 | 138–162 knots | 57 | 52 | 0 (one reader credit, not a join) |
| 3/10 | 16 | 518–588 | 114–132 knots | 21 | 14 | 0 |

**The reader's credit at birth 545.**
- **The write.** (130, 135, 255) loses exactly the word 10011000 on originals 17, 21, 36, 39, 41, 49 and 86 with 255, and its complement.
- **The six tests pass.** The panel is full before the write. Each of the lower causes 55, 61, 114 and 122 returns the word, and so does omitting the closing at birth 172 or at birth 205. Four-to-three and the sibling pass, and the pair had never shared a knot. This was checked by separate code and by the referee's own code.
- **The 135 part is valid.** Its side reads 21, 49 and 86 through causes 114 and 122 and the closing at birth 172 (28, 42, 135). That is a valid depth-one reading at its birth, though not the one stored there.
- **The 130 part is not.** Its side reads 17, 36 and 41 through causes 55 and 61, forcing 45, and reads the other operand, 39, directly on the panel. Through the closing at birth 205 (39, 45, 130), one of that closing's two operands then has no lower cause. The reader's own rule would not credit that reading at birth 205. It counts it at depth one only because it hands a closing's credited depth, earned on another panel (causes 51 and 66), to every reading built through that closing.

The check script was written after the census, with the parents taken from the tape, outside the frozen instrument. So the six tests do not check that each part is itself a credited depth-one reading. The ladder's joins satisfy that by construction, since their parts are stored credited readings; a reader-found credit must be checked separately. This is recorded against A464. [Check](check_reader_join.py)

**Stalls.**
- *At 9/10:* about half of the seeds stall at birth 3, as in the stored records: 9 of the first 17, and 4 of seeds 17 to 34. Seeds 28 to 34 were grown but not used.
- *At 1/2 and 3/10:* no seed stalls.

**Against the stopped-lower arms of the spare-bits study.** Only chance 1/2 is shared with them, since 7/10 was not run on one law and 3/10 not on a stopped lower. At 1/2 the stopped lowers gave joins on 6 of 32 tapes each.
- *Per tape, the difference is not shown:* 0 of 16 against 6 of 32, one-sided p = 0.055 to 0.074.
- *At the full-panel rung it is shown.* At 1/2, none of the 57 one-law rows has a full panel before the write, against 19 of 73 and 12 of 32 on the stopped lowers.
- *That contrast is confounded.* It is mixed with the lower's density (1.50 knots per name here, 1.18 there), with later births, and with a lower that is not stopped here.
- *Opportunity is not the cause.* The one-law arm at 1/2 had more writes on three upper-born names (552 on 16 histories) than either stopped arm (320 and 168 on 32 tapes).

**The advisor's frozen prediction.** At 3/10, a join among the first three histories (0.5): fails.

**A hypothesis about the lower (the advisor's, unverified).** The built lower has no pair of originals in more than two knots. Law A's own first names are knotted to one another: on the 1/2 seed-5 lower, pair (1, 2) lies in six base knots and nine more pairs in four or five. Three of that tape's six best panels hold a base knot inside their measured names, so they cannot be full. That would explain the full-panel gap without the stopped lower as such.

**Not shown.**
- **One prefix and one reach.** The study reads only the first 100 names and only up to name 500. That reading choice belongs with A466 and A467.
- **Three 9/10 histories were not read to name 500.**
- **No search beyond stored readings.** Joins over readings the reader did not store were not searched for.
- **The readiness probe of the other study was not run.**

**Notes.**
- The grower's docstring still says 9/10, which is stale, because the file is frozen. The chance is its argument.
- The arms are read over the same names except for the three cut 9/10 histories.

**Cost.** Histories grew in about ten seconds each. The censuses took up to 45 minutes, at one core and 4 GiB, sixteen at a time, from 09:53 to 10:50 UTC.
