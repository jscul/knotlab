# The sizes that supply several effects of the same loss

[Law on large losses](limit.md) · [Price at an ordinary loss](price.md) · [Attaining the price](lower.md)

For the next actual payment, require the payment itself to be a loss in all three events below. Let \(S\) be its prepayment part size. Look at all later links from this payment, requiring the whole issue spent strictly before each next link. A fork means that some reached loss, possibly the starting payment, has at least two distinct direct successors. This includes overlapping lines. For the lower estimate require something stronger at the starting payment itself, namely \(m\) direct successors in disjoint parts, the same full fourteen-name loss on each and all its output parts untouched at one observation. Here \(m\ge2\) is fixed.

In the [limiting next-payment distribution](../../ONE-HIDDEN-SUM-20261214-001/free/limit.md) from one knot, put \(p=4/\lambda=1.144\ldots\), using the growth exponent of the ordinary part. Then
\[
\begin{split}
 \Pr(S>x,\ m\text{ such successors})&=\Theta_m(x^{-p}),\\
 \Pr(S>x,\ \text{any fork})&=\Theta(x^{-p}),\\
 \Pr(S>x,\ \text{any continuing infinite path})&=O(x^{-p}).
\end{split}
\]
These are probabilities of events. No upper bound on the **number** of successors on a qualifying history is being used. For comparison, having even one direct effect has tail of order \(x^{1-p}\) by the [race result](limit.md). Among losses above size \(x\), the chance of a fork thus has order \(1/x\), even with a choice among all later times. The size of the original part has finite conditional mean given a fork, and infinite conditional mean given at least one effect, in the limiting distribution. Both means are about the size at the source, not the size of the causal family.

## How many names have to remain outside the ordinary groups?

Keep the [actual physical charge](../../PRICE-THE-STOCK-20261215-001/inherited/proof.md). At a part of size \(s\), mark every remaining nonaffine table from the seed or a previously doubled physical group. Let \(Z\) be the sum of arity minus two on those tables. Put \(q\) equal to the chance a uniform pair inside this part traverses at least one marked table, counting a marked endpoint as traversed. Then
\[
 q\ge Z/(s-1).
\]
Such a traversal lowers the sum of \(Z\) over the daughters by at least one. Its only possible increase is at a first double of an unmarked group, by at most four with probability at most \(5/(s-1)\). This description is for charging the actual growth only.

Remove the marked nodes in the current parity tree, retaining every name as a leaf, even if it now stands alone. If the resulting pieces contain respectively \(m_i\) current names, then
\[
             1-q=\frac{\sum_i m_i(m_i-1)}{s(s-1)}
                    \le\frac{\max m_i-1}{s-1}.
\]
Thus one piece has at most \(q(s-1)\) names **outside** it. It consists of ordinary mixed groups and free individual slots at one sum. Indeed unmarked nonaffine nodes are ordinary leaves with their mixing tests. All the other nodes left there have only a parity equation. The values on the attachments to the removed nodes are determined by the words outside, summing each separated branch's equations. Solving the remaining parity equations leaves only their total and the mixing tests. The simultaneous restrictions on the other names can be put into one arbitrary predicate. If all remaining names lie at a single marked group the estimate is trivial.

The [price argument](price.md) also allows free slots in the tracked collection. Track such a slot with weight one. It has no mixing test, and it disappears when used. Two separate tracked inputs still yield the same gain of at least two, a cross to the other names still adds three. For a stolen free slot its value can be chosen freely in the [lifting proof](lift.md). A first use of the issued six can join a piece carrying an original free slot. If a triple pays with a free slot there is no \(Y\) list to follow, just as when two triples pay. A spare free slot fits either total. All bounds then hold with the same constants.

Consequently, given this actual part and its physical past, but **before selecting its pair**, the chance of a loss leading to any fork or to survival is bounded above by
\[
                         C(q+1/s).                                      \tag{1}
\]
For \(q\ge1/2\) or bounded sizes increase \(C\) if necessary. Otherwise the chance to use any of the outside names is at most \(2q\), and of an internal double among the tracked groups at most \(5/(s-1)\). A cross between two different tracked groups can lose a meeting only when a triple shortens. Indeed the arbitrary predicate is unchanged, each other tracked group still admits single flips, and fitting the total is free on spare tracked groups. The postpayment tracked weight is at least \(s/6\) and the outside inventory at most \(qs\). Apply (1) of the price proof. This covers the whole subsequent family.

## A bound at the sizes being sampled

Uniform bounded moments of the physical charge on their own would lose precision on a small tail event. Use a weight depending on the actual size:
\[
       f_x(s)=\min\{(s/x)^2,1\},\qquad
       V_x(s,Z)= f_x(s)(e^Z-1).
\]
Sum \(V_x\) over every part. There are absolute \(C_1,c>0\) for which the conditional expected change in that sum at a payment in size \(s\) satisfies
\[
              \mathbb E\Delta V_x\le C_1 f_x(s)/s-c f_x(s) q.          \tag{2}
\]
To check this, the sum of \(e^{Z_i}-1\) over daughters is at most \(e^{\sum Z_i}-1\), even when a payment has many daughters. The largest weight factor grows by at most \((1+4/s)^2\le1+16/s\) for \(s\ge2\), at most nine. The charge changes therefore give the upper bound
\[
           e^Z f_x(s)\,[D/s-(1-e^{-1})q],\qquad D=16+90(e^4-1).
\]
At \(Z\ge2D/(1-e^{-1})\) the negative term absorbs the positive one with half to spare by \(q\ge Z/(s-1)\). At smaller \(Z\) enlarge the constant on \(1/s\). This proves (2), with no attempt at a favorable numerical constant.

For a given complete part type \(A\), let \(h(A)\) be the conditional probability of a fork or survival, drawing the pair and the entire later family. No earlier rival is tested, so it is intrinsic to this current type. By (1) and (2), summing in actual ranks, taking expectations and dropping the nonnegative terminal potential,
\[
 \frac1n\sum_{j=1}^n \mathbb E[f_x(S_j) h(A_j)]
 \ \le\ \frac{C_2}{n}\sum_{j=1}^n \mathbb E[f_x(S_j)/S_j]+O(1/n).
\]
Here \(A_j\) is the acting part chosen by the uniform first name **without revealing the name itself**. Both tests are bounded on the present type. Its convergence therefore gives the identical inequality at stationarity with the final error removed. There is no assumption that the bookkeeping presentation itself has a stationary distribution. The [size tail](../../ONE-HIDDEN-SUM-20261214-001/free/tail.md) gives
\[
 \mathbb E_\pi[f_x(S)/S]\le x^{-2}\mathbb E_\pi[S\,{\bf1}_{S\le x}]
                          +x^{-1}\Pr_\pi(S>x)=O(x^{-p})
\]
because \(1<p<2\). This proves the upper estimates. Using the limiting law for a fixed threshold first is essential.

## Why this power is attained

In \(x<S\le 2x\) there is mass asymptotic to \(K(1-2^{1-p})x^{1-p}\) with \(K>0\). The [ordinary descriptions](limit.md#from-one-knot) with all four group sizes in positive proportions cover all but a vanishing fraction of that mass. A cross of a triple with a six has probability bounded below there. The [direct construction with unrestricted surrounding activity](lower.md) gives probability at least \(c_m/S\) of the required \(m\) successors from that very loss, with its own six already spent. This proves the lower estimates. For each fixed threshold and \(m\), the [frequency theorem](../../ONE-HIDDEN-SUM-20261214-001/free/frequency.md) also gives the corresponding proportions of origins in one complete history, where future effects may occur after the counted prefix. This claim gives no rule to select successful origins in advance.
