# A late direct effect costs more

The [three finite-horizon bounds](../context.md) have enough room to charge **more** for a late success. Start at any actual loss in a part of size s. Keep every competing birth. Let \(v=s+4\). For a positive j let \(I_j\) be one when the jth later payment in its whole family is a direct successor under at least one legal change at that fixed loss. In particular this counts multiple explanations once. Then
\[
 \mathbb E\sum_{j\ge1}(1+4j/v)^{1/8000} I_j\ \le\ 120v(s-2).
\]
The small power is an explicit sufficient value. It is not estimated to be optimal. It is the physical **family** rank, not the number of useful draws.

## Change one rate in the proof

Use auxiliary time from the source. Fix one unavailable original x. Give every surviving payment that avoids x its unchanged rate. Spend x at an independent deadline of rate two, at which the comparison ends. This has exactly the same law up to use of x, since its total use rate is always two. Discard the identity of the final payment. No earlier payment changes its relative price. Ignore all other reasons the comparison may end only where the upper count permits it.

Set \(\epsilon=1/2000,\ \lambda=2-\epsilon,\ d=2/\lambda\). Replacing the deadline by one of rate \(\lambda\), leaving all nonterminal rates unchanged, multiplies the density of every surviving prefix through time t by \(e^{\epsilon t}\). This is an auxiliary calculation, not a new sampling rule. The original drawing continues to include payments involving x. Here is a quantitative check of the three bounds with this smaller expiration, in the same induction order and units.

### General count

Every other initial name has nonterminal hazard at most two. The mean number L spent before expiration is at most \(2v/(2+\lambda)\). A new original-pair issue stays unspent through expiration with chance at least \(\lambda/(12+\lambda)\). Thus the price per name is at most
\[
 1+{1\over2+\lambda}\max\{U,\ T+U(1-\lambda/(12+\lambda))\}<120 .
\]
This follows from the same [count of final trees](general.md#counting-nested-mergers). The lower bound on a local touch or the deadline was \(a+2\) with a local names, including when x shares a host. The thinned process has lower bound \(a+\lambda\) because only the terminal hazard changes. The rates of all desired internal pairs are unchanged. This is exactly what is needed for comparison with a standalone account having independent expiration \(\lambda\). No x is needed inside the standalone account.

### First exposure

For [the tracking calculation](exposure.md), use the same additive increase \((15/2)(d-1)\) on the two fallback allowances \(15/2,45/8\). All differences are then unchanged and terminating stock costs no more relative to the new price. Since \(\lambda(15/2)(d-1)=\epsilon(15/2)\), the loss of expiration credit on either old price is covered. This increases each of the two old allowances by a factor at most \(d^2\). The large-w hitting probability used no expiration credit and retains its old upper bound. The U cap for an odd group or a six is unchanged.

At each of 46 tracked touches the conditional price expression at fixed host size increases by a factor at most d for the change of the denominator. Any maximum over hosts and the choice of an earlier fallback preserve an upper comparison. Thus the two final bounds are at most \(d^{48}\cdot0.6532453<2/3\) G units. The charge \(w=2/5\) in T units still covers both.

### The mixed six

In the [opening table](root.md), each of the first three payments changes its upper probability by a factor at most d. The allowance after a first or an averaged second payment of a two-input issue does not need to increase, because the corresponding isolated prefix now occurs at least as often. One loose original pays before expiration with probability at most \(d/2\). The four-loose-origin expectation and the first-double bound \(6/19\) increase by at most d each. For clarity, with the notation of the table the bound after the second private payment there is \(u\mathbb E(D+S/2)+\Pr(F)\), hence at most d times the old one. The eighteen-name row c increases by at most d, including its \(9/10\) probability of a further service. The price e increases by at most d, and the three-loose row by at most \(d^2\) including the chance of any loose touch. No row's remaining coefficient increases by more than \(d^2\). Thus
\[
 2+200d^5(1311307/1343680)<200 .
\]

### Crossing the two factors

Use [the same phases](../factors/proof.md). On the outcome where B fixes first take the initial potential \(a_0=101/100\) in T units. Take \(a_1=8/5\) after one private H payment and \(a_2=8/5+(47/50)a_0\) at prospective registration on the next. The necessary hit for another restart has chance at most \(28/(28+\lambda)<47/50\). Early fixation costs at most the original 1 or \(4/3\). A two-singleton wait has price at most the initial price. The two rate tests at the smallest complement \(b=4\) are
\[
  (10/3)(a_1-a_0)\le\lambda a_0,\qquad
  [90(a_2-a_1)-80(a_1-a_0)]/13\le\lambda a_1 .
\]
Larger complements only reduce the positive part of each drift.

On the other outcome raise the constant P from \(3/4\) to \(19/25\), leaving every increment unchanged. The additional \(1/100\) adds no positive live drift, since it cancels on every continuation including a restart and can only help at termination. For stages zero through four the old active minimum was at most \(3/4+11\). The increase of expiration credit relative to the old test is therefore at least \(\lambda/100-\epsilon(3/4+11)>0\). For all later stages use \(P+h/2\) or \(P+b\). With \(h,b\ge4\) the cross rate \(2hb/(h+b-1)\) is at least \(32/7>4\) in the undiluted part. This alone pays the continuation increases in either linear bound. The fixing payment at cost b is still paid by the same cross estimate \(tb\le(2hb/(h+b-1))h/2\) for private H rate t. Taking the smaller potential is valid as before. The whole U charge is at most \(1+(101/100)200+(19/25)120=294.2<300\).

Thus the thinned comparison costs at most \(120v\) per x, uniformly over horizons. Equivalently the mean of the original comparison's directly successful payments weighted by \(e^{\epsilon t}\) is bounded by that amount. Sum over the at most \(s-2\) extra names to include every rival. No choice of x is imposed on future growth.

## Return to actual ranks

Under the actual drawing the time to family rank j is independent of the choices, with successive holding rates \(v+4i\). Therefore
\[
 \mathbb E e^{\epsilon t_j}
 =\prod_{i<j}\frac{v+4i}{v+4i-\epsilon}
 \ \ge\ \exp\left(\epsilon\sum_{i<j}\frac1{v+4i}\right)
 \ \ge\ (1+4j/v)^{\epsilon/4}.
\]
Together with monotone convergence this proves the assertion. In particular the expected remaining count after rank m is at most \(120v(s-2)(1+4m/v)^{-1/8000}\). It is an effective, very weak estimate. If Z is the total number of direct successors, charging them at the earliest possible ranks gives
\[
 \mathbb E Z^{1+\delta}\le(1+\delta)(v/4)^\delta120v(s-2),
 \qquad \delta=1/8000 .
\]

The same time argument uses the **global** roster at the source instead of v only inside \(1+4j/v\), when j counts later global births. All external choices are independent of this family's internal clocks. This gives a useful information distinction. Keep one source rank fixed. The mean number of its direct answers at ranks \(n+1,\ldots,2n\) is \(O(n^{-\delta})\), uniformly over its finitely many possible starting histories. If this mean is m, even before giving the reader the current state the entropy of the chronological binary answers is at most \(n h_2(m/n)=O(n^{-\delta}\log n)=o(1)\) by subadditivity and concavity of binary entropy. This contrasts with [all earlier losses taken together](../free/entropy.md).

A direct successor may start its own comparison. None of these bounds assumes or asserts that this second comparison succeeds with a price below one.
