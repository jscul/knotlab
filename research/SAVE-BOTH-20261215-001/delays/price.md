# The chance of renewal from a large ordinary part under uniform first names

Use [the registered drawing](../plan/main.md) and the [ordinary opening](lift.md). Require the six spent strictly before every next loss. After the charge at \(h\) let \(w\) be the sum of size minus two on tracked groups in the continuing part, \(U_0\) the number of other names there. Two-name departures are separate. There is an absolute \(C\) such that, with conditional probability at least
\[
                       1-C(1+U_0)/w ,
\]
the **entire** family of losses causally reached from \(h\) consists of a single finite line, possibly with no successor. More precisely the probability of a line of at least \(k\) links is at most
\[
               (5/21)^k+C(1+U_0)/w .                                  \tag{1}
\]
This includes every choice of comparisons and all delays. Thus the probability of survival, or even of any branching, tends to zero when \(w\to\infty,\ U_0=o(w)\). There is no assertion that the number of effects has a small mean on the exceptional event. [The sharper limiting law](limit.md) treats all fixed lengths.

## Keep the whole future in the test

Use auxiliary time in which a part of size \(s\) pays at rate \(s\) and a specific pair at rate \(2/(s-1)\). This gives the specified order because the full rate is the total number of eligible names. Each name pays at rate two. Each payment raises the total size by four, so there is no explosion in finite time. For instance the time to the \(n\)th payment has diverging mean and bounded variance by independent holding times. Keep the actual draws in every part. Always include the previously identified departures.

Let \(g\) be the current number of tracked names, \(W_*\) the current sum of sizes minus two and \(U\) the other names in this part of size \(s=g+U\). A tracked cross adds at least two to \(W_*\). A double within a tracked group loses at most four. Conditional on touching the tracked groups, a double has probability at most \(5/(s-1)\) since the total touching probability is at least \(g/s\). While \(W_*\ge w/2\), for \(w\ge 200\), this is at most \(5/99\). Hence \(\exp(-W_*/4)\) has nonpositive conditional drift, using
\[
           (1-5/99)e^{-1/2}+(5/99)e^1 <1 .
\]
Hold it fixed once \(W_*<w/2\). Even the final decrement leaves enough tracked groups to unambiguously continue in their common part. The probability of such a decrease below \(w/2\) **ever**, including after the last payment we choose to follow, is at most \(e^{-w/8}\) by the finite stopped inequality and passage to the limit. The argument does not require the other inventory to stay small. Count this failure once. For smaller \(w\) we can take the bound trivial.

## There is at most one next place to check until an exception

Run the following observation of the actual growth. Start with \(h\). For each current source inspect the first use of its new \(W\), and the successive touches of its shortened \(Y\) until it has two names. For a source with two departures there is only the first \(W\) test. If either first \(W\) or any of these \(Y\) touches is internal to that group or has an untracked partner, stop and count an exception. A cross between \(W\) and \(Y\) passes both relevant tests. Also stop at the preceding inventory failure or at \(U\ge w/8\).

If \(Y\) reaches two before the first \(W\) use, still check that first use. No continuation is credited then. In general continue only when the last single taking \(Y\) to two occurs with the entire issue \(W\) already spent. Include the two-name repayment required if the issue released its own opposite pair. Advance to this last single as the next source, even if no actual witness is available. It used an ordinary triple and a different tracked group. Its own service has already been paid and is not drawn again. Use the same tracking, excluding the separated pairs, with the newly issued six tracked. The [lifting proof](lift.md) shows that on a history free of all these exceptions the observation includes **all** possible links from the starting loss, even when their existence is decided in hindsight. A previously covered source has no overlooked later success just because its turn at observation ended. This uses the inventory control on the entire future.

Conditional on any stage beginning, the [two-group spending inequality](../../SPEND-AND-RENEW-20261215-001/throughput/mixed.md#price-all-fourths-including-shared-ones) bounds the probability of continuing by \(5/21\). That inequality uses the physical numbers of \(W,Y\) and the requirement that \(Y\) pay only singly. It needs no other hypothesis on its earlier history and it includes simultaneous hits. Hence the expected number of stages is at most \(21/16\). Each stage ends or stops in mean auxiliary time at most \(3/3+1/6\). Indeed a list of size at least three has hit rate at least three, there are at most three successive \(Y\) hits, and the initial \(W\) has hit rate at least six. Overlap only reduces the waiting charge. Thus the total expected observation time \(\mathbb E T\) is below two, and the probability of advancing \(k\) times is at most \((5/21)^k\).

## Price the exceptional events

Up to the live stop a double on a tracked group adds at most ten untracked names, at rate at most six. A draw of two untracked names can put up to six new ones there. A cross involving any tracked group creates no untracked names. Every existing untracked name pays at rate two. Untracked departures help. Therefore, while live,
\[
  {\cal L} U\le 60-2U+6U(U-1)/(s-1)\le 60-\tfrac12 U ,
\]
since \(s\ge w/2\) and \(U<w/8\) (for \(U>0\), \((U-1)/(s-1)\le U/s\)). Use the actual new inventory even on the last step. By summing up to the earlier of \(T\) and a finite payment count, then increasing that count,
\[
 \mathbb E U_T+\tfrac12\mathbb E\int_0^T U\,dt\le U_0+120.
\]
This gives probability at most \(8(U_0+120)/w\) of reaching the upper stop. The same count works if the initial inventory already triggers it.

There are at most eleven named slots being monitored at once. For each, an undesired partner lies among at most \(5+U\) names. Their combined rate is at most \(22(5+U)/(s-1)\le 66(5+U)/w\). Integrate the rate up to the stop. This pays all such competing draws once or more, giving an upper probability \(66(10+2U_0+240)/w\). Together with the two stopping bounds this proves (1), for instance with \(C=18000\). We use this conservative constant for asymptotic scope only. It gives no small-part exclusion.

The unlimited delays and possible changes of measurement are important here. A [prepared collection](../../OLDER-CAUSES-20261215-001/sizes/guard.md) can have many simultaneous continuations before any of the six pays. Here every comparison after spending must also pass the first-use test. We do not infer extinction at any particular finite opening from a probability tending to zero at other openings.

## What if growth need only use the issue once?

Require just one use strictly before each next loss. Until that first use all of \(W\) remains with the tracked \(Y\). In the same observation advance if \(W\) was used before the terminal single. The bound is now \(31/33\) per stage. Here is a short verification, also covering stops. At the next hit of the two lists, for \(r=3\) every touch of \(Y\) is already too soon or ends the attempt. Its fraction is at least \(1/3\). For larger \(r\), with \(b\) other names in the part, failure has probability at least
\[
  \frac{\binom r2+rb\,a_{r-1}}{\binom{r+6}2+(r+6)b}
       \ge a_r,\qquad a_3=1/3,\quad a_4=2/15,\quad a_5=2/33 .
\]
This uses internal pairs of \(Y\) and single uses with the other \(b\) names, conditional on the actual pre-hit state. A stop on an exception also ends the observation for this count. This is the [one-use race](../../AFTER-RESET-20261214-001/fourth/proof.md#price-the-unique-candidate). If \(r=2\) continuation is impossible. Thus \(\mathbb E T <20\) and the same estimates give (1) with \(31/33\) and a larger absolute constant. The first use may even coincide with the next loss if the simultaneous hit is allowed, using the earlier \(65/66\) estimate and testing the first-use merger at that payment as in the lifting proof. These variants still say nothing about an intervening loss **before** any use.
