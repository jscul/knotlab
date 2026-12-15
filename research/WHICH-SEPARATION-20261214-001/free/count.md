# Even the numbers of surviving names per issue leave a growing prediction cost

Use the [original drawing](../plan/odds.md) with [this additional observation](../plan/spent.md). The present information given for free is the entire permission partition and the groups of remaining names from the same issuing payments, up to **one** renaming. It includes the numbers per group and every intersection of the two partitions. It does not include the identity or birth rank of a group, its past payers, or the full missing relation.

At rank n let \(P_n(b)\) be the full conditional probability that exactly b old survivors lose at least one meeting at the next payment. The prediction is the list over b including zero. Let \(G_n\) denote the information just given. Under unrestricted growth from the seed,
\[
                   H(P_n\mid G_n)
                 =\Omega\!\left(\frac{\log^2 n}{\log\log n}\right)
                 \quad\text{bits}.
\]
The bound also holds if each probability need only be recovered to absolute error \(1/(3N_n)\) or less. This concerns how many answers the predictor must be ready to give on the actual distribution of **histories**. One observed number b carries at most \(\log_2(N_n+1)\) bits.

## Why the old comparisons separate individual entries

Any separation of old survivors in a complete part of size s affects all \(s-2\) survivors. Each loses every formerly permitted meeting with members of the other old pieces. Old survivors in other parts are unaffected. Thus a positive value b identifies the size \(s=b+2\) of the acting part. This argument requires only the complete-menu rule and that separated parts cannot join again.

Use the [two specified preparations](../../ONE-COMMON-LOSS-20261214-001/unmarked/paid.md#matching-the-group-sizes-as-well) on one ready six, for even \(k\ge4\). Each takes \(7k-11\) services, leaving a main part of \(6k\), a separate six and \(k-2\) parts of 22. They agree in \(G_n\) under one simultaneous matching. [Physical checks including the issuer rosters](../../ONE-COMMON-LOSS-20261214-001/physical/check.md). In the ordinary main part there are no triples and no next old loss. In the other main part exactly one of its k sixes must have odd parity. Every cross forces all other sixes independently even, a loss, with conditional probability of drawing a cross \(6(k-1)/(6k-1)\). Therefore changing preparations gives a positive increment of at least
\[
                   \frac{6k}{N_n}\frac{6(k-1)}{6k-1}
\]
in the coordinate \(6k-2\). Other main sizes in this list of tests cannot contribute to that coordinate. Neither can any of the sixes or 22s. The interior of a 22 can affect other predictions and is retained in the history. These comparisons are **whole preparations at generally different prices**, separate from the single equal-price changes used in the late-probability test.

## Pricing simultaneous trials on free histories

At \(m=\lfloor n/2\rfloor\) there are linearly many disjoint untouched independent sixes except with probability \(O(n^{2\alpha-2})\) by the [supply theorem](supply.md). Assign equal numbers of those sixes for observation to each even k from four to
\[
                 K=\left\lfloor c\frac{\log n}{\log\log n}\right\rfloor .
\]
The assignment may use the actual prefix, for instance in order of issue. It has no effect on any draw. Keep the unused sixes and other parts competing. For either of the two words from one six require the whole family to enact exactly that word before a small fixed time and have no other family services through a larger fixed time, as in the supply proof. Choose the times strictly below and above \((\log 2)/4\), respectively. The global rank n lies between them except with probability \(O(1/n)\).

Uniformly in k, each of the two words with this timing costs at least \(\exp(-C k\log k)\) in probability. Indeed take \(7k-11\) equal subintervals before the first time. Each assigned named pair has rate at least a constant divided by k, the total rate in that family is at most \(28k\), and each subinterval has length at least a constant divided by k. Requiring exactly the one payment in each subinterval thus costs at least a constant times \(k^{-2}\) per service. Holding the family unused costs at worst another \(\exp(-C' k)\). This argument imposes no upper bound on the work in other families. Choose c sufficiently small that each lower bound is at least \(n^{-1/8}\) for every tested k and all large n.

The independent family clocks thus give at least \(c_0 n^{7/8}/K\) occurrences per k with probability tending to one simultaneously. For example the variance of a count of independent successful words is at most its mean, so halving that mean costs at most four divided by the mean in failure probability. Sum over k and include the rank-timing error. We use this only to lower-bound the number of actual words completed and still untouched at rank n, ignoring the clock conditions for the next calculation.

## The hidden choices under the genuine conditioning

Given the prefix at m, reveal the ranked allocation to all its families. Reveal all the unsuccessful histories, everything else in the system and which of the tested families completed either word with no other service by n. On successes conceal which word. Whether a success could occur depends on its allocation count, but the allocation depends only on the initial family sizes and earlier allocation counts. The price of a particular internal word is the relative family product \(2/[(6+4j)(s_j-1)]\) over its services indexed from zero. The two prices need not be equal. Conditional on the exposed record, the hidden settings are independent with probabilities in their true price ratios. Each probability is at least \(n^{-1/8}\) for large n by the individual word bound and the fact that the sum of prices is at most one. This entire exposed record determines \(G_n\), since both outcomes within each family have the same two partitions up to one matching and no exterior initial name belongs to the issuing group of that untouched six.

At each k the hidden count of second words is binomial on \(M_k\) trials with parameter \(p_k\) given by this price ratio, independently between sizes. On the event of enough successes, \(M_k p_k(1-p_k)\) is at least \(c_1 n^{3/4}/K\). For a binomial count the largest mass is at most \(C/\sqrt{M p(1-p)}\). Indeed integrating \((1-p+pe^{it})^M e^{-ijt}\) over a full period and dividing by \(2\pi\) extracts the j-th mass. Bound its modulus by \(\exp[-2Mp(1-p)\sin^2(t/2)]\), use \(\sin(|t|/2)\ge |t|/\pi\) on \([-\pi,\pi]\) and integrate. Thus each count contributes at least a fixed positive multiple of \(\log_2 n\) bits of conditional entropy.

Given the exposed record, the observed coordinates recover the entire vector of these counts. Even the stated rounding error is too small to merge two consecutive counts in any one coordinate. Entropy adds across the independent counts. Averaging and then discarding the extra conditioning proves the claim. It is a cost for exact or sufficiently precise prediction from a compressed description of the **whole growing system**. It does not show that the law computes this list or that a single group transmits the whole amount.

## Coarser prediction

Fix **any** \(\delta>0\). The same lower bound holds for a discrete message from which, given \(G_n\), we can recover the list with all coordinate errors at most \(n^{-1/2-\delta}\). For \(0<\eta<\min(\delta,1/2)\) decrease c until both word probabilities are at least \(n^{-\eta}\). Now \(M_k\ge c_0 n^{1-\eta}/K\) simultaneously with high probability. Both hidden probabilities are at least \(n^{-\eta}\) and one at least one half. The maximum individual count mass is \(O(\sqrt K\, n^{-1/2+\eta})\).

At a given exposed record one answer in coordinate \(6k-2\) permits at most \(1+O(n^{1/2-\delta}/k)\) consecutive counts by the spacing bound. Such an interval has probability at most
\[
 O\big(\sqrt K\, [n^{-1/2+\eta}+n^{\eta-\delta}]\big)=n^{-\Omega_\delta(1)} .
\]
One message has to satisfy all these restrictions at once. Conditional independence multiplies the bounds. The negative logarithm of its maximum probability is thus at least a positive constant times \(K\log n\). Average over the record as above. This uses no particular rounding rule. It does need accuracy improving with size. The exponent one half is a limit of the argument, with no reverse bound at that precision.
