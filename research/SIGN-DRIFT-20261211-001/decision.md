# Does a held example steer the next change?

**The proposed sign of learning can occur without changing a single sign.** Give compatible laws extra weight. Their average score improves even on inputs that were never shown. For the two main scores, whether one or two examples are shown, a shuffled table's response averaged over the inputs depends only on how many answers agree with the target. [Why](symmetry.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| B171, direction of the next sign attempt | **Status:** Successful · negative test, independently reviewed | With the ordinary rule, none of six comparisons was positive and strictly increasing at 5, 50 and 200 attempts. |
| Are better individual steps possible? | Yes | Under one example the advantage in moving closer to the nearest counting law was +0.00535, then −0.00361, then +0.00080. |
| G15, G16 and G17 | Obstruction learned | Holding only the free letters in motion before the probe gave a growing raw response. Neither comparison matching compatible laws kept that growth. |

**What changed.** We replaced a solver's first satisfying assignment by a uniform one for each starting law. We used the earlier grade, proposals and acceptance rule, counting every attempt. Targets are compared with all 70 balanced answer tables. Matching means comparing orientations of the same law with the same two completion counts or, separately, the same possible answers at the shown inputs.

**What the result leaves open.** The nearest law can change during a step. Five ordinary attempts favored moving toward the nearest set while the score for each fixed partner favored its opposite on average. At a fixed input difference, particular partners can also distinguish two answer tables with the same number of mistakes. The symmetry result concerns the aggregate scores. A nonzero change after a probe does not by itself exclude filtering before the probe. We measured neither equilibrium nor a saving in search time.

[Design](instrument.md) · [Certified calculation](transition/check.md) · [Independent physical replay](controls/check.md) · [Review and counterexample](audit/review.md) · [Earlier search](prior_work.md)

**Intuition.** A learner can look closer to the target because the example has made the competing answers harder to see. Three different examples would allow a joint dependence on all three errors that the one- and two-example comparison cannot detect.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does a third example make the arrangement of mistakes matter? | 2/3 — Substantial | 3/3 — Ready | Extract the term that needs all three answers → a surviving contrast at matched agreement or exact cancellation | Alternative · deferred |
| 2 | Does a held law keep what earlier examples taught? | 2/3 — Substantial | 2/3 — Testable | Release the clamp and compare after a fixed number of attempts → persistence or loss after release | Alternative · deferred |
| 3 | Can the supplied order of examples decide the result? | 2/3 — Substantial | 2/3 — Testable | Compare reverse orders on a fixed table → an order-sensitive response under equal counts or equality | Alternative · deferred |

**STOP on B171.** The finite test is settled and the underlying comparison is ambiguous even without any search. A third example would test a different mechanism.

**Corrections:** None. The individual-law qualification was checked before closure.

**Goals:** G15, G16 and G17 advanced.

**Assumptions:** A544.

**Scaffolds:** Supplied eight-row start and grade, symmetric starting distribution, choice of examples, fixed lengths, scores, reweightings and comparisons. No conclusion about a general learner.

**Basket:** B171 answered. The earlier training comparison remains separate.
