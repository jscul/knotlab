# A short proof can become a long identity

**At six places, a proof can reuse what it has already shown and keep its degree at six.** Require instead one polynomial identity that expresses the contradiction in terms of the original forbidden assignments. In the worst case the degree then grows as the logarithm of the number of knots. Both results hold over every field. On these same histories ordinary resolution needs clauses of width at most six. [Conventions and upper bounds](proof/proof.md) · [Lower bounds](binary/proof.md)

**An exact comparison.** Let each child take two names from its parent and repeat to height $h$. On this complete binary branching, working in characteristic two, every missing word takes degree $h+5$ if the two visible letters of the seed agree, or $h+4$ if they differ, for $h\ge2$. At height one it takes four. The matched chains stay at four however long they grow. [Every missing word](binary/proof.md) · [Chain and independent review](audit/review.md)

**At eight places, changing the arithmetic alone can change the answer.** On a chosen family of arbitrarily large histories, every missing word has degree **five** in characteristic two and degree **linear in the size** over the rationals or any other field of characteristic different from two. These same exclusions require exponentially many ordinary resolution lines. Here the possible constant words are already ruled out at each knot by the visible letters. On another eight-name history, different pins give degrees six and $h+5$ in characteristic two. [Matched construction](audit/review.md) · [Width proof](../HARD-BINDING-20261211-001/width/proof.md) · [Two pins](binary/proof.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| B417, cost of one identity at six places | **Status:** Successful · proved and independently reviewed | The worst case grows logarithmically even when both reusable degree and clause width are bounded |
| Same history, different arithmetic | Successful | At eight, degree five versus linear for every missing word on one chosen family |
| Eight in characteristic two in general | Open here | A different example needs logarithmic degree. The six-place upper proof uses a decomposition no longer guaranteed |
| G3 and G9 | Capability gained | Which witnesses of impossibility are permitted matters even with the encoding fixed |

**Checks.** The displayed branching at heights one through three has exact degrees 4, 7 and 8 over the fields of two and three elements. Independent expansion recovered all 21 positive certificates. At height three a signed calculation on 15 assignments also excludes degree seven over every field. [Certificates and replay](controls/check.md) · [Comparison](prior_work.md) · [Design](instrument.md)

**Intuition.** A reusable proof can settle one part and forget what it cost to settle it. A single identity must account for the earlier conditions in its terms. Summation modulo two can cancel dependencies when the local parity equations really hold. Allowing one constant word can make the price of justifying those equations grow.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | How much can the extra constant words cost? | 3/3 — Barrier | 3/3 — Ready | Force a local exception and look for a smaller impossible part → a general degree bound or a counterexample, including the random histories | Selected |
| 2 | What is the exact cost over the rationals? | 2/3 — Substantial | 2/3 — Testable | Track the cost of proving a pair mixed on a complete branching → matching upper and lower formulas or a first failed height | Alternative · deferred |
| 3 | Can a short proof also be written with few terms? | 2/3 — Substantial | 2/3 — Testable | Count terms after expanding the displayed identities → a bound or one family needing more terms | Alternative · deferred |

**GO on #1.** Summing the parity equations alone fails when a local exception survives. Removing a knot at which a constant is proposed might leave two smaller contradictions. That would change the general eight-place question.

**Corrections:** None.

**Goals:** G3 and G9 advanced. B417 answered.

**Assumptions:** A533.

**Scaffolds:** Two-input growth, selected histories and pins for examples, the direct polynomial encoding, choice of field and permission to reuse intermediate equations. No frequency on histories is inferred.

**Basket:** The comparison of methods on one history came from the earlier clause-width result. The matched field and pin controls give the next question.
