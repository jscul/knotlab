# What can you count if the same places always meet?

**One bit still leaves the count blind.** The pattern specifies exactly which places meet. Even with that information, using one Boolean knot at every meeting and counting each allowed assignment once can give only a constant invariant under the test below. This settles a qualifier in the [earlier question](prior_work.md) about dimension three.

| Scope | Verdict | Why |
| --- | --- | --- |
| One shared bit at each match | **Status:** Successful · obstruction proved and reviewed | Two ways of placing the same additions force parity. A census of 742 tables found only those two survivors. |
| All connected closed colored presentations | The normalization cannot rescue the count | The elementary changes can align the full list of color-component counts between any two such spaces. The argument works even if only orientable ones are compared. |
| G2 and G9 | Capability gained | With three letters a count sees orientability. With nine letters and signed weights a different count separates two orientable examples with the same binary ranks. |

**Evidence.** The [twelve comparisons](bits.md) are all on one space. With $n$ knots the count is $2^{n+1}$. The [changes and ternary test](moves/proof.md) check both the represented space and the actual local projection. The [signed construction](signed/proof.md) gives one and three classes of differences modulo three. The [independent review](audit/review.md) counted the Boolean assignments directly and found that removing signs on that particular support breaks invariance. [Question](instrument.md) · [Finite checks](controls/check.md)

**Intuition and limit.** Two presentations can encode different relations while their numbers of assignments agree. Cancellation can retain information that this total loses. The spaces are supplied. We have not grown them, classified signed tables, or proved nine letters necessary. The obstruction uses all presentations, including ones with more than one corner of a given color.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can signs suffice on two letters? | 2/3 — Substantial | 3/3 — Ready | Put signs on one parity class and simplify two places → a nonconstant invariant or a failed placement | Alternative · deferred |
| 2 | What does an unsigned three-letter count see on orientable examples? | 2/3 — Substantial | 2/3 — Testable | Match the placements for a sum with changed letter order → a distinction beyond orientation or a bound for these tables | Alternative · deferred |
| 3 | Does restricting the presentations matter? | 2/3 — Substantial | 2/3 — Testable | Require just one corner of each color → matched comparisons forcing parity or a nonparity survivor | Alternative · deferred |

**STOP on the unsigned Boolean question.** The surviving counts and the full freedom of the normalization have both been addressed. Each further question changes which data enter the sum or which presentations have to agree.

**Corrections:** None.

**Goals:** G2 reopened and G9 advanced.

**Assumptions:** A541.

**Scaffolds:** A colored presentation, matching by place, an identical table and the allowed normalization. The comparison adds an alphabet and then signed weights.

**Basket:** Three changes of the test remain separate.
