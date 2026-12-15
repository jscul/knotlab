# Independent check of finite anonymous power measurements

[Measurement under review](../finite/payments.md) · [Stopping count](../../KEEP-THE-BLOCK-20261215-001/futures/count.md) · [Finite tail](../../KEEP-THE-BLOCK-20261215-001/scale/clock.md) · [Growing-list forecast](../../LATER-PARTNERS-20261215-001/powers/growing.md#uniform-entropy-and-forecast-bounds)

The finite power estimate and its common sixth-power horizon hold. The certificate pays for reconstructing the terminal relation from the later paid rows. The prediction error concerns the original unrestricted distribution of the terminal sizes and limiting sizes.

At deterministic rank \(m\) the total \(N=8+4m\) is known. Assign arbitrary placeholders to the \(N\) opening distinctions. The first time an input appears without having been issued earlier within the window it takes an unused opening placeholder. The remaining placeholders stand for unspent opening distinctions and carry no old names. The anonymous tape supplies exactly the needed correspondence from its own issues to later payments. The raw input-sum computation therefore uses only the observed rows and \(N\). The one-seed theorem forces the viable sums once \(N/4\) pieces still have both raw sums. At this stopping cut the complete observable relation is determined up to renaming. Applying the remaining recorded payments determines the terminal part sizes. Arbitrary renaming of placeholders and of the window's names has no effect on the resulting powers.

The known tail for the certificate time \(T\) gives, uniformly conditional on the full reachable opening,

\[
\begin{split}
 \Pr(T>H\mid\mathcal F_m)
 &\le \binom{3N/4+1}{2}\prod_{\ell<H}(1-2/(N+4\ell))\\
 &\le C N^2\exp\!\left[-2\int_0^H\frac{du}{N+4u}\right]
  = C N^2\sqrt{\frac{N}{N+4H}}.
\end{split}
\]

The decreasing integrand bounds the sum from below. For \(H\ge N^\gamma\) the expression is bounded by \(C N^{(5-\gamma)/2}\) with a constant independent of \(\gamma\). The count \(N/4\) uses the actual reachable one-seed opening; the proof does not assume that count for an arbitrary unrelated allowed relation.

Define all empirical powers from the actual terminal sizes at \(t=m+H\) whether or not the certificate succeeds. The mean power error is at most \(C_p(t+2)^{-\alpha/2}\). On certificate success the computed power equals this empirical one. Thus the union of certificate failure and the individual Markov errors gives the displayed bound in [the measurement proof](../finite/payments.md). This union requires no independence and no conditional moment estimate after the certificate test. The terminal-rank estimate holds with uniform constants over \(m\ge n\).

The dependence \(C_p\le\exp(Cp^3)\) suffices for the centered proof's growing cap. The wider power drift introduces \(p^2\exp(Cp)\) at the \(p\)-th Taylor step. The product comparison adds at most \(\exp(Cp^2)\) at each induction level, and the local normalization, beta moment and real-power interpolation add at most the resulting order. Summing over the moment levels costs \(\exp(Cp^3)\). The physical tracking exception can be bounded uniformly using a threshold of order \((p+3)\log(t+2)\), leaving only polynomial factors in \(p\) in the composition charge. Thus for at most \(D+1\) powers and precision \((n+2)^{-1}\) with \(H=N^6\), the power term is bounded by

\[
        C(n+2)D\exp(C(D+1)^3)(m+2)^{-3\alpha}.
\]

For \(D\le c(\log(n+2))^{1/3}\) with sufficiently small fixed \(c\) this is \(o(1)\) uniformly in \(m\ge n\). The same horizon gives total failure \(O((n+2)^{-1/2})\) for every fixed list. The coefficient norm and signal margin in the centered test determine what this precision can read. The certificate supplies a bound on observed payments and does not give the running time of a reconstruction procedure. [Centered comparison](../finite/slow.md)
