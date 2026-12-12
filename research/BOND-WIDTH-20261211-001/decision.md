# What the bond distances tell us about a proof

**The table of bond distances recovers which names occur together in every written knot.** No birth order is given. From that table we can estimate within a factor of four the least clause width needed to exclude **each** missing word. We use the direct clauses in ordinary resolution. The table does not identify which words are missing.

This holds for growth with two inputs, the same number $r\ge5$ of places per knot and a binding on all the once-used names at each stage. If two names are $d$ steps apart, their bond distance is between $(r-4)d+3$ and $(r-2)d+1$. Both bounds are sharp. At distance $r-1$ the names share a knot, and every set of $r$ names pairwise at that distance is exactly a written support. [Why this works](bonds.md)

**How hard is a split?** On any subset of knots put weights totaling one, at most a third on any knot. Count the least number of shared names between two parts each holding at least a third of that weight. Take the greatest count over the subsets and weights. Let $P$ be the larger of that count and the greatest number of shared names at any knot. Every missing word has proof width between $P$ and $4P$. A linear lower bound requires and suffices for the presence of a part of proportional size where any subdivision costs at least a fixed multiple of the smaller side. [Proof and unweighted comparison](width/proof.md)

**Ball growth alone misses the difference.** Take the six- and eight-place rules allowing odd totals and both constants. With equal probabilities for legal pairs, or for eligible first names followed by a uniform partner, bond balls around each fixed name grow exponentially almost surely. The radius covering a prefix grows logarithmically. Yet at six every missing word has a proof of width at most six. At eight, uniform pairs give linear width and exponentially many lines almost surely at all sufficiently late stages. These results use the full allowed states and also hold for the finite readings reached by finite changes from zero. A different starting assignment can affect what finite changes allow. [Orders and infinite readings](balls/proof.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Bond distances and written knots | **Status:** Successful · proved and independently reviewed | The shortest bonds recover the physical incidence |
| Cost of a missing word | Two-sided bound | The weighted splitting count and the local shared count together give a factor of four |
| Reading from volume alone | Insufficient | Both arities give exponential growth under both draws while proof costs differ |
| G1 and G3 | Capability gained | The same intrinsic measurement controls a proof cost across different growth orders |

**Checks.** Literal projections on six finite histories recovered the entire bond family. A five-knot example already needs width five with $P=4$. [Controls](controls/check.md) · [Independent review](audit/review.md) · [Design](instrument.md) · [Earlier work](prior_work.md)

**Intuition.** Having many names within reach and keeping many names in play at once ask different things of growth. The literature connects separators and proof width. Here the constraints themselves supply the numerical distances from which one can read the relevant separations.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does an apparently wider binding beat every older reading? | 2/3 — Substantial | 3/3 — Ready | Compare the full exterior with every minimal disconnecting set → first failure and its size dependence | Alternative · deferred |
| 2 | How much of the order is left in the distances? | 2/3 — Substantial | 3/3 — Ready | Forget the seed, then restore it → a recovery rule or two incompatible histories | Alternative · deferred |
| 3 | Can the two width bounds be brought closer? | 1/3 — Incremental | 2/3 — Testable | Test the five-knot example repeatedly → a larger gap or an improved constant | Alternative · deferred |

**STOP on the distance question.** The comparison now holds for every eligible history and every missing word. The first alternative concerns newness, the second earlier choices, and the third numerical precision. None is needed to decide whether the distance table suffices.

**Corrections:** None.

**Goals:** G1 reopened for the connection with G3. G17 supplied the comparisons between draws.

**Assumptions:** A538.

**Scaffolds:** Fixed arity at least five, two spent inputs, the binding on the names used once, the distance from actual minimal constrained sets and the direct proof system. The weights used to test a split have no role in drawing births.

**Basket:** The question about every older reading is also in the earlier six-place study. Its measure is the number of letters in a binding, distinct from the number of letters in a proof line.
