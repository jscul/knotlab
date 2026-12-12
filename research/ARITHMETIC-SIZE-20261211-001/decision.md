# How many terms must a proof keep?

**The same missing word can need exponentially many terms with letters 0 and 1 and only polynomially many with letters −1 and 1.** The degree stays high in both. This holds for polynomial proofs outside characteristic two, almost surely for every missing word at every sufficiently late size of the eight-place odd-or-constant growth.

| Scope | Verdict | Why |
| --- | --- | --- |
| Expanded proofs in bits | **Status:** Successful · sharp orders, independently reviewed | For n knots the logarithm of minimum term count has order $n^{0.873822\ldots}$ with uniform first names and uniform partners, and order n with uniform legal pairs. Even distinct terms suffice for the lower bound. |
| Changing the letters | A real difference in proof length | In sign variables both one identity and reusable proofs have polynomial size for every bounded-arity Boolean K2 assembly under the two-occurrence condition. In characteristic two the earlier polynomial-size result uses bits directly. |
| Finding a violation | Optimal queries with polynomial work | A search given the history and pins can follow one succession of earlier choices. Its worst-case number of letters read has the two orders above. |
| G3, G6, G9 and G17 | Capability gained | Some costs depend on how one writes a proof. The number of places needed by an exact local replacement has a distinct obstruction. |

**What survives changed descriptions.** Replacing a bit by one minus that bit can expand a product into many terms. The lower bound allows separate variables for both letters with explicit complement equations. It survives bounded private witnesses at each knot, provided the local replacement keeps all odd words and admits no originally forbidden word. Changing variables to signs lets an entire parity calculation travel in one monomial. [Lower bound](lower/proof.md) · [Matching construction](upper.md) · [Sign proof](sign/proof.md) · [Search](search/proof.md)

**Why eight cannot simply be built from threes.** At the eight-place knot, all zeros are possible, yet changing any two letters is impossible. This property forces some knot with at least eight places in any exact K2 replacement with each input exposed once and other names used at most twice. A ternary parity chain keeps 128 of the 130 allowed words. It can certify a missing word while losing the two constants. Repeating names many times instead permits an exact ternary description. [Proof and checks](arity.md)

**Intuition and limit.** The cost of naming every product can be much larger than the work of finding one failed knot. The sharp rates apply to specified proof systems and variable choices. They give no unrestricted lower bound on deciding satisfiability. [Question](instrument.md) · [Physical checks](controls/check.md) · [Independent challenge](audit/review.md) · [Earlier work](prior_work.md)

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can one characterize every exact replacement by smaller knots? | 2/3 — Substantial | 2/3 — Testable | Apply the two-letter-change argument to missing words joined by successive changes → a decomposition criterion or a smallest exception | Alternative · deferred |
| 2 | How many sign products are needed at the optimum degree? | 2/3 — Substantial | 2/3 — Testable | Test a branching family against the linear bound → a sharper lower bound or a linear construction | Alternative · deferred |
| 3 | How much of the order can the search forget? | 2/3 — Substantial | 2/3 — Testable | Present the search only with the final physical record → recover its cost under a valid new order or give an obstruction | Alternative · deferred |

**STOP on the size comparison.** The encoding change, matching exponents and private-variable control are settled. The first alternative asks for a general criterion beyond the obstruction tested here.

**Corrections:** None to earlier records. Pinning a chain internally exposed the need for connectivity after pins or K2 of the resulting reading in the arity lemma.

**Goals:** G3, G6, G9 and G17 advanced.

**Assumptions:** A550.

**Scaffolds:** The growth rule, two draws, proof rules, variable choices, and access to the record and pins. Local replacements occur after drawing the history.

**Basket:** Took the term-count question from the [degree comparison](../SHARED-PROOFS-20261211-001/decision.md), direction 1. The fixing tests (FIX-PATTERNS-20261210-001#1) and the recovery of order (ORDER-FREE-20261210-001#2) concern different observations.
