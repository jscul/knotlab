# Accuracy of later sizes on the unrestricted drawing

Use the growing system from one eight-name knot. A uniform eligible name chooses a uniform partner in its permission part. The roster at rank \(j\) is \(N_j=8+4j\). Put \(\lambda=4\alpha\), where \(\alpha=0.87382233467\ldots\) is the ordinary group exponent.

## A rate for one surviving ordinary collection

On a persistent ordinary collection of size \(c_j\) there is an almost surely finite random constant such that
\[
 \left|c_j/(j+2)^\alpha-L\right|
      \le C_\omega (j+2)^{-\alpha/2}\log(j+2).
\]
This holds simultaneously for each actual collection launched at a finite rank and surviving. The constants need not be bounded across collections.

Here are the details needed in addition to the [physical group growth equations](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size). For the vector \(X\) of the four counts let \(A=a^\top X\), \(a^\top B=\lambda a^\top\), \(Bv=\lambda v\), \(a^\top v=1\). The cited equations give conditional drift \((BX+O(m+1))/N_j\), with \(m\) the number of other names in this part. On persistence \(m=O_\omega(\log(j+2))\) and \(c_j=O_\omega((j+2)^\alpha)\). An increment of \(X\) is bounded in norm and is zero unless this part receives the payment. Its conditional second moment is therefore at most \(C c_j/N_j\).

Fix the launch rank and stop on exit or on \(c_j>H(j+2)^\alpha\) for a fixed integer \(H\). Center the increments before stopping. For the scalar product \(P_j=\prod_{i<j}(1+\lambda/N_i)\), starting the product at the launch, \(P_j=C_0(j+2)^\alpha(1+O(1/j))\) by summing logarithms. The centered increments of \(A\) divided by \(P_{j+1}\) form martingale differences with total expected square from rank \(j\) onward \(O_H((j+2)^{-\alpha})\). At \(j=2^h\) the squared maximal inequality bounds the probability of a tail larger than \(h\,2^{-h\alpha/2}\) by \(C_H/h^2\). A dyadic bound on every sufficiently late tail follows by summability and gives the asserted order at every rank. The predictable errors in \(A/P\) from \(j\) onward sum absolutely to \(O_\omega((j+2)^{-\alpha}\log(j+2))\) on persistence without the stop. Hence \(A/(j+2)^\alpha\) has the stated rate about its limit.

For the vector of centered, unweighted increments the expected squared norm through \(j\) is \(O_H((j+2)^\alpha)\). The same dyadic argument, this time for prefix maxima, gives \(O_\omega((j+2)^{\alpha/2}\log(j+2))\). On \(\ker a^\top\) the cited proof gives a uniform bound both on the norms and on the total variation in \(i\) of the products \(\prod_{\ell=i}^{j-1}(I+B/N_\ell)\). Summation by parts thus bounds the propagated centered sum by this same prefix maximum times a fixed constant. The propagated predictable errors sum to \(O_\omega(\log^2(j+2))\). This establishes the bound for \((I-va^\top)X\). Finally \(c_j=\sum_{s=3}^6 sX_s+m\). On every persistent track some finite \(H\) covers the whole stopped estimate, so taking the countable union over \(H\) and launches proves the claim. No step conditions a martingale on future persistence.

The [sorted-size theorem](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md) gives strict limiting inequalities and a uniformly vanishing late tail. Each fixed finite number of largest successions is therefore eventually made up of the same respective persistent collections. They inherit the rate above.

For an independent mixed even six growing in its own family, its largest part at local service rank \(h\) likewise has size \(U(h+2)^\alpha+O_\omega((h+2)^{\alpha/2}\log(h+2))\), with \(0<U<\infty\). To see this directly from the seed result, realize a fixed such six at a fixed finite prefix of positive probability. Its family has share \(p>0\) and its services conditional on \(p\) are independent Bernoulli allocations at global ranks. Their count through \(j\) differs from \(pj\) by \(O_\omega(\sqrt j\log(j+2))\) by the squared maximal inequality on dyadic intervals. Its leading succession stabilizes by the same distinct limits and vanishing late tail, restricted to this family. Substitute the allocation count in its global rate, using \(\alpha<1\), \(p>0\), and that every local rank is visited. The resulting assertion concerns only the local ranked history, which has the same law for every starting copy. Uniform estimates below use identical marginal distributions of these constants.

## How many size ranks a later observation must encode

For every \(\delta>0\), \(0<\zeta<\delta/2\), and deterministic \(b\to\infty\), the following event has probability \(1-o(1)\). At every \(r\ge b\), at most \(R=\lceil b^{1+\delta}\rceil\) parts have size at least \((r+2)^\alpha b^{-\alpha-\zeta}\).

At each division continue the parent succession on one largest child and begin a succession on each other child. At most \(O(b)\) successions have begun through \(b\), by telescoping the increase in the number of parts. The [smaller-child estimate](../../RENEW-CAUSES-20261213-001/escape/proof.md#two-sides-of-one-physical-supplier) gives a deterministic \(D\) for which, with probability tending to one, every succession after \(b\) starts at size \(v\le D\log(s+2)\) at its starting rank \(s\). This follows from the almost sure finiteness of the exceptions. Count only launches satisfying this size test, at their actual birth. With \(x=b^{-\alpha-\zeta}\), the conditional chance that even one of a launch's descendant parts ever reaches \(x(r+2)^\alpha\) is bounded by \(C(v^2+v)x^{-2}(s+2)^{-2\alpha}\). For a weak threshold apply the cited strict-threshold inequality at \(x/2\). [Conditional whole-family estimate](../../ONE-COMMON-LOSS-20261214-001/unmarked/estimates.md#when-a-new-family-is-small)

In each interval \(t\le s<2t\) there are deterministically \(O(t)\) launches in total, including simultaneous launches. Summing conditional probabilities at their births gives an expected count of at most \(Cx^{-2}t^{1-2\alpha}\log^2(t+2)\). Sum at \(t=b,2b,\ldots\), using \(2\alpha>1\), to get \(Cb^{1+2\zeta}\log^2(b+2)\). Dividing by \(R-O(b)\) proves the result. This upper count may include both a newly made succession and one of its later descendants for the same threshold crossing. Such counting only increases the bound.

## An upper bound on all the information in the opening sizes

Write \(\beta=\alpha/(1+\alpha)\). At deterministic rank \(n\) the entropy of the complete unordered size multiset satisfies
\[
          H(B_n)=O\!\left(n^\beta(\log(n+2))^{1+2\beta}\right).
\]
This also bounds any information common to these sizes and a later observation. It leaves a gap above the lower exponent \(\alpha/(2+\alpha)\).

For the expectation, one needs a tail bound for even the exceptional large launches. The [same supplier calculation](../../RENEW-CAUSES-20261213-001/escape/proof.md#two-sides-of-one-physical-supplier) bounds the conditional probability at any supplier birth of two still separated sides ever reaching size \(k\) in its color count by \(16\,3^{-\lceil(k-48)_+/4\rceil}\), including the seed. A division with two children of size at least \(v>14\) requires this count at least \(v-14\) at some supplier born already. Thus with \(D\) sufficiently large, the probability of any nonlargest launch through \(n\) exceeding \(D\log(n+2)\) is \(O(n^{-3})\), by a union bound over at most \(n+1\) suppliers. This uses just the exponential estimate in that proof.

Take an integer cutoff \(S=\lceil n^\beta(\log(n+2))^{2\beta}\rceil\) for the displayed size and \(b=\lfloor nS^{-1/\alpha}\rfloor\). The number of parts of size at least \(S\) at \(n\) is at most \(O(b)\) from successions launched through \(b\), plus the later launches reaching this threshold. The exceptional event just estimated costs \(O(n^{-2})\) in expectation since there are at most \(N_n/2\) parts. For launches of initial size \(\le D\log(n+2)\) use the preceding conditional-family calculation with \(x=S/(n+2)^\alpha\), summing only from \(b\) to \(n\). Its expected count is bounded by \(Cx^{-2} b^{1-2\alpha}\log^2(n+2)=O(b\log^2(n+2))\). The definition of \(S\) gives \(b\log^2(n+2)=O(S)\).

Encode each multiplicity of a size at most \(S\) in \(O(\log(n+2))\) bits; then give the number of larger sizes and list them in increasing order with multiplicities by repeating the entries. Each entry takes \(O(\log(n+2))\) bits. This is decodable and has expected length \(O(S\log(n+2))\), giving the bound.

To sharpen either bound one could try to charge every nonlargest child's squared starting size only a bounded number of times to a color assignment at its separating physical knot. An average \(O(t)\) budget on all such starts in \(t\le s<2t\), together with control of the local size errors at the two observation ranks, would reduce the disclosure cost near the threshold. Neither estimate is needed for the stated bounds.
