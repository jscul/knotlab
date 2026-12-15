# One exact size-square total under many matched changes

Distinct laws for the size-square total need not convey many bits in one exact observation. Use cuts of population N at which two common, unchanged ordinary parts have sizes \(s_1,s_2\asymp N^\alpha\) separated by at least \(cN^\alpha\), ordinary weight divided by size tending to \(1/d\), and exterior counts O(log N). Here d is the limiting size-to-weight ratio. The ranked-size convergence and ordinary proportions supply these conditions along the two leading parts of the actual path, with eventual positive constants depending on the path. All compared changes affect separate smaller families of sizes \(v_i\le N^\varepsilon\). In particular they leave these two large parts unchanged. If there are at most O(log N) binary changes and \(\varepsilon<3\alpha/4\), then for **any** prior X over the settings at this cut, one exact observed \(Y=\sum_j\Lambda_j^2\) has \(I(X;Y)=o(1)\). This compares settings at a given cut. It concerns the scalar, with no upper bound here on information in the full ranked list. [Allocation and common statistic](../arrivals/joint.md)

## Local square totals of the two common parts

Put p=2α. For a common part of size s let \(Y_s\) be its family's local squared limiting total, H its initial ordinary weight, \(p_s\) the limiting principal product in local units, and r its outside count. The two-sided estimate extends to r=O(log N): the broader squared initial weight is \((H+r/4)^2\) and the accumulated squared-cost error is O(s). Hence

\[
 E Y_s\le d^2p_s^2\{H^2+O(s(r+1))\}.
\]

The all-time scalar estimate supplies a main continuation size limit at least \(dp_s(H-s^{3/4})\) except with probability O(\(s^{-1/2}\)). This uses its O(s) squared maximal bound, the O(\(s^{1/4}+1\)) mean predictable error, and the normalized-weight and exponential outside-exit bounds. The remainder of the square total is nonnegative. Consequently the expected deficit of \(Y_s/(d^2p_s^2H^2)\) below one is O(\(s^{-1/4}\)), and the expectation upper bound gives the same bound on its expected excess above one. A fixed relative tolerance therefore fails with probability O(\(s^{-1/4}\)). Since \(H/s\to1/d\) and \(p_s\sim(s/4)^{-\alpha}\), one can use the center \(4^p s^{2-p}\) in this fixed-tolerance assertion. [Square-total estimate](../../ONE-COMMON-LOSS-20261214-001/unmarked/estimates.md) [All-time scalar error](../../COUNT-DOUBLES-20261215-001/remote/precision.md)

## A beta split smooths the scalar

In the independent gamma representation let G be the sum of the two common macro gammas, T the sum over all families, and U the fraction of G in the first macro part. U is beta with parameters \(s_1/4,s_2/4\), independent of G, the other gammas and all local ranked paths. Give a proof-only oracle G, the other gammas and the unchanged local square totals. These have the same law in every setting, and T follows by summing. Conditional on the oracle, Y is a fixed constant plus an independent nonnegative sensitive contribution plus the common noise

\[
 f(U)=(G/T)^p\{Y_{s_1}U^p+Y_{s_2}(1-U)^p\}.
\]

With probability \(1-O(N^{-\alpha/4})\), the two macro totals meet a sufficiently small fixed relative tolerance about their centers, and G and T are comparable with \(s_1+s_2\) and N. At the beta mean \(u_0=s_1/(s_1+s_2)\), the leading derivative of f is proportional to \(s_1-s_2\), using \(s_i^{2-p}(s_i/(s_1+s_2))^{p-1}=s_i/(s_1+s_2)^{p-1}\). The gap and comparability bound its absolute value below by a positive constant when the relative tolerance is small. The second derivative is bounded on a fixed neighborhood of \(u_0\) within (0,1), since \((G/T)^pY_{s_i}\) are bounded. On a smaller fixed interval \(|f'|\) stays bounded below. The beta variance puts only O(\(N^{-\alpha}\)) mass outside that interval. Its unimodal density has supremum and total variation O(\(N^{\alpha/2}\)) by Stirling at its mode, since both parameter ratios stay away from zero. The pushforward of its restriction to this interval has a density of bounded variation of the same order. In the change of variables the reciprocal derivative is bounded with bounded variation, and endpoint jumps satisfy the same bound. Thus translating the full noise law by z costs at most \(C N^{\alpha/2}|z|+O(N^{-\alpha})\) in total variation.

## Price of the sensitive terms in one observation

The expected local square total from any affected family of size v is O(\(v^{2-p}\)), by the squared-weight estimate from that cut. Its share's pth moment is O(\((v/N)^p\)), either by gamma moments or by its second moment and p<2. Thus the expected nonnegative sensitive contribution is at most \(C\sum_i v_i^2/N^p\) uniformly in the setting. Omit just that contribution while retaining every gamma in the normalization. The resulting comparison variable \(Y^0\) has one common law for all settings. Integrating the conditional translation bound gives

\[
 \sup_x \operatorname{TV}(\mathcal L(Y\mid X=x),\mathcal L(Y^0))
 \le C\left(N^{-\alpha/4}+\frac{\sum_i v_i^2}{N^{3\alpha/2}}\right).
\]

Conditional on the oracle, the omitted terms are independent of the beta noise. The estimate pays for their entire contributions, including their different means and local fluctuations. Write \(\delta_N\) for its right side, truncated at one. The joint law of (X,Y) is within \(\delta_N\) of the product of its X prior and \(\mathcal L(Y^0)\). Take a maximal coupling of these two joint laws. On agreement their finite-setting conditional entropies coincide. Disagreement costs at most \(\delta_N\log_2|\mathrm{range}(X)|\), and announcing agreement costs at most \(h_2(\delta_N)\) when the bound is small. Hence

\[
 I(X;Y)\le h_2(\delta_N)+\delta_N\log_2|\mathrm{range}(X)|.
\]

For the logarithmic geometric choices the right side tends to zero at a polynomial rate up to logarithms. For the polynomial-size prime list of d≤\(N^\eta\) switches with \(v_i\le N^\eta\), the two terms in \(\delta_N d\) are bounded by constants times \(N^{\eta-\alpha/4}+N^{4\eta-3\alpha/2}\). Taking the small exponent in the supply theorem less than \(\alpha/4\) makes both vanish, so the same conclusion holds uniformly over priors on the full prime list, including fixed-count subsets. More generally the displayed bound applies to any matched smaller-family array on cuts with the two common macroparts and their stated size gap. The constants are uniform over compared settings and can depend on the path's macroscopic size ratios. Every fixed yes/no event of the scalar has the same vanishing upper bound by data processing, even when the exact setting probabilities are all distinct.
