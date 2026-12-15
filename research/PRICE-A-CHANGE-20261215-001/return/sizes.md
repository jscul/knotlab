# What current sizes alone tell us about one observed sum

[Signal test](../plan/signal.md) · [Limiting sizes](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md) · [Future uncertainty](../sum/entropy.md)

Use the unrestricted drawing from the seed, with \(N=4(n+2)\) names after \(n\) payments. Write \(B_n\) for the sizes of all present parts without names and \(S_n=\sum_{s\in B_n}s^2\) with multiplicity. Write \(Y\) for the sum of squares of the sizes at infinity, in the same units as the forecast. Put \(q=2\alpha\) where \(\alpha=\lambda/4=0.87382\ldots\). Then
\[
              \mathbb E |(n+2)^qY-S_n| \le C(n+2)^{3\alpha/2}.                 \tag{1}
\]
No history, labels, receipts or knowledge about large stocks enter \(S_n\).

In particular the mean absolute error in predicting \(Y\) from current sizes is \(O((n+2)^{-\alpha/2})\). The entropy bound obtained by comparing the error with a two-sided exponential density of that scale gives
\[
  h(Y\mid B_n)\le -(\alpha/2)\log(n+2)+C.
\]
The [noise estimate](../sum/entropy.md) gives the matching lower bound even conditional on the whole ranked history \(\mathcal F_n\). Thus, in bits,
\[
 \begin{split}
 I(\mathcal F_n;Y\mid B_n)&\le C',\\
 I(\mathcal F_n;Y)= (\alpha/2)\log_2(n+2)+O(1),\qquad
 &I(B_n;Y)= (\alpha/2)\log_2(n+2)+O(1).
 \end{split}
\]
Here \(h(Y)\) is finite: the noise bound at a fixed rank supplies a lower bound, a finite first moment the upper bound. The error order in (1) is sharp even among estimators using the entire past, by the same entropy comparison in reverse. This is a statement about a single exact future sum. It permits an informative forecast and far more information in a list of separate values.

## A moment of the present sizes

Use the [wider tracking](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together). For \(p=3/2\) or \(2\), start at the seed and take \(F_p=\sum V^p\), with \(s/10\le V\le s/4\). On serving a part of size \(s\), its children's weights except for newly detached opposite pairs sum to \(V+D\), with \(|D|\le C\) and conditional mean at most \((\lambda V+C)/s\). Their powers sum to at most \((V+D)^p\). The at most two new pairs add a bounded amount. The remainder above the tangent at \(V\) is bounded uniformly by bounded \(D\) and \(1<p\le2\), also when \(V+D\) is small. Hence
\[
  \mathbb E_n F_p(n+1)\le (1+p\lambda/N)F_p(n)+C,\qquad
                  \mathbb E\sum_{s\in B_n}s^p\le C(n+2)^{p\alpha}.            \tag{2}
\]
The normalized additive errors sum because \(p\alpha>1\).

## Tracking the large parts at one common rank

Fix the observation rank \(n\), and take an even \(K\) of order \(\log(n+2)\) with a sufficiently large constant. We give a history-dependent check for this proof only. Outside an event of probability \(O((n+2)^{-4})\), every part above \(C K\) at rank \(n\) has an ordinary collection with at most \(C K\) names outside it. We need the check to begin at size \(O(K)\) so that the initial group sizes cannot dominate the final estimate.

* The [large division bound](../../RENEW-CAUSES-20261213-001/escape/proof.md#two-sides-of-one-physical-supplier) and a union over the first \(n+1\) physical suppliers exclude any nonlargest child at least \(K\). At every upward passage from below \(K\), follow the largest child until next falling below \(K\). A drop below \(K\) simply ends that account and allows a new passage later. The entry size \(b\) is between \(K\) and \(K+2\). Different current successions have different parts. For these arguments a tie can be decided from the observed prefix.
* Start the [bounded preparation](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#how-many-threshold-hits-can-be-newly-made) on each such passage, freezing unrelated work for the physical description only. Count blocks incident to suppliers with available names in this part. Initially at most \(8b\), the count drops by at least one on a no-common-block draw, increases by at most one on a same-supplier draw and cannot increase otherwise. Until the conditional probability of the former falls below \(\delta=1/2000\), or size drops below \(K\), these probabilities are at least \(\delta\) and at most \(5/(K-1)<\delta/2\), respectively. For a small fixed \(\theta>0\), the expected factor for the exponential of \(\theta\) times this count is at most \(1-c\) while preparing, by comparison with the two indicated increments. Killing the exponential at exit makes this bound valid without conditioning on future success. Thus the probability of preparing for \(L K\) local services is at most \(\exp(8b\theta)(1-c)^{LK}\). Choose \(L\) large. During preparation size is at most \(b+4LK\).
* At launch, the [centroid and dominance proof](../../RENEW-CAUSES-20261213-001/escape/proof.md#finding-a-large-ordinary-collection-using-the-current-history) supplies clean groups and possibly free single letters. Their stock has weight at least a quarter of the part size, with at most one sixteenth of that weight outside. The chance of ever failing dominance is \(O(e^{-c'K})\), by the stopped exponential estimates there. Moreover the stopped exponential of \(\theta'\) times the outside count has expectation bounded by its starting value plus \(C t\) at local time \(t\). The launch size is at most \(C_0 K\); stop starting late launches if the preceding \(LK\) cap failed. Increasing the constant in the outside threshold \(C_1K\), Markov's inequality and a union over local times through \(n\) give a polynomially small exception of arbitrarily high order. Free single letters present at launch are never replenished as singles, so they add at most \(C_0K\) to the number outside the tracked **mixed** groups. The constants only need to be finite.

Use a union over at most \(n\) potential starts and increase \(K/\log(n+2)\) as necessary. All calculations are estimates on ordinary histories, before knowing which starts will succeed. They require no independence between successions. For the next expectation stop the entire check and give zero value on detected failure of these tests. This keeps all charges nonnegative. There is at most one new launch per global payment before stopping, including entry launches that already satisfy the test.

## The shape of the ordinary collection

For each active launch let \(X\) be the vector of counts of its mixed groups of sizes three through six and \(H=a^\top X\) its ordinary weight. Use \(B,a,v\) from the [group proportions proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size), normalized by \(a^\top v=1\), and \(d=\sum_{j=3}^6 jv_j\). Put
\[
 Z=(I-va^\top)X.
\]
On the subspace \(a^\top Z=0\) the eigenvalues of \(B\) have negative real part. Choose a fixed positive definite quadratic norm with \(2\langle Z,BZ\rangle_*=-\|Z\|_2^2\), for instance by integrating the ordinary squared norm of \(e^{tB}Z\) over \(t\ge0\) and differentiating. In particular
\[
                   |s-dH|\le C(\|Z\|_*+K).
\]

Given service of this part, the provisional update on the continuing collection has bounded increments and
\[
            \mathbb E[\Delta Z\mid\text{service, past}]=(BZ+O(K))/s.
\]
Indeed two distinct mixed groups receive the usual update. The remaining cases, including any involvement of free initial letters, have probability \(O(K/s)\). This argument uses the pre-service count, so it holds for the provisional update even on the stopping step. Consequently the expected provisional square is at most
\(\|Z\|_*^2+C(1+K^2/s)\) by absorbing the linear error into the negative quadratic. The new size is at most \(s+4\), and terminating a check removes that term. On surviving launches use \(\sqrt{s+4}\le\sqrt{s}(1+2/s)\).

Take \(W=\sum_{\rm active}\sqrt{s}\|Z\|_*^2\). The initial cost of a new launch is \(O(K^{5/2})\). At global index \(i<n\) with \(N_i=4(i+2)\), part service probabilities \(s/N_i\) and (2) give
\[
 \mathbb E W_{i+1}
 \le (1+2/N_i)\mathbb E W_i+
 C\left(K^{5/2}+\mathbb E\sum_s(s^{3/2}+K^2\sqrt{s})/N_i\right)
 \le (1+2/N_i)\mathbb E W_i+C(K^{5/2}+(i+2)^{3\alpha/2-1}).
\]
The product of the homogeneous factors grows only as the square root of the rank ratio. Summing gives \(\mathbb E W_n=O(nK^{5/2}+(n+2)^{3\alpha/2})=O((n+2)^{3\alpha/2})\). Applying Cauchy twice, on the good event the expected sum \(\sum s\|Z\|_*\) is bounded by \((\mathbb E W_n\cdot\mathbb E\sum s^{3/2})^{1/2}\) of that same order. This avoids paying a logarithm on every large group.

For active parts retain the mixed groups and place the other \(O(K)\) names outside. One can discard all parts of size at most \(C K\) from this tracking at observation and count their whole sizes as outside. Increase this constant so every retained mixed collection has starting stock \(\sum (j-2)X_j\ge41\). Write \(H_i=0\) for discarded parts. On a failure discard all parts. Then
\[
   \mathbb E \sum_i |s_i^2-d^2H_i^2|\le C(n+2)^{3\alpha/2},              \tag{3}
\]
since \(\sum s_iK=NK\) and on the exceptional event even \(N^2\) times its probability is negligible.

## From each current part to the same future sum

Fix a part at the cut of size \(s\), retained weight \(H\) and \(m\) other names. Write \(Y_s\) for its own limiting sum in units \((j+s/4)^\alpha\) after \(j\) services of its whole family. Set \(P_j=\prod_{\ell<j}(1+\lambda/(s+4\ell))\), \(Q_j=\prod_{\ell<j}(1+2\lambda/(s+4\ell))\). Uniformly in \(s\ge2\), the limits of the ratios of these products to \((j+s/4)^\alpha,(j+s/4)^q\) are \((s/4)^{-\alpha}(1+O(1/s)),(s/4)^{-q}(1+O(1/s))\), respectively, by summing the logarithmic errors.

The upper drift from (2), initialized with wide weight \(H+m/4\), gives
\[
                  (s/4)^q\mathbb E Y_s\le d^2(H+m/4)^2+Cs.
\]
Indeed \(\sup_j\mathbb E F_2(j)/Q_j\le(H+m/4)^2+Cs\). Along each persistent largest-child succession the eventual ordinary tracked groups contribute at most the wider weight after the finitely many names at its launch are spent. Every new group of this ordinary tracking is then also in the wide tracking, which registers every new six. The ordinary weight gives the limiting size divided by \(d\). Apply the nonnegative lower-limit inequality first to any finite list of those successions, then include them all using the [whole-family limit](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md). Extra wide mass could only increase the upper bound.

For the lower estimate, if \(H>0\), track its ordinary weight \(A_j\) until the unweighted stock \(\sum (j-2)X_j\) first drops below 32. This time include the free letters among the other names. The collection and its complement meet the [ordinary drift assumptions](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#drift-at-a-surviving-launch). The stopped normalized \(A_j/P_j\), frozen with denominator at exit, has cumulative adverse drift at most
\(\sum_j C/[(s+4j)P_{j+1}]=O(1)\).
The martingale part has total expected squared increments \(O(\sum_j 1/P_j^2)=O(s)\) by bounded increments of \(A\) and \(2\alpha>1\). On no exit the normalized weight tends to a limit \(U\) and this family contributes at least its one surviving size squared. On exit put \(U=0\), losing at most 32 from the stopped ratio. Consequently \(\mathbb E(H-U)_+\le C\sqrt{s}\). Using \((H^2-U^2)_+\le2H(H-U)_+\) and the product estimates gives
\[
          \mathbb E[d^2H^2-(s/4)^qY_s]_+\le Cs^{3/2}.
\]
For \(H=0\) this holds automatically. Combining with the upper mean gives an absolute error at most \(C(s^{3/2}+sm)\).

Finally the limiting allocation fraction \(P_i\) of each whole family has the beta marginal with parameters \(s_i/4,(N-s_i)/4\), independent of its internal future. Use the constant fraction one for the only family. Thus \(Y=\sum_i P_i^qY_{s_i}\). The beta variance and the power difference bound give \(\mathbb E|(NP_i)^q-s_i^q|\le C s_i^{q-1/2}\): use Cauchy on \(|NP_i-s_i|((NP_i)^{q-1}+s_i^{q-1})\) with second moment of \(NP_i\) at most \(C s_i^2\). Since \(\mathbb E Y_s\le Cs^{2-q}\), the allocation adds only \(Cs^{3/2}\) in the common units per part. Sum over the present parts using (2), (3), and \(\mathbb E\sum s_i m_i=O(NK+N^2(n+2)^{-4})\). This proves (1).
