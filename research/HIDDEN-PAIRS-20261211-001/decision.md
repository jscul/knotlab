# What the visible letters still tell us after the earlier knots are hidden

**Two histories can allow the same words and the same choices forever, yet their earlier meetings can be recovered.** Count every complete allowed assignment once, including its hidden letters. The exact agreement probabilities of visible pairs already determine which knots met, up to renaming the spent names. They need not tell which knot was first. [Reconstruction](recovery/proof.md)

The history here starts with one six-name knot. Each birth spends two names from a **single** earlier knot. A knot can have every one of its names spent. The later choices we ask about are unrestricted legal two-input choices, even between different knots. The complete list of possible visible words, or the answers to all those future-choice questions, identifies the visible groups but can miss the entire arrangement joining them. For instance four visible groups of four can meet through two entirely hidden knots in different ways.

**The cost in examples can be high.** Sample a complete physical assignment uniformly and see all its visible letters. At $n$ knots, for error at most $\delta\le1/3$, the worst-case number of independent samples is of order
$$
 n^{2\log_2(65/2)}\log(1/\delta).
$$
The exponent is about **10.045**. Even knowing the four parts and asking which two were joined can take that many observations. Conversely, combining the evidence at many ends recovers all the meetings at this cost. This bound concerns recovering the full incidence. Predicting choices alone can cost far less. [All-sample lower bound](lower/proof.md) · [Independent review](audit/review.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| B418, recovering hidden branching | **Status:** Successful · proved and independently reviewed | The agreement table suffices even when earlier knots have no visible names left |
| Number of observations | Sharp order | The upper bound using pair counts matches the lower bound using even whole visible samples |
| What the future choices disclose | Exact limitation | Two arrangements can disagree on physical meetings and agree on every future choice |
| G16, G9 and G6 | Capability gained | Hidden witnesses can preserve history in their counts after every distinction in eligibility has disappeared |

**Checks.** Exact counts reproduced 1,020 pair correlations. The recovery survived renaming and shuffling. At 14 knots two arrangements have identical visible support but different completion counts on 198,759,716 words. A 30-knot comparison made the difference between the two probability distributions smaller still. [Physical controls](controls/check.md) · [Independent counts](audit/review.md) · [Question](instrument.md) · [Context](prior_work.md)

**Intuition.** A weak sign of an earlier meeting can survive at many ends at once. Combining them helps. Repeated branching can still make two whole distributions very close. That difference matters when the question is about what was built, even if growth no longer needs to tell the alternatives apart.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Does one use across different knots spoil recovery? | 2/3 — Substantial | 2/3 — Testable | Allow one such use in an otherwise paired history → a collision or an extension of the formula | Alternative · deferred |
| 2 | Does the large cost persist for the next decision alone? | 2/3 — Substantial | 3/3 — Ready | Compare the visible partition under the two sample weightings → matching bounds or the remaining gap | Alternative · deferred |
| 3 | Which earlier orders remain indistinguishable? | 1/3 — Incremental | 3/3 — Ready | Count roots and orders on one recovered incidence → an exact count or a detectable preference | Alternative · deferred |

**STOP on the branching class.** Both bounds agree, including the confidence factor. One use across different knots can invalidate the exact calculation and is a different test. The second direction has an observable partition and the third is a counting comparison after the harder recovery has already succeeded.

**Corrections:** None.

**Goals:** G16, G9 and G6 advanced. B418 answered for the specified histories.

**Assumptions:** A536.

**Scaffolds:** A growth family, labelled observations, equal weights for full assignments and independent samples. These are worst-case bounds over histories. Growth was not asked to select an arrangement at random.

**Basket:** Combined the hidden-knot and sample-cost questions of the earlier pair study. They needed different upper and lower arguments.
