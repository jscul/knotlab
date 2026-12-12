# Can a choice be read beyond every finite list?

**At six, no.** Fix any legal order of the six-place odd-or-constant rule. Give each allowed way of filling the new places equal weight at birth, or give every complete filling equal weight up to a distant stopping point and take the limit. Under either choice every event readable outside **every** finite set of physical letters has probability zero or one. A finite observation can still distinguish early choices. The two weightings can give it different chances.

| Scope | Verdict | Why |
| --- | --- | --- |
| B421, bounded number of places | **Status:** Successful within stated classes · proved and independently reviewed | Successive uniform choices forget under every bounded even arity at least six. Complete counts do so on every legal six-place order and all bounded orders using two names of the same maker at each birth. |
| Eight with complete counts | Partial | The test covers bounded height of the parts separated at one knot, a larger countable-path class and a repeated example with uncountably many paths. Arbitrary legal orders remain open. |
| Paired growth with varying numbers of places | Exact boundary | A single series decides the answer when every pair is used and each level has one prescribed arity. |
| G7, G11 and G17 | Capability gained | The choice of weighting and the opportunity to lose a disagreement can be tested separately. |

**The boundary.** Suppose level $j$ has $N_j$ knots, each making $b_j$ pairs for the next level. Sum $N_j/4^{b_j}$ over levels. If the sum diverges, the complete-count limit forgets. If it converges, one can read a whole sequence of signs arbitrarily far out, with probability zero for each particular sequence. The test allows the numbers of pairs to rise and fall. [Proof for paired histories](paired/proof.md)

**Why look at the whole outside?** In a five-knot comparison the parity of twelve observed letters saw no difference between two earlier assignments. The whole distribution differed by $691/5623$ in total variation under complete counts. The checks include 67,968 rows for observations on paired parts. [Controls](controls/check.md) · [Successive choices](sequential.md) · [General proof](general/proof.md) · [Review](audit/review.md) · [Question](instrument.md) · [Earlier work](prior_work.md)

**Intuition and limit.** One disagreement can keep moving until a constant word lets it disappear. Even a small chance of that happening can be enough when there are enough opportunities. When several parts meet, a change can instead require other changes. The proof for successive draws cannot just be applied to the whole counting law.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can information survive at eight? | 2/3 — Substantial | 2/3 — Testable | Bound the joint change at every attachment of a part → contraction across all branches or a legal obstruction | Alternative · deferred |
| 2 | What happens on randomly grown orders? | 2/3 — Substantial | 3/3 — Ready | Combine the limit test with the different draws of first names and pairs → a decision for each draw or a missing estimate | Alternative · deferred |
| 3 | Can the two weightings be identified from a single infinite assignment? | 2/3 — Substantial | 2/3 — Testable | Compare frequencies of constant words in a repeated history → a separating event or equal laws | Alternative · deferred |

**STOP on the fixed classes.** The results address all six-place orders. No argument here controls the simultaneous changes of a general eight-place part at all its attachments.

**Corrections:** None.

**Goals:** G7, G11 and G17 advanced.

**Assumptions:** A543.

**Scaffolds:** The fixed order, two different weightings of assignments, the paired levels in the series test and a supplied repeated example at eight. Holding distant letters fixed changes the question.

**Basket:** B421 answered in the classes above. The remaining general question is narrower.
