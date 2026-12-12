# How two letters reveal which earlier knots met

**Pairs suffice beyond a chain.** Keep at least two visible names at every knot of the six-name rule. Draw a complete satisfying assignment uniformly and show just the visible letters. From the agreement probabilities alone one can recover which names came from each knot, and whether two knots share zero, one or two names. This determines the choices after any specified legal meeting. The order of past births need not be known or recoverable.

Take twice the chance of agreement minus one. A score below 0.003013 between two visible names occurs when their distinct knots share no names. One shared name gives at least $1/289$ and less than 0.006130. Two give at least $1/145$ and less than 0.010133. Two names from the same knot score above 0.041274. The gaps can be small, but they do not shrink as more knots are added under this condition. [Proof](proof/proof.md) · [Observation](instrument.md)

**What this costs.** With $v$ visible names the worst-case number of independent examples needed for the whole next menu has order $\log(v/\delta)$ for error probability $0<\delta\le1/3$ and even $v\ge12$. The gaps give the upper bound. A family of chains gives the lower bound. The constants in the upper bound can be large. This concerns the number of examples, with no assumed bound on the speed of simulating the recovered law. [Independent review and confidence bound](audit/review.md)

**When a knot disappears from view.** Through six knots, all 142 physical records still have distinct pair tables up to renaming. All symmetries preserve the present menu and every common next choice. Of the 106 records at six knots, 37 contain an entirely hidden knot. This is a finite check. Already at four knots, leaving just one visible name on a knot breaks a step of the proof. For one pair the resulting signed count is 158 instead of the predicted 162 over 21,038 complete assignments. This is a failed formula, with no failure of recovery in that example. [Full census](census/census.md) · [Comparison](prior_work.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| B416, learn the next menu beyond a chain | **Status:** Successful · proved and independently reviewed | At least two visible names per knot suffice for exact recovery from pair statistics |
| What if a knot has one or no visible names? | Open beyond six knots | All 142 small records are distinguished. The cancellation used in the proof can fail |
| G16, G9 and G17 | Capability gained | The number of physical ways to make a word reveals earlier meetings even before their use |

**Intuition.** A run of constant knots can carry agreement through a shared name. Counting how often it reaches another knot distinguishes an immediate meeting from a longer succession. Once a knot loses its visible names, this calculation may have to include other causes of agreement.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can visible letters recover a whole branching history with hidden knots? | 3/3 — Barrier | 3/3 — Ready | Spend pairs together until only the ends remain visible → an exact reconstruction or two histories with the same statistics and different implications | Selected |
| 2 | Are a few examples still enough with deeply hidden knots? | 3/3 — Barrier | 2/3 — Testable | Compare a change near the first meeting with noise from many later meetings → a sample bound or indistinguishable alternatives | Alternative · deferred |
| 3 | Do any two general histories lose a future choice from view? | 3/3 — Barrier | 1/3 — Conjectural | Study transfers between arbitrary hidden knots → a complete invariant or a collision | Alternative · deferred |

**GO on #1.** A completely hidden knot defeats the simple physical counting formula. A branching family lets us repeat that obstruction at growing depth without introducing a different primitive. The choice of history is supplied. The sample cost and the difference between incidence and menus must remain separate.

**Corrections:** None.

**Goals:** G16, G9 and G17 advanced. B416 answered for the stated family and bounded census.

**Assumptions:** A530.

**Scaffolds:** The six-name rule, visible labels, physical weighting, the visibility condition for the theorem, and a specified next meeting. The small census is exhaustive within its bound and gives no frequency on histories.

**Basket:** The earlier distinction between visible words and complete assignments led to this test. Its new limitation is the disappearance of every letter of an earlier knot.
