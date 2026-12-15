# Fixed power estimates from finite anonymous payments

[Registered question](../plan/questions.md) · [Paid-only certificate](../../KEEP-THE-BLOCK-20261215-001/futures/proof.md) · [Pinning rate](../../KEEP-THE-BLOCK-20261215-001/scale/clock.md) · [Whole-history power error](../../LATER-PARTNERS-20261215-001/powers/sizes.md)

Use the unrestricted drawing from the seed, with a uniform eligible first name followed by a uniform legal partner. At a deterministic later rank \(m\ge n\), record \(H\) successive paid pairs and their six newly issued slots. The ranks \(m\) and \(t=m+H\) are parameters of the observation. Keep the name correspondence within the recorded window. An input absent from its earlier issued slots is simply an opening input spent at that row. Its placeholder and all unspent opening placeholders have no correspondence back to the earlier history. The observation receives no earlier relation, marks or selected payers.

For a fixed list \(\mathcal P\) of integer powers at least two, let \(Y_p=\sum_j\Lambda_j^p\) in the common limiting units. There is a function of this window alone that reports either one failure symbol or the estimates
\[
                 \widehat Y_p=(t+2)^{-p\alpha}\sum_{s\in B_t}s^p
                         \quad(p\in\mathcal P).
\]
Here \(B_t\) is recovered by the certificate. For every \(\epsilon>0\), the total probability of failure or an error exceeding \(\epsilon\) in any entry is at most
\[
 C N_m^2\sqrt{\frac{N_m}{N_m+4H}}
       +\frac{(t+2)^{-\alpha/2}}{\epsilon}\sum_{p\in\mathcal P}C_p,
 \qquad N_m=8+4m.                                                   \tag{1}
\]
The constants are independent of the remote rank and of the choice of \(H\). The first term is uniform even conditional on a reachable history through \(m\). The forecast term is an average under the unrestricted seeded law.

## Reading and pricing the report

Run the raw input-sum certificate on the anonymous window, treating all \(N_m\) possible opening inputs as placeholders. Once \(N_m/4\) raw pieces allow both sums, the reachable one-seed certificate gives the complete current relation in this window's names. Its permission parts are then determined, including after applying the remaining recorded payments through \(t\). If the certificate is still absent at \(t\), report failure. Thus an observer already given the full relation at \(t\) could compute the same \(B_t\) directly. The payment-only report obtains it from this finite record and pays for failure to do so.

The certificate tail is at most \(\binom{3N_m/4+1}{2}\prod_{\ell<H}(1-2/(N_m+4\ell))\). Using \(\log(1-u)\le-u\) and the integral of the decreasing reciprocal gives the first term of (1). On all histories define the empirical power from the actual sizes at \(t\), for purposes of bounding its error. The earlier power theorem bounds its mean absolute difference from \(Y_p\) by \(C_p(t+2)^{-\alpha/2}\). On certificate success this is exactly the reported power. Taking a union and applying Markov's inequality proves (1). No forecast is taken conditional on the certificate passing, and no independence of the powers or of the error events is required. One may retain the integer sums \(\sum s^p\) and the deterministic normalization if exact finite encoding is desired.

For \(H=\lceil N_m^\gamma\rceil\), \(\gamma\ge6\), the two terms are bounded by \(C N_m^{(5-\gamma)/2}\) and \(\epsilon^{-1}N_m^{-\gamma\alpha/2}\sum_p C_p\), with constants independent of \(\gamma\). For example, the single exponent six and \(\epsilon=(n+2)^{-1}\) give failure \(O_{\mathcal P}((n+2)^{-1/2})\) uniformly for every deterministic \(m\ge n\). Since \(\alpha/2<1\), this absolute precision is \(o(n^{-\alpha/2})\). These are bounds on the number of recorded payments and on the numerical error, with no estimate of the computational cost of recovering the relation.

## Transporting a finite centered comparison

Suppose an earlier comparison uses a polynomial \(P_i(x)=\sum_{p\in\mathcal P}a_{i,p}x^p\) chosen from a past disclosure and subtracts its known current-size value. Replace its limiting-size sum by the paid-window report, retaining the same subtraction. On certificate and accuracy success every projection changes by at most \(\epsilon\sum_p|a_{i,p}|\). This holds also for coefficients selected from the earlier observations, because the single event in (1) controls all coordinates. No part labels, coefficient choices or old information are used in producing the report of powers itself. If a fixed finite comparison has uniformly bounded coefficient sums and a sign margin at scale \(n^{-\alpha/2}\) times a fixed positive constant, the replacement contributes a vanishing error. A flag of marginal probability at least \(p_*>0\) pays at most the unconditioned failure divided by \(p_*\). The argument permits a finite list of flags without requiring a simultaneous correct classification of all signs.

In particular, a slow construction can first establish its comparison for each fixed number of signs and each fixed finite coefficient bound. It can then choose a deterministic sequence of ranks so that the transport error on each stage is small relative to that stage's margin and flag probability. This uses the same polynomial exponent for every stage, with the degree and required starting rank allowed to depend on the stage. Write \(S_n\) for the full present relation up to renaming, and \(D,U\) for a disclosure and signs determined by the ranked past \(\mathcal F_n\). Conditional on \(S_n\), the future paid record is independent of \(\mathcal F_n\). The information inequality for the finite report \(\widehat{\mathbf Y}\) is therefore
\[
 I(S_n;\widehat{\mathbf Y}\mid B_n)
 = I(\mathcal F_n;\widehat{\mathbf Y}\mid B_n)
 \ge I(U;\widehat{\mathbf Y}\mid B_n,D).
\]

## Absolute cost of replacing a part by its future family

The centered test also uses a matched square estimate that charges every later subdivision. At any deterministic rank \(r\), set \(x_i=s_i/(r+2)^\alpha\) for the actual present parts. Let \(L_i\) be the largest normalized limiting size in the whole descendant family of part \(i\), and \(\lambda_{i,k}\) its other limiting sizes in global units. Then
\[
 \mathbb E\sum_i\left(|L_i^2-x_i^2|+\sum_k\lambda_{i,k}^{\,2}\right)
                       \le C(r+2)^{-\alpha/2}.                    \tag{2}
\]
The family correspondence is only used in this estimate. All summands in the measured powers are anonymous.

For (2), use the retained ordinary weight \(H_i\) and present shape estimate (3) of the [square-sum proof](../../PRICE-A-CHANGE-20261215-001/return/sizes.md#from-each-current-part-to-the-same-future-sum). On each part that proof's local lower comparison uses one surviving ordinary size, which is bounded by the largest local family limit \(\ell_i\). With \(q=2\alpha\) it gives
\[
 \mathbb E\bigl[d^2H_i^2-(s_i/4)^q\ell_i^2\bigr]_+
                 \le C s_i^{3/2}
\]
conditional on the cut, where \(d\) is the conversion from ordinary weight to size. For the discarded parts use \(H_i=0\). The true global limit is \(L_i=P_i^\alpha\ell_i\), where the beta family share \(P_i\) is independent of its local history. The same variance and power calculation as in the square-sum proof replaces \((s_i/4)^q\ell_i^2\) by \((r+2)^q L_i^2\) at mean error \(Cs_i^{3/2}\), since \(\mathbb E\ell_i^2\) is bounded by the local square-sum mean. The expected sum of the \(s_i^{3/2}\) and the shape error is \(O((r+2)^{3\alpha/2})\). Divide by \((r+2)^q\) to bound \(\mathbb E\sum_i(x_i^2-L_i^2)_+\).

Pathwise, the quantity inside (2) is \(Y_2-\sum_i x_i^2+2\sum_i(x_i^2-L_i^2)_+\), after summing over all current parts. The square forecast estimate and the deficit bound yield (2). In particular this controls leakage from other parts in a centered polynomial with \(|P'(u)|\le2u\). For paired main sizes the change is at most \(|L_i^2-x_i^2|\), and for each newborn limiting part its absolute contribution is bounded by its square when \(P(0)=0\). Applying a smaller multiplier on a chosen subset of the size range gives the corresponding smaller charge there. This control concerns genuine subdivisions as well as fluctuations in the surviving leading sizes.
