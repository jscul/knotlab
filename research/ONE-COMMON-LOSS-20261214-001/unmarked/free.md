# A single free history has infinitely many distinguishable lasting sizes

**Claim.** Start at one eight-name knot. Use a uniform eligible first name, then a uniform legal partner forever. After \(n\) births read the sizes of **all** permission parts, in decreasing order, append zeros and divide by \((n+2)^\alpha\), where \(\alpha=0.87382233467\ldots\) is the [proved group exponent](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md). Almost surely this list converges in sum of squared differences to
\[
                 L_1>L_2>\cdots>0,\qquad \sum_i L_i^2<\infty .
\]
For every fixed \(k\), the joint law of the first \(k\) limits has a density in \(k\) variables. This holds also conditional on any specified reachable finite prefix. In particular, even if one knows the first \(k-1\) values exactly, the next one still has a continuous distribution for almost every such observation. [Test](../plan/free.md)

No group is marked by the reader and no births are selected. The k numbers are not independent as stated. The density assertion excludes their all being fixed smooth functions of one common random size. [What information this licenses](read.md)

## Follow one current part and control all later ones

For the proof only, continue each part on a largest remaining child at every service, resolving ties by the earliest available name in birth and slot order (preserved under local reranking). Begin a new succession on **each** other child. Distinct successions can never rejoin. A part always has at least one child and receives every finite number of further family services almost surely. The [largest-child theorem](../../RENEW-CAUSES-20261213-001/escape/proof.md) gives eventual persistent ordinary growth along each of these successions, simultaneously from all finite cuts. The [ordinary proportions](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size) and negligible remaining population in such a part consequently give a finite strictly positive limit for its size divided by \((n+2)^\alpha\). These are the actual parts of the unchanged law. The proof does not assume an earlier cause can stay on one of them.

There are infinitely many successions. Otherwise eventually the total number would be fixed, with each of their sizes of order at most \(n^\alpha\). Their sum is \(8+4n\), which grows faster. The difficulty is uniform control of the later arrivals.

Write \(P_z(n)=\prod_{i<n}(1+z/(8+4i))\), \(Q(n)=P_{2\lambda}(n)\), \(\lambda=4\alpha\). Then \(Q(n)\) is between fixed positive multiples of \((n+2)^{2\alpha}\). At a new child's birth \(m\), let \(v\) be its initial size. Following **all** of its descendants let \(T_n\) be their total size and \(F_n\) the sum of their squared group weights as in the [conditional family estimate](estimates.md#when-a-new-family-is-small). In particular \(V\ge c/10\) for a part of current size \(c\). For \(n\ge m\),
\[
  B_n=\frac{F_n}{Q(n)}
        + C\frac{T_n}{8+4n}\sum_{i\ge n}\frac{1}{Q(i+1)}
\]
is a nonnegative supermartingale in global births. Indeed \(T_n/(8+4n)\) is a martingale, and a service occurs in the family with exactly that conditional probability. The square estimate charges \(C\) only at such a service. Thus at arrival \(B_m\le C_1(v^2+v)/(m+2)^{2\alpha}\). The estimates remain true in the global filtration.

By the [bound on smaller children](../../RENEW-CAUSES-20261213-001/escape/proof.md#two-sides-of-one-physical-supplier), for one deterministic sufficiently large \(D\) all except finitely many new successions start at sizes \(v\le D\log(m+2)\) almost surely. Retain just these small launches, testing at birth. There are deterministically \(O(2^j)\) new successions over the entire interval \(2^j\le m<2^{j+1}\). Their number telescopes to the increase in the number of parts, bounded by half the final number of names. Thus the combined starting budget of the retained launches on this interval is at most
\[
          C_2 (j+1)^2 2^{-(2\alpha-1)j}.
\]
This bound is summable. It would have been incorrect to count only one new family per service.

To control the sum at every later draw, consider launches at or after a deterministic rank \(b\), and stop on the first global draw where their current sum of \(B_n\)'s exceeds \(u>0\), or at a finite horizon. For each launch observed by this stop, apply the supermartingale bound from its own birth to that same stop. The event of inclusion is known at the birth, including at a crossing caused by the new launch itself. Equivalently, sum conditional drifts of all already living accounts until the stop and add each new starting budget. The expected stopped sum is bounded by the sum of the deterministic bounds over intervals meeting \([b,\infty)\). Thus the probability of ever crossing \(u\) is at most this tail divided by \(u\). The proof counts some descendants several times to give an upper bound. It assumes no independence among those accounts.

As \(b\) increases the supremum of the tail sum decreases, so the limit is zero almost surely by the probability bound for every positive rational \(u\). The finitely many excluded starts do not affect this conclusion. At every rank the squared normalized sizes of successions started at or after \(b\) are bounded in sum by a fixed multiple of this same tail. Therefore the sequence of sizes indexed by the proof's successions converges in squared sum: take a finite prefix, use its individual convergence, then use the uniform tail for the rest and for its limits. Sorting cannot increase the sum of squared differences between two such nonnegative lists. For finite lists, swapping a reversed match increases the sum of products and lowers that error. Truncation and the squared tails give the same fact for the countable list. This proves convergence to the sorted positive sizes.

## Why a finite list of limiting values has a joint density

Condition at a finite cut on all its history, with current parts of sizes \(s_1,\ldots,s_d\). Partition the future by **whole** descendants of these parts. The choice of which family gets each next turn is independent of all their internal ranked choices: drawing family \(i\) adds four to its size regardless of the pair. If there have been \(b_i\) turns in each, the chance of choosing \(i\) is
\[
      \frac{s_i/4+b_i}{\sum_j(s_j/4+b_j)} .
\]
One can equivalently first sample shares \(p_i>0\), \(\sum_i p_i=1\), with density proportional to \(\prod_i p_i^{s_i/4-1}\) on the first \(d-1\) entries, then sample independent family choices with those shares. This is the literature's Dirichlet mixture. To check the calculation, the integral of that product with positive exponents shifted by the counts is \(\prod_i\Gamma(s_i/4+b_i)/\Gamma(\sum_i(s_i/4+b_i))\), obtained by setting each positive integration variable in the product of gamma integrals to a common sum times its share. The ratio after adding one count is the displayed probability. This proves agreement on every finite order. Almost surely empirical shares converge to the sampled ones by the law of large numbers, independently of the internal ranked histories.

For a given family, in its own number of turns \(r\), its largest part divided by \((r+2)^\alpha\) has a positive finite limit \(U_i\). This also follows from the already proved convergence with succession labels restricted to that family and \(r/n\to p_i>0\). Every finite local rank is visited, and the limit in local ranks is measurable from that local ranked history alone. Thus the \(U_i\) can be conditioned on without fixing the shares. In global units the leading values of each of the current families are \(U_i p_i^\alpha\).

Fix \(k\) distinct families with at least one other family remaining. Conditional on the local histories the \(k\) chosen shares have a joint density, by integrating out the others with one spare coordinate determined by their sum. Raising each strictly positive share to the fixed positive power and multiplying by its local positive constant preserves absolute continuity. Thus the probability that these \(k\) leading values fall into any specified null set is zero.

Any two different limiting successions coexist in distinct parts at a sufficiently late finite cut. By the same calculation applied to *these individual successions* with their local limits, all ties have probability zero. There are only countably many cuts and choices of parts, and at least one spare exists eventually. At a sufficiently late cut the top \(k\) successions are necessarily in \(k\) different families, each the largest limiting member of that family. Apply the null-set argument to every finite cut and every ordered choice of \(k\) distinct parts there. One must use the countable union, since the cut identifying the eventual leaders is not specified in advance. This gives the claimed joint density. Conditioning on any reachable finite prefix preserves null events. All arrivals in this proof are counted under the unrestricted drawing.
