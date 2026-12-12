# When growing a binding makes a proof hard

**The same number of knots can give a short proof or require an exponentially long one.** In both cases the binding needs every knot and every available name. The difference is which knots share names. This result is for ordinary resolution, a specified way of proving a word impossible.

Take one Boolean knot and keep adding copies at two names that each occur once. A birth must leave a binding on the names still occurring once. Fix a word on those names and use the direct clauses of the physical knots. [Exact comparison](instrument.md) · [Earlier results](prior_work.md)

**One test on the starting knot decides the width question.** Fix all but five of its letters. Can the remaining words be exactly those with an even total, or exactly those with an odd total?

- **No.** Every missing word has a proof using at most the larger of six and the arity in any one clause. The same decomposition counts all ways a possible word can occur in polynomial time for fixed arity. The histories are promised legal. [Proof](blocks/proof.md)
- **Yes.** There are legal histories on which every missing word requires a clause of width proportional to the number of knots and an exponentially long proof. Every later legal extension keeps the width lower bound measured against the original construction. The comparison at the same size is a chain with proofs of width at most four. [Construction and persistence](width/proof.md) · [Additional size consequence](size.md)

With all places interchangeable and both letters interchangeable, **eight** is the first arity with both this capacity and a choice between permitted and refused pairs. Without the two symmetries **six** suffices, with a special role for one letter. [Symmetric cases and controls](tests/check.md) · [Asymmetric check](asymmetric/check.md)

**Random growth also supplies wide proofs.** For the eight-name rule allowing odd totals and the two constant words, choose an eligible name uniformly, then a partner uniformly. Almost surely the *easiest* missing word eventually needs wider clauses than any fixed bound, permanently. This holds throughout the divergent case of the [weighting theorem](../EIGHT-MAKERS-20261211-001/threshold.md). We have no rate in total births and no such inference here for uniform pairs. [Why other births do not spoil it](random/proof.md)

**Even a possible word can be hard to count.** For that eight-name rule, an exact counter for completions on legal histories would count satisfying assignments of any Boolean clause system with polynomially many calls and polynomial extra work. Every query is possible. In a small comparison two histories have identical named possible words, but one word has 393,728 completions in one history and 393,216 in the other. This does not make that word hard to recognize. [Reduction](counting/proof.md) · [Exact counts](checks/count.md) · [Independent review](audit/review.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| B415, can the way a binding grew affect proof cost? | **Status:** Successful · proved and independently reviewed | A five-place test distinguishes bounded width from attainable linear width |
| Growth making the obstruction by itself | Successful for the stated eight-name draw | Earlier obstructions remain in force for every later missing word |
| How much observing possible words can tell us | Limited | Equal support can hide different counts. The counting reduction uses a chosen family |
| G3, G4 and G17 | Capability gained | A local test, a counting comparison and a weighting under which wide proofs persist |

**Intuition.** A clause about just part of a contradiction must still mention each shared name through which that part could repair itself. Simply seeing a long missing word gives no measure of how many such names must be mentioned together. A different proof system could keep track of something else.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does a short clause proof also mean a low-degree algebraic proof? | 3/3 — Barrier | 3/3 — Ready | Pin a branching six-name history → prove a degree gap and an upper bound or break the comparison | Selected |
| 2 | When is exact counting easy above the width threshold? | 3/3 — Barrier | 2/3 — Testable | Compare pure parity with a non-pure restriction → an exact family beyond eight or the smallest unresolved case | Alternative · deferred |
| 3 | Do uniform pairs still force growing proof width? | 2/3 — Substantial | 2/3 — Testable | Track opportunities on the surviving part → a repeated finite construction or a precise obstacle | Alternative · deferred |

**GO on #1.** The six-name rule supplies a control where clause width is proved small. Branching can still force a different proof to remember many decisions. The earlier parity degree problem gives a way to test exactly what the choice of proof system costs.

**Corrections:** None. The arity-six asymmetric comparison and the proof-size calculation are additional consequences.

**Goals:** G3, G4 and G17 advanced. The counting result does not classify the older questions about Fano pieces. No conclusion about general SAT algorithms follows.

**Assumptions:** A527.

**Scaffolds:** A fixed Boolean primitive, freely assigned roles, two available inputs per new knot, the reading of all names occurring once, direct encoding and resolution with weakening. The constructed families choose the meetings. The random result uses the first-name weighting of A525.

**Basket:** Compared the proof problem with the earlier counting and learning questions. A promised legal, possible query lets us separate counting from finding a single witness.
