# Joint uncertainty in finitely many realized power sums

[Question](../plan/powers.md) · [Observed supply of parts](../audit/supply.md) · [Size-only prediction](sizes.md) · [Single power](../../PRICE-A-CHANGE-20261215-001/sum/entropy.md)

**Standard statement.** Under the unrestricted uniform eligible first name followed by a uniform legal partner, write \(\mathcal F_n\) for the entire ranked past and \(B_n\) for the unordered current part sizes. Let \(\mathbf Y=(Y_{p_1},\ldots,Y_{p_d})\) with \(2\le p_1<\cdots<p_d\) fixed integers, where \(Y_p\) is the realized sum of the \(p\)-th powers of all limiting sizes in their common global units. Put \(b=n+2\) and \(\alpha=\lambda/4\). Differential entropies in the proof use natural logarithms. Then

\[
\begin{split}
 h(\mathbf Y\mid \mathcal F_n)&=-\tfrac{d\alpha}{2}\log b+O_d(1),\\
 h(\mathbf Y\mid B_n)&=-\tfrac{d\alpha}{2}\log b+O_d(1).
\end{split}                                                     \tag{1}
\]

In particular, in bits,

\[
\begin{split}
 I(\mathcal F_n;\mathbf Y\mid B_n)&=O_d(1),\\
 I(\mathcal F_n;\mathbf Y)=\tfrac{d\alpha}{2}\log_2 b+O_d(1),\qquad
 I(B_n;\mathbf Y)&=\tfrac{d\alpha}{2}\log_2 b+O_d(1).
\end{split}                                                     \tag{2}
\]

Here constants depend on the fixed list. The result includes \((2,3)\) and every fixed list of successive powers. The observer receives just the anonymous vector. The part identities, ranked history and allocations below are mathematical conditioning devices.

**Nearest known result.** For the single square sum, an unequal pair of parts keeps its allocation away from a stationary point with high probability. For several powers, a nonzero slope for each individual pair does not control the joint density. The following argument controls both the joint determinant and injectivity using separated main-part sizes.

## Candidate blocks selected at the observed cut

A block consists of \(d\) disjoint pairs of current parts, with main size \(s_\ell\) and smaller size \(t_\ell\) in pair \(\ell\), and \(S_\ell=s_\ell+t_\ell\). Choose fixed windows giving \(s_\ell/t_\ell\) between two fixed large constants and \(s_{\ell+1}/s_\ell\ge R\) for a fixed sufficiently large \(R\). The lower ratio and \(R\) will be chosen explicitly by the derivative comparison below. The size window lemma uses a single ordinary preparation with a common lower bound \(\kappa\) for the ordinary weight divided by size. This \(\kappa\) is independent of the location of the size windows.

At rank \(n\), test each earlier dyadic \(m\) from a fixed \(m_0\) through \(n^{1/4}\) for eight disjoint blocks whose parts lie in these windows, with the required ordinary weight. Take \(m_0\) large enough that the linear supply at each window provides eight. Use the first qualifying \(m=M_n\), choosing all names and pairings by the observed prefix. Each tested size is between prescribed constant multiples of \((b/(m+2))^\alpha\). The supply estimate with exponent \(20\) gives

\[
 \Pr(\text{no qualifying scale})=O(b^{-5}),\qquad
 \mathbb E[\log(M_n+2);\text{a scale qualifies}]=O(1).
                                                               \tag{3}
\]

For the second bound, on success the event \(M_n>m\) implies failure at that scale. Summing the resulting decaying tail over dyadic \(m\) bounds the expected logarithm. In every selected block the smallest part has size at least \(c b^{3\alpha/4}\).

At this cut let \(N=4b\), and let \(A_{i,h}\) be the local \(p_i\)-power amplitude of current part \(h\) in its own number of future family services. The physical factorization and allocation theorem make these local futures independent conditional on the ranked past, and independent of the vector of limiting allocation shares. Write the share of part \(h\) as \(G_h/G\), where the \(G_h\) are independent gamma variables of shapes \(s_h/4\), and \(G=\sum_h G_h\). For a pair, \(G_L+G_S\) is independent of \(X_\ell=G_L/(G_L+G_S)\), whose beta shapes are \(s_\ell/4,t_\ell/4\). Its combined share is \(T_\ell=(G_L+G_S)/G\).

Uniformly at size \(s_h\) with the observed ordinary stock, with conditional probability \(1-O(1/s_h)\) the local amplitudes satisfy

\[
     c_i s_h^{p_i(1-\alpha)}\le A_{i,h}\le C_i s_h^{p_i(1-\alpha)}
                \qquad (1\le i\le d).                         \tag{4}
\]

For the lower bound keep the persistent ordinary size on the all-rank event of the local martingale estimate. The upper bound follows on its wider square-sum event from \(\sum_u L_u^p\le(\sum_u L_u^2)^{p/2}\) for \(p\ge2\). Both events have exceptional probability \(O(1/s_h)\). [Local moment and concentration proof](../../PRICE-A-CHANGE-20261215-001/sum/moments.md#a-local-lower-bound-from-a-currently-large-ordinary-collection)

Disclose the local amplitudes, the paired gamma totals in all eight blocks and the individual gamma variables outside those pairs. A viable block satisfies (4) in every part and has each gamma total between fixed multiples of \(S_\ell\). The second test fails with probability \(O(\exp(-c S_\ell))\), by the gamma moment generating function \((1-u)^{-S_\ell/4}\). Conditional on the past, the eight viability tests are independent in these unnormalized data, since the parts are disjoint. Their individual failure probabilities are \(O(b^{-3\alpha/4})\). Choose the first viable block. All eight fail with probability \(O(b^{-6\alpha})=O(b^{-5})\), using \(6\alpha>5\). Also require \(G\) between fixed multiples of \(N\), at an exponentially small probability cost. This aggregate requirement can be correlated with viability. The retained block now has \(T_\ell\asymp S_\ell/N\) in every pair.

Disclose the ratios of every other pair. The selected \(X_\ell\) are still independent beta variables conditional on the above data. Let \(I_\ell\) be the interval centered at their mean \(\mu_\ell=s_\ell/S_\ell\), of radius \((1-\mu_\ell)/4\). The fixed proportions of both inputs give \(\Pr(X_\ell\notin I_\ell)\le C e^{-c S_\ell}\). For example, require the two independent gamma variables of the pair to lie within a small fixed proportional error of their means before forming the ratio. The good event \(G_n^*\) includes this last central-interval test, the viable block, the denominator bound and existence of the observed scale. It has probability \(1-O(b^{-5})\). Conditional on the disclosed data and the good event, the selected variables are independent truncated beta variables on \(\prod_\ell I_\ell\).

## Joint change of variables

Put \(q_i=p_i\alpha\). With the disclosed data fixed, the observable has the following form, with \(C_i^0\) summarizing all other parts:

\[
 F_i(x)=C_i^0+\sum_{\ell=1}^d T_\ell^{q_i}
       \big(A_{i,\ell}^{\rm main} x_\ell^{q_i}
           +A_{i,\ell}^{\rm small}(1-x_\ell)^{q_i}\big).       \tag{5}
\]

On \(I_\ell\), both \(x_\ell\) and \(1-x_\ell\) lie within the factors \(3/4,5/4\) of the corresponding mean proportions. After removing the factor \(q_i T_\ell^{q_i}\), the positive term in derivative column \(\ell\) is at least \(c_i' s_\ell^{p_i-1}/S_\ell^{q_i-1}\). The subtracted term is at most \(C_i' t_\ell^{p_i-1}/S_\ell^{q_i-1}\). Choose \(s_\ell/t_\ell\) large enough that the second is at most half the first for each fixed \(i\). There are constants \(0<c<C\), uniform in the ratios between different main sizes, for which

\[
    c N^{-q_i}s_\ell^{p_i}
          \le \partial_\ell F_i(x)
          \le C N^{-q_i}s_\ell^{p_i}.                         \tag{6}
\]

For a permutation \(\pi\) of the columns, its size product is \(\prod_i s_{\pi(i)}^{p_i}\). Removing any inversion increases this product by at least \(R\), since the exponents are strictly increasing integers and successive sizes increase by at least \(R\). Thus every nonidentity product is at most \(1/R\) times the identity product. Taking \(R>2d!(C/c)^d\) ensures the sum of the absolute bounds for all other determinant terms is less than half the identity lower bound. In particular

\[
     |\det DF(x)|\ge
          (c^d/2) N^{-\sum_i q_i}\prod_{\ell=1}^d s_\ell^{p_\ell}.
                                                               \tag{7}
\]

This same comparison applies to any matrix whose columns are separately averaged on subintervals of the \(I_\ell\), because (6) bounds each averaged entry. For \(x,y\) in the rectangle, \(F(x)-F(y)\) is the product of such an averaged matrix with \(x-y\): each summand in (5) depends on just one coordinate. The matrix is invertible by (7). Hence \(F\) is injective on the whole rectangle. This separate-column argument is needed for the density estimate. As a check on the separation requirement, two equal-size pairs with identical coefficients in (5) give equal derivative columns at \(x_1=x_2\), even when each column has positive entries.

Each truncated beta density is at most \(C\sqrt{S_\ell}\). The original beta peak has this bound by integrating its density within \(c/\sqrt{S_\ell}\) of the mode, where the second derivative of the log density is \(O(S_\ell)\) and the mode is uniformly interior. Truncating keeps a fixed positive amount of mass. The joint density formula using (7) therefore bounds the conditional density of \(\mathbf Y\) on good data by

\[
                C N^{\sum_i q_i}\prod_\ell s_\ell^{-p_\ell+1/2}.
                                                               \tag{8}
\]

Since \(\log s_\ell=\alpha\log b-\alpha\log(M_n+2)+O(1)\), its conditional entropy is at least

\[
       -\tfrac{d\alpha}{2}\log b
       -\alpha\Big(\sum_\ell p_\ell-\tfrac d2\Big)\log(M_n+2)-C.
                                                               \tag{9}
\]

The determinant order and the density peaks both matter. The leading logarithm in (9) is the same for each fixed power. The mean cost of selecting the scale is bounded by (3). Independently, (8) provides a uniform polynomial density bound \(C b^K\) on every good cut, including after averaging all the disclosed data conditional on \(\mathcal F_n\).

## Retain exceptional histories in the entropy bound

At any rank \(r\), realize the gamma representation on the original infinite ranked path by multiplying its actual vector of limiting family shares by a fresh independent total of shape \(r+2\). This has the same conditional distribution as the independent family gamma numerators. It couples all the flags on one space without asserting that flags at different ranks are independent.

Take ranks \(n_j=2^j b-2\), \(j\ge0\), and partition by the first good flag at these ranks. Almost surely some flag is good since \(\Pr((G_{n_j}^*)^c)=O((2^j b)^{-5})\). The layer at \(j=0\) uses (9). For \(j\ge1\), its conditional subprobability law of \(\mathbf Y\) given \(\mathcal F_n\) is dominated by the subprobability law on \(G_{n_j}^*\) alone. By (8) and the tower rule through \(\mathcal F_{n_j}\), its density is bounded by \(C(2^j b)^K\). If \(u_j\) is the conditional mass of this layer, the normalized density of the layer is bounded by \(C(2^j b)^K/u_j\). Its weighted differential entropy is consequently at least

\[
             u_j\log u_j - u_j\log(C(2^j b)^K),
                                                               \tag{10}
\]

with zero contribution at \(u_j=0\). The mean masses satisfy \(\mathbb Eu_j\le C(2^{j-1}b)^{-5}\) by the failure of the preceding flag. Jensen's inequality for \(u\log u\) and summation show that the average lower bound from these later layers costs only \(O(b^{-5}\log b)\). This argument conditions on the first-good choice after restricting each density by domination, so its test need not preserve the beta laws from the earlier flags.

To justify the entropy manipulations, use the product exponential reference density on the positive orthant. The first moments of all powers are finite by the power moment bound and the family limit. On each layer a lower entropy bound gives an upper relative entropy bound by adding the corresponding mean of \(\sum_iY_{p_i}\). Thus (9), (10) and convexity of relative entropy give a finite conditional relative entropy after averaging over all these layers and all the extra conditioning. They prove

\[
               h(\mathbf Y\mid\mathcal F_n)
                     \ge -\tfrac{d\alpha}{2}\log b-C.
                                                               \tag{11}
\]

In particular \(h(\mathbf Y)\) is finite, applying this argument at one fixed sufficiently large rank and removing its history by convexity. The same proof covers smaller ranks with a harmless adjustment of constants.

## Information beyond sizes

The \(p_i\)-th size-only predictor has mean absolute error at most \(C_i b^{-\alpha/2}\) by the [power-size estimate](sizes.md). Compare the conditional law given \(B_n\) to the product of translated two-sided exponential densities centered at these predictors with common scale \(b^{-\alpha/2}\). The relative entropy inequality gives \(h(\mathbf Y\mid B_n)\le -\tfrac{d\alpha}{2}\log b+C\). Since \(B_n\) is a function of \(\mathcal F_n\), this and (11) give (1) and (2). Every statistic of the ranked past therefore contributes at most \(O_d(1)\) further bits about the fixed vector when the current sizes are supplied. The bound is for the actual future sums and its constants depend on the number and values of the powers.
