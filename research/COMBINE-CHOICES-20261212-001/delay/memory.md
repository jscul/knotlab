# How many old answers does the next choice really need?

**Result.** At a completed cut with $n$ raw decisions and no later choice already paid, let
\[
 m=\max(0,\lfloor(n-2)/2\rfloor), \qquad p=n-m.
\]
For the [delayed construction](proof.md), the longest suffix of raw decisions individually pivotal for the current report has length exactly $p$. For a different question, at known $n$ the number of distinct possible future responses is **exactly $2^p$**. An exact predictor carrying its own summary of the past needs $p$ bits to predict the entire later stream, even with a common all-zero continuation. This is a lower bound on state, not on time to read a given proposal.

## An explicit inverse

Write $r_0=0$. At input $i$ combine $x_i$ with $r_{i-1}$. At $i=2j+2$, $j\ge1$, also combine with $r_j$. The report $r_i$ is one exactly when an odd number of the indicated arguments are one. The [physical proof](proof.md) establishes these as actual paid answers. Summing increments modulo two gives
\[
 r_n=\bigoplus_{i=1}^n x_i\ \oplus\ \bigoplus_{j=1}^{m}r_j .
\]
All $x_i$ with $i>m$ occur just once. If $m\ge1$, $x_m$ also occurs in $r_m$ and in no earlier $r_j$. It cancels. Thus $p$ is exact for the uninterrupted suffix. Older isolated inputs may matter too. This is a direct intervention at every word with the other free decisions fixed. The unique permitted results on the way must be paid again, not held at now forbidden values.

The earlier reported values $r_{m+1},\ldots,r_n$ are precisely those awaiting a second use. All $2^p$ assignments occur: even the entire report string can be set arbitrarily by solving for each new $x_i$ with the earlier reports known. Given the pending values and the position $n$ one can advance by the rule, using the most recent answer and also the earliest pending one when due. Remove an answer from the pending list after its delayed use and append the new one. A finite list at each cut suffices. Its position convention is given to this predictor.

For necessity, set every future $x_i$ to zero. At $i=2j+2$ the difference modulo two between $r_{i-1}$ and $r_i$ recovers $r_j$. In particular $r_{2n+1}$ and $r_{2n+2}$ recover $r_n$ itself. If the first later read fell at $n+1$, use that recovered $r_n$ as the preceding value. Hence **future results alone** recover every pending bit. Two different pending lists cannot be represented by the same predictive state. This proof uses ordered physical reports on matched proposals. It does not identify the list from an arbitrary unlabelled relation.

The exact number of further all-zero reports required to separate every possible pair of lists is one at $n=1$, $n$ for even $n\ge2$, and $n+2$ for odd $n\ge3$. For even $n$, $r_{n+1}=r_n$, and the last missing older value is due at $2n$. Vary just $r_{n-1}$ for sharpness. For odd $n\ge3$, change both $r_{(n-1)/2}$ and $r_n$. They cancel at $n+1$, the first subsequent read. Nothing distinguishes them until the second use of $r_n$ at $2n+2$. This also shows why a test at just the immediately following birth could underestimate memory.

## Two histories

Choose the raw words **110** and **011**. The first three answers are **100** and **010**. Both end with zero. Give both the next input zero. The ordinary intermediate result is zero in both. The delayed use of the first answer then gives **one** versus **zero**. [Replay](../delayed_replay/check.md) · [Independent check](../review/delay.md)

The two uses of an earlier result are consequential. To see what part the delayed use plays on its own, fix the immediate input to the second combination and withhold one of its two final deliveries. The [four-case omission test](../parity/proof.md#what-is-essential-and-at-which-step) applies. At unlike operands each delivery is needed to exclude the other result. At equal operands only the false delivery is needed for exclusion. Varying the delayed operand with the immediate operand fixed always reverses the winner. Such comparisons can be realized with independent raw choices: vary the older report and compensate any change in the immediate contribution by the current free input. The displayed histories do not even need that compensation.

The receiver addresses in the physical construction are supplied. Keeping the list available for later reading therefore has a different meaning from recovering it up to arbitrary renaming. A computation may forget its old inputs as an unlabelled pattern even while they still affect the answers at designated pairs.
