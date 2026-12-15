# When can a change of physical block matter?

[What stays together](../attached/proof.md) · [The genuine departure](../attached/routes.md) · [Earlier charges](where.md)

Use the same full class as in the [rank estimate](ranks.md). Count distinct payments. Almost surely there are only finitely many reached changes from i to a same-branch first R payment j for which the acting part before i, and every part on the actual descent to j just before and after intervening draws, have size at least
\[
                   d_i=N_i^{3/8}(\log N_i)^2 .
\]
Here the final size tested is just before j. We do not require either daughter at j to be large. This concerns the case where j does not traverse the image of the source block. It need not traverse any particular other block. We count a direct link, without conditioning on the future choice of a path. The threshold grows. The estimate gives no fixed small size which every such switch must visit.

### All parts simultaneously

For a cut with N names, put \(L_N=40\log N\). Except on a summable set of cut probabilities, removing any single physical supplier in any part cannot give two sets of branches both containing more than \(L_N\) of that part's names. Ignore the supplier's own names in this comparison.

Indeed run the [two-colour tests](../../KEEP-TRIPLES-20261215-001/scale/colours.md) on **every** part from the seed. The costs of existing tests have nonpositive drift, even through division. Each actual double starts at most eight tests at bounded total cost before passing them to daughters. There is no initial cost at a single seed holder. Thus the expected total charge at rank n is \(O(1+n)\). A violating assignment costs at least \((5/4)^{-144}[(5/4)^{L_N}-1]\). Markov's inequality gives a summable bound since \(40\log(5/4)>8\). Conditioning on a finite actual starting tape is harmless.

In a part with \(c>4L_N+20\) names at such a good cut, some block B has every incident branch of mass at most \(L_N+8\), measuring only names in this part. To see it, give each supplier its current mass and walk in the incidence tree toward any component of mass greater than \(c/2\), stopping when there is none. The walk cannot immediately go back. A stopping supplier has at most eight names. If any of its components has more than \(L_N\), the others together also exceed \(L_N\). If none does, accumulate components until the total first exceeds \(L_N\), leaving more than \(L_N\) in the rest. Both violate the cut condition. At a stopping block, the supplier at the start of any branch has all the other branches on one side of it of mass at least \(c/2\). This bounds that branch minus its supplier by \(L_N\), as claimed.

### A marked payment almost always traverses this block at large size

In the estimate for the weighted live populations C and G, the candidate next single or first use touches at most three or eight specified names respectively. Conditional on the past, the rate of such payments that miss B is at most \(16(L_N+8)/(c-1)\) per registration, by counting ordered choices of a marked name and its partners in its branch. These are rates before division by N. In comparisons with \(c\ge d_i\), this is \(O(N_i^{-3/8})\). A fresh J acts on a fixed small size. The [weighted live-time bound](ranks.md#consequences) proves finite mean total missed sources on good large cuts. The other cuts contribute only finitely many physical ranks almost surely. For each such exception there are finitely many older guards and at most one first use per guard.

### The remaining departures

Suppose i traversed B. Deletion of the merged block now gives subbranches of its former branches and the new issue. None has mass exceeding \(L_{N_i}+8\) in any daughter. Through all later services the maximum such mass along a descent can rise by at most six per payment. An internal service adds at most four there, a crossing only subdivides prior branches and adds the fresh six, and restriction to a daughter never increases a mass. If a branch has mass at most half, the preceding good-cut condition bounds it by \(L_N+8\). Thus up to \(N_j\le N_i^2\), while along the stipulated large descent and on good cuts, all these masses stay at most \(2L_{N_i}+8\) by induction for sufficiently large i. Any earlier bad cut affects only finitely many starting ranks.

There is no difficulty from longer waits. For each intact guard left after i its chance of no touch by the first cut with \(N\ge N_i^2\) is at most the product of \(1-8/N\) through the earlier cuts, hence \(O(N_i^{-2})\). Losing the eight together ends the test as well. Use the [factorial tail](where.md) to discard the almost surely finitely many sources with more than \(\log N_i\) eligible older guards. The remaining long waits have summable probability even over all source ranks.

At any remaining eligible cut, for a specific guard the fraction of all its touches which pay R with an outside name in its one branch is at most
\[
             \frac{2(2L_{N_i}+8)}{8c-36}
             =O\!\left(N_i^{-3/8}/\log N_i\right).
\]
Here \(8c-36\) counts every pair touching the eight. Stop on failing any cut condition. The same upper price holds from the source by summing against the conditional first-touch probabilities, without conditioning on the future descent or on eventual success. Summing over the at most \(\log N_i\) eligible guards then the already reached sources is finite by the [rank estimate](ranks.md). Every such link without the earlier exceptions has been included. No step treats different reached paths as independent.

The remaining possibility is real. In the [small replay](../replay/check.md) the first payment elsewhere causes another loss. This estimate leaves open precisely the price at smaller visits for this kind of departure. It does not bound the total price of independent new openings.
