# Random growth makes even the easiest exclusion expensive to prove

Draw uniformly from the legal pairs of the eight-name rule. With probability one, after some finite stage **every missing word at every later stage takes exponentially many lines to rule out in ordinary resolution**. The number of names needed together in one line grows at least in proportion to the number of knots. The constants can depend on the history. [How the two proofs combine](consequence.md)

Two facts give this conclusion. Almost surely the number of legal pairs eventually grows as the square of the number of knots. And there are too few histories admitting even one narrow proof to carry appreciable probability under that draw. The count allows the easiest word to change completely at each stage. [Offers](tracking/proof.md) · [Growth of the count](rate/proof.md) · [Counting histories](count/proof.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Uniform unordered pairs at eight | **Status:** Successful · proved and independently reviewed | Linear least width and exponential size almost surely, from some stage on |
| Other choices of first name | Partial | Least width diverges for every positive nondecreasing weight at most linear in the number of partners. The rates are open in general |
| G3 and G6 | Capability gained | A growing supply of choices can force a growing cost even for the easiest exclusion |
| G17 and production | Distinction | One part per finite separation continues indefinitely under this draw. Hard proofs do not require several separately continuing parts |

**Checks.** The projection from the actual written knots agreed with the update of the whole missing set at 59 prefix occurrences in eight specified histories, including all 20,006 pair entries. The almost-sure conclusion comes from the proofs. [Exact checks](controls/check.md) · [Independent review](audit/review.md) · [Design](instrument.md) · [Context](prior_work.md)

**Intuition.** A short description can rule out most histories if there are many choices at each step. Here repeated splitting of a narrow proof gives such a description of the whole history. The literature's width and size estimate then turns the failure of that description into a cost in lines. The argument supplies no lower bound on the running time of an arbitrary method.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Do several continuing parts cost as much to prove? | 3/3 — Barrier | 2/3 — Testable | Under uniform first names, bound the size of the largest group of choices that still interact → a rate or an obstruction to the same counting argument | Alternative · deferred |
| 2 | Does the conclusion survive more powerful proof rules? | 3/3 — Barrier | 2/3 — Testable | Test whether the balanced splitting argument still applies to algebraic proofs on these histories → a degree bound or a short proof family | Alternative · deferred |
| 3 | Can concentrating the draw preserve a narrow proof? | 2/3 — Substantial | 2/3 — Testable | Weight the first name faster than linearly and control repeated pair choices → a proof for those weights or a counterexample | Alternative · deferred |

**STOP on the uniform-pair rate.** Both width and the logarithm of size have the largest possible order. Changes of proof system and of weighting are separate questions.

**Corrections:** None. The earlier result for uniform first names remains true without a rate.

**Goals:** G3, G6 and G17 advanced.

**Assumptions:** A532.

**Scaffolds:** The eight-name law, two-name spending rule, weighting, pinning and proof system are given. No growth order or missing word is prescribed.

**Basket:** Pursued the alternative weighting from the earlier five-place test because its single continuing part defeated the earlier proof.
