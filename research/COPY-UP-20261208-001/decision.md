# Can a native (0, 2) reading be passed through two newly born names (B394 end to end)?

## Final report as sent

**B394's worked-example test passes on 16 native rows at 10 writes. On those writes the stage grows B394's six-name relation by itself, and a four-name reading then passes through two newly born names, with its missing words owed to one four-name one-pair reading. B394's own stop rule is not met, and the history differs from the example's.** An implied knot is a set the stage constrains as a whole with every part free.
- **The six-name relation grows.** "a = b and c = d force x = y = 1 − a" holds natively for both values of c = d, even with its carrier knot removed.
- **The copy is forced.** Three legal writes copy any native (0, 2) row whose tied pair is in no knot: all 111 such rows. The copy's result depends only on the lower stage, so the evidence is 16 rows at 10 writes, not the 637 copies.
- **Not met:** signed lower deletions, matched fresh controls and B394's own rosters. The old reading changes at a knot holding two of its names (the example's closing-step form), not at a disjoint mark.
- **The controls held.** Rows whose tied pair is in a knot are refused every time; rows of class (1, 1) keep all 16 words.

Computed, refereed (confirmed with fixes; the referee recomputed all 771 rows). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · B394 end to end on native rows | **Status:** Partially successful · computed, refereed (confirmed with fixes) | The example's test passes on 16 rows at 10 writes; B394's own stop rule is not met |
| Local direction · passing a reading up | Continue | The six-name relation grows natively; what marks the 16 is upstream and readable with no plant |
| Broader exploration · the recursion question (reading a fact up) | Capability gained | A native four-name reading passes through two new names, owed to one older four-name reading |
| G18 · how newness compounds | Capability gained (computed) | The supplied premise of B394's example is native on 10 writes |

**What was run.**
- **Part A.** On every (0, 2) row: the knots on the write's third that carry the premise for each value.
- **Part B.** On every row: B394's three writes, for every role and every held u, each under the archived gate one write at a time. Then the target's reading, the deletion table, the first test, and the example's four conditions.
- **The referee** rebuilt all 32 stages and recomputed every row with its own code and solver. It derived that the copy is forced, and ran a matched fresh-third substitution and a census of other closings.

[Plant](copyup.py) · [Controls](control.py) · [Tallies](analyze_cu.py)

**The frozen predictions.** All seven held.
- **Forced, not tested:** every legal copy goes to (0, 2) and passes the first test; held closings are refused; (1, 1) rows keep 16 words.
- **The two that mattered:** one knot carries both values on some row (credence 0.25; 132 rows), and the example's test passes on some row (0.15; 16 rows).

**Next step:** Research directions. The coordinator picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| B1 | The condition with no plant on all 389 rows, and what older readings make it | 3/3 if it climbs; 2/3 likely | 3/3 | The two native statements per row → how many readings deep each of the 16 goes | Alternative · deferred |
| B2 | A second passing above a copy | 3/3 if found; 1/3 likely | 2/3 | Every three-write form on the copies → a two-step passing, or the gate's reasons | Alternative · deferred |
| B3 | B394 in the roster's terms on the open 94 row | 2/3 | 3/3 | Is the relation implied by the 94 base alone → one row passing signed lower deletion and a matched fresh control, or why not | Alternative · deferred |
| B4 | Copies by draw | 2/3 | 3/3, then 2/3 | Stored histories: pairs with two thirds that are a stock row's tied pair → the count; then continuations (A481's challenge) | Alternative · deferred |
| B5 | One-value rows as two sources | 2/3 | 2/3 | The 236 rows' two carriers → an A431 case at one write, or none | Alternative · deferred |
| B6 | Walk-law rows | 1–2/3 | 3/3 | The census on walk-law histories → the same table | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the study's files). My checks:
- **"The plant adds only its own legality" agrees with the referee's derivation.** Two of the four conditions hold for every row with a legal copy, and the other two are statements about the native stage. So B1 can read the 16 rows' mark on all 389 rows with no plant. I take it as the first step.
- **"Alone" is A430's sense, and the row's own reading passes the same test.** This is consistent with the 3,996 first-test passes.
- **The counterexamples to "native growth supplies the six-name condition" are fair limits.**
  - It holds in the supplied form on at most 132 rows (78 writes) and passes the full test on 10 writes.
  - There is no passing row at 1/2 or on closed 94, and no walk-law row was read.
  
  The finding states the result on 10 writes only.
- **B2 is likely closed (by the advisor's hand argument).** Both pairs of a copy lie in knots, so a closing above it would force c and d. Its payoff is rated low for that reason.
- **Where I differ.** None in order. B1 is the cheapest step toward the recursion question; B3 is the cheapest step toward B394's own terms.

**Corrections:** None to earlier records. The draft's title ("B394 end to end"), "the copy is always legal", "in the example's shape" and "an older one-pair reading" were narrowed before publication on the referee's report.
**Goals:** G18 checkpoint; B394 narrowed (the example's test met natively on 10 writes; its own stop rule not met).
**Assumptions:** A481 is new: plant B394's copy as three written births. The copy is forced, so the scaffold decides only legality, not the reading.

**Scaffolds:**
- **The plant (A481).** The result is about the model: the copy's outcome is a property of the native lower stage, and each write has a positive chance under law A. How often it would be drawn is about the scaffold and is unread.
- **The two-name rows (A479).**
- **What should replace them.** Copies found by draw on stored histories (B4).

**Advisor:** Fable 5.2 designed the plant, the tests and the controls before the freeze, and set the predictions. At the close it showed the plant adds only legality, pressed B394's stricter terms, and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
