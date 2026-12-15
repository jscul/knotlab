# A polynomial number of distinguishable part-size intervals

Under the [same unrestricted one-seed drawing](proof.md) there is an absolute \(c>0\) such that for all sufficiently large deterministic \(n\),

$$
             H(Y_n\mid\Pi_n)\ \ge\ c\,n^{1/40}\log n.
$$

Here \(Y_n\) is the unnamed histogram of sizes and minimum weights, and \(\Pi_n\) includes the whole physically named roster and its partition into permission parts. This improves the fixed-time bound by letting independent actual sixes grow for longer and keeping all activity in their detached families. The exponent is a proved lower bound.

## A growing part with a uniformly priced set of other draws

Use the same [five first payments](stock.md#spend-every-initial-name-on-either-side) on each of the two actual sixes. Each side is now one part of size 26, containing 15 names in \(A,Q,R\) and mixed ordinary groups of sizes five and six. The ordinary collection enters the remaining conditions only by its aggregate parity \(h\), up to a constant. The two sides' different sign tests are carried by \(A,Q,R,h\).

In the side being followed, consider **every** payment between distinct groups of this ordinary collection, including groups of size three. A hit on a triple splits off its last two names as an independent opposite pair. A hit on each of two triples splits off both pairs. Each has its whole future free thereafter. The shorter groups of sizes at least three and the new mixed six stay with the 15 names, subject to the same predicates and an updated constant in \(h\). The flip witnesses in the [five-payment calculation](stock.md) show that this whole continuing roster is one permission part on both choices of the original six. Both choices yield the identical labelled permission parts, and the detached families have identical complete relations. This follows inductively for every finite sequence of the indicated services, however daughters interleave.

Write \(G\) for the current number of ordinary names, \(s=G+15\), and \(g_i\) for the sizes of their groups. The instantaneous auxiliary rate of accepted crosses is \(\sum_{i\ne j}g_i g_j/(s-1)\). All other pairs in this **one part** have total rate at most 35. The 15 specified names have individual expenditure rate two, and the same-group doubles in ordinary groups have total rate at most \(5G/(G+14)\). No payment outside this part is disallowed. To price the indicated trajectories, run just its accepted transitions with their actual rates. Given its path up to \(t\), the density that no other payment in the part has intervened is the factor \(\exp(-\int_0^t\lambda_{\rm other}(v)\,dv)\ge e^{-35t}\). This follows by multiplying the exponential holding densities at each successive visit, including survival to any stopping time of the accepted transitions. Independent daughter clocks integrate out with unit probability. The factor charges every alternative draw excluded from this event.

Require one first cross of the starting five with the six. Immediately after it \(s=30\) and the ordinary groups have sizes four, five and six. Define \(L=\sum_i (g_i-2)\), initially 9 at this stage. Every later accepted cross raises \(L\) by exactly two. Each of its old groups loses one unit, including when a triple leaves the collection, and the new six contributes four units. The actual continuing size increases by 0, 2 or 4. Since \(3\le g_i\le6\), after \(b\) further accepted crosses

$$
 G\ge \tfrac32(9+2b),\qquad
 \lambda_{\rm cross}\ \ge\ \frac{G(G-6)}{G+14}\ \ge\ G-20.
$$

The small-\(b\) rates are positive and uniformly bounded below (already \(G\ge 11\)). To reach any integer \(B\ge32\) it suffices to take \(\lceil B/3\rceil\) accepted crosses. With \(H_B\) the first time the continuing size is at least \(B\) after the required initial cross, the accepted-transition experiment therefore satisfies

$$
        E H_B\ \le\ C+\tfrac13\log B .
$$

Indeed for \(b\ge4\) the conditional mean time to the next accepted birth is at most \(1/(3b-7)\), whose sum through \(\lceil B/3\rceil\) has this bound. At entry the size belongs to \([B,B+3]\). No expected growth under unrestricted, possibly interrupted preparations has been assumed here.

## All the trials stop at the same actual rank

Start the count at deterministic \(m=\lfloor n^{19/20}\rfloor\). With probability tending to one there are at least \(\epsilon m\) mutually disjoint pairs of independent \(E,O\) sixes, by the [positive fixed-rank supply](../../ONE-HIDDEN-SUM-20261214-001/free/limit.md). The separate [35-service preparation inside one actual even six](../controls/six.json) is also a finite reachability check. The supply follows from the full free process; its positive constants include the opportunity and preparation costs of producing both types.

Put \(B_{\max}=\lfloor n^{1/40}\rfloor\), \(\delta=1/B_{\max}\), and use the disjoint target intervals \([B,B+3]\) for multiples of four \(B\ge32\) with \(B+3\le B_{\max}\). Allocate disjoint paired trials evenly among these order \(B_{\max}\) intervals. Write

$$
\tau_n=\sum_{i=m}^{n-1}(8+4i)^{-1}=\tfrac1{80}\log n+o(1).
$$

The elapsed auxiliary time to rank \(n\) differs from \(\tau_n\) by at most \(\delta\) except with probability \(O(B_{\max}^2/m)=o(1)\), by the sum of the independent rank holding-time variances. This estimate includes all actual payments, even those far outside the selected pairs.

Price one successful trial for a specified interval. Both sixes first complete the same five payments by a small fixed auxiliary time \(u>0\), with no more service in either before \(u\). This costs a fixed positive probability. The inactive one receives no further service through \(\tau_n+\delta\), at price \(e^{-26(\tau_n+\delta-u)}\). The other's first waiting time \(D\) from \(u\) has density \(26e^{-26D}\). At this first service require the five-by-six cross, costing \(30/\binom{26}{2}\). Its subsequent accepted-transition process and daughter histories are independent of \(D\), with common law on either founding kind.

For \(B\le B_{\max}\), the mean bound gives \(E H_B\le C+\log(n)/120\). Thus \(H_B\le0.9\,\tau_n\) with probability bounded below by a positive constant for all large \(n\), by Markov's inequality. For each such path, the desired placement \(u+D+H_B\in[\tau_n-2\delta,\tau_n-\delta]\) specifies a nonnegative interval of \(D\) of length exactly \(\delta\). Integrate the density over that interval. The active-side no-other-payment price through the hit is at least

$$
 e^{-26D}e^{-35H_B}\ \ge\ e^{-35\tau_n},
$$

since \(D+H_B<\tau_n\). On hitting the target, require no further payment in the continuing part through \(\tau_n+\delta\). This costs at least \(e^{-3B_{\max}\delta}=e^{-3}\). The branches already separated at earlier crosses continue with **all** their actual draws, even while the continuing part waits. There are no further restrictions. The probability of the complete event, with both possible active sides admitted, is at least

$$
                c_1\,B_{\max}^{-1} e^{-61\tau_n}
                 \ \ge\ c_2 n^{-63/80}.
$$

The exponent includes the chosen early wait, moving and holding the size within the specified interval, and the inactive side's wait. Intervals of time implement no decision in the law. A trial that departs the condition ceases to contribute to the lower bound, while its actual growth is retained.

## What reaches the unnamed score

There are order \(m/B_{\max}\) independent trials per target interval, conditional on the true earlier cut with sufficient supply. The mean of the success count \(K_B\) is at least order \(n^{11/80}\). Its variance is at most its mean. A union bound over the \(O(n^{1/40})\) intervals gives \(K_B\ge n^{1/10}\) simultaneously with probability tending to one. Intersect with sufficient earlier supply and the fixed-rank clock bracket. Independence from this last event is unnecessary.

Reveal the same extra past, held times, failed trials and successful relative transcripts as in the [exchange proof](proof.md#counting-which-branch-supplied-the-larger-part), forgetting the founding-six assignment independently in every successful pair. In this version also reveal the complete interleaved histories of every detached daughter through \(\tau_n+\delta\). They have identical complete missing states, names and pair prices in both assignments. The prescribed active-part pairs at all times have equal exact prices on both entrances, including the competition from the unused 15 names, same-group doubles, detached families and every outside draw. Thus the two whole histories have equal density under the original law. The assignment bits are independently fair within the resulting class. The full named \(\Pi_n\) is determined by the disclosed data even with the original physical birth-slot numbering.

On the fixed-rank bracket the continuing part lies in its assigned size interval. Its actual minimum when descended from \(E\) exceeds the value when descended from \(O\) by exactly one. Each service raises the family's sum of minima by one, and every removed daughter had the same initial minimum and subsequent history on either assignment. The inactive companion at size 26 compensates outside all observed intervals. The score \(Y_n\) determines the **sum of the minimum weights of all parts with sizes in each interval**. After the extra disclosure, this sum has a known offset plus the number of \(E\)-active successes in that interval. This works when the exact size on entry and the number, sizes and later births of detached parts vary across the successful histories. The offsets include all other activity, even when an old detached daughter has itself entered a target interval.

There are order \(n^{1/40}\) such disjoint sum readouts. Conditional on the auxiliary disclosure their nonconstant terms are independent fair binomials with the indicated \(K_B\). On the event just proved each readout has at least \(c_3\log n\) bits. Averaging proves the stated entropy bound for the original freely grown opening. The proof uses no new law or steering to synchronize returns, nor any inference about one cause surviving forever.

## What occurs repeatedly along one freely drawn history

The trial supplies actually occur in every one of the specified intervals at all sufficiently large ranks, almost surely. To check this strengthened quantifier, the known six-name supplies hold at every sufficiently large \(m\) almost surely. Conditional on enough supply, the independent Bernoulli counts have lower-tail probability at most \(e^{-c n^{11/80}}\) in each interval. This follows by bounding \(E e^{-(\log 2)K_B}\le e^{-E K_B/2}\) and applying Markov's inequality at half the mean. The clock-bracket failure is summable too. For the sum of the independent exponentials of rates \(\lambda_i=8+4i,\ i=m,\ldots,n-1\), its centered moment generating function is bounded by \(\exp(C z^2/m)\) for \(|z|\le\lambda_m/2\), since \(-\log(1-z/\lambda_i)-z/\lambda_i\le C(z/\lambda_i)^2\). Taking \(z\) of order \(m\delta\) of either sign gives failure at most \(2e^{-c m\delta^2}\). Sum the probabilities of these failures over all integer \(n\) and use the almost sure supply. Removing the auxiliary clock preserves the implication for the existence of the paid configurations in the discrete history. This concerns many newly begun trials. Every given one of the 15 protected names is eventually used almost surely because its inclusion probability at rank \(i\) is \(2/(8+4i)\).

There is also an almost sure conditional-entropy conclusion along dyadic observation ranks. The two types have a quantitative supply failure \(O(m^{2\alpha-2})\), with \(\alpha<1\), by applying the [fixed finite history supply bound](../../WHICH-SEPARATION-20261214-001/free/supply.md) to the separate even six and to the [finite history supplying the odd six](../controls/six.json). Disjoint copies supply at least this many independent parts of each type. The combined failure probabilities are therefore summable on dyadic ranks. If \(G_n\) is the favorable event on which every interval has \(K_B\ge n^{1/10}\), the probability that \(\Pr(G_n\mid\Pi_n)<1/2\) is at most \(2\Pr(G_n^c)\). On the complementary menus, the exchange-class entropy lower bound still holds with a factor \(1/2\), since these classes refine the named menu. Almost surely \(H(Y_n\mid\Pi_n=\text{the actual menu})\ge c n^{1/40}\log n\) at all sufficiently large dyadic \(n\). Expectations in the main theorem cover every sufficiently large deterministic rank.
