# Can two counts on each pair predict how growth changes them?

**Part of the answer holds at every size.** Choose any legal pair under the unchanged eight-name law. Count the missing words lost when two names exchange, and those in which their letters differ, as fractions of all missing words. With these two numbers for every pair, one can always predict both numbers between two of the six new names. One can also predict how many times larger the missing list becomes and the unequal share between any new and any surviving name. The proof needs no birth order, supplied grouping, exterior setting or choice of which birth to take.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · B437, every numerical update | **Status:** Partially successful | All new pairs proved. Survivor updates proved within two bounds |
| Local direction · Read the new permissions | Continue | One kind of hidden refusal remains for an old and a new name |
| Broader exploration · Continuing growth | Known alternatives | Shared settings on up to four old names suffice for one birth |
| Long-term goal · G16 Learning the rules behind what a system allows | Capability gained | Present relationships predict part of their own change |

## The difference made by the other names

In [one legal pattern](tree/two.json) two pairs both have zero exchange loss and disagree in two thirds of the missing words. Spending one gives disagreement $8/15$ on the new six, the other $12/23$. The chosen pair alone is insufficient. The **full** comparison separates them. It tells how often both 00 and 11 work at the very same setting of all other names. The chosen entries alone tell this for 01 and 10. Each common setting of the first sort contributes 32 words to the new six, and each of the second sort contributes 30. The [proof](transfer/proof.md) includes the difficult case of an isolated pair and [independent checks on 464,506 pairs](orientation/check.md). The two cases were reviewed [with third correlates](review/transfer.md) and [without](hidden/isolated-review.md).

## How far the entire update works

- On the [three kinds of second birth](first/check.md) inside the released six, all 1,104 named next choices passed, including those in other parts. The 41-birth example still defeats exchange loss alone. The second count separates the two proposals in advance by $1/30$. All six later orders work in one case, none in the other.
- [From the seed](tree/check.md), every birth through the tenth passed. The check covered 29,851 representative trees, 28,255 distinct measured patterns and 23,111,750 legal named proposals on the representatives. The same matching carried every survivor, including under symmetries and between different histories. These are exact checks on representatives, not counts of ordered histories.
- [At any age](reduced/proof.md), a part with at most eighteen available names has its entire missing relation determined. The rest can have any size. Among 251,698 descriptions covering every such part, no matching of measurements changed that relation. This is a finite inverse, with no claim of efficiency. [Independent review](review/main.md).
- There is [no size bound](hidden/divisions.md) on the grown family of mixed sixes with exactly one odd six per missing word. Any competing physical history with the same pair data agrees on the full relation there. Separate proofs cover comparisons *within* the family with all internal bits changing under complementation, and within [a family with separate mixed groups](hidden/proof.md). Simply changing a parity in an abstract comparison can make even future permissions differ, but one of those starting relations cannot arise.

## The exact obstruction still to resolve

To compare one survivor to the new six, count settings on the other names at which the two spent names and that survivor admit all four rows of one parity together. For two survivors, four old names suffice. The [equations](joint/proof.md) give the necessary and sufficient combinations of these counts, checked on 10,626 output pairs. They supply a one-step rule with an extra measurement. There is no unrestricted proof that the original numbers always give these combinations or that the extra measurement updates itself.

For the **permission** of a meeting between old and new, only whether the three-name count is positive matters. In the same part, the [two-count rule](transfer/vanishing.md) decides this whenever any one of the three unequal shares differs from half. The [literal check](reduced/control.md) includes 717,388 such triples. If all three shares equal half, one remaining obstruction is a [single zero required among several branch values](reduced/normal.md). On a [49-birth history](reduced/marked.json), all three ways to form two pairs from four names give the same product of simultaneous flip shares. After spending $(4,79)$, new name 303 may meet 166 and may not meet 25. The products tie, but their factors differ. This rules out a shortcut. No full-pattern counterexample was found.

[Knowing the actual description](review/permission.md) even settles which disjoint proposals can work together. With just the two numbers, repeated prediction is warranted where each step stays inside a proved range. The law leaves choices open. These results do not select the actual birth or prove that every order keeps recreating the conditions for another productive choice.

**Intuition.** Other relationships can carry information which a chosen relationship on its own loses. The [comparison of divisions](hidden/divisions.md) explains why this helps when internal changes stay visible. On the actual tied example, a smaller comparison loses a distinction about the next possible meeting.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can a new name meet an old one when all three shares equal half? | 3/3 — Barrier | 2/3 — Testable | Compare all individual entries around the tied restriction and parity equation → identify the two sides in this family or replay a permission mismatch | Selected · deferred |
| 2 | Can two survivors still meet? | 2/3 — Substantial | 2/3 — Testable | Test two competing proposals on the nine-birth example and its one-zero extensions → a count criterion there or a matched disagreement | Alternative · deferred |

1. This would test directly whether growth can read its next opportunity from the pair measurements. One remaining obstruction and a tied example make the test concrete. Restrict the proof first to one such meeting with a parity equation. It is unknown whether individual branch counts force the division.
2. This would settle a separate joint permission on that family. The nine-birth example and exact description give a test, but agreement on the underlying four-name quantities may be harder to show.

**STOP for this assignment.** The extensive-bound endpoint is met. The 49-birth obstruction calls for a different proof about the individual entries. No successor started, as requested.

**Corrections:** None. The abstract sign change and the four-name tie are controls.

**Goals:** B437 reaches the bounded endpoint. G1, G5 and G16 advanced. B438 records direction 1.

**Assumptions:** A578 added. A525 and A577 retained.

**Scaffolds:** The two chosen shares weight each missing word equally. The common-setting queries, reduced descriptions and specific replays are comparisons. The two-number predictor gets none of them as extra input. No weighting over histories.

**Basket:** B437 taken. Repairing a missed return in the earlier [directions](../READ-THE-NEXT-SIX-20261212-001/decision.md) could extend a particular history but would leave the predictive question unanswered.

## Final report as sent

2026-12-12 17:56 PST

**The relationships carry part of the growth law forward.** At every finite stage of the eight-name law, the two fractions on all pairs and a chosen legal birth predict both fractions between any two new names. They also give the factor by which the missing list grows. An old and a new name differ in exactly half the new missing words. [Proof](https://github.com/jscul/knotlab/blob/main/research/TWO-COUNTS-20261212-001/transfer/proof.md)

The rest of the pattern matters. In one history, exchanging either of two pairs leaves the missing list unchanged. In both pairs the letters differ in two thirds of the missing words. Yet spending one gives an unequal share of **8/15** on the new six and spending the other gives **12/23**. The full comparison recovers how often 00 and 11 are both missing with the other letters held fixed. That explains the difference.

| Scope | Verdict | Why |
| --- | --- | --- |
| B437 · Complete update | **Status:** Partially successful | Every birth through ten, and any acting part of up to 18 names at any age |
| Local direction · Which meetings remain possible? | Continue | One hidden restriction remains for old and new |
| Broader exploration · Repeated prediction | Known alternatives | Common settings on up to four old names suffice for one step |
| G16 · Learning the rules behind what a system allows | Capability gained | Some predictions hold at every size |

[All 1,104 initial choices and the 41-birth control passed](https://github.com/jscul/knotlab/blob/main/research/TWO-COUNTS-20261212-001/first/check.md). The [larger checks](https://github.com/jscul/knotlab/blob/main/research/TWO-COUNTS-20261212-001/decision.md) preserved the same surviving names across histories and symmetries. The two numbers even recover the whole missing list for [arbitrarily many mixed sixes with exactly one odd six per word](https://github.com/jscul/knotlab/blob/main/research/TWO-COUNTS-20261212-001/hidden/divisions.md).

**The full update involving surviving names remains open.** Take the two spent names and one survivor. If any pair among those three differs in more than half the missing words, we can tell whether that survivor may meet a new name. When all three shares equal half, a [49-birth replay](https://github.com/jscul/knotlab/blob/main/research/TWO-COUNTS-20261212-001/reduced/control.md) defeats a simpler comparison. The unresolved case involves a hidden requirement that exactly one branch value be zero. No counterexample to the full two-number rule appeared.

This shows how relationships can carry information into the next birth. It leaves open whether they can do so indefinitely and which birth gets chosen.

**Next step:** Continue — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Can an old name meet a new one? | 3/3 — Barrier | 2/3 — Testable | Use all entries in the tied family → locate that restriction or replay a mismatch | Selected · deferred |
| 2 | Can two survivors still meet? | 2/3 — Substantial | 2/3 — Testable | Extend the nine-birth refusal → a criterion there or a mismatch | Alternative · deferred |

I’d prioritize #1 because it isolates one cause of refusal. #2 requires tracking two proposals together. **Stopped at the requested bounded outcome.**

**Corrections:** None. The tracker found zero problems and 122 warnings, including the deferred follow-up. A wider policy check failed on an unrelated local edit and passed on committed files.

**Goals:** B437 Codex goal complete in about 43 minutes. G1, G5 and G16 advanced. B438 records #1.

**Assumptions:** A578 added. A525 and A577 retained.

**Scaffolds:** Missing words count equally. The chosen replays and extra counts are controls. No weighting of histories.
