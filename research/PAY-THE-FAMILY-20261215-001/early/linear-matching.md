# Distinguishing a large measured size in a linear number of global births

Use deterministic opening rank \(n\), earlier \(b=o(n)\), \(b\to\infty\), and probe ranks \(r_1,r_2\) from [the payment register](bundles.md). Both \(r_1/n\) and \(r_2/n\) tend to fixed constants greater than one with \(r_2/r_1>1\) in the limit. Put \(L=(n-b)/(b+2)\) and \(s_0=L^\alpha\); these are comparable to \(n/b\) and \((n/b)^\alpha\), respectively. Each target was a separate mixed even six protected by no restrictions on draws after rank \(b\).

## Size of the true local leader on a bounded ratio of local ranks

In one locally growing six let \(z(j)\) be its largest part after \(j\) family services and \(U>0\) its limiting size divided by \((j+2)^\alpha\). For every fixed \(0<a<d<\infty\),
\[
    \sup_{aL\le j\le dL}
      |z(j)-U(j+2)^\alpha|= O_p(L^{\alpha/2}).
\]
This bound on one scale does not carry the logarithm in the earlier simultaneous almost sure bound on all scales. To verify it, use [the centered group-count equations](../../CHOOSE-A-PART-20261215-001/information/accuracy.md#a-rate-for-one-surviving-ordinary-collection). For any requested error allowance one can truncate to finitely many launches by a fixed local rank, with one furnishing the eventual leader, and constants \(D\) so that on the selected path \(c_j\le D(j+2)^\alpha,\ m_j\le D\log(j+2)\) throughout its persistent stage. This follows from eventual ordinary growth of the leading succession and the almost sure bounds; the exceptional probability tends to zero as the finite bounds increase. The same projective equations apply with local family roster \(6+4j\), because its local ranked law draws a uniform eligible name in the entire family and a uniform partner in its part, including after divisions. The local growth facts follow also by embedding this separate six in a fixed reachable seed cut and using its positive limiting share of turns.

Enumerate all the ordinary presentations at the finite possible launch ranks up to this deterministic cutoff. For each candidate, observable from its own launch prefix, stop on its exit or failure of the deterministic growth bounds. Up to the stop, centered count increments have conditional variance \(O_D((j+2)^{\alpha-1})\). The squared maximum inequality for the normalized scalar martingale tail from \(aL\) onwards costs \(O_D(L^{-\alpha})\); multiplication by \(O(L^\alpha)\) gives \(O_p(L^{\alpha/2})\). Its normalized predictable tail is \(O_D(L^{-\alpha}\log(L+2))\) on no stop. For the other vector coordinates, the unweighted centered sums through \(dL\) have expected squared maximum \(O_D(L^\alpha)\). The complementary propagators have bounded total variation in their starting index, uniformly in the ending rank, so their propagated centered sum has order \(O_p(L^{\alpha/2})\) by summation by parts. The total predictable complementary error is \(O_D(\log^2(L+2))\). The deterministic scalar product has the usual relative correction \(1+O(1/j)\), and the \(O_D(\log(j+2))\) other names contribute less than the stated precision. Taking the finite union completes the bound at arbitrary fixed confidence, without conditioning an increment on eventual survival. Both the local constants and the distribution of \(U\) are the same for each selected family.

Write \(J(j)\) for its allocated service count since \(b\) at global rank \(j\). On any fixed-ratio window \(j\in[n,r_2]\), with arbitrarily high probability all such counts belong to \([aL,dL]\) for suitable fixed positive \(a,d\). Under the exact [gamma-share allocation](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md#why-a-finite-list-of-limiting-values-has-a-joint-density) its share \(p\) multiplied by \(b\), and the reciprocal, are bounded in probability. Its turn indicators conditional on the share are independent Bernoulli trials. On each compact range for \(bp\), the squared maximum inequality through \(r_2-b=O(n)\) bounds the centered count errors by \(O_p(\sqrt L)\), uniformly across the window. Consequently
\[
  J(j)=\frac{j-b}{n-b}J(n)+O_p(\sqrt L)
\]
uniformly there. Combining the compact-window estimates, at any fixed confidence the actual largest part of this family satisfies, throughout \(r_1\le j\le r_2\),
\[
       z(J(j))=\gamma_j U(J(n)+2)^\alpha+O_p(\sqrt{s_0}),
       \qquad \gamma_j=((j-b)/(n-b))^\alpha .
\]
The change of the \(\alpha\)-power from an \(O_p(\sqrt L)\) change of local rank costs \(O_p(L^{\alpha-1/2})=o_p(L^{\alpha/2})\). Each of these error statements is marginal over the unrestricted paths of the indicated family. They do not claim that every selected family has a uniformly accurate measurement at once.

Let \(h=\sum_{r_1\le j<r_2}1/N_j,\ G=h/(\sum_{r_1\le j<r_2}1/(N_j\gamma_j))\). The harmonic mean of \(z(J(j))-1\) with these weights is
\[
                         G U(J(n)+2)^\alpha+O_p(\sqrt{s_0}).
\]
Indeed on compact ranges the sizes throughout are between positive fixed multiples of \(s_0\); the harmonic mean on this range is Lipschitz in the sup norm with constant depending on their ratio. The target's genuine leading succession stays the largest member from the earlier partner tests through this measurement window with failure \(o(1)\), by [local rank stabilization](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md) and the diverging local service counts. The normalized second largest converges to a strictly smaller limit in that same family. Thus throughout the window, with an arbitrarily small exceptional probability the genuine runner-up is smaller than the leader by at least a fixed positive multiple of \(s_0\). Shrink this multiple for any desired exceptional probability.

## Comparing with arbitrary reports from every other family

At \(r_1\) each active bundle lies wholly in one true part. Bundles at that cut are disjoint even if their later probes overlap. By the [mass-tail argument](local.md#recovering-one-family-while-other-comparisons-remain-unresolved) the number whose starting count \(g_0\ge v s_0\) has expectation \(O_v(b)\), for any fixed \(v>0\), since \(r_1=O(n)\) and \(s_0^{-1/\alpha}=1/L\). In particular after choosing the target's lower size cutoff, we can keep the \(R=\lceil C_R b\rceil\) bundles with largest \(g_0\) in each competing pile for the comparison, charging arbitrarily small probability for any relevant omission. The restriction in the actual decoder uses only a candidate's observed \(g_0\) and its target's past size in the disclosure. The proof truncation never needs the numeric probe results in advance.

Ties in the proof's largest-bundle list are resolved by a fixed order of the pile's families from the prefix at \(b\) and the order of issues and slots inside each family. This uses no global timing of the pile's later payments. On the event that at most \(R\) bundles reach the size cutoff, every relevant bundle is retained regardless of ties.

Split the other \(b\)-families into two piles of initial shape at least \(c b\) each by distributing the other selected sixes between them. For the target and any one of these piles use independent terminal negative binomials of shapes \(\mathrm{size}/4\) and parameter \((b+2)/(r_2+2)\). For each family, conditionally split its terminal count by a multinomial in proportions
\[
       (n-b,\ r_1-n,\ r_2-r_1)/(r_2-b).
\]
The three proportions tend to strictly positive constants. Upon conditioning the three column totals on their stated values, these are precisely the actual allocations at the required three deterministic ranks, by exchangeability of the order of family services conditional on terminal counts. Each pile needs only its known counts at \(n,r_1,r_2\) and its own internal ordered paths to compute *all* its numerical probe reports: group updates and scores depend only on local payments, and the numerator \(h\) is deterministic. No exterior order or timing enters them.

The conditional-to-independent probability multiplier for the target and one pile is bounded by a fixed constant after charging \(o(1)\) under the true law for a residual terminal count below \(c'(r_2-b)\). This is the [two-cut argument](proof.md#matching-against-all-the-proposed-sizes) with three columns. In detail its terminal negative-binomial point-mass ratio is \(O(1)\) from the comparable reserved shape. Given the terminal count, the multinomial probability of the remaining column totals is at most \(C/(r_2-b)\) if that count is at least \(c'(r_2-b)\); the full multinomial at its mean has probability at least \(c''/(r_2-b)\). The lower estimate follows by Stirling's bounds. For the upper bound split off the first column binomially, then split the remaining two. If the size left for the second split is a fixed positive fraction of the original count, each maximum binomial mass is \(O((r_2-b)^{-1/2})\). Otherwise the first count is a fixed fraction away from its mean and has exponentially small probability by the binomial exponential moment. The beta-binomial variance \(O(r_2+r_2^2/b)\) makes the charged rare small reserve probability \(o(1)\). Thus observing one whole pile needs no price for restoring all the integer sums when testing a probability upper bound apart from the stated constant.

Under the independent allocation, condition on one pile's entire data and the target's local ranked path alone. The target's opening count \(J(n)\) has negative-binomial shape \(3/2\), mean \(3L/2\), and maximum atom \(O(1/L)\). This follows by thinning its gamma-Poisson representation. The smooth comparison center \(G U(J(n)+2)^\alpha\) is evaluated without conditioning on this count. On compact ranges for \(U,J(n)/L\) bounded away from zero, its derivative in \(J(n)\) is at least \(c L^{\alpha-1}\). For any fixed rival estimate the event of being within \(D\sqrt{s_0}\) therefore covers at most \(C_D L^{1-\alpha/2}+1\) integers. This gives probability at most
\[
                    C_D R (s_0^{-1/2}+L^{-1})
\]
for the whole pile. Cost the target's compact ranges once under the true law, apply the bounded multiplier on the compact intersection, and exchange the two piles to cover every exterior rival. The competitors may be poor estimates of their own acting-part sizes; this bound treats their numbers as arbitrary.

For \(b=\lfloor\kappa n^{\theta}\rfloor,\ \theta=\alpha/(2+\alpha)\), the \(R L^{-1}\) term vanishes and \(R s_0^{-1/2}=O(\kappa^{1+\alpha/2})\). Choose \(\kappa\) last to make this as small as needed at fixed confidence. This estimate does not approximate the true laws of all competing families or require simultaneous success on all targets.
