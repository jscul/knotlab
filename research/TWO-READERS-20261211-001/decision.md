# When two hidden letters can change the score

The two selectors are letters in the same allowed word as the answers. Each reader has two answers and returns the one indexed by its selector. Keep both local answers' joint distribution unchanged when the other selector changes. Add the four conditional agreement scores with one or three signs reversed. Each agreement score is twice the probability of agreement minus one. [Question and controls](instrument.md)

**Equal chances settle one case.** If the two sides are independent given two shared bits, complementation preserves the weighting and the four selector combinations are equally probable, the absolute score is at most **two**. One common distribution of possible answers reproduces all four observations. [Proof](channels/proof.md)

**Even a small imbalance can matter in supplied tables.** The example scores $32/15$ while hiding both full local records. Choosing fresh independent indices on those same states gives $32/25$. There are exact examples arbitrarily close to equal selector probabilities, even keeping the shared bits uniform. The exact unsmoothed examples exclude two answer patterns the original not-all-equal law must allow. Adding positive noise fills those gaps and can preserve the excess. Realization by the ordinary law is still open. [Obstacle and scope](audit/review.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| Two shared bits and equal selector chances | **Status:** Successful · proved and independently reviewed | Every placement meeting the hypotheses scores at most two |
| Unequal chances | Separated | The abstract examples can exceed two. Ordinary placements face extra restrictions |
| B239, the original physical question | Partial | No excess if the two shared names occur together on either side, or if each side has an answer used only once |
| G17 and G18 | Capability gained | The choice of weighting and the restrictions on physical completions can be tested separately |

**The two archived rosters.** Across the two 19-name records there are 252 eligible readings. All 252 fail the full local equality test, including the 16 with equally frequent selector combinations. This is exhaustion of two stages only. [Counts](checks/checks.md) · [Further restrictions](ordinary/proof.md) · [Previous question](prior_work.md)

**Intuition.** Sorting the same words by letters already present can change which hidden possibilities the readers share. A high score under that sorting need not survive choosing the indices separately. This conditional score gives no claim about freely chosen settings or a physical quantum effect.

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can the remaining ordinary readers exceed two? | 2/3 — Substantial | 2/3 — Testable | Separate the two shared names on both sides and reuse both answers on one side → a realized strict excess or another exact obstruction | Alternative · deferred |
| 2 | How much can a small imbalance add? | 2/3 — Substantial | 2/3 — Testable | Optimize among four-state hidden tables → the sharp first-order coefficient or a gap to the explicit family | Alternative · deferred |
| 3 | Can a physical completion simulate the smoothed control? | 2/3 — Substantial | 1/3 — Conjectural | Test the compulsory answer patterns against inequalities on counts → a new separating inequality or an explicit realization | Alternative · deferred |

**STOP on the two rosters and the equal-chance question.** The first direction addresses the original physical gap, but only a restricted residual class is located. The second has an exact starting family. For the third even the first unsmoothed example fails a mandatory test, and no physical implementation is known.

**Corrections:** None. The example was supplied as a control. Its failure of physical realization narrows what a future test can try.

**Goals:** G17 and G18 advanced. B239 remains open for the other ordinary placements with unequal selector chances.

**Assumptions:** A534.

**Scaffolds:** Uniform complete assignments, the two archived rosters, the choices of marks and the full local equality requirement. The contrasting tables, altered weights, noise and independent settings are supplied controls.

**Basket:** Returned to the unresolved two-name question from the older one-name bound. The later tests with settings chosen from births ask a different question.
