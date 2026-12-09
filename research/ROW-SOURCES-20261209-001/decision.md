# What makes a native reading pass up, read with no plant, and how deep do its sources go?

## Final report as sent

**Read on the stage with no plant, B394's example test marks 51 of the 389 native (0, 2) rows, at 31 writes: exactly the copy study's 16 unheld rows and 35 held ones.** On the held rows the gate refuses the copy's closing, so their mark is a reading of the stage only. An implied knot is a set the stage constrains as a whole with every part free.
- **What the mark is.** The pins force the third through one carrier only, and the six-name relation holds without that carrier.
- **The sources.** On no passing row do they close for both values of c = d, and on 41 or 42 of the 51 they close for neither. The chains stop at facts the pins force, when first forced, only by case analysis.
- **The frozen depth is one walk's count.** It depends on the walk's order. Order-free, the least depth to case analysis runs 1 to 19 by write.

Computed, refereed (confirmed with fixes; the referee recomputed every row and every depth). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · the mark with no plant, and the depth of sources | **Status:** Partially successful · computed, refereed (confirmed with fixes) | The no-plant mark is exact (51 rows); the depth recursion stops at case analysis and does not close |
| Local direction · reading a fact up | Continue, narrowed | The six-name relation's sources need case analysis, not single-knot chains |
| Broader exploration · the recursion question | Obstruction learned | Single-knot carriers do not reach the sources; the next tool must read case analysis |
| G18 · how newness compounds | Narrowed (computed) | 51 native rows carry B394's mark; their sources stay open |

**What was run.** The no-plant test on all 389 rows (every knot on the write's third), and the depth recursion per row and value, on 32 stages.

[No-plant test](rowmark.py) · [Depth](depth.py) · [Tallies](analyze_rs.py)

**The frozen predictions.**
- **Held:** exactly the 16 (forced); held rows passing (35); 15 to 55; one knot per row; t joint (forced); ρ ≥ 2 for some value; ρ ≥ 4 on some write; the knot-count bounds (where testable).
- **Failed:** largest ρ exactly 2 on 5 of the 10 writes (1 of 10); chains complete for both values on 6 of 10 (none); falls equal on all 10 (8 of 10).

**Next step:** Research directions. The owner picks.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Births and least closed stage of the held-by-the-whole sets and the other not-implied sets | 3/3 | 3/3 | Regrade the 378 (and the 219); date each missed pair's fall and the write that made it; take a least set of knots, close it, run the gate and the order search → all dated; drop the pattern route if no closed stage under 25 names | Alternative · deferred |
| 2 | The exact search on the five-name kind, to 10 names (then a six-name full class) | 3/3 | 3/3 | The parity-stage encoding with five names and the 24 allowed words, four sign classes, n = 6 to 10 → the first stage found, or n = 10 | Alternative · deferred |
| 3 | B1 re-read: rounds of case analysis and least sets of knots | 2/3 | 3/3 | Report the 748 of 778; mend the stored value; one round of case analysis with propagation per forced fact; least sets on the 31 passing writes and 31 matched others → that sample, no further recursion designs | Alternative · deferred |
| 4 | Pins on later names at names 400 and 600, by sample | 2/3 | 3/3 | 1,000 sampled pins per history in names 100–199 at name 400 and 300–399 at 600, the held-by-the-whole sets re-read at 600 (about 7 core-hours) → one pass | Alternative · deferred |
| 5 | The exact search further: lazy clauses and a seeded search | 2/3 | 2/3 | Add completion clauses lazily, time n = 10 against 634 s; seed with one equal-pin and one unequal-pin pattern from #1 or #2 → n = 12, or an hour a cell | Alternative · deferred |

These directions and ratings are the advisor's (Fable 5.2, extra-high effort, read from the three studies' files), written for all three closes. My checks:
- **Its count of not-implied sets holds.** The referee independently gives 378 graded sets not implied by their parts, and 56 parities (219 sets) held by the whole only, against the frozen grading's 33. The finding now reports both.
- **"Old kind, early names" holds.** The five-name form is the kinds study's open 94 seed 11 check, and all 219 sets are dated over 2 to 4 births, none at one write (the referee's table). New here is the exact count, and the reading as a choice with one exclusive-or condition still open: (a ⊕ b = α) ∨ (a ⊕ x ⊕ y ⊕ z = β).
- **Its per-history contrast (law A more than the walk law, rank sum about 0.01) is after the fact** and on one read, unmatched for density. It is not a result.
- **The closure lemma and "a full class is two of the 33's kind" are by hand,** unverified. The second is cheap to assert in any rerun (#1, #2).
- **B1: "one-knot propagation never reaches the third on 748 of 778" and the open-label artefacts** agree with the B1 referee's findings, now folded in. #3 is the cheap mend.
- **Where I differ.** I would take #2 first. It answers the "strongest small" question exactly, with code already built and checked. #1 dates the sets, and the referee has already dated the falls of all 219.

**Corrections:** None to published records. The draft's "2 to 12 deep" and "depth is mostly a floor" were replaced before publication on the referee's report.
**Goals:** G18 checkpoint; B394 narrowed further (the mark on 51 rows, sources unread past case analysis).
**Assumptions:** None new. A479 (two-name rows) and A481 (the plant, here unused) still frame the rows.

**Scaffolds:**
- **The order by fall** (the change from the advisor's design) and **single-knot carriers**. The depth is about these scaffolds: it changes with the walk's order. The no-plant mark is about the model.
- **What should replace them.** Rounds of case analysis and least sets of knots (#3).

**Advisor:** Fable 5.2 designed the no-plant test and the recursion before the freeze, and set the predictions. At the close it pressed the "open" label and wrote the directions. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
