# One depth-two join on a tape's own births passes four-to-three; the reader's cap had hidden it

**Pairing every stored reading of each operand, across the 177 rows that the frozen reader read at nominal depth two in 40 stored censuses, finds one depth-two join on a tape's own births that passes all six tests, including the archived four-to-three test.** These are all the archived paid standard's tests that were run; its matched true/fresh comparisons were not. It lies on the closed arm of the built two-constituent lower (A468), seed 1, at birth 96 (126 names), write (101, 108, 110). 101 is paid at birth 31 from constituent A's originals 3, 4 and 5, and 108 at birth 49 from constituent B's 4, 51 and 72. The write loses exactly the word 111111 on 3, 4, 5, 51, 72 and 110, and its complement. Each of the four lower causes 2, 4, 58 and 100 returns the word, and so does each parent closing. The pair (101, 108) shared no knot before. A recheck with separately written code passes every test, and so does the referee's own code. The reader credited this write only at depth one, by another reading: at birth 95 its support book, capped at 12 readings per name and value, held neither part's reading. With a book of 48 readings the frozen reader credits the same write at depth two, by yet another reading that also passes four-to-three (referee). [Referee](../TWO-CONSTITUENTS-20261208-001/referee-R1/report.md) All of this is computed on single histories under A461 and A428. [Instrument](instrument.md) · [Recheck](recheck.json) · [Rows](rows/TWO_closed_s1.json)

| Census (rows read at nominal depth two) | No pairing or incompatible | No full panel | Table | Causes | Four-to-three | Passes all six |
|---|---:|---:|---:|---:|---:|---:|
| Two constituents, closed (95) | 3 | 76 | 8 | 2 | 5 | **1** |
| Two constituents, open (20) | 1 | 18 | 1 | 0 | 0 | 0 |
| Running closings, 47 originals (15, plus 8 built joins) | 0 | 15 | 0 | 0 | 0 | 0 (8 built) |
| Neighbour third, 47 originals (31, plus 8 built joins) | 2 | 22 | 3 | 4 | 0 | 0 (8 built) |

Each row is counted at the first test failed by its furthest-reaching pairing. *No full panel:* the merged word already had no state before the write. *Table:* the write loses more than the word and its complement. *Causes:* some lower cause does not bring the word back. All 16 built joins at birth 10 pass all six tests, as the positive control requires. The two depth-two credits of the two-constituents study reach the parent omissions and fail four-to-three, as before. Across all 1,542 pairings, 232 are incompatible, 1,250 have no full panel, 28 fail the table, 9 fail the causes, 6 fail four-to-three and 17 pass. [Script](pairings.py) · [Recheck script](recheck.py)

*Deviation.* The frozen script took its full-panel and table rungs from one pass that stops at the first failing word, so a pairing whose first failing word failed the table could also lack a full panel. The referee of the two-constituents study found this on the other readings of birth 263. The table above is from a rerun that checks every word for a state before the write first, and otherwise runs the frozen script unchanged. The frozen script's own table gave 97 rows without a full panel and 46 failing the table. No row's outcome beyond the table rung changes. [Rerun](ladder_v2.py) · [Frozen rows](rows) · [Rerun rows](rows_v2)

**What four-to-three separates.** Six rows on the closed arm pass the independent check and the parent omissions. In five of them, the operand pair already shared a knot whose third name is an original (13, 17, 18, 42 and 54), and all five fail four-to-three. In the sixth, birth 96, the pair shared no knot, and it passes. At any complete original, a pair held with an original third has at most three values, so the test fails by arithmetic. The rows show that this is the only thing stopping those five.

**Why the reader missed it.** The reader keeps at most 12 readings for each name and value, preferring those with fewer upper knots. Before birth 96, 101 had been the output of credited closings at births 17, 24 and 31, and 108 at 39, 47, 49 and 70. At birth 95 the reader's twelve kept readings for each were mostly through the first of these closings. Through births 31 and 49 it kept only the operands' own one-letter readings, which have no lower cause. So the reader read the write through a candidate whose parts gave only two separately returning causes, and credited depth one. This is a limit of the reader (A464), not of the tape.

**Further checks (advisor's).** The join also passes these archived checks [(checks)](checks96.json):
- four-to-three with the shared original 4 pinned at the word's value, as the archive pins it;
- each parent closing cut at a complete original shared with the stage before the write;
- the panel widened by the separator 47: full before, and exactly the four words carrying the word or its complement lost after;
- the complete-original sibling of parent B at its own birth.

It survives on the six births alone: the bare lower, then 101 born on (77, 78) at birth 10, 108 on (66, 67) at 28, the closing (1, 2, 101) at 31, 110 born on (66, 108) at 41, the closing (50, 77, 108) at 49, and the join at 96. The join holds by its reading, not by birth: 101 was born on two of constituent B's originals and also has a reading through B (birth 24). By names, the write re-closes (108, 110), which was held with original 66. That is the built join's two-birth pattern: 110 born on one operand, then the old write paid through the pair (108, 110). [Script](checks96.py)

**The frozen prediction.** At least one more depth-two reading among the demoted rows (credence 0.6, the advisor's): holds. Birth 96 was a demoted row.

**What it changes.** The two-constituents study said that at the archived paid standard neither arm shows a depth-two join. That is wrong for the closed arm, and it is corrected. On the open arm and on the 47-original lower, no pairing of stored readings passes all six tests. There the reader's zero survives this check, but only as a statement about the readings a capped reader stored.

**Not shown.** The pairings use only readings the reader stored: one per credited write, at the frozen caps. The reader at a cap of 48 finds readings these pairings do not. Parts whose output is forced through a fresh name's birth knot, and readings beyond the caps, are not tried, so the open arm's and the 47-original lower's zeros are bounded by the same book. The matched true/fresh comparisons of the archived standard were not run. The join lies on a built lower, under a written rule (A468), on one tape of eight. Nothing here gives a rate.

**Cost.** The forty censuses took 6.5 seconds on eight cores, and the recheck a few seconds.
