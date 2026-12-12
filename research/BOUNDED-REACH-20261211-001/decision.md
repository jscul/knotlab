# Two questions about reaching far without needing more names

**Both boundedness questions are decidable.** A bond is a set of names whose letters cannot be chosen freely together. Erasing any one makes every remaining word possible. Ask whether a bond can reach from the top to every requested depth while using at most some fixed number of names. The procedures find a bound or show that none works. No proposed size limit is needed.

**Recursive calls, in the living limit.** Require a top input and a name made in an eligible copy at the requested depth. All other members can be anywhere, even deeper. Group the depths by remainder after dividing by a computable period. In each group, past a computable starting point, either no bond exists or its exact minimum size is a straight formula $\mu s+h$ in the depth $s$. This answers B179. One rule always needs just three names, yet each single infinite choice of calls reaches a qualifying copy at most once. The choice of copy must be allowed to change with depth. [Proof and example](recursive/proof.md)

**Addressed patterns, at every finite stopping depth.** For the laws with bounded orbits, fix the first level. Ask over all positive level differences and all stopping depths at or below the second level. The procedure decides absence separately from arbitrarily large finite costs. If a uniform bound exists it gives the **least** one. This answers the decision question in B196. All branches must stop at the same depth. Two branches can take turns being cheap, so taking separate worst cases first would give a wrong answer. [From the actual laws](addressed/proof.md) · [Effective stopping rule](limits/proof.md)

**Do just the two ends suffice?** This stronger condition is itself decidable per description. It can fail for more general repeated tables even when six names always suffice. A bond may need four names at the very last level, arbitrarily far from both requested levels. Those tables cannot be expressed by three-name constraints on those same physical names. So this example leaves the original conjecture open. [Example, failed translations and control](third/proof.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| B179, reach in the living limit | **Status:** Successful · proved and independently reviewed | A finite calculation finds the eventual formula and all exceptions |
| B196, uniform boundedness for small orbits | Successful | One common remaining height is retained. The algorithm handles every positive separation and stopping depth |
| Are the old five tests complete? Are two bounded end pieces necessary? | Open for the original addressed law | The decision uses a different method. The counterexample uses more general rules |
| G1, G7 and G17 | Capability gained | A finite description can settle a question about every depth. No native geometry or infinite bond follows |

**Checks and limits.** Independent comparisons included 11,280 placements of up to three marks in two archived addressed laws, 13,122 weighted-walk cases, separate cutoff controls, and an example where forgetting one mark reveals a difference missed by the ordinary state list. The algorithms can be very large. We have not run the new decision on the full earlier census. [Checks](controls/check.md) · [Review](audit/review.md) · [Scope](instrument.md) · [Context](prior_work.md)

**Intuition.** A repeated part can be described by what it permits at its shared names, provided we remember what changes when any one measured letter is forgotten. Repeating such descriptions with a common remaining height gives a new use of the literature's weighted tree automata. It need not tell us where each member of the bond sits.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can the original three-name law force use of the last level? | 3/3 — Barrier | 2/3 — Testable | Look for a transfer whose extra names remain harmless when measured → an actual separating description or failure of that transfer | Alternative · deferred |
| 2 | Make the decision practical on a comparison family | 2/3 — Substantial | 2/3 — Testable | Remove redundant sets of admissible words after forming erasure pairs → a first exact comparison or a stated space limit | Alternative · deferred |
| 3 | Can a fixed infinite path do as well as a new choice at every depth? | 2/3 — Substantial | 2/3 — Testable | Keep one infinite path in the recursive calculation → a decision procedure for a common path or the precise obstacle | Alternative · deferred |

**STOP on the two boundedness decisions.** A larger sample cannot strengthen the quantifiers. The general counterexample fails the original three-name condition for a concrete reason. A stronger follow-up needs a different realization or an invariant about those three-name rules.

**Corrections:** None. The earlier decisions on individual patterns stand.

**Goals:** G1, G7 and G17 advanced. B179 and the decision part of B196 are answered. The original tests and the stronger conjecture remain separately challengeable.

**Assumptions:** A529.

**Scaffolds:** The finite presentation, eligible targets, fixed first level, marked readings and limit conventions are given. The general block example is a separate control. Neither weighting nor a supplied spatial dimension enters the decisions.

**Basket:** Reopened the two questions after comparing the parked targets with the older proof that erasing single marks can be summarized. The two settings required different treatments of depth.
