# Every reported join is built from valid parts; most of the reader's own depth-two credits are not; no join's output goes one layer up on the stored readings

**Every depth-two join counted so far passes a part-by-part guard: 52 distinct joins, or 67 counting the archived join once on each of its 16 tapes.** The reader's own depth-two credits mostly fail: of 25 distinct credits, 4 pass and 21 fail (19 of 40 pass counting the archived join on each tape). The 21 failures are all 7 in the missing-cells study, 13 of 14 in the spare-bits study, and the one-law credit at birth 545. Its cap-48 credit of the join at birth 96 fails too. No reported join changes, since every join was counted through the pairing ladder, whose parts are stored credited readings. What is corrected are the statements that cited the reader's own credits. The referee's own code reproduces every verdict, and its wider search for parents finds no valid part the guard missed. [Guard](guard.py) · [Results](guard.json) · [Cap-48 reading](guard_cap48.json) · [Referee](referee-R1/report.md)

| Items | Count (distinct) | Pass | Why the others fail |
|---|---:|---:|---|
| Joins counted through the ladder | 67 (52) | 67 (52) | — |
| Reader credits: the archived join at birth 10 on the running-closings and neighbour-third tapes | 16 (1) | 16 (1) | — |
| Reader credits: two constituents (births 263 and 106) | 2 | 2 | — |
| Reader credits: missing cells | 7 | 0 | a parent's operand is read directly on the panel |
| Reader credits: spare bits | 14 | 1 | an operand read directly (9); an operand that is not the output of any earlier closing (3); an operand whose only closing reads an original directly (1) |
| Reader credit: one law, birth 545 | 1 | 0 | an operand read directly |
| The reader's cap-48 reading of birth 96 | 1 | 0 | an operand read directly in both parents |

**The guard.** For each item, the write (x, y, z) has a panel, a lost word and four lower causes. Its parents are the earlier census closings with output x or y whose omission alone brings the word back. For each parent closing (a, b, out) at birth p, the guard requires:
- **Direct.** Neither a nor b is a measured name of the panel.
- **Forced.** With the panel's originals at the word's values, a and b are forced equal on the stage before the write.
- **Causes.** Each of a and b has at least one of the item's lower causes whose omission alone unforces it, and the two parents' cause sets are disjoint, two on each side.
- **At its birth.** A minimal set of panel originals forcing a and b before birth p, found by one pass of removal, gives with out a panel that is full before p and loses exactly its word and complement at p.

It refuses the one-law credit at birth 545 and accepts the archived join and the join at birth 96. Three of its choices are narrower than the definition or could misfire on other data: parents are restricted to necessary census closings, the set at the parent's birth is minimal rather than least, and outputs are assigned by membership in the knot. The referee checked that none of them changes a verdict here: every accepted item has a unique valid pair of parents.

**A reading choice the guard makes (A472).** The guard takes a part to be a closing whose two operands each have a lower cause of their own, which is the archived form. It does not follow an operand back one fresh birth. The advisor found two refused credits that would pass the part tests under a looser reading. In each, an operand is a fresh name born on a closing's output and an original read on the panel.
- **Spare bits, 94 at 1/2, seed 19, birth 316.** 158 was born on (26, 97), and 97 is the output of the closing (22, 38, 97); 162 was born on (40, 123), and 123 is the output of (54, 55, 123). The write passes the panel, table, four causes, both closings' omissions and four-to-three, and its pair was never held. Under the looser reading it would be a join, adding a seventh tape of 32 to that arm.
- **Spare bits, 94 at 7/10, seed 9, birth 384.** It fails four-to-three under either reading: its pair was held through original 2.

The correction's counts hold under the archived form. Under the looser reading, one of the 21 would pass.

**How the reader goes wrong (A464): three routes.**
1. It stamps a credited closing's depth on every support built through that closing, even from supports of its operands on other panels, an original read directly included.
2. A fresh birth on a closing's output inherits that closing's depth.
3. Its 2^(d−1) causes per side need not include a cause for each operand of the side's closing. At the missing-cells credit (94 closed, seed 15, birth 162), causes 66 and 68 both unforce one operand while the other, 55, is read directly.

A fix to the reader must cover all three.

**What is corrected.**
- **The cap-48 credit of birth 96.** In both of its parents an operand is read directly: 4 in (4, 6, 101), and 50 in (50, 77, 108). Three records, A468's history and the goals doc cited it as a second witness of that join; they now say it fails the guard. The join stands on its stored readings.
- **The missing-cells finding** had said three reader-only readings pass every test the ladder ran. They fail the guard, as do that study's other four reader credits.
- **A prediction outcome there,** "5 reader depth-two credits on 35 tapes", now reads none valid.

**Not shown.**
- **Other readings of refused writes.** The guard checks parts against the item's own panel and causes; it does not look for another valid reading of a write whose reader reading fails. Five such writes are ladder joins, valid through their stored readings: missing cells, closed 94 seed 33 birth 77 and seed 42 birth 40; spare bits, 139 at 7/10 seed 2 birth 310; and spare bits, 94 at 1/2 seed 26 birth 210 and seed 30 birth 252.
- **Credits not guarded.** These include the reader's credits of the archived joins in other studies' controls (the two-constituents control at depths 2 and 3, the regrade's cap-48 control) and the 39 credits of the running-closings pilot reader.

## One layer up

**On the stored readings, no join's output goes one layer up within the reaches read.** [Script](layer_up.py) · [Results](layer_up.json)

**Depth three.** Twelve pairs of joins lie on one tape: one at old-third chance 1/2 (94-original lower, seed 26, births 210 and 348) and eleven on the closed and span arms.
- **Incompatible.** One pair shares a parent and its causes (the span joins).
- **No common state.** In ten pairs, the two joins' stored readings cannot hold in one state at all.
- **A dead word.** In the eleventh (139 closed, seed 2, joins 144 and 232), the merged panel has a dead word. The referee probed a sub-panel: join 232's own five originals force both outputs and form a full panel. But that sub-panel reaches one output only through join 232, with the other output's four lower causes, so it gives no two separate parts.

So no depth-three reading is built from the joins' stored readings. Sub-panels and other readings were not searched.

**A join's output as a part.** 123 later old writes hold a join's output with an upper-born name, 3 of them after the 1/2 joins. The join's depth-two reading was paired, as one part, with every stored reading of another name of the write as the other. None reaches a full panel:
- 67 lack a full panel before the write;
- 41 have no stored reading of another name;
- 15 have no compatible pairing.

**Outputs are reused, at depth one.** A join's output is sometimes an operand of a later join, through an earlier depth-one closing of that name.
- At 139 closed, seed 5, the join at birth 251 has as an operand 163, the output of the join at 171, paid through 163's closing at birth 134.
- At 94 closed, seed 33, name 109 is the output of two joins (births 77 and 94), then an operand of a third (165), through its closing at birth 92.

At both writes the joins' depth-two readings fail as parts, and the other operands (142 and 95) have only depth-one readings, so under the reader's rule (one plus the shallower part) depth could not reach three there. Names are closed and joined again and again without depth climbing.

**Not shown.** Writes the law could make but did not were not tested, except the depth-three writes on the merged stored readings. The other study's readiness probe was not run.
