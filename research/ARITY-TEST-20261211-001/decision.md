# Can the same binding be made from smaller knots?

**Yes exactly when a test of its missing words passes.** Arrange the measured names at the ends of a tree. For each link put the two sides of a missing word in a row and a column. The occupied positions must form one or two rectangles with no shared rows or columns. The smallest possible maximum number of places at a knot is the smallest possible maximum number of links meeting at an internal vertex. Here each measured name occurs once and every other name at most twice.

| Scope | Verdict | Why |
| --- | --- | --- |
| Exact realization | **Status:** Successful · proved and independently reviewed | Every permitted split can be made in an optimal realization. For any fixed maximum number of places the first suitable small split is safe. Repeating this gives a polynomial algorithm on the complete missing list. |
| Four measured names | Complete census | Of 742 bindings, 430 can be made with three-place knots and 312 require four. Allow each measured name to occur twice and all 742 can be made with threes. |
| Reading from samples | Exponential separation | Two lists of just eight and six missing words require three and four places respectively. Under unknown letter flips, uniform allowed examples need about $K\log K$ draws with replacement for fixed confidence, where $K=2^n/8$. |
| G3, G9, G16 and G18 | Capability gained | The list determines the minimum size of an exact realization. Several different physical histories can have precisely the same list. |

**Why the test works.** On each link a missing word needs one bit that either side alone determines. Conversely those bits specify local forbidden rows. Reversing the bit at one end of each internal link gives actual knots whose joint projection misses exactly the prescribed words. To force an arbitrary permitted split, fix common letters of two closest representatives. The remaining copies of one bit can be compressed after rearranging their connections. [Equivalence](criterion.md) · [Algorithm and rearrangement](recovery/proof.md)

**What the observation costs.** The examples start with all even four-letter words or only the words of weight two and repeat one position. Even asking about chosen words needs order $2^n$ queries with unknown flips. At $K\log K$ independent uniform allowed examples the limiting common success probability is about 68.4%. Allowing a second occurrence of measured names changes the physical problem. For $n\ge4$, $n-1$ places always suffice then, and this is sharp in the worst case for all sufficiently large n. [Measurements and sampling](observation/proof.md) · [Critical window and review](audit/review.md) · [Replays](controls/check.md) · [Question](instrument.md) · [Prior results](prior_work.md)

**Intuition and limit.** A one-bit agreement about an impossible word can show precisely where that word can be split. Repeated measurement gives another way to rule it out. This recovers an exact realization under a stated exposure rule. It supplies neither a birth history nor a law that chooses the realization.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can the least size be found efficiently without a fixed cap? | 2/3 — Substantial | 2/3 — Testable | Seek one nontrivial split without enumerating subsets → a sparse algorithm or a hardness obstruction | Alternative · deferred |
| 2 | How much does a single repeated measurement change? | 2/3 — Substantial | 3/3 — Ready | Restrict the copying test to one doubled name → a sharp maximum saving or an explicit growing separation | Alternative · deferred |
| 3 | Can a least realization itself grow by legal births? | 2/3 — Substantial | 2/3 — Testable | Compare the tree certificates with the two-input law → an ordered realization or a smallest obstruction | Alternative · deferred |

**STOP on exact replacement.** The size criterion, reconstruction for fixed caps and first observation limits have proofs.

**Corrections:** None to previous records.

**Goals:** G3, G9, G16 and G18 advanced.

**Assumptions:** A553.

**Scaffolds:** Boolean K2 tables, measured letters used once unless varied, all other letters used at most twice. The sampling comparison uses uniform distinct allowed words and known positions of the repeated letters.

**Basket:** Took direction 1 from the [arithmetic proof comparison](../ARITHMETIC-SIZE-20261211-001/decision.md). Fixing tests (FIX-PATTERNS-20261210-001#1) and recovering order (ORDER-FREE-20261210-001#2) do not determine this minimum.
