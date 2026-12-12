# Every name can change while a pair stays tied

**The same infinite growth order can give two different answers.** Start with a knot on six names permitting odd totals and the two constant words. Each birth uses two names occurring once and four fresh ones. Read the full list of names still occurring once at any finite stage. From all solutions the list is a binding. Fix a single solution and allow changes to only finitely many physical letters at a time. Which words on the list can we still realize?

**At zero, every possible word survives.** This holds on every legal order. But on some of those very same orders a second solution lets each individual name change while forcing two letters to stay opposite. From the first affected list onward, a proper part of every list is constrained, so K2 fails. The two letters can trade values. Making them equal would require changes with no last one. [Proof and first affected list](proof/proof.md) · [Independent review](audit/review.md)

**Exactly which orders admit this difference?** Remove any finite initial stretch of knots. Group the remaining knots by chains of shared names. If each group always has a name used only once in the whole history, finite changes suffice to recover every finite possibility at every solution. If that condition ever fails, a second solution as above exists. Drawing permitted unordered pairs uniformly eventually spends every name almost surely. Thus almost every order under that weighting admits both kinds of solutions. [Design](instrument.md)

**Existence and sampling give different answers.** Fix any legal order. Either of the following ways to sample letters almost surely preserves every finite possibility under finite changes.

- Draw a uniform seed word, then choose uniformly among the ways to complete each next knot.
- Choose uniformly among full assignments through a distant cutoff. Use any limiting distribution as the cutoff grows.

These weightings can disagree even on the seed. The proof works with any fixed even arity of at least six under the same odd-or-constant rule. Giving every permissible choice a positive chance alone does not suffice. Chances can decrease so quickly that an enduring tie occurs almost surely. [Extension design](extension.md) · [Proof](weightings.md) · [Review](audit/weightings.md)

**What the checks see.** With all three seed pairs used for repeated paired births, 34 possible seed words fell to eight under an opposite continuation. With a pair from different earlier knots, the first affected reading fell from 160 to 80. Every one of the 194 tested physical distinctions could change. These are finite comparisons with an outside choice held fixed. The proof supplies the conclusion at infinity. [Controls](controls/check.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Can individual changes leave the binding inaccessible? | **Status:** Successful · proved and independently reviewed | Every physical name can still change at a solution on which a pair cannot change its parity |
| What does order decide? | Exact at six | One condition on all remaining groups separates the orders |
| What does weighting decide? | Exact for the stated choices | Both uniform protocols preserve the full reading almost surely. Positive chances alone need not |
| G7, G11, G5 and G17 | Capability gained | The stronger reading in A1 matters even for a nonlinear law growing from one knot |

**Intuition.** A change can be repaired where a name is free to change without another knot noticing. Some solutions have no such stopping place for the change a pair would need. This concerns the finite changes at a given solution, known as its homoclinic class in the literature. [Earlier distinction and limits](prior_work.md)

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does counting every completion equally give one limit? | 3/3 — Barrier | 2/3 — Testable | Compare earlier word probabilities at increasing cutoffs → convergence for each order or one order giving different limits | Selected |
| 2 | Can the order criterion extend to eight? | 2/3 — Substantial | 2/3 — Testable | Track separated groups that use all their names → an enduring obstruction or a counterexample to necessity | Alternative · deferred |
| 3 | Which finite repairs preserve the original pairings? | 2/3 — Substantial | 2/3 — Testable | Count repairs by the number of names changed → a sharp comparison or a family with no common bound | Alternative · deferred |

**GO on #1.** The sampling result covers every limit because it uses uniform bounds valid at every cutoff. It leaves open whether two cutoffs tending to infinity could lead to different probabilities on the same earlier list. The earlier chain calculation and the new bound on conditional biases give a first test.

**Corrections:** None. The unrestricted reading and the earlier single-name changes at zero stand.

**Goals:** G7, G11, G5 and G17 advanced. The source-aware condition stays in force. No single infinitely wide knot is claimed.

**Assumptions:** A531. A1 and A9 remain separate tests.

**Scaffolds:** The odd-or-constant rule, observing names used once, the order weighting and the three letter protocols. A chosen order and a chosen assignment demonstrate failure. No probability on solutions is implied by a probability on orders.

**Basket:** Connecting the older example with hidden linear constraints to productive growth shows the gap again, now between solutions of one law. The two sampling choices come from the parallel learning comparison.
