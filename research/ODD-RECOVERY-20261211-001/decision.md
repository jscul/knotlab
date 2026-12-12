# The order we can recover from the allowed words

**At three finite periods, a single yes-or-no comparison between any two alternatives determines how to shift all alternatives together.** No column order, class labels or list order are shown. The original law did use cyclic steps. This tells us what survives forgetting them.

Identify a word with its opposite. For two alternatives count their disagreements, taking the smaller count over the choices of sign. Show the observer only whether that count is at most a threshold. At period 61 the comparison works exactly for thresholds 11 through 29. At 73 it works for 18 through 35. At 193 it works for 19 through 95. Every other threshold admits a symmetry that changes the proposed group of translations. [Design](instrument.md) · [Proof](proof/translations.md) · [Finite certificates](symmetry/check.md)

**What addition means here.** For two members of one class there is a unique translation carrying the first to the second. Apply it to any third alternative, including one in a different class. This gives the finite operation corresponding to adding the difference. It chooses no origin, unit step or handedness. At 73 there are five classes. At threshold 18 one is singled out, and a midpoint rule matches each of the other four to it. Symmetry alone permits 73 alignments. The four have a common cyclic action and an opposite, with no distinguished first class.

**What the same words say about competition.** At 73, equal cost for each distinct co-occurring pair having equal letters excludes every one of the 730 strict words from the minima. One violating word costs 124. The strict words cost 126 or 162. Give each pair one of three positive costs $a,b,c$ by step scale instead. Precisely $a-2b+4c=0$ selects the strict words. For individual pair costs the 292 freedoms from the original triples leave one further freedom. With a common triple contribution $L$ and an extra amount $\gamma$ added at step 1 and subtracted at step 27, exact selection needs and suffices to have $L>7|\gamma|$. There is a separate exact test for arbitrary costs. [Proof and conditions](competition/proof.md) · [Rational cost test](competition/membership.py) · [Independent review](audit/review.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Recover a simultaneous translation from one comparison | **Status:** Successful · proved with exhaustive checks | Exact success and failure ranges at the three periods |
| Recover which costs select the same words | Successful at 73 | One extra direction of equality survives. Strict minima need additional inequalities |
| G8 Arithmetic | Capability gained | A shift between alternatives can be applied to a third one. The law already used cyclic steps |
| G10 Competition | Capability gained | Uniform cost on distinct pairs fails. Multiple cost choices can reproduce the strict rule |

**Intuition.** In the literature the symmetries of a comparison on a prime number of alternatives can determine addition. Here one comparison carries the same addition across five classes even after we erase the original labels. This says nothing yet about growing the arithmetic without the initial cyclic rule or choosing competition as the meaning of allowed. [Context and limits](prior_work.md)

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Recover arithmetic when the starting law supplies no cyclic steps | 3/3 — Barrier | 1/3 — Conjectural | Find an independent grown family with a detectable comparison class → an intrinsic repeating operation or extra symmetries | Alternative · deferred |
| 2 | Which cyclic steps permit such a small roster? | 2/3 — Substantial | 2/3 — Testable | Revisit the earlier harmony predictions → a structural explanation or a counterexample | Alternative · deferred |
| 3 | When can pair costs be inferred from exact choices? | 2/3 — Substantial | 2/3 — Testable | Compare the remaining freedom with the costs at 61 → a condition across periods or a counterexample | Alternative · deferred |

**STOP on the three finite examples.** All threshold ranges and the cost question at 73 are settled. More prescribed periods alone would not answer how the cyclic structure arose. A new test needs a family chosen independently of that structure. The parallel question about which choices can be learned from hidden assignments is already open in G16.

**Corrections:** None to earlier records. Review distinguished the cyclic action on four classes from a linear ordering.

**Goals:** G8 and G10 advanced. No new claim on the infinite integers or the physical interpretation of competition.

**Assumptions:** A528.

**Scaffolds:** The finite cyclic laws, identifying complements, the disagreement threshold and the choice to charge distinct pairs once. The threshold scan is exhaustive within the three supplied examples.

**Basket:** Compared the earlier harmony question with the question about learning from repeated examples. These finite alternatives settle what survives full information about one chosen comparison.
