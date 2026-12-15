# Where a long interval begins and what its target brings

Use the [law, weighting and exact named comparison](../plan/main.md) from one fixed loss. At each observed loss \(f\), let \(s_f\) be its prepayment size and let \(I(f)\) be any [valid entrance charge](rank.md), chosen from the prepayment data. The smallest of the available integer bounds may be used, with a fixed tie rule over finite presentations. No test chooses a physical birth.

For a link \(g\to f\), let \(r(g,f)\) be the number of *whole-family* payments after \(g\) through \(f\), including services in every daughter. Call it late here if \(r(g,f)>3\). Write \(D(s)=120(s+4)(s-2)\) and \(\epsilon=1/8000\). There are absolute constants \(\theta>0,C>0,\beta>0\) such that almost surely, simultaneously on all length-\(d\) paths from the fixed loss,
\[
 \theta d+\epsilon\!\sum_{\rm late}\log\!\left(1+\frac{4r(g,f)}{s_g+4}\right)
 \ \le O_\omega(1)+\sum_{\rm late}
       [C+\beta I(f)+\log D(s_g)].                                      \tag{1}
\]
Thus late links must occur with positive lower frequency if their **starting** sizes and the exceptional charges at their **targets** are bounded. The target sizes themselves may grow without bound. The other losses can have any size, all sister work is included and the long intervals can have arbitrarily many payments. Large ratios of elapsed family work to the former size increase the left side. Even a part reached very late at a very large size can supply zero new parity charges.

## The inherited groups fit the five prices

Explore the union of all real losses reachable with at most three whole-family payments per link, conditional on the full prefix at an arbitrary opening \(h\). Use ordinary initial groups as well as subsequently born sixes in the [rank count](rank.md). A useful first double must precede a later reached loss in its descendants. A true incoming source to the first such loss preceded this double. It therefore covers the double before its third turn, with a subsequent service still due in the relevant daughter. This argument also holds for a double of an inherited roster. The original calculation already priced the first double of **any** eligible group of four through six among the unknown names, in addition to the known issue and nominees. The postdouble predicate is \(M(U)[M(R)\ \mathrm{or}\ p(U)=0]\) at the old group's effective sum. Its proof, the exemptions for lossless subsequent pairs and the packing of remaining disjoint groups depend on the current predicate and remaining sizes. [Double prices and controls](../../PAY-FOR-A-LOSS-20261215-001/replay/check.md)

At a terminal single of any tracked group the only possible other nominee is the group of the other payer. If two terminal singles coincide there is none. Only an earlier single of the same group can supply a restored watch on its released pair. When \(A\) has another nominee its fresh issue and nominee share a sum and a compulsory pair has separated. When \(B\) has two nominees they share the same sum with the fresh issue and this payment itself completes neither. The remaining groups can be treated by the identical worst-case price for unlabelled names. These are exactly the distinctions charged by the [five source weights](../../PAY-FOR-A-LOSS-20261215-001/earnings/three.md). An inherited roster assumed only by its present relation is disjoint from all other tracked rosters and all later issues. At an admission after this block was started each of its still-mixed remainders has had only singles **in the block**. Thus the same conditional equations and all five numerical upper bounds continue to hold. Sources before the opening are never used to sponsor a comparison inside this calculation.

Let \(T\) count the hits in the union of all active accounts. They are scanned on the actual full history, with one account per loss. The preceding calculation has initial price at most four, subsequent weight at least \(0.46\), contraction factor \(\rho=0.99999\), and conditional increments bounded by 20. Its [finite-prefix estimate](../../PAY-FOR-A-LOSS-20261215-001/earnings/three.md#why-the-price-decides-every-line-at-once) applies with \(I(h)\) replacing \(s_h/2-1\). In particular, for \(a=(1-\rho)0.46/3,\ \kappa=a^2/800,\ \beta=2a/800,\ b_0=4+(1-\rho)0.46\),
\[
 \Pr(T\ge n\mid h)\le\exp[-(an-b_0-I(h))_+^2/(800n)]
              \le e^{\beta[I(h)+b_0]} e^{-\kappa n}.                    \tag{2}
\]
The estimate is weak numerically but independent of the number of names at an ordinary entrance. Use \(\theta=\kappa/2\). Include \(h\) and all following short-reachable endpoints \(g\). At each such endpoint let \(j(g)\) be the greatest length of a short path from \(h\) to \(g\), measurable by that payment. There are at most \(T\) endpoints other than \(h\), and all \(j(g)\le T\). Summing (2) gives
\[
 \mathbb E\sum_g e^{\theta j(g)}\le M(h)=C_0e^{\beta I(h)}
\]
for an absolute finite \(C_0\ge1\). This counts distinct physical endpoints, regardless of how many paths reach them.

## Buy an unrestricted link at its own source

At every \(g\), conditional on its entire prefix, the [all-delay direct-effect bound](../../PRICE-THE-SIX-20261215-001/price/tail.md) gives
\[
 \mathbb E\sum_{\text{distinct direct }f}
     \frac{(1+4r(g,f)/(s_g+4))^\epsilon}{D(s_g)}\le1 .
\]
Keep only the late \(f\)'s. For a short block from \(h\) ending in one such \(g\to f\), multiply the displayed weight by \(e^{\theta[j(g)+1]}/[2e^\theta M(h)]\). The total conditional expected weight of all extensions from \(h\) is at most \(1/2\). For a final block of short steps give a terminal \(g\) weight \(e^{\theta j(g)}/M(h)\). Its conditional expected sum is at most one. One may overcount a common endpoint reached from two different \(g\)'s in these upper estimates. The direct-effect test from one \(g\) counts it only once even if several rival names could restore a meeting.

Iterate over successive late steps and finish with all short-block endpoints. For rigor sum over the possible increasing physical ranks, conditioning at each block's end, before summing the nonnegative continuations. Membership and longest short length are determined through the given endpoint. Earlier costs may use every real outside payment and still be determined then. No independence of siblings, blocks or explanations is assumed. The expected sum is at most \(\sum_{n\ge0}2^{-n}=2\). For any actual path, each short segment is covered by its block's longest possible length up to that same \(g\). The logarithm of this one almost surely finite sum therefore bounds every path's total log-weight. Cancelling the block factors gives (1) with \(C=\log(2 e^\theta C_0)\) and only the fixed \(M(h_0)\) added at the start.

## Paying for reciprocal expense along the continuing part alone

There is a separate statement for another definition of a late link. Now call the link expensive if \(L(g,f)>1/40\), where \(L\) sums \(1/(c-1)\) only on the actual physical descent from \(g\) to \(f\). All outside work is still replayed in the comparison. For these sums, write \(s_{\rm end}\) for the final paying size and take \(\theta'=1/20\). Almost surely on all paths,
\[
\begin{split}
 \theta'd+\log\frac{s_{\rm end}+4}{s_0+4}
 +\epsilon\sum_{\rm expensive}\log\!\left(1+\frac{4r(g,f)}{s_g+4}\right)
 \ \le\ O_\omega(1)+\sum_{\rm expensive}
 [C'+(\log4) I(f)+\log\{120(s_g-2)(s_f+4)\}].
\end{split}                                                            \tag{3}
\]
The extra term here accounts for selecting daughters in hindsight. The whole three-service bound (1) avoids it because its original price already buys the whole family.

For the proof use the [auxiliary descent with daughter selection proportional to size](../../PAY-FOR-A-LOSS-20261215-001/waits/frequency.md). The rank proof gives \(\Pr(N\ge n)\le C_1 4^{I(h)}e^{-\gamma n}\) for its number of short admissions, with \(\gamma=\min(\log3-27/40,\log4-39/40)>0.41\). Fix a realizing short path of length \(j\) to \(g\) using only its observed physical prefix. Conditional on this physical history the auxiliary descent follows that path with probability at least \(s_g e^{-4j/40}/(s_h+4)\). This is the [exact telescope of daughter shares](../../PAY-FOR-A-LOSS-20261215-001/waits/descent.md#pay-once-for-choosing-a-daughter). Summing over endpoints of maximum short length \(j\), their conditional mean total weight with factor \((s_g+4)/(s_h+4)\) is at most \(3e^{4j/40}\mathbb E[N{\bf1}_{N\ge j}]\) for \(j\ge1\). Hence the mean of
\[
 \sum_g e^{\theta' j(g)}(s_g+4)/(s_h+4)
\]
is at most \(C_2 4^{I(h)}\), independent of the opening size. Indeed \(\theta'+4/40<\gamma\). Repeat the previous conditional block sum with these size-weighted endpoints. Over all blocks their size factors telescope to \((s_{\rm end}+4)/(s_0+4)\) times \(\prod_{\rm expensive}(s_g+4)/(s_f+4)\). Combining this with the direct charge \(D(s_g)\) proves (3).

Neither conclusion controls all histories with unbounded exceptional entry stock or the number of unrestricted successors of a large clean source uniformly in its size. The latter remains charged at the established all-delay price. There is no assumption that every physical division transmitted an effect.
