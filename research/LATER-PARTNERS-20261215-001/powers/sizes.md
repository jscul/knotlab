# Predicting every fixed power from today's sizes

[Observation](../plan/powers.md) · [Scalar estimate](../../PRICE-A-CHANGE-20261215-001/return/sizes.md) · [Current supply](../audit/supply.md)

Write \(b=n+2,\ N=4b,\ \alpha=\lambda/4\), where \(\alpha=0.87382\ldots\) in the uniform eligible name drawing. Let \(B_n\) be the unordered sizes, with multiplicities, and \(Y_p\) the sum of powers \(p\) of the limiting sizes, in units \(b^\alpha\). The [whole-family convergence](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md) in square sum also gives this reading for \(p\ge2\). Indeed convergence in the square norm implies convergence in every such power norm. For each fixed integer \(p\ge2\),
\[
 \mathbb E\left|Y_p-b^{-p\alpha}\sum_{s\in B_n}s^p\right|
                 \le C_p b^{-\alpha/2}.                                      \tag{1}
\]
The values of \(B_n\) determine \(n\) by summation. The estimate has no labelled input. This states a precision of prediction. It requires a separate estimate on future uncertainty to deduce a bound on information.

## Power moments

Start a local family on \(s\) names in any reachable state. Use the wide weight \(V\) on each part, giving \(c/10\le V\le c/4\) at size \(c\). With local index \(i\), let \(N_i=s+4i,\ F_p=\sum V^p\) and \(Q_p(i)=\prod_{\ell<i}(1+p\lambda/N_\ell)\). Constants below may depend on \(p\). When a part of size \(c\) is served, the total new weight except for at most two released pairs is \(V+D\), with bounded \(D\) and conditional mean at most \((\lambda V+C)/c\). Thus the powers of its children sum to at most
\[
 V^p+pV^{p-1}D+C_p c^{p-2}
\]
for \(p\ge2\) by Taylor's bound, including the extra pairs. The old claim about the sum of weights here is the [wide tracking calculation](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together). Applying the actual selection probabilities \(c/N_i\) yields
\[
 \mathbb E_i F_p(i+1)\le(1+p\lambda/N_i)F_p(i)+ C_p F_{p-1}(i)/N_i.
\]

For \(p=2\) the normalized error sums to \(O(s)\) since \(F_1\le N_i/4\), \(Q_2(i)\asymp(N_i/s)^{2\alpha}\) and \(2\alpha>1\). For higher integer \(p\), induction gives \(\mathbb E F_{p-1}(i)\le C_p s^{p-1}Q_{p-1}(i)\). The terms \(Q_{p-1}(i)/(N_i Q_p(i+1))\) sum to a bounded amount uniformly in \(s\), by the product comparison with \((N_i/s)^{-\alpha}/N_i\). Thus
\[
 \mathbb E F_p(i)/Q_p(i)\le F_p(0)+C_p s^{p-1}.                              \tag{2}
\]
From the seed this proves \(\mathbb E\sum c^p=O(b^{p\alpha})\) for each such \(p\). The same bound holds for all real \(p\ge3/2\) by the [scalar proof at \(3/2\)](../../PRICE-A-CHANGE-20261215-001/return/sizes.md#a-moment-of-the-present-sizes) and Hölder interpolation. Throughout, the normalized product is \((N_i/s)^{p\alpha}(1+O_{p}(1/s))\), where the subscript denotes a deterministic constant depending on the power, by summing the squared errors in its logarithm.

## One observed part

Use the same tracked weights \(H\) as in the [scalar proof](../../PRICE-A-CHANGE-20261215-001/return/sizes.md#the-shape-of-the-ordinary-collection), with \(m\) untracked names of the current part and conversion constant \(d\) from ordinary weight to size. Write \(Y_{p,s}\) for its whole family's local future in units \((i+s/4)^\alpha\). Take \(V_0=H+m/4\). The comparison with each eventual continuing part in the scalar proof applies before taking powers. Each such part's limiting size is \(d\) times its limiting ordinary weight, which is bounded by the corresponding wide weight in the same units in the limit. Apply (2) to any finite number of them, pass to a lower limit and then include all. This gives
\[
 (s/4)^{p\alpha}\mathbb E Y_{p,s}\le d^p(H+m/4)^p+C_p s^{p-1}.
\]
For the other direction, on survival of the ordinary collection use its nonnegative limiting normalized weight \(U\), zero on exit. When \(H=0\) take \(U=0\) directly. The [lower comparison](../../PRICE-A-CHANGE-20261215-001/return/sizes.md#from-each-current-part-to-the-same-future-sum) has \(\mathbb E(H-U)_+\le C\sqrt{s}\). Its single contribution to the power sum and \((H^p-U^p)_+\le pH^{p-1}(H-U)_+\) bound the expected shortfall from \(d^pH^p\) by \(C_p s^{p-1/2}\), including normalization. Therefore
\[
 \mathbb E\left|(s/4)^{p\alpha}Y_{p,s}-d^pH^p\right|
                    \le C_p(s^{p-1/2}+s^{p-1}m).                              \tag{3}
\]

## Put all other draws back

At the global cut inherit the [size proof's tracking](../../PRICE-A-CHANGE-20261215-001/return/sizes.md#tracking-the-large-parts-at-one-common-rank) with \(K\) a sufficiently large multiple of \(\log b\). Increase the constant for this fixed \(p\): the discarded event has probability \(O(b^{-p-2})\) by the same exponential bounds. There \(N^p\) pays the deterministic stock error. Elsewhere \(m\le C K\) in every part. The scalar proof supplies \(|s-dH|\le C(\|Z\|_*+K)\) and \(\mathbb E\sum\sqrt{s}\|Z\|_*^2=O(b^{3\alpha/2})\), using zero \(Z\) on discarded small parts. Consequently
\[
 \mathbb E\sum s^{p-1}\|Z\|_*
 \le\left(\mathbb E\sum \sqrt{s}\|Z\|_*^2\ \mathbb E\sum s^{2p-5/2}\right)^{1/2}
 =O_{p}(b^{(p-1/2)\alpha}).
\]
The \(K\sum s^{p-1}\) charge fits as well: at \(p=2\) use \(N K\), and at larger integers use (2). This controls both the weight substitution in (3) and all untracked names.

For the share \(P\) of each family in the limiting allocation, independent of its internal history, put \(q=p\alpha\). Its [beta law](../../CHANGE-THE-LOSS-20261215-001/signal/supply.md#units-and-exterior-competitors) gives \(\mathbb E(NP-s)^2\le4s\) and \(\mathbb E(NP)^r\le C_r s^r\) for any fixed \(r\ge1\), by the rising products for integer moments and interpolation. With one family take \(P=1\). Hence
\[
 \mathbb E|(NP)^q-s^q|
 \le q\sqrt{\mathbb E(NP-s)^2}\sqrt{\mathbb E((NP)^{q-1}+s^{q-1})^2}
 \le C_p s^{q-1/2}.
\]
Multiply by \(4^{-q}\mathbb E Y_{p,s}\le C_ps^{p-q}\). This adds at most \(C_ps^{p-1/2}\) per part in units \(b^{p\alpha}\). Summing (3) and this charge using (2) proves (1). All limits concern the same realization. No independence between the entries of the vector of powers is needed for this half of the proof.
