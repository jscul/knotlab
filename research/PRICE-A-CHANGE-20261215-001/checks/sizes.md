# Independent check of the current-size forecast

[Forecast under review](../return/sizes.md) · [Physical preparation](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#how-many-threshold-hits-can-be-newly-made) · [Whole-family limit](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md)

The mean absolute error bound follows under the stated uniform eligible first name, then uniform legal partner. It sums across every current part and averages over ranked histories.

## A simultaneous observed cutoff

The finite coloring estimate gives failure probability at most \(C(n+1)3^{-(K-C')/4}\) for any division through rank \(n\) with two children of size at least \(K\). The tail conditional at each supplier's birth yields the deterministic constant needed to bound the exceptional contribution in expectation.

On the complement every current part of size at least \(K\) is on a largest-child succession since an upward passage from below \(K\). The part enters with \(K\le b\le K+2\) since sizes are even and growth per service is at most four. End that account if the succession falls below \(K\). A later upward passage starts a new account, so there is at most one new passage per global service before any forbidden large division. The observed block count starts at most \(8b\). If the two active suppliers have no common block, both ends of the old sequence of blocks already touch active suppliers and the new supplier merges their blocks. A same-supplier payment can add one. Thus until the preparation test or the cutoff is reached, the exponential multiplier is bounded by

\[
          1+\delta(e^{-\theta}-1)+\frac{5}{K-1}(e^\theta-1)<1-c
\]

for fixed \(\theta>0\) small enough and \(K\) large. Killing on exit validates the geometric bound on completing \(LK\) preparatory services. The conditional law is that of the next service in the part given the observed history. In global ranks, all competing parts receive their actual service weights.

At launch use the dominance estimate on the mixed groups together with the free singleton letters. Its stopped outside bound, \(e^{\theta u_0}+Ct\), applies from a launch of size at most \(C_0K\). Markov's inequality at each local time up through \(n\) bounds the probability that \(u\) ever exceeds a sufficiently large \(C_1K\). There are at most \(n+1\) launch attempts. These two unions cost at most a fixed polynomial in \(n+2\) against exponential bounds in \(K\), giving \(O((n+2)^{-4})\) by increasing the multiplier of \(\log(n+2)\). A part still preparing is of size at most \(b+4LK\), so it can be discarded at observation under the small-part threshold.

The clean free letters at launch enter the relation solely through the common total. Their surviving number is bounded by the launch size. For the mixed-group vector and for the fresh continuation from rank \(n\), move them to the outside inventory, now at most \(C_2K\). Any old singleton created by an internal double is already counted by the outside increment bound. Any extra effect of using a launch singleton on the provisional mixed-group update is bounded and has conditional probability \(O(K/s)\). Removing the initial singleton letters leaves a valid mixed-group description with an arbitrary exterior predicate.

## Composition at rank \(n\)

Projection along the positive eigenvector removes the \(\lambda\) mode of the exact group drift. With \(Z\) the projected vector, the stable quadratic norm gives a conditional loss of order \(\|Z\|^2/s\) to absorb the cross term \(O(K\|Z\|/s)\). The square increases in expectation by at most \(C(1+K^2/s)\), including at the provisional stopping step. A birth gives at most \(s+4\) names in the counted child, and deleting a failed account reduces the nonnegative weighted sum. Multiplication by its actual global service probability \(s/N\) gives the homogeneous factor \(1+2/N\) and the additive contribution \(C(s^{3/2}+K^2\sqrt{s})/N\).

The bound on all part powers of orders \(3/2\) and \(2\) follows directly from the wider weight drift, including the at most two new opposite pairs. The deterministic total \(\sum\sqrt{s}\le N\) and the one-launch charge \(O(K^{5/2})\) then give

\[
  \mathbb E\sum_{\rm active}\sqrt{s}\|Z\|^2
     \le C\big((n+2)K^{5/2}+(n+2)^{3\alpha/2}\big)
     =O((n+2)^{3\alpha/2}).
\]

The last step uses \(3\alpha/2>1\). Cauchy on parts and then on histories bounds \(\mathbb E\sum s\|Z\|\) by the same power. The contribution of the remaining \(O(K)\) names per retained part and of the discarded small parts is \(O(NK)\). This explains why the simultaneous logarithmic cutoff does not increase the forecast rate.

## Future size in one common normalization

The simultaneous group identity allows the wider weight to be initialized with precisely the retained mixed groups and weight \(1/4\) per outside letter. The identity for both old completions of a payment then tracks every fresh issue. Along each persistent succession, all the names present at its own ordinary launch are eventually spent. Its later narrow groups then occur in the wider accounting. The ordinary proportions and negligible outside fraction imply

\[
               Y_s/d^2\ \le\ \liminf_{j\to\infty} F_2(j)/(j+s/4)^q
\]

first for a finite list of successions and then for all of them by nonnegativity and the family limit. The upper drift and summability of \(1/Q_j\) give the claimed upper mean with additive cost \(Cs\). The constant \(d\) comes from the ordinary group proportions, while the two fixed comparisons between part size and wider weight suffice for the earlier power bounds.

For the lower bound the applicable starting cutoff is mixed stock \(\sum_{r=3}^6(r-2)X_r\ge41\). Stop when that stock is below 32, freezing both numerator and denominator of the normalized eigenweight. Bounded increments give total martingale variance \(O(s)\) because \(2\alpha>1\). The adverse normalized drift sums to \(O(1)\). On exit the stopped weight ratio is at most 32, so replacing it by zero costs only a constant in the expected one-sided weight error. On survival ordinary proportions give size divided by weight tending to \(d\). Converting the one-sided \(O(\sqrt s)\) weight error to squares costs at most \(2H\); the relative error \(O(1/s)\) from the product normalization costs only \(O(s)\) for this bound. Combining the lower error and upper mean gives absolute error \(O(s^{3/2}+sm)\) with \(m\) outside names. [Exact group identities](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words) · [Ordinary drift and proportions](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#drift-at-a-surviving-launch)

The beta allocation is independent of each internal family continuation. Its marginal gives \(\operatorname{Var}(NP_i)\le 4s_i\) and \(\mathbb E[(NP_i)^2]\le C s_i^2\). Using \(1<q<2\) in the power difference inequality gives \(C s_i^{q-1/2}\) for the mean allocation error before multiplying by \(\mathbb E Y_{s_i}\le C s_i^{2-q}\). Summing \(C s_i^{3/2}\) over all present families completes the check. The lower entropy bound from the hidden beta ratio and the two-sided exponential comparison for this mean error apply to the same scalar. Their difference bounds the average conditional information beyond sizes by a constant number of bits. [Independent future uncertainty](../sum/entropy.md)
