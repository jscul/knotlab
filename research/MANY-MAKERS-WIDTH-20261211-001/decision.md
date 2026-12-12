# How much a change in who meets costs in a proof

**The same legal births give two different orders of proof cost.** Start with one eight-place knot allowing odd totals or a constant word. Each birth spends two eligible names and adds six, keeping the once-used names bound as a whole. At $n$ knots fix any missing word on those names. Count the least width and the least number of lines needed to exclude it by ordinary resolution on the pinned direct clauses.

| Choice made at each birth | Width | Logarithm of lines | What keeps producing |
| --- | --- | --- | --- |
| Uniform legal unordered pair | Order $n$ | Order $n$ | One side of each finite separation keeps acting, counting its descendants |
| Uniform eligible first name, then uniform legal partner | Order $n^{0.873822\ldots}$ | Order $n^{0.873822\ldots}$ | Many separate parts keep producing further parts at every depth |

Both conclusions hold **almost surely for every missing word at every sufficiently late stage**. The constants can depend on the history. The second power is exact, from a polynomial equation. It is not fitted to observed growth. [Equal pairs](../RANDOM-WIDTH-20261211-001/decision.md) · [Production](../EIGHT-MAKERS-20261211-001/decision.md) · [New rates](rates.md)

**Why this power?** The eligible names divide into groups of partners. Within each complete menu every pair is eligible. Different menus cannot meet again. At one early split two separate pairs sit beside 24 other names that all can meet. The next birth uses one of the two pairs with probability $1/7$ if we draw a first name, and $1/139$ if we draw a pair. With equal chances for first names, a continuing part still gets bigger, but it has to share later births with the parts it releases.

Count the mixed groups with three, four, five or six names left. Their growth under shortening and replacement gives the positive root $\lambda$ of
$$
 \lambda^4+30\lambda^3+272\lambda^2+288\lambda-5760=0.
$$
The exponent is $\lambda/4$ because each physical birth adds four available names on balance. [Calculation](growth/proof.md)

**Why both proof bounds match.** The sum of squared menu weights bounds the largest menu that can have appeared. Following the separate menus supplies an upper bound on the proof. In the other direction, interchanging equal groups shows that separating their makers must cost proportionally many shared names. That cost already occurs in a smaller set of connections. Compressing the intervening chains gives a parity contradiction whose size and required width have the same order. Applying the width and size comparison to that smaller contradiction is essential. [Separation](split/proof.md) · [Transfer and upper bound](rates.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Equal first names at eight | **Status:** Successful · proved and independently reviewed | Matching powers for width and logarithm of length, with no logarithmic loss |
| Comparison of two weightings | Strict separation | Both scarce and abundant choices are kept, with different probabilities |
| G3, G5, G6 and G17 | Capability gained | Continuing production by many parts can coexist with proof lengths exponential in a power strictly below one |

**Checks.** Direct projection covered 1,868 pair choices. The simultaneous release of two pairs required both extra terms in the square bound. Literal proof transfer at eight, nine and ten knots gave a reduced contradiction of exact width four. The referee checked 444,528 individual substitutions. A larger alternative census exceeded its memory cap. The retained alternative checks stop at nine knots and the single tape at eleven. [Controls](controls/check.md) · [Review](audit/review.md) · [Question](instrument.md) · [Additional test](extension.md) · [Context](prior_work.md)

**Intuition.** A branching process can make more parts that stay active while leaving fewer names in the largest part that must be handled together. Here the partner choices split exactly. That supplies both a way to build a proof and a limit on how much smaller a proof could be.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does any preference for more partners restore linear width? | 2/3 — Substantial | 2/3 — Testable | Weight the first name by a power of its partner count → a linear rate or a genuinely intermediate example | Alternative · deferred |
| 2 | Does the normalized width itself settle? | 2/3 — Substantial | 1/3 — Speculative | Compare one growing menu with the whole proof → a limit or two different subsequential bounds | Alternative · deferred |
| 3 | Does arithmetic modulo two also distinguish the draws? | 2/3 — Substantial | 3/3 — Ready | Follow a released pair through a prescribed finite branching → unbounded single-identity degree or a failure to preserve it | Alternative · deferred |

**STOP on the two rates.** The orders agree from above and below for both measures. The first alternative changes the draw and needs new uniform estimates. The second asks for a limiting constant beyond the current comparisons. The third changes the proof system and can use the earlier explicit branching examples.

**Corrections:** None.

**Goals:** G3, G5, G6 and G17 advanced.

**Assumptions:** A540.

**Scaffolds:** The eight-place relation, choice of two inputs and rule for permitted pairs are supplied. The two weightings are choices. We use the direct physical variables and ordinary resolution. This is a bound on that proof system.

**Basket:** Answered the question about several continuing parts from the uniform-pair study. The third alternative also occurs in the study of [parity certificates](../ODD-EXCEPTIONS-20261211-001/decision.md).
