# Slowly many powers still read a growing amount beyond current sizes

[Frozen test](slow-plan.md) · [Earlier matched signs](../../COUNT-DOUBLES-20261215-001/remote/proof.md) · [Power precision](../../LATER-PARTNERS-20261215-001/powers/growing.md)

**Standard statement.** Use the unrestricted uniform eligible name followed by a uniform legal partner. Let \(S_n\) be the anonymous complete relation at rank \(n\) and \(B_n\) its unordered sizes. For every deterministic integer budget \(d(n)\to\infty\), at most \(d(n)\) prescribed power sums, each using \(O(\log(n+2))\) bits, have unbounded mutual information with \(S_n\) conditional on \(B_n\). This holds for the limiting powers and for an anonymous paid stretch of length \((8+4m)^6\) starting at any deterministic \(m\ge n\).

More explicitly, put \(\gamma=1+5\alpha/2\), \(D_n=\min\{d(n),\lfloor c(\log(n+2))^{1/3}\rfloor\}\) with fixed small \(c>0\), and use the powers \(2,\ldots,D_n+1\). The lower bound is \(c' D_n^{1/\gamma}\) bits for all sufficiently large \(n\), uniformly in \(m\ge n\). Only the even powers are needed. This follows from a polynomial projection of the centered powers. The earlier intervals around limiting sizes remain an input to the proof of the projection, rather than an input to the future measurement.

## Match each present size to one future size

Let \(s_i\) be the sizes at rank \(n\), \(x_i=(s_i/(n+2)^\alpha)^2\), and \(X_i\) the square of the largest limiting member of the whole family descended from part \(i\), in global units. Assign all other limiting squares \(Z\) in that family to zero at rank \(n\). Then the absolute paired error satisfies

\[
 \mathcal E_n=\sum_i |X_i-x_i|+\sum_{\rm other} Z,\qquad
                 \mathbb E\mathcal E_n\le C(n+2)^{-\alpha/2}.
                                                               \tag{1}
\]

To see this, start a single family with \(s\) names, ordinary weight \(H\) and \(u\) untracked names, using the cutoff of the scalar size estimate. In units multiplied by \((s/4)^{2\alpha}\), write \(Y_s\) for its future square sum, \(L_s\) for its largest square, and \(a=d_0^2H^2\), where \(d_0\) converts ordinary weight to size. The prior upper mean gives \(\mathbb E(Y_s-a)\le C(s^{3/2}+su)\). Its lower proof already follows one ordinary continuation and charges exit. The largest descendant dominates that one size, so the same proof gives \(\mathbb E(a-L_s)_+\le Cs^{3/2}\). This also holds if no ordinary weight was retained. The identity

\[
              |L_s-a|+(Y_s-L_s)=Y_s-a+2(a-L_s)_+
\]

gives the matched absolute cost in these units. Changing the local multiplier to the actual beta family share costs in absolute sum at most the full local sum times the absolute multiplier change, since the multiplier is common to all descendants of that part. The prior beta estimate prices this conditionally by \(Cs^{3/2}\) in common rank-\(n\) units. Finally substitute \(s_i^2\) for \(d_0^2H_i^2\). The prior composition estimate, moment bound for \(\sum_i s_i^{3/2}\), and outside inventory charge give total \(O((n+2)^{3\alpha/2})\) before division by \((n+2)^{2\alpha}\). This proves (1) without cancellation between the parts. [Local and global scalar estimates](../../PRICE-A-CHANGE-20261215-001/return/sizes.md#from-each-current-part-to-the-same-future-sum)

## Use one flagged sign at a time

Choose \(b=\lfloor c_1 D_n^{1/\gamma}\rfloor\) with a sufficiently small fixed \(c_1>0\). At rank \(b\) use the previous proof's order-\(b\) independent sixes. The compared histories through \(n\) have identical sizes at \(n\), and with uniformly positive marginal probability an index is flagged. Given the past class and flags, the flagged signs are independent fair bits. On a good flagged index the midpoint in rescaled size units is \(a\) in a fixed compact subinterval of \((0,\infty)\). The scaled target \(z=(b+2)^\alpha\sqrt{X_i}\) differs from \(a\) in the correct direction by between fixed multiples of \(w=((b+2)/(n+2))^{\alpha/2}\), with the earlier conditional accuracy. The prior largest-succession stabilization identifies it with the leading size of its whole rank-\(b\) family apart from a vanishing marginal error. This comparison applies because \(b\to\infty\), \(n/b\to\infty\), and the good opening part has size of order \((n/b)^\alpha\). The signal in squared global units therefore has magnitude at least

\[
 \sigma=c_2(b+2)^{-2\alpha}w
        =c_2(b+2)^{-3\alpha/2}(n+2)^{-\alpha/2}
                                                               \tag{2}
\]

about the squared midpoint \(a^2(b+2)^{-2\alpha}\).

Take \(\rho=\eta(b+2)^{-1-2\alpha}\). The target has no other limiting square within \(8\rho\), apart from small marginal error. On the target compact range, such a square gap implies a gap of order \(\eta/b\) in the \(z\) units. For the other families, the earlier free target-gamma estimate charges this by \(C\eta\) in probability, after fixed compact and count errors. Within the target family, the two largest local limits have strictly positive gap almost surely and fixed local law, so the additional error tends to zero. Choose the fixed errors and \(\eta\) small relative to the lower flag probability, using no conditioning of the gamma on the flag or the gap. [Competitor estimate](../../COUNT-DOUBLES-20261215-001/remote/proof.md#competing-values-at-the-limit)

Also require \(\mathcal E_n\le K(n+2)^{-\alpha/2}\) with fixed \(K\) large. Its error is small by (1) and this bound is eventually below \(\rho/4\). Fix \(M\ge1\) so, at small marginal cost, all present and limiting squares are in \([0,M]\), using the first moment of the limiting sum and (1). The target's present square \(x_i\) is then in the same range of order \(b^{-2\alpha}\) as its limiting square. Use a function \(g\) equal to one within distance \(\rho\) of \(x_i\), zero beyond \(2\rho\), and linear in the intervening intervals. Set \(F(x)=\int_0^x g(u)\,du\). The changes in the sum of \(F\) come entirely from the target:

\[
         \sum_{\rm limits}F(\Lambda_j^2)-\sum_i F(x_i)
                          =X_i-x_i.                           \tag{3}
\]

Every other matched interval stays outside the support, by the gap and the bound on each paired distance in (1). Every unmatched square is at most \(\mathcal E_n\) and so stays below the support when matched to zero. This last check is needed even when the unmatched endpoint is far from the target.

## Project onto finitely many powers

Use a polynomial \(P\) with \(P(0)=0\) and \(\sup_{[0,M]}|P'-g|\le\epsilon\), taking \(\epsilon=c_3(b+2)^{-3\alpha/2}\) with \(c_3\) small. This replaces (3) by an estimated change with absolute error at most \(\epsilon\mathcal E_n\), applying the derivative bound separately on every matched and unmatched interval. By (1)–(2) this is at most one quarter of the target signal on the retained event. The estimate of \(X_i\) is the change plus \(x_i\). Its comparison is to the squared midpoint, which can differ from \(x_i\).

Here is a degree and precision bound for this approximation. In \(x=M(1-\cos t)/2\), the even periodic function \(g(x)\) is Lipschitz with constant \(C b^{1+\alpha}\). Indeed its slope in \(x\) is at most \(1/\rho\), and it changes only for \(x=O(b^{-2\alpha})\), where \(|dx/dt|\le C b^{-\alpha}\). Convolve with the even kernel proportional to \((\sin(kt/2)/\sin(t/2))^4\) on \([-\pi,\pi]\). Its integral before normalization is of order \(k^3\), by comparison with \(\min(k,1/|t|)^4\) and integrating near zero for the lower bound. Its first absolute moment before normalization is \(O(k^2)\) by splitting at \(1/k\). The approximation error after normalization is at most \(C b^{1+\alpha}/k\). This is an even trigonometric polynomial of degree at most \(2(k-1)\). Express its cosines as \(T_j(1-2x/M)\), with \(T_j\) the Chebyshev polynomials, then integrate from zero to obtain \(P\). Taking \(k\) a sufficiently large fixed multiple of \(b^{1+5\alpha/2}\) gives the desired derivative error. The simpler Bernstein approximation on \([0,M]\) also works: its pointwise error is bounded by the Lipschitz constant times the mean binomial deviation, giving sufficient degree \(O(b^{2+7\alpha})\). Either gives a fixed degree for fixed \(b\).

The sum of absolute coefficients of this \(P\) is at most \(C^{2k}\) for an absolute \(C\) once \(M\) is fixed. The cosine coefficients are bounded by a constant since convolution keeps the supremum at most one. The recurrence for \(T_j(1-2x/M)\) bounds the coefficient norm by \(7^j\) for \(M\ge1\), and integration does not increase it. Choose \(c_1\) so the resulting top even power \(2\deg P\) is at most \(D_n+1\). Since \(D_n=O((\log n)^{1/3})\), errors \(O(n^{-1})\) in the reported powers cause an error \(n^{-1+o(1)}=o(\sigma)\). This uses the polynomial in the original square units, so there is no further factor \(b^{\alpha D_n}\) in the coefficient bound.

The decoder forms \(\sum P(\Lambda_j^2)\) from the reported even powers and \(\sum P(x_i)\) from the supplied sizes. Its individual choice of polynomial is computed using the disclosed target size, outside the measurement. On a fixed high-probability \(Y_2\) bound the powers satisfy \(Y_p\le Y_2^{p/2}\); an overflow symbol and \(O(D_n+\log n)=O(\log n)\) bits per number suffice for the required original-unit precision.

## Finite observation and conditional information

Starting at deterministic \(m\ge n\), read only the next \((8+4m)^6\) anonymous paid rows. The [paid-only size certificate and precision bound](payments.md) give exact terminal sizes except with \(O(m^{-1/2})\) error, with no opening labels or partition. At terminal rank \(t\), measure the corresponding empirical powers in units \((t+2)^\alpha\). Their mean absolute discrepancies from the limiting powers are bounded by \(\exp(Cp^3)(t+2)^{-\alpha/2}\) by the [power forecast](../../LATER-PARTNERS-20261215-001/powers/growing.md#uniform-entropy-and-forecast-bounds). With \(D_n\le c(\log(n+2))^{1/3}\) and \(c\) sufficiently small, a union bound and Markov at precision \(n^{-1}\) cost \(o(1)\), uniformly in \(m\ge n\). Indeed \(t+2\ge c'(m+2)^6\) and the union is at most \(C nD_n \exp(C(D_n+1)^3)(m+2)^{-3\alpha}\). Round and use the same overflow rule, allowing slack in the cutoff for the empirical readings. All draws retain their original weighting.

All signal, gap, matched-error, and measurement failures can be charged separately at each index so its error conditional on being flagged is at most \(1/8\), averaged across the classes. This uses the uniform positive flag probability and the earlier conditional signal error, with remaining marginal errors chosen small compared with the former. The complete anonymous relation \(S_n\) determines the law of the later anonymous report, conditional on the fixed ranks. Conditional on \(S_n\), adjoining the full earlier history cannot add information about the report. The chain rule therefore lower-bounds \(I(S_n;\mathrm{report}\mid B_n)\) by the information about the signs with both \(B_n\) and the earlier class and flags supplied. The independent fair signs give entropy equal to the expected flag count. The individual error bounds and conditional subadditivity leave a positive fraction of those bits. The result is \(\Omega(b)=\Omega(D_n^{1/\gamma})\), for exact limits or for the finite anonymous report.

The proof uses separately grown contributions and a mean information bound. It permits arbitrary slow growth in the number of readings. It gives no degree-independent information lower bound and makes no inference about continued causation from a single earlier loss.
