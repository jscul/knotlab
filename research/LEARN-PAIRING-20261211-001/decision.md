# The same possible words can teach at different rates

**Counting hidden ways to make a word can change the number of examples needed to predict a later choice from exponential to logarithmic.** This comparison is exact for a supplied family. The observer gets independent examples of the same visible names before one specified meeting. Every pair is then offered. After that meeting, the menu on the $2m$ interior names discloses their hidden pairing. Predicting that whole menu is the task.

* **Give each distinct visible word equal weight.** Order $2^m\log m$ examples are necessary and sufficient. The restrictions distinguishing the pairings exclude a fraction $(9m+24)/(64\cdot 2^m)$ of the words. Trying all matchings attains the sample bound, with no guarantee of fast decoding.
* **Give each complete physical assignment equal weight and show just those same names.** Order $\log m$ examples are necessary and sufficient. The two letters left by one knot agree measurably more often than letters left by different knots. The same examples even recover the order of the pairs along the chain, from a named end. With just the first observation rule, even the complete table leaves all $m!$ orders possible. This order is how the knots meet, not which was born first.

These are asymptotic sample bounds for recovering the whole menu with success at least two thirds. The sampling rule changes no possible example. The hidden history is fixed throughout the draws. [Question and controls](instrument.md) · [Proof and computational costs](proof/proof.md) · [Order](order/proof.md) · [Background](prior_work.md)

**Why the distinction matters.** In a separate four-knot example the same twelve names have exactly the same 3,592 possible words in two histories. Every common continuation keeps their permissions identical. Yet one word has nine ways to occur in one history and eight in the other. The number of ways supplies information that permissions alone erase. [Example](control/check.md) · [Independent review](audit/review.md) · [Chain calculations](counts/counts.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Predict the whole next menu on the chain | **Status:** Successful · proved and independently checked | Matching lower and upper bounds under each sampling protocol |
| Recover how the groups are ordered | Successful under full-assignment weighting | Visible support forgets this order. Completion counts preserve it |
| Learn an unknown law or unrestricted grown history | Open | The law, family of histories and proposed change were supplied |
| G16 Learning, G6 Information, G9 Witnesses and G17 Weighting | Capability gained | Counting hidden assignments changes how much an example can disclose |

**Intuition.** Two words may both be possible, yet have very different numbers of witnesses. Sampling witnesses lets the observer learn from this difference. It does not say which sampling rule the model should use.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Do two-name statistics still predict future choices beyond a chain? | 3/3 — Barrier | 3/3 — Ready | Compare exact correlations under the first meetings across makers → a matched collision or a recovery theorem on a fixed family | Selected · started |
| 2 | Predict the menu more cheaply under equal visible weights | 2/3 — Substantial | 1/3 — Conjectural | Replace exhaustive matching search → a faster decoder at the same sample scale or an explicit cost obstacle | Alternative · deferred |
| 3 | Count full assignments on more general legal histories | 3/3 — Barrier | 2/3 — Testable | Keep the possible words fixed and vary the hidden meetings → counting algorithm or reduction | Alternative · started |

**GO on #1.** The paired examples determine a real future choice. The four-knot example shows why testing identical support without a different future choice would not suffice. A small exact comparison can break the correlation method outside this family. Direction 2 asks for an algorithm beyond the current counting proof. Direction 3 is already part of the independent comparison of proof costs, B415.

**Corrections:** None.

**Goals:** G16, G6, G9 and G17 advanced. The next question tests transfer beyond the chain.

**Assumptions:** A526.

**Scaffolds:** A supplied family, one common proposed write, independent positive examples and the two declared weightings. Uniform interior renaming gives the lower-bound prior. Named end groups are supplied in the main comparison. A separate control recovers the groups from physical samples without those labels, up to reversal.

**Basket:** Compared the earlier guarded learning problem with the newer hidden pairing example. The latter has distinct future decisions and an exact cost for each observation rule.
