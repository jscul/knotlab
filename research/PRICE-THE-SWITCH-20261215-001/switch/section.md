# A sector that survives work on the old senders

On the same [paid large-bank starts](lower.md) the limit inferior of the chance of an actual fast target is at least **\(9/32\)**. Both named tests at source and target pass under a single legal source replacement, and the target is the first touch of its source six. Its watch can have the other name in the source six, hence outside the entire waiting guard. If that other name must be one fixed exterior distinction already alive before the source, the lower bound is **\(9/38\)**. Both estimates allow arbitrary work on the old senders after the source.

## The restored inputs

Fix an initial guard \((R,U)\) and a possible target \(f=(u,z)\) from \(U\) and \(E\). Change the actual \(e=(A_4,F_1)\) to a double on two other members of \(U\), issuing the same six \(E\). On either history the intervening payments avoid the eight guard slots available on the actual tape and \(E\). The replacement-only \(A_4,F_1\) are never requested. Let \(V\) be the four surviving \(U\)'s of the replacement, including \(u\).

At \(e\) the actual \(A_5,A_6\) must be opposite, and the five old \(F^-=F\setminus F_1\) must mix. These same restrictions on their reverse fillings are sufficient for the restored original \((A_4,A_5,A_6)\) and \((F_1,F^-)\) to mix **at either fixed choice** of the two restored letters. In particular every common outside tape whose earlier requirements were supported on the actual history can still use those requirements on the replacement, including redemption of \(A_5,A_6\) and every legal use of \(F^-\) and their descendants. Here is the total-sum check.

Remove the untouched guard and \(E\) at the cut just after \(e\). The actual old-block total contains, besides the remaining outside terms,
\[
 p(A_5,A_6)+pF^-+1+t_a,\qquad t_a=pR+pU+pE .
\]
On the replacement the restored old-block contribution is
\[
 p(A_5,A_6)+pF^-+A_4+F_1+1+t_b,\qquad t_b=pR+pV+pE .
\]
Select mixed \(V,E\). The original \(U\) sum is then \(1+pV+pE\). When \(R\) is equal this sum must be zero. Mixed \(V\) ensures that both old orientations of the double in \(U\) mix. For any actual supported value of \(t_a\) and any feasible new \(t_b\), fix \(A_4+F_1=t_a+t_b\) for the entire reverse tape. Every exterior filling that worked on the actual slice works at this equality on the replacement. A later universal choice of orientation when reversing an outside birth neither changes these two fixed bits nor the untouched sums. This inclusion applies to any prefix of the common tape and its two necessary old fillings whenever an actual exterior pair is paid. It also applies to projections after arbitrary work on the opposed \(A\) pair. Thus no future replay is conditional on a supplier remaining unused.

Take the later watch \((R_1,z')\), where \(z'\ne z\) is any other original \(E\) name. Before \(f\) on the actual history keep \(U\) even and mixed, with \(E\) mixed as \(R_1,z'\) flip together; their combined sum stays fixed and can be chosen to fit any supported exterior. Afterwards actual \(R\) is an opposite pair, so the watch is lost. On the replacement set \(1+pV+pE=0\) at the equal-\(R\) endpoint. Flip \(R_1,z'\) together. The old \(U\) becomes odd precisely at the endpoint where \(R\) is opposite, which allows either sum. The two words have the same \(t_b\). At the payment \(f\), its two reversed orientations flip \(u,z\) together, preserving \(pV+pE\); keep opposite companions among the three other \(V\) positions and among the untouched \(E\)'s avoiding \(z,z'\). The new issue's parity fits the chosen sum, unchanged when \(z'\) and \(R_1\) flip. With the preceding fixed \(A_4+F_1\), this gives the target and its rescue on the same intervening tape. The watch was available on both histories immediately before \(f\). At \(e\) the same replacement separately saves the original fixed watch \((A_5,Z_1)\). This earlier watch is tested there even if one endpoint has since paid.

For the stronger naming requirement take the fixed watch \((R_1,Z_1)\) where \(Z\) is the reserve predating \(e\). Protect only \(Z_1,Z_2,Z_3\), and allow all other \(Z\) inputs to pay. Start with opposite \(Z_2,Z_3\). This ensures mixing on every old filling as their other names are reversed. For a viable outside slice now include the sum of these protected three in \(t_a,t_b\). Any such old protected triple can be replaced by one with \(Z_2,Z_3\) opposed and the same triple sum, so keeping them opposed loses no exterior section. Flip \(Z_1,R_1\) together and choose \(1+pV+pE=0\) at both endpoints. The combined \(t_b\) including the protected three remains fixed on the two words and in the two reverse orientations. The same replay works. In particular neither a whole \(Z\) group nor the two sender names used at \(e\) have to remain available until \(f\).

## Price per individual guard

Protect its eight, the source six, and optionally the three fixed \(Z\) names. Write \(m=14\) or \(17\). The target event for each guard is that the first subsequent family payment hitting this protected set is an \(E\)-to-\(U\) cross. Every untouched such guard can meet the intact \(E\) on the shared block; for fixed \(Z\) the mixed-three section also supplies the watch. At rank \(i\) its 36 pairs have mass at least \(72/[N_i(N_i-1)]\); its protected set has hit chance at most \(2m/N_i\). Success events at different ranks or from different guards are mutually exclusive because there is only one very first \(E\) touch. Thus their full weights can be summed:
\[
  \Pr(\text{genuine target}\mid e)\ge
  \sum_{i\ge0}\!\frac{72K}{N_i(N_i-1)}
       \prod_{j<i}\left(1-\frac{2m}{N_j}\right),
   \qquad N_i=38+8K+4i .
\]
As in [the first estimate](lower.md#the-price-after-entry), first restrict to \(i\le tK\) and pass to the limit at fixed \(t\). Then let \(t\) increase. This gives
\[
 \liminf_{K\to\infty}\Pr(\text{genuine target}\mid e)\ge
 \int_0^\infty\frac{72}{(8+4x)^2}
     \left(\frac{8}{8+4x}\right)^{m/2}dx
  =\frac{9}{2(m+2)} .
\]
All comparisons, entry costs and probability qualifications from the first estimate carry over. In particular a large affordable conditional event following a chosen start does not itself replenish the consumed guard.
