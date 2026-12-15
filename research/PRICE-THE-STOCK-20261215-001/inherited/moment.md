# The price at an actual payment and at a stopping rank

Start from the single eight-name knot. Write \(N_n=8+4n\) after \(n\) births. In each complete part \(p\) of size \(s_p\), take \(Z_p,K_p\) from [the physical charge](proof.md), including previously doubled nonaffine holders with at most one live incidence. If \(P_n\) is the part whose name is drawn first at birth \(n+1\), then for every finite \(a>0\)
\[
                    \sup_{n\ge0}\mathbb E\exp(a K_{P_n})<\infty.              \tag{1}
\]
Almost surely, simultaneously over all actual parts seen by rank \(n\),
\[
 \limsup_{n\to\infty}
  \frac{\max_{0\le j\le n,p}K_p(j)}{\log n/\log\log n}\le1 .
                                                                            \tag{2}
\]
For \(Z\) the corresponding coefficient is four. These estimates also cover the smaller number obtained by charging only nonaffine holders with at least two live incidences. The minimum entry price over exact presentations, including the genuine ordinary-roster convention, is bounded by (1) and (2).

## Sum over all real daughters

Put
\[
 \psi(z)=\left[\frac{(32+z)!}{32!\,32^z}\right]^{1/4},\qquad
 X_n=\sum_p s_p\psi(Z_p).
\]
The factor \(s_p\) makes \(X_n/N_n\) the conditional mean of \(\psi\) at the actual first name. It also accounts for all four extra names after each draw. Conditional on the paying part of size \(s\) and charge \(z\), the daughters have total size \(s+4\). Their combined contribution is at most \((s+4)\psi\) of their total charge. A new charge has size at most four and probability at most \(5/(s-1)\). A traversal decreases at least one unit of total charge and has probability at least \(z/(s-1)\). Every other outcome has no increase. Since
\[
 \frac{\psi(z+4)}{\psi(z)}\le 1+\frac{z+4}{32},\qquad
 \frac{\psi(z-1)}{\psi(z)}=(1+z/32)^{-1/4}\quad(z\ge1),
\]
we obtain
\[
 \mathbb E[\Delta X_n\mid p,\text{past}]
 \le \psi(z)\left[4+\frac{s+4}{s-1}
   \left\{\frac{5(z+4)}{32}-z[1-(1+z/32)^{-1/4}]\right\}\right].
                                                                            \tag{3}
\]
At \(z=0\) omit the decrement. For \(z\ge128\) the square bracket inside the braces exceeds \(1/4\), and the braces are at most \((20-3z)/32<-4\). The drift is nonpositive. At \(z<128\) the drift is bounded by an absolute \(C\), for example \(\psi(127)[4+6(5\cdot131/32)]\), since \(s\ge2\). Conditional on any choice of paying part this is the same upper allowance. Hence
\[
 \mathbb E X_{\tau\wedge n}\le X_0+Cn,\qquad X_0=8\psi(6)
\]
for every stopping rank \(\tau\). This follows by summing the one-step inequalities while \(\tau>j\). Each fixed horizon has finite state and all expectations exist. In particular \(\sup_n\mathbb E\psi(Z_{P_n})\le\max\{\psi(6),C/4\}\). Since \(K\le Z\) and \(\psi(z)\) eventually exceeds every fixed exponential, (1) follows for every finite \(a\), with a constant depending on \(a\).

One may start after any specific finite history of the actual family. With initial mass \(X_{\mathrm{in}}\) and size \(v\), the conditional bound for its \(j+1\)st actual service is \((X_{\mathrm{in}}+Cj)/(v+4j)\). Exterior work is retained. Conditional on servicing any part in the family, the first name is uniform over its current \(v+4j\) names. Between its services the family is unchanged. Each next service occurs almost surely since its fixed positive size before that service has divergent total first-name probability. The uniform bound in (1) is for deterministic ranks from the seed. Conditioning on a specially selected expensive entrance incurs its own price.

## A coefficient of one for the number of holders

For an arbitrary fixed \(0<\delta\le1\) give each historically marked nonaffine holder weight \(1+\delta(a-3)\). Let \(Y\) be their sum. Then \(K\le Y\le Z\). A traversal reduces total \(Y\) by at least \(\delta\), including when the holder disappears. Any new mark costs at most \(A=1+3\delta\) since its reduced arity is at most six. This bound holds for new marks after the seed, whose initial weight is \(1+5\delta\). The departure probability is at least \(Y/(s-1)\), and the immigration probability has the bound used in (3).

Use an increasing continuous weight with the same factorial growth,
\[
 F_\delta(x)=\exp\left\{\frac{(x+32)\log(1+x/32)-x}{A}\right\}.
\]
Integrating its logarithmic derivative \(A^{-1}\log(1+x/32)\) gives
\[
 \frac{F_\delta(x+A)}{F_\delta(x)}\le1+\frac{x+A}{32},\qquad
 \frac{F_\delta(x-\delta)}{F_\delta(x)}
   \le (1+(x-\delta)/32)^{-\delta/A}\quad(x\ge\delta).
\]
In (3) replace the braces by
\[
 \frac{5(x+A)}{32}
    -x\left[1-(1+(x-\delta)/32)^{-\delta/A}\right].
\]
They are at most \(-4\) for all sufficiently large \(x\) at fixed \(\delta\), since their ratio to \(x\) tends to \(5/32-1<0\). For bounded \(x\) use a finite constant. This proves the same stopped expectation estimate with \(X_n^\delta=\sum_p s_p F_\delta(Y_p)\) and constant \(C_\delta\). It also proves a uniform selected-service moment of \(F_\delta(K)\), with logarithmic growth \(x\log x/(1+3\delta)+O_\delta(x)\).

In particular for **every** \(0<\gamma<1\), choose \(\delta>0\) so that \(\gamma<1/A\). Then \((k!)^\gamma/F_\delta(k)\) is bounded over all integers \(k\ge0\). Thus \(\sup_n\mathbb E(K_{P_n}!)^\gamma<\infty\). One can also price (1) explicitly in its parameter. Maximizing \(ax-\log F_\delta(x)\) at \(x=32(e^{Aa}-1)\) gives, for \(a\ge0\),
\[
 \sup_n\mathbb E e^{a K_{P_n}}\le
 C'_\delta\exp\!\left(\frac{32}{A}[e^{Aa}-1-Aa]\right),
 \qquad C'_\delta=\max\{F_\delta(1+5\delta),C_\delta/4\}.
\]
Here \(\delta\) may be fixed first and \(a\) may then vary with the observation rank. Selecting only the actual losses keeps this unnormalized upper price since their indicator is at most one.

## Prices for large parts and for hindsight

Stopping at the first qualifying part through rank \(n\) gives
\[
 \Pr\{\exists j\le n,p:\ s_p(j)\ge S,\ Z_p(j)\ge z\}
       \le \frac{X_0+Cn}{S\psi(z)} .                                       \tag{4}
\]
For \(K_p\ge k\) replace \(X_0,C,\psi(z)\) by \(X_0^\delta,C_\delta,F_\delta(k)\). This already includes all parts that could be chosen after seeing the tape. For the moments at \(P_n\) the actual selection uses each part's size. For a maximum over a window, (4) instead pays for the selection at its stopping rank.

The elementary sum of \(\log(1+i/32)\) gives \(\log\psi(z)=z\log z/4+O(z)\). In (4), take ranks \(2^m\) and \(z=(4+\epsilon)\log(2^m)/\log\log(2^m)\). The probabilities have a summable geometric bound in \(m\) for every fixed \(\epsilon>0\). Between dyadic ranks the normalizations at the endpoints have ratio tending to one. For \(K\) use the same argument with coefficient \(A+\epsilon\), since \(\log F_\delta(x)=x\log x/A+O_\delta(x)\). Taking countably many \(\epsilon,\delta\) decreasing to zero proves (2). This does not assert a uniform bound for the exact factorial at its limiting exponent.

More specifically, for \(0<\alpha<1\), restrict the actual parts in \(n\le j\le2n\) to \(s_p(j)\ge j^\alpha\). The same almost-sure upper coefficients relative to \(\log n/\log\log n\) become \(4(1-\alpha)\) and \(1-\alpha\). In a dyadic interval use \(S=2^{\alpha m}\) and upper rank \(2^{m+1}\) in (4), and apply the preceding summability argument. Constant changes to the window do not affect its coefficient. If \(s_p(j)\ge cN_j\) for fixed \(c>0\), (4) on each dyadic interval has numerator divided by \(S\) bounded uniformly in \(m\). Thresholds \((4+\epsilon)\log m/\log\log m\) for \(Z\), or \((A+\epsilon)\log m/\log\log m\) for \(K\), now give summable powers of \(m\). Hence these macroscopic parts have almost-sure upper coefficients four and one relative to the smaller scale \(\log\log n/\log\log\log n\). The statements remain upper bounds if no part satisfies the size restriction.

The probability enters only through the uniform eligible first name and its uniform legal partner. All knots, payments, branches and unused parts in this count belong to the unchanged physical history. The estimates constrain the supply of usable preparation. Whether a fixed old loss gives an infinite succession of actual effects requires the separate causal comparison.
