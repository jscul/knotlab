# Centering the later question without the hidden choices

Here is the precision needed to ask about **the earlier cause** directly. The [previous anonymous information proof](../../COUNT-DOUBLES-20261215-001/remote/proof.md) could center its questions in an information argument using extra disclosures about the entire past, because the future depends on that past only through the present. A list telling us which older payment mattered does not in general have that property. We give estimates that remove the disclosures.

## The present size supplies an adequate center

Use the [four ordinary counts](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size) \(X=(X_3,X_4,X_5,X_6)^t\), their drift matrix \(D\), vectors \(a,v\) with \(a^tD=\lambda a^t\), \(Dv=\lambda v\), \(a^tv=1\), and \(d=\ell^tv\), \(\ell=(3,4,5,6)^t\), \(\alpha=\lambda/4\). Inside an ordinary collection the groups must each mix and enter a common parity, possibly with a further predicate on the other names.

Start at a whole mixed even six and count its local family payments. At deterministic rank \(h\) consider its largest part of size \(s\). For a physical tracking chosen from its history as below,
\[
                   X-vs/d=O_{\Pr}(\sqrt s).
\]
This says the ratio is bounded in probability. A discarded failure to find a tracking has probability tending to zero. The conclusion is about one index at a time.

The [ranked size theorem](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md) gives eventual stabilization on a continuing largest part with ordinary tracking, \(s/h^\alpha\) tending to a finite positive random value. The result applies from the independent six by launching it in the original history and using its independent family. Track from every finite possible launch of the cited physical rule, ordered by launch rank and then physical order. For example one can stop a launch at the first failure of its ordinary abundance and dominance conditions, allowing launches anew from every later configuration. There is a surviving dominant launch on the eventual leader, by eventual ordinary growth and the logarithmic exterior bound. Choose the earliest still surviving such tracking in the leading part at the start of the short comparison interval. For any error budget only a fixed finite number of launches need be considered, as the first permanently successful one has finite launch rank almost surely. Earlier starts that cease to qualify after a finite time or remain in another succession are eventually irrelevant. Once distinct, successions cannot rejoin. This convention involves no choice by the asymptotic value.

For each fixed start work through its stop. With arbitrarily high marginal confidence the tracked part size is bounded by \(C(j+2)^\alpha\) and the additional names by \(C\log(j+2)\) at all relevant local ranks \(j\) on its continuing event, by increasing \(C\). Stop also before violating those bounds. While active the martingale difference of the count vector has expected squared norm at most a constant times the part's share, hence \(O_C((j+2)^{\alpha-1})\). The predictable drift is
\[
         [D X_j+O_C(1+\log(j+2))]/(6+4j).
\]
For the stopped noise set increments to zero after stopping. Project to \(I-va^t\), propagate each contribution to \(h\) by the deterministic products of \(I+D/(6+4j)\). On this subspace the products have bounded norm by the cited negative-real-part calculation, unchanged at the shifted initial population six. Orthogonality of the increments now gives total expected squared noise \(O_C(h^\alpha)\). The predictable remainder costs \(O_C(\log^2(h+2))\), and the fixed starting term is bounded. On no stop this is exactly the expansion of the projected vector. Remove the auxiliary bounds by the arbitrary confidence level and use \(s=\ell^t X+O_{\Pr}(\log(h+2))\). This proves the assertion. Applying the same expansion through the end of the comparison interval allows the tracked continuation instead of maximizing again at \(h\).

For a six selected at rank \(b\) its family ranks are independent of its internal path, and the ratios of the relevant local ranks to \(n/b\) and their reciprocals are bounded in probability [by the service allocation](../../MANY-VISITS-20261215-001/information/proof.md#many-separately-grown-opportunities). Both ranks tend to infinity in probability. Hence the one-index assertion applies there, with the same constants at every selected index. If a different ordinary presentation is used, it suffices to use the same tracked groups except for \(o_{\Pr}(\sqrt{s})\) names. No claim for arbitrary presentations with unrelated groups is needed.

## Response when the earlier cause is exchanged

The [two-primary comparison](../plan/which.md) below uses the version with a common pre-use state. It changes the final counts by
\(\Delta=(-1,2,-1,0)^t\) when two fives leave a three and a five in one setting and two fours in the other. Both count changes preserve current size. We need \(a^t\Delta>0\) and a nonvanishing response on the fixed later measurement windows.

For \(M=D+10I\) all entries are nonnegative. Multiplying the displayed matrix in the cited growth proof gives
\[
 M^5\Delta=(8832,2784,4032,5184)^t,\qquad
 \sum_{j=0}^5\frac{M^j\Delta}{2^j j!}
       =(19/5,27/20,61/20,149/40)^t.
\]
Thus \(\exp(D/2)\Delta\) is strictly positive, proving the first assertion by the positive left vector. For \(u\ge1/2\), the nonnegative matrix \(\exp(D(u-1/2))\) transports this strictly positive vector. Comparing \(\ell\) and \(a\) entrywise shows that \(e^{-\lambda u}\ell^t e^{Du}\Delta\) is bounded above and below by positive constants. The same holds with the [actual rank products](../../COUNT-DOUBLES-20261215-001/remote/precision.md) divided by \(P_{n,j}\) at cumulative time at least one, by the uniform \(O(1/N_n)\) normalized error derived there.

## One common comparison point at all later times

Suppose \(M_i\) successful choices in a part of size \(s_i\) have independent fair orientations conditionally on the switch class, with \(c s_i\le M_i\le C s_i\). Put \(X_i=X_{i,*}+\Delta(K_i-M_i/2)\), where \(K_i\) counts the later parents and \(X_{i,*}\) is the center of this class. The preceding result and the conditional binomial variance give
\[
                X_{i,*}-vs_i/d=O_{\Pr}(\sqrt{s_i})
\]
on the indicated population of classes, charging failures marginally per index. The bound is a property of the class, invariant under changing \(K_i\).

Take \(b=\lfloor\kappa n^{\alpha/(2+\alpha)}\rfloor\), \(l_j=(j+2)/(b+2)\), \(w=l_n^{-\alpha/2}\). For \(s_i\) in a fixed compact range in units \(l_n^\alpha\), center **both** readings at \(s_i/l_n^\alpha\). If the last display holds with constant \(D_0\), the required displacement error is \(O((D_0+1)w)\).

* At the limit the class center is \((b+2)^\alpha d c_n a^t X_{i,*}\), with \(c_n=(n+2)^{-\alpha}(1+O(1/n))\) by the gamma product. Substituting \(v s_i/d\) gives the asserted center to \(O(1/n)\). The remainder costs \(O(D_0 w)\).
* In the finite report after rank \(m\ge n\), use the [same harmonic measurement](../../COUNT-DOUBLES-20261215-001/remote/window.md). On \(v s_i/d\) the predicted sizes are exactly \(P_{n,j}s_i\). Uniformly over the probe interval \(P_{n,j}=((j+2)/(n+2))^\alpha(1+O(1/n))\), by summing the logarithmic product errors. After harmonic averaging and the deterministic division by \(G_m l_m^\alpha\) this gives \(s_i/l_n^\alpha+O(1/n)\). A perturbation of size \(D_0\sqrt{s_i}\) costs \(O(D_0 w)\) by the normalized product bound and the harmonic mean's bounded sensitivity on compact size ratios.

An orientation count at displacement \(u\sqrt{M_i}\) to \(2u\sqrt{M_i}\) changes each predicted reading by between \(c' u w\) and \(C'u w\) in the indicated direction, uniformly for fixed \(u\) and sufficiently large \(n\). This follows from the positive responses just proved and the harmonic mean's increase by at least the minimum pointwise increase of a positive curve. The high-confidence measurement errors around the **actual** predictions are \(O(w)\) by the cited estimates. These errors and the class center bound can be set before choosing \(u\). No rounding of the current state or change to the law is needed.
