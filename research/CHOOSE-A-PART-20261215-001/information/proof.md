# What later payments retain about the sizes at a fixed earlier rank

From one eight-name knot, draw a uniform eligible name and then a uniform legal partner at every birth. Let \(B_n\) be the multiset of the sizes of all permission parts at deterministic rank \(n\). Let \(F_n\) be the next \(\lceil(8+4n)^6\rceil\) actual paid pairs and their issues. The future keeps its own correspondence of slots. Its initial names can be scrambled independently of everything the first observer sees. The observers receive no opening partition, history, or matching between their observations.

**Theorem.** Write \(\alpha=0.87382233467\ldots\) for the growth exponent of a large continuing part. For every fixed \(0<\eta<\alpha/(2+\alpha)\), there is \(c_\eta>0\) such that at all sufficiently large deterministic \(n\),
\[
                    I(B_n;F_n)\ \ge\ c_\eta n^\eta\log_2 n.
\]
The future observation can itself be reduced to the unordered sizes at its end when certified from the payments, and a failure symbol otherwise. The proof uses neither a distribution on hand-built settings nor a selection of favorable histories. The opening or later observations need only retain each size and its multiplicity.

The exponent threshold is \(0.30406275\ldots\). The entropy of all the opening sizes supplies an [upper bound](accuracy.md#an-upper-bound-on-all-the-information-in-the-opening-sizes) of \(O(n^\beta(\log(n+2))^{1+2\beta})\) with \(\beta=\alpha/(1+\alpha)=0.46633147\ldots\). The full unlabelled present has at least the displayed lower bound in common with the payments, by taking its sizes. It carries some further information at every rank \(n\ge4\), demonstrated by a different [two-payment test](controls.md). The separate [free family comparison](../controls/extra.md) gives \(\Omega(1/n)\) bits conditional on the opening sizes using the same later tape. No growing lower bound on this extra conditional information is proved here.

## Two observations of a continuous proportion

Put \(N=8+4n,\ t=n+\lceil N^6\rceil\). The [certificate from the paid pairs alone](../../KEEP-THE-BLOCK-20261215-001/scale/clock.md) fully determines the later relation once the number of still-flexible pieces of the initial roster is \(N/4\). The probability of missing this certificate after \(h\) draws is bounded by \(C N^2(N/(N+4h))^{1/2}\). At rank \(t\) the failure probability is \(O(N^{-1/2})\), uniformly in the opening. The certificate works after any permutation of the opening names and subsequent consistent renaming. It requires equality of slots *within* the future.

In decreasing order of size let \(s_{1,n},s_{2,n},\ldots\) be the parts at the opening. For fixed \(k\), consider \(s_{2i-1,n}/(s_{2i-1,n}+s_{2i,n})\), \(1\le i\le k\), assigning zero if a denominator vanishes. Their limiting vector has a density by the [ranked-size ratios theorem](../../ONE-COMMON-LOSS-20261214-001/unmarked/read.md). The same limits are read by the ratios at \(t\). A fixed grid can therefore recover arbitrarily many bits as \(n\) increases. More quantitatively, the [accuracy estimate](accuracy.md) makes both readings accurate to within one bin with probability \(1-o(1)\) on a grid of \(\lfloor n^\gamma\rfloor\) bins per coordinate for any \(\gamma<\alpha/2\). A vector with a density on \([0,1]^k\) has discretized entropy \((k-o(1))\log_2 J\) on the grid of \(J\) bins per coordinate. Indeed truncate its density at a finite bound on a subset of mass arbitrarily close to one and apply the upper bound on the mass of each bin on that subset. Entropy from a one-bin uncertainty per coordinate costs \(O(k)\) plus \(o(k\log n)\) for failures. Consequently \(\liminf_{n\to\infty} I(B_n;F_n)/\log_2 n\ge k\alpha/2\) for each fixed \(k\). Distinct ratios need not be independent. To let the number of proportions grow polynomially requires a separate argument.

## Many proportions generated in the same unrestricted history

Take \(b=\lfloor n^\eta\rfloor\), an earlier deterministic cut, and \(K=\lfloor e_0 b\rfloor\) for a small fixed \(e_0>0\). With probability \(1-o(1)\) there are \(K+1\) unused independent mixed even sixes at this cut, by the [free six supply theorem](../../WHICH-SEPARATION-20261214-001/free/supply.md). Denote this supply event by \(E\). For the proof, order those available sixes by their least physical names and take the first \(K+1\), numbered \(0,\ldots,K\). Neither observer receives these names. The sixes occupy whole separate parts. No draw is steered. Interior ranked histories are independent copies of one six-family growth law and are independent of the allocation of turns between these families and the rest.

In the exact [family allocation representation](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md#why-a-finite-list-of-limiting-values-has-a-joint-density), take independent \(G_i\) of gamma shape \(3/2\) and scale one for the selected families, and a common remaining gamma variable of shape \(b+2-3(K+1)/2>0\). Write \(G_*\) for their sum. Conditional on these numbers the family choices on successive whole births are independent, with shares \(p_i=G_i/G_*\). Integrating out these variables gives exactly the physical probability proportional to a family's current size after every possible allocation. The local histories and \(G_i\)'s for the selected families have these laws conditional on each viable prefix at \(b\), hence also conditional on \(E\). The probabilities at \(n\) and \(t\) use the very same allocation and histories.

Let \(U_i>0\) be the local largest-part limit of family \(i\). For \(i\ge1\) define
\[
      A_i=U_iG_i^\alpha,\qquad Z_i=A_i/(A_i+A_0),\qquad A_0=U_0G_0^\alpha.
\]
Given \(E,A_0\), the \(Z_i\)'s are independent with the same absolutely continuous law. For any fixed positive \(U_i\), the smooth positive gamma variable gives \(U_iG_i^\alpha\) a density. Mixing over \(U_i\) and applying the increasing transformation with fixed \(A_0>0\) preserves absolute continuity. The conditional distribution of \(A_0\) given \(E\) is fixed, independent of \(n\). Using a common reference cancels the total gamma variable. No random shares are supplied to the observers.

Write \(u_i(r)\) for the actual largest descendant part of family \(i\) at \(r=n,t\). For each selected \(i\), including the reference, the following estimates hold under \(E\) with the same marginal error bounds for every index. The quantities \(bp_i\), \(U_i\) and their reciprocals are bounded in probability because \(G_*/b\longrightarrow1\) in probability and the individual positive factors have fixed distributions. Conditional on \(p_i\), the number of local turns between \(b\) and \(r\) has the binomial law with parameters \(r-b,p_i\). Thus that count divided by \((r-b)p_i\) is \(1+O_p((r/b)^{-1/2})\). This follows by first restricting \(bp_i\) to a fixed compact subinterval of \((0,\infty)\) of arbitrarily high probability, then using the binomial variance. By the [local growth rate](accuracy.md), the error of \(u_i(r)\) relative to \(U_i((r-b)p_i)^\alpha\) is \(O_p((r/b)^{-\alpha/2}\log(r+2))\). The finite random constants in the local estimate have the same law for every selected family. These are marginal bounds, without any assertion about the maximum error over \(K\) families.

It follows for any \(\gamma<\alpha(1-\eta)/2\) that
\[
 \left|\,\frac{u_i(r)}{u_i(r)+u_0(r)}-Z_i\right|=o_p(n^{-\gamma})
 \qquad (r=n,t).
\]
Moreover, \(u_i(r)/((r+2)^\alpha b^{-\alpha})\) is bounded away from zero in probability. Given \(\delta>0\), the [rank-count estimate](accuracy.md#how-many-size-ranks-a-later-observation-must-encode) shows that the rank of this part among *all* sizes at either observation is \(\le R=\lceil b^{1+\delta}\rceil\) with probability \(1-o(1)\), again for each index with the same error. Indeed take any \(0<\zeta<\delta/2\) there. Ties may be broken by any physical rule for the analysis since equal ranks tied in size convey the same number. The high-probability rank count continues to hold conditional on \(E\) because \(\Pr(E)\to1\).

## Cost of removing the bookkeeping information

For \(J=\lfloor n^\gamma\rfloor\), quantize each \(Z_i\) into one of \(J\) equal intervals and sort the \(K\) resulting integers to form \(C\). Use a list of \(K\) zeros on \(E^c\). Conditional on \(E,A_0\), an ordered list of these integers has entropy \(K\) times a single-bin entropy. Sorting costs at most \(\log_2(K!)\). By the density argument for one proportion and bounded convergence on the conditional entropy divided by \(\log_2 J\), averaging over \(A_0\) gives
\[
 H(C)\ \ge\ \Pr(E)\{K(1-o(1))\log_2 J-\log_2(K!)\}
       \ \ge\ K[\gamma-\eta-o(1)]\log_2 n.
\]

For the proof disclose separately at each of \(r=n,t\) an *unordered* subset of ranks in \(\{1,\ldots,R\}\). It indicates the positions of the \(K\) leading descendants, one per selected nonreference family, omitting positions above \(R\). Disclose the reference position as well, or zero if above \(R\). On \(E^c\) send the empty subset and zero. The disclosure \(D_r\) need never identify a family or match the two observations. For large \(n\), \(K<R/2\), and
\[
 H(D_r)\le\log_2[(R+1)(K+1)({\rm e}R/K)^K]
       \le K\delta\log_2 b+O(K+\log b).
\]
This counts all possibilities, including ties and omission of any number of positions.

At each observation the corresponding disclosure gives a multiset of approximate bins by reading the indicated sizes, taking their ratios with the reference size, and padding with zeros to length \(K\). Use all zeros if the reference is absent or the future certificate has failed. By the marginal estimates, the expected number of entries that cannot be matched to a true \(C\) entry within one bin is \(o(K)\). This includes a possible common reference failure, the failure of the future certificate and the event of insufficient original supply. Summing marginal error probabilities suffices, even with perfectly correlated errors. Given each approximate list in sorted order, describe the exact \(C\) by a failure flag on each entry, a correction of at most one on each successful entry, and an exact bin for each failed entry, then sort. One may choose any valid matching. This is a decodable binary description with expected cost \(O(K)+o(K\log n)\). Thus the conditional entropy of \(C\) given either enriched observation is \(o(K\log n)\).

For arbitrary random variables \(X,Y,C\), \(I(X;Y)\ge H(C)-H(C\mid X)-H(C\mid Y)\). Also \(I(X,D;Y,D')\le I(X;Y)+H(D)+H(D')\). Apply both inequalities with the two disclosures, observing only the certified size multiset at \(t\) or its failure symbol. It follows that
\[
 I(B_n;F_n)\ \ge\ K[\gamma-\eta-2\eta\delta-o(1)]\log_2 n .
\]
For the stated range of \(\eta\) choose \(\eta<\gamma<\alpha(1-\eta)/2\), then \(\delta>0\) small enough for a positive coefficient. This gives the claim with all growth and all competing draws included.

No bound on the work required to obtain the certificate is used. The earlier proof for [a supplied named partition](../../PRICE-THE-SWITCH-20261215-001/information/observation.md) asks for different information, including the minima of parts at fixed names. The result here concerns two separately anonymous observations. It proves dependence between what the growing law allows at separated ranks. It makes no assertion that one earlier loss is needed for an endless succession of later losses.
