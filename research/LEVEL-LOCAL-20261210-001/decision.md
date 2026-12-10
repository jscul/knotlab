# Where does a fixed set's hidden information level off, and is it local?

## Final report as sent

**A fixed set gains less at each doubling for two reasons of comparable size, and locality barely registers once age is matched.**

**The two reasons the gains shrink.**
- **The set's own filling.** Within one stage, a set that already hides more gains less, on 29 of 32 law-A histories.
- **The larger stage.** At equal starting bits the larger stage gives less too: a matched set gains 0.80 of the earlier set's gain (0.70 to 0.88, all 32 law-A histories), and the walk law also gives 0.80.

**Locality.**
- **Steps apart take only 3 or 4 values on these stages,** too few to read locality by.
- **The far knots carry little of a set's hidden bits.** Deleting every knot more than one step away keeps about four fifths of them.
- **Most of the first draft's contrast was the control.** Against random knots of the same ages, sparing the set's own and the first names' knots, only a small locality survives: 0.02 to 0.12 more of the bits kept.
- **The bits rest heavily on the oldest busy names as a group,** not on the first ten in particular.

The referee confirmed every number and refuted the first draft's two headline readings, "mainly because the set fills up" and "the information sits within one step and on the first names". The finding now carries the replacements.

Counts are under these growers' weighting at 9/10, on 72 stored histories (Part B on law A and the walk law only). Computed, refereed (refuted as first headlined; numbers confirmed; readings replaced). [Finding](finding.md) · [Frozen instrument](instrument.md) · [Deviation](deviation.md) · [Referee](referee-R1/report.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · levels and locality of a fixed set's hidden information | **Status:** Successful with the referee's replacements · computed, refereed (headline refuted, numbers confirmed) | 72 histories; one grid of four sets; every stopping write; deletion tests with the referee's matched controls |
| Local direction · locality in steps apart | Stop | Steps apart span 3 or 4 values; once age is matched only a small residual remains |
| Local direction · where a set levels off | Continue | Two effects of comparable size; the level is not fixed at these sizes |
| G6 · growth of emergent information; G1 | Capability gained (G6: why a set's gains shrink, in two parts); obstruction learned (G1: no usable nearness from steps apart on these growers) | The stage's share is now measured; nearness has too few values here |

**Next step:** Research directions. The coordinator picks. #1 is my recommendation, reworded from the stand-in advisor's.

Ratings use the owner's grading: Payoff is the raw value of a positive answer, Concreteness the chance of reaching an answer.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The oldest busy names as the reference for far sets: given their word, how much does a far set still hide? (G6, G18) | 3/3 | 3/3 | On A_0 at 1,200 names (timed), list the words of the 10 busiest old names. For each, read names 100 to 115's words with those names held there, with closures. Do the same with names 0 to 9, and with 10 matched one-step names, and check the union over words equals the set's words. If A_0 takes at most 10 minutes: 3 more law-A, 2 walk-law and 1 arm-D histories → stop when, given that word, the set hides under 30% of its bits on at least 4 of 6 and the matched names do not; or over 70% (not the mechanism). A positive answer is the less likely one (advisor's credence 0.4) | Alternative · deferred |
| 2 | Where a fixed set levels off, with the stage's share (G6) | 3/3 | 2/3 | Stored data first: per history, gain against starting bits with a doubling term over the 4 sets and 3 doublings, bootstrapped; fit bits = L − (L − b₀)ρᵏ on 150 to 600 names and predict 1,200 out of sample. Then time regrowing one law-A history to 2,400 names; if it takes at most an hour, grow 8 → stop when the out-of-sample miss exceeds the spread of the 600→1,200 gains on half the histories, or when 6 of 8 gains at 2,400 fall in the predicted band (record L). Low odds of fixing a level with one more doubling | Alternative · deferred |
| 3 | Which knots fill a cycle, read from its words (G1) | 2/3 | 3/3 | Exact, minutes: a patch of the six-regular weave, radius 6, every triangle a knot; rings of radius 1 to 3 around a name; delete each knot singly → stop if any knot beyond the ring changes its words, or a filling knot does not. If it holds, run it on one rough-weave history | Alternative · deferred |
| 4 | Incidence against nearness, matched deletions | 2/3 | 3/3 | The referee's birth-matched sparing control on all 32 law-A histories and the walk law, plus deletions from one-step knots only against two-step knots only (as many each) → stop when the two are within ×1.5 on 6 of 8 | Alternative · deferred |
| 5 | Leftovers, as one | 1/3 | 3/3 | Part B on arm D and the tree start; A2's bits by steps apart for all rules; B1 with relations on name 0 → after the table | Alternative · deferred |

These directions are from a stand-in advisor, Opus 5.5 at maximum effort; Fable 5.2 was at its usage limit, and John has used Opus 5.5 at maximum as the advisor before. My checks:
- **#1 is reworded.** The advisor wrote it for the first ten names. The referee's block deletions show names 10 to 19 or 20 to 29 often matter as much, and the ten busiest other names more. So I state it for the oldest busy names, with the first ten as one arm.
- **#2's stage share is in hand.** The matched set gives 0.80 (0.70 to 0.88), from the referee and the advisor independently. What remains is the level.
- **#4 is partly done.** The referee's five-history controls left a residual of 0.02 to 0.12. The rest is the scale-up.
- **#3 links to G1** on stages where steps apart do have many values (the six-regular weave). It does not rest on these growers.
- **Where I differ.** None in order. I would add the whole stage's bits from its pairs, by model counting, as a leftover; it needs a counter that is not installed.

**An intuition, not evidence** (the stand-in advisor's; the literature's terms, from memory). On the six-regular weave, the zero-temperature triangular antiferromagnet of the literature, whose height mapping the ruler study already uses, each knot holds exactly one equal pair. Around any cycle the height changes by 6 for each all-equal knot among the knots filling it, so a state's word on a cycle must close the height. A set's hidden information would then sit in the knots filling its cycles. On these growers every cycle through far names closes through the oldest names, which would make "the oldest busy names as background" the same thing seen on another kind of stage. Cheapest test: #3's first step.

**Corrections:** One, logged in docs/CORRECTIONS.md (Not a block). My interim report in the thread said the gains shrink "mostly because a group fills up" and that "the deletion test still shows the hidden information is local" (79% against 12% kept). The referee refuted both: the stage's share is comparable, and most of the contrast was the control's design.

**Goals:** G6 moved (why a fixed set's gains shrink, in two parts); G1 obstruction (no usable nearness from steps apart on these growers).
**Assumptions:** One new scaffold entry, A492 (fixed sets on one grid; the deletion control and its alternatives).

**Scaffolds:**
- **The growers and the four sizes.**
- **Blocks of 16 consecutive names.**
- **Support bits with equal weight on words.**
- **Steps apart.**
- **The deletion control.** Tested under other choices by the referee, and the claim changed: the first draft's locality reading was about the control, not the model.

**Advisor:** The stand-in advisor (Opus 5.5) reworked the design before the freeze: one grid, the matched set, base rates, and controls for the stop rule and B1. At the close, independently of the referee, it made the matched-set comparison that the first draft had skipped. [Hivemind](../../docs/ADVISOR_HIVEMIND.md)
