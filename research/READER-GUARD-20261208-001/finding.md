# Every reported depth-two join is built from valid parts; most of the reader's own depth-two credits are not

**All 67 ladder-paid depth-two joins pass a part-by-part guard. Of the reader's own 40 depth-two credits, 19 pass (the 18 on the running-closings, neighbour-third and two-constituents tapes, and one spare-bits credit) and 21 fail.** The 67 joins are the 16 built joins, the join at birth 96, the 30 missing-cells joins and the 20 spare-bits joins. The 21 failures are all 7 in the missing-cells study, 13 of 14 in the spare-bits study, and the one-law credit at birth 545. Most fail because an operand of a parent closing is read directly on the panel, so it has no lower cause of its own; the rest have an operand with no single necessary parent closing. This is the reader defect found in the one-law study (A464): it hands a closing's depth to readings built through it on other panels. No reported join changes, since every join was counted through the ladder, whose parts are stored credited readings. What changes are the statements made about the reader's own depth-two credits, corrected below. [Guard](guard.py) · [Results](guard.json)

| Items | Count | Pass the guard | Main reason for failing |
|---|---:|---:|---|
| Ladder-paid joins (pairing study, missing cells, spare bits) | 67 | **67** | — |
| Reader credits at depth two: running closings and neighbour third (the built join at birth 10) | 16 | 16 | — |
| Reader credits: two constituents (births 263 and 106) | 2 | 2 | — |
| Reader credits: missing cells | 7 | 0 | an operand read directly |
| Reader credits: spare bits | 14 | 1 | an operand read directly (9), or no single necessary parent for an operand (4) |
| Reader credit: one law, birth 545 | 1 | 0 | an operand read directly |
| The reader's cap-48 reading of birth 96 (referee's rerun) | 1 | 0 | an operand read directly in both parents |

**The guard.** For each item, the write (x, y, z) is read on its panel with its lost word and four lower causes. The parents are the earlier closings whose output is x or y and whose omission alone brings the word back. For each parent closing (a, b, out) at birth p, the guard requires:
- **Direct.** Neither a nor b is a measured name of the panel.
- **Forced.** With the panel's originals at the word's values, a and b are forced equal on the stage before the write.
- **Causes.** Each of a and b has at least one of the item's lower causes whose omission alone unforces it, and the two parents' cause sets are disjoint, two on each side.
- **At its birth.** The least set of panel originals forcing a and b before birth p gives, with out, a panel that is full before p and loses exactly its word and complement at p.

The guard derives everything from the item itself, not from stored readings, and uses its own encoding and solver.

**Controls.** It refuses the one-law credit at birth 545, which the referee of that study showed invalid with its own code. It accepts the archived built join and the join at birth 96, both through the parts the referees checked by hand.

**What is corrected.**
- **The reader's cap-48 credit of birth 96** fails the guard. In both of its parents an operand is read directly: original 4 in the closing (4, 6, 101), and original 50 in (50, 77, 108). The pairing and two-constituents records, A468's history and the goals doc had cited it as a second witness of that join; they are corrected. The join at birth 96 stands on its stored readings.
- **The missing-cells finding** had said three reader-only readings pass every test the ladder ran. They fail the guard, as do the study's other four reader credits. None was counted as a join.
- **A prediction outcome.** "5 to 40 reader depth-two credits on 64 closed tapes", recorded as 5 on 35, now reads: none valid part by part.

**Not shown.** The guard checks parts against the item's own panel and causes. It does not search for other valid readings of a write whose reader reading fails: five such writes are also ladder joins, valid through their stored readings: missing cells closed 94 seed 33 birth 77 and seed 42 birth 40, and spare bits 139 at 7/10 seed 2 birth 310, and 94 at 1/2 seed 26 birth 210 and seed 30 birth 252. The matched true/fresh comparisons are still not run.
