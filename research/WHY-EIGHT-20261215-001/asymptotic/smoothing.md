# Uniform accuracy through a late payment window

The large deterministic gap in the registered replacement test permits one direct comparison with the limiting sizes. The following bound includes all parts, however many of them are competitors. Part identities below serve the proof only. A part continues on the part retaining its issue of six. Every other child begins with exactly two, no part disappears and none merge. Each payment begins at most two new parts. Write \(N_j=4(j+2)\), \(\alpha=\lambda/4\) as in [the growth proof](growth.md), and \(s_p(j)\) for the size of succession \(p\). Its global limit in units \((j+2)^\alpha\) is \(\Lambda_p\).

**Claim.** For every fixed \(K>1\), some \(C_K<\infty\) works at every integer \(m\ge 2\). In the following supremum a part is considered only at ranks where it exists.
\[
 \mathbb E\sum_{p:\,t_p\le Km}\ 
  \sup_{\max(m,t_p)\le j\le\lfloor Km\rfloor}
   |s_p(j)-(j+2)^\alpha\Lambda_p|^2\le C_Km .                    \tag{1}
\]
Here \(t_p\) is its birth rank. Also \(\mathbb E\sum_{t_p>m}[(m+2)^\alpha\Lambda_p]^2\le C m\). This second bound need not be imposed on the decoder.

## A uniform drift equation

Start at rank one, when the seed payment has produced two groups of six in one part. In this paragraph use group-count coordinates \(X=(X_1,X_2,X_3,X_4,X_5,X_6)^\top\). Coordinate 2 records a whole unspent two-name part and is zero in every other part. With \(\ell=(1,2,3,4,5,6)^\top\), \(s=\ell^\top X\). Along one continuing part, at every rank after arrival,
\[
 X_{j+1}=(I+H/N_j)X_j+e_j/N_j+\xi_{j+1},\qquad
 \|e_j\|\le C,\quad \mathbb E_j\xi_{j+1}=0,\quad
 \mathbb E_j\|\xi_{j+1}\|^2\le C s_j/N_j .                     \tag{2}
\]
For coordinates \(3,4,5,6\), \(H\) has the four rows of the matrix in [the physical group calculation](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size). The first two rows are \(-2X_1,-2X_2\). The last row has the extra terms \(X_1+2X_2\). A particular live slot pays with probability \(2/N_j\). On an ordinary part count a single shortening for each endpoint and one six for the payment. A singly shortened triple vanishes from the continuing part. Only doubles in a single group can make this count incorrect. Their probability is \(\sum_{r=3}^6r(r-1)X_r/[N_j(s-1)]\le 6/N_j\) for \(s\ge6\), and their correction is bounded. A whole two pays with probability \(2/N_j\) and changes from \(e_2\) to \(e_6\), exactly as the corresponding column of \(H\) prescribes. At each service at most a fixed number of coordinates change by bounded amounts. This proves (2), including for lone survivors.

Let \(a^\top H=\lambda a^\top,\ Hv=\lambda v,\ a^\top v=1\), with \(a_6=1\). The two extra eigenvalues are \(-2\), \(a_1=1/(\lambda+2),\ a_2=2/(\lambda+2)\), \(v_1=v_2=0\). Put \(A=a^\top X,\ d=\ell^\top v,\ J=I-va^\top\). All entries of \(a\) are positive. Thus \(A\) and \(s\) are comparable even at a whole two. Let \(P_{u,j}=\prod_{r=u}^{j-1}(1+\lambda/N_r)\). Its exact ratio to \((j+2)^\alpha\) tends to \(c_u=\Gamma(u+2)/\Gamma(u+2+\alpha)\), with \(c_j(j+2)^\alpha=1+O(1/(j+2))\) and \(c_u=P_{u,j}c_j\). The estimate also follows by summing the \(O((r+2)^{-2})\) difference between the logs of the factors and \(((r+3)/(r+2))^\alpha\).

For each succession after any observed cut \(u\), its *whole descendant family* then gains four when served, with chance equal to its current share of the total. Its expected share at every later deterministic rank therefore equals \(s_u/N_u\). In (2) the compensated increments for \(A_j/P_{u,j}\) have total conditional second moment at most \(C(s_u/N_u)\sum_{j\ge u}P_{u,j+1}^{-2}\le C's_u\), since \(2\alpha>1\). The total absolute predictable correction is at most \(C\sum_{j\ge u}(N_jP_{u,j+1})^{-1}=C/\lambda\), by telescoping. Consequently \(A_j/P_{u,j}\) tends to a finite limit \(W_u\), with
\[
 \mathbb E_u\sup_{j\ge u}|A_j/P_{u,j}-W_u|^2\le C(s_u+1),
 \qquad \mathbb E_u W_u^2\le C(s_u^2+s_u+1).                    \tag{3}
\]
These inequalities follow by the squared martingale maximal inequality for the compensated part. The limiting size is \(\Lambda_p=d c_u W_u\) by convergence of group proportions in [the growth proof](growth.md). We use no estimate for any other family under conditioning on a future event.

## Summing errors over all parts

On the range of \(J\) every eigenvalue has negative real part. Its propagators \(R_{i,j}=\prod_{r=i}^{j-1}(I+H/N_r)|_{\operatorname{ran}J}\) have norms at most \(C((i+2)/(j+2))^\gamma\) for some \(\gamma>0\). Expand in Jordan form, sum the logarithms of the scalar factors and absorb each fixed polynomial in \(1+\log((j+2)/(i+2))\) in a smaller decay exponent. Finitely many early factors affect only \(C\). In particular \(\sum_{r=i}^{j-1}\|R_{r+1,j}\|/N_r\le C\) and their total variation in \(i\) at fixed terminal \(j\) is bounded by a constant using \(R_{r,j}-R_{r+1,j}=R_{r+1,j}H/N_r\).

At fixed \(m\), apply \(J\) to (2) and expand from each part's own arrival. Its initial stable term is bounded, since every arrival has size two apart from the bounded seed. Its accumulated stable bias is bounded by the last sum. In the martingale term the coefficient at each step is a deterministic matrix at fixed terminal \(m\). Orthogonality first within each succession, then summation over all successions, bounds the sum of the expected squared norms of these terms by \(C\sum_{r<m}\mathbb E\sum_{p:t_p\le r}s_p(r)/N_r\le Cm\). Formally index new arrivals by rank and first or second release and put martingale increments zero before their observed arrival or if that slot is unused. Determining their beginning at the preceding birth keeps later indicators predictable. Since there are at most \(2m+1\) starts,
\[
                     \mathbb E\sum_{p:t_p\le m}\|JX_p(m)\|^2\le C m .       \tag{4}
\]

For the supremum between \(m\) and \(Km\), restart old successions at \(m\) and start new ones at their births \(u=t_p\). Their combined initial stable terms have expected square sum \(O_K(m)\) by (4) and bounded arrival sizes. Their drift terms contribute \(O_K(m)\). By summation by parts and bounded total variation of \(R\), the supremum of each propagated martingale is at most a fixed multiple of the supremum of its ordinary vector martingale partial sums. The squared maximal inequality and \(\sum_p s_p(j)/N_j=1\) bound the sum of their expected squared suprema by \(C_K m\). Thus (4) also holds with \(\sup_{u\le j\le Km}\|JX_p(j)\|^2\) summed over these successions. This argument permits arbitrary dependence between them.

Apply (3) at these same cuts \(u\). Since \(P_{u,j}\) is bounded for \(m\le u\le j\le Km\), the squared difference between \(dA_j\) and \((j+2)^\alpha\Lambda_p\) has expected supremum at most \(C_K(s_u+1+(s_u^2+s_u+1)/m^2)\) conditional on the opening. The final term accounts for the ratio \((j+2)^\alpha c_j\) in the exact gamma product. Summing over old starts costs \(O_K(m)\) because their sizes sum to \(N_m\). New ones cost \(O_K(m)\) by their bounded sizes and number. Adding the stable residual \(\ell^\top JX\) proves (1). For all launches at \(t>m\), (3) with \(s_t=2\) gives conditional \(\mathbb E\Lambda_p^2\le C(t+2)^{-2\alpha}\). Summing at most twice per birth proves the late-start assertion.

## Precision at the registered gap

For \(b=\lfloor\kappa n^\theta\rfloor\), \(\theta=\alpha/(2+\alpha)\), write \(l_j=(j+2)/(b+2),\ w=l_n^{-\alpha/2},\ S=l_m^\alpha\). For deterministic \(m/(n+2)^3\to\infty\),
\[
            m/(w^2 S^2)\asymp m^{1-2\alpha}(n+2)^\alpha(b+2)^\alpha=o(1).
\]
Indeed \(3(1-2\alpha)+\alpha(1+\theta)<-1\) at the displayed root. By (1) and Markov's inequality, all actual sizes during the later window simultaneously differ from their own curves \((j+2)^\alpha\Lambda_p\) by \(o_{\Pr}(w S)\). Distinct later probes may share a true succession. No upper bound on the size of an unrelated succession is needed.
