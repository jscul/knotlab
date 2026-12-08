# Does one law alone, from one knot, make depth-two joins at a lower old-third chance?

## Final report as sent

**Not within this reach: one law grown from a single knot shows no depth-two join in 48 histories, at the registered 9/10 or at 1/2 or 3/10.** Each history is read against its own first 100 names up to name 500. The pairing ladder finds none. The reader credits depth two once, at 1/2, and that write passes the six tests, but one of its parts is not a credited depth-one reading, so it is not a join. By the frozen rule no arm pays, so model against weighting is not separated, and the design was weak for that question. At 1/2, the one chance shared with the stopped lowers, the stopped lowers gave joins on 6 of 32 tapes each. Here the difference shows at the full-panel rung (0 of 57 rows against 19 of 73 and 12 of 32), not yet per tape (p = 0.055 to 0.074). So the earlier joins needed something the stopped lowers supplied, as well as the lowered chance. Computed, refereed (confirmed with fixes). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · one law alone at three chances | **Status:** Unsuccessful · computed, refereed (confirmed with fixes) | No join in 48 histories; no arm pays by the frozen rule |
| Local direction · depth two on a law's own history | Narrowed | Stored readings never make a full panel at 1/2 here, where they did on the stopped lowers |
| Broader exploration · native depth two | Obstruction learned | The lowered chance is not enough on one law's own first names, within this reach |
| G18 · how newness compounds; G17 · typical and rare meeting patterns | Obstruction learned (computed) | Joins on uppers over stopped lowers do not carry over to one law read against its first names; a reader defect found (A464) |

**What was run.**
- **Histories.** Law-A histories grown from the knot (0, 1, 2) at chance 9/10, 1/2 and 3/10, 16 each. The 9/10 arm takes the eight stored one-history seeds plus the next eight that grow. The grower reproduces the stored history.
- **Reading.** Each history was read against its first 100 names to name 500 with the frozen reader, the pairing ladder and the recheck. Three 9/10 censuses were cut at 45 minutes.
- **The reader's credit.** Its one depth-two credit was checked with separate code, and the referee then checked its parts.

[Grower](grow_chance.py) · [Tape](mk_tape.py) · [Reading](read_olc.py)

| Chance | Rows at nominal depth two | No full panel | Joins |
|---|---:|---:|---:|
| 9/10 | 89 | 84 | 0 |
| 1/2 | 57 | 52 | 0 (one reader credit, not a join) |
| 3/10 | 21 | 14 | 0 |

**The reader's defect (A464).** The reader hands a credited closing's depth to every reading built through that closing, even when the reading's own panel is not one the closing was credited on. At birth 545 one part reads an operand directly, with no lower cause on its side, so it is not a credited reading. Ladder-paid joins are not affected, because their parts are stored credited readings. Every reader-found depth-two credit should now be checked part by part.

**The frozen prediction.** At 3/10, a join among the first three histories (0.5): fails.

**Next step:** Research directions. The coordinator picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Where stored pairings fail: on the lower alone, or after the upper's writes | 2/3 · says whether the lower or the upper closes the panels (G17) | 3/3 · SAT only, stored rows | Every pairing of these 167 rows and the knob arms' rows: is its panel full on the lower alone, and if so which upper birth closes it → three shares tabled per arm | Alternative · deferred |
| 2 | A like-for-like count, and readings that avoid the most-knotted names | 2/3 (3 if an arm then pays) | 3/3 | Check the 21 reader credits part by part; then feed the reader's kept supports to the ladder, or break ties toward names in fewest knots, on the 32 lowered tapes; then 48 more seeds at 1/2 → one rerun and the added seeds, with the pay rule declared first | Alternative · deferred |
| 3 | Lower by upper: untie the two chances | 2/3 (3 if the capped law pays) | 3/3 | Uppers at 1/2 and 7/10 over the stored 3/10 lowers; the built 94 under 3/10; law A refusing a fresh birth on a pair held twice → four cells of 16 tapes of 400 births | Alternative · deferred |
| 4 | A join's output one layer up | 3/3 · compounding (G18) | 2/3 | The other study's readiness probe at the stage after each join, with the join's free name as a part → none ready on 21 stages records the bound | Alternative · deferred |
| 5 | The base's size | 2/3 | 3/3 | Read the stored 1/2 histories at W = 50 and W = 200, no new growth → two readings | Alternative · deferred |
| 6 | Leftovers: the readiness probe on the lowered arms, the three cut censuses, the stall formula, the archived comparisons | 1/3 | 3/3 | Each once | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks:
- **The advisor's view of the 545 credit.** It reproduced the credit by hand but did not flag the invalid part. The referee did, with z3, and that verdict stands. Direction 2's first step would apply the same part-by-part check to every reader credit so far.
- **Its contrast at 1/2.** By old writes and by rows (chances 0.006 and 0.003) it is its own arithmetic, unverified. The referee's per-tape figure (p = 0.055 to 0.074) and full-panel figure are checked.
- **Its stall formula.** b²/((5 − 4b)(4 − 3b)) for the chance that law A reaches the four-name dead stage gives 0.445 at 9/10, against 9 of 18 seen and none of 32 at the lowered chances. It is unverified, and worth a line in G17 if it holds.
- **Its hypothesis on the lower's knotting.** It is the most concrete lead (see the finding). Direction 1 tests it directly and cheaply.
- **Where I differ.** I would run #1 first: it is SAT-only on stored rows, and it decides whether #3 is worth growing.

**Corrections:** None to earlier records. The reader credit at 545 was never published as a join. A464's history records the defect, and the missing-cells finding now says its three reader-only readings were not checked part by part.
**Goals:** G18 and G17 checkpoint (obstruction learned, computed).
**Assumptions:** A464's history records the depth-inheritance defect. A470 is tested on one law alone, without a join at 1/2. A466 and A467 are unchanged, and reading to name 500 is a reading choice under them.
**Scaffolds:**
- **The chance (A470).** It is tested on one law: lowering the chance alone does not make joins within this reach.
- **The reading against the first 100 names (A466, A467).** W was not varied (#5).
- **The reader (A464).** It bounds every zero, and it has a second defect.
- **What should replace them.** A law whose own lower supplies loosely knotted names, if #1 and #3 find that this is what the stopped lowers supplied.

**Advisor:** Fable 5.2 proposed this direction at the spare-bits close. At this close it:
- read the two settings as one law differing only in the lower;
- found the knotting of law A's first names;
- derived the stall formula;
- wrote the directions.

It did not catch the invalid part, which the referee did. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
