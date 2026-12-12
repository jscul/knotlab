# Counting the words that are missing

**There is exactly one certificate for each missing word.** This works for any connected finite collection of Boolean tables with two conditions. Every filling but one place in a table can be completed there. Each name occurs in one or two distinct tables, once in each. The word fixes the names occurring once.

At a knot, look at which other knots remain connected when it is omitted. Group the shared names by the part they lead to. At a missing word each part can present **one whole parity class** on its group. Together these classes give only forbidden rows at the omitted knot. One bit per group at each knot suffices, with a parity check between knots. A second certificate for that word is impossible. [Exact tests and proof](messages/proof.md)

With explicit tables this counts **distinct** missing words, hence also possible words and the legal two-input offers, in polynomial time. Counting the hidden ways to make one possible word can still be [as hard as counting solutions of general Boolean formulas](../HARD-BINDING-20261211-001/counting/proof.md). Large tables specified by short programs need a separate analysis.

**The same growth can demand very different proofs.** Start with the eight-place rule allowing odd totals and both constants. Choose uniformly among legal unordered pairs. Almost surely a finite bound on polynomial degree works simultaneously for every missing word at every stage in arithmetic modulo two. The bound for a single identity depends on the history. No predetermined finite bound works with probability one. In any field of characteristic other than two, even with reuse, every missing word eventually needs degree proportional to the number of knots. The earlier exponential bound on **lines** concerns ordinary resolution. [Random order](random.md) · [Earlier line bound](../RANDOM-WIDTH-20261211-001/consequence.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| B420, exceptions to parity | **Status:** Successful · proved and independently reviewed | In characteristic two, with reuse the exact degree is the largest number of hidden places at any knot. One identity can need logarithmic degree at fixed arity |
| General one-letter erasure test | Successful | The certificate is unique even when the forbidden local rows have both parities |
| Other characteristics | Successful | Reusable degree is controlled within constant factors by the larger of the hidden count at one knot and the worst balanced split |
| G3, G6, G9, G16 and G17 | Capability gained | The same missing word can be easy to recognize and expensive to prove under a specified rule |

**Checks.** Direct assignments verified 1,452 visible words on 60 examples and 1,554 proposed births on seven actual prefixes. The independent seven-knot example gave 16 unique certificates and none on 112 possible words. At 9, 21 and 45 knots the exact degrees of one identity on the chosen examples were 9, 10 and 11. [Controls](controls/check.md) · [Review](audit/review.md) · [Arithmetic modulo two](algebra/proof.md) · [Other fields](dynamic/proof.md) · [Question](instrument.md) · [Additional test](extension.md) · [Context](prior_work.md)

**Intuition.** Two incompatible answers that both allow any single letter to be forgotten must alternate at every one-letter change. That leaves just parity. This explains why the proof rules that cancel repeated letters can exploit a feature absent from the list of allowed rows at any single knot.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does the bound for a single identity survive choosing the first name uniformly? | 2/3 — Substantial | 3/3 — Ready | Use separately continuing parts to plant the sharp examples → a persistent lower bound or a failed attachment | Alternative · deferred |
| 2 | Can counts of missing words be kept between births? | 2/3 — Substantial | 2/3 — Testable | Update the affected parity checks → a bound in the number of groups changed or a history requiring a larger update | Alternative · deferred |
| 3 | Can we tell which words have the shortest single identity? | 2/3 — Substantial | 2/3 — Testable | Compare pins in one branching history → a growing gap or a common bound for that family | Alternative · deferred |

**STOP on the uniform-pair question.** The random and worst-case bounds now separate. The first alternative changes the weighting. The second asks for an update cost beyond the full calculation. The third compares individual pins, while the sharp examples here choose them.

**Corrections:** None. The degree examples with six hidden places and eight hidden places have different constants.

**Goals:** B420 answered. G3, G6, G9, G16 and G17 advanced.

**Assumptions:** A537.

**Scaffolds:** Boolean tables, at most two occurrences, physical variables and direct forbidden-row indicators. Only the random comparison uses the eight-place law and equal weights on unordered pairs.

**Basket:** Combined the issue of extra allowed words with the question of reusable proofs on the same random histories. The count of distinct words also covers the choice of a pair.
