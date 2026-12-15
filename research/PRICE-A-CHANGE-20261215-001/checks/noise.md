# Independent check of beta allocation noise

[Registered scalar question](../plan/signal.md) · [Earlier allocation formula](../../PRICE-THE-PARTS-20261215-001/arrivals/joint.md)

Let \(P\) have a beta density \(w\) of shapes \(a,b\ge 3/2\). Conditional on the two shape parameters, let \(T,A,B>0\) be given and let \(1<p=2\alpha<2\). Write
\[
 Z=g(P),\qquad
 g(u)=T^p\big(Au^p+B(1-u)^p\big),\qquad
 L=T^p(A+B),\qquad \kappa=p(p-1)L .
\]
If \(M=\|w\|_\infty\), then for every real \(h\),
\[
 d_{\rm TV}(\mathcal L(Z+h),\mathcal L(Z))
 \le \min\{1,\ 4\sqrt2\,M\sqrt{|h|/\kappa}\}.
\]
The square-root modulus applies even at the interior minimum where the two slopes cancel. Its exponent is sharp for fixed positive coefficients.

## Proof of the translation bound

We have \(g''(u)\ge\kappa\) on \(0<u<1\) since \(p<2\). In particular \(g'\) increases through zero once. Remove the interval with \(|g'|<t\) for \(t>0\). Its length is at most \(2t/\kappa\) and its probability at most \(2Mt/\kappa\). Each retained side has a pushforward density given on its image by \(w(u)/|g'(u)|\). The beta density is unimodal, vanishes at both endpoints and has total variation \(2M\). On either retained side, \(1/|g'|\) is monotone with supremum at most \(1/t\). The product variation of the density in its original variable is at most \(3M/t\). Monotone change of variable preserves this bound. Extension by zero across the image boundary adds at most \(M/t\) at the inner cutoff, since \(w\) vanishes at the other endpoint. Sum over both sides, whether or not their images overlap.

For an integrable function \(f\) of bounded variation, \(\|f(\cdot-h)-f\|_1\le |h|\operatorname{Var}(f)\). This follows by integrating its variation measure over intervals of length \(|h|\). The retained output therefore contributes at most \(4M|h|/t\) to total variation distance. The deleted mass contributes at most \(2Mt/\kappa\), including its translate. Taking \(t=\sqrt{2\kappa|h|}\) proves the bound for \(h\ne0\), and \(h=0\) is immediate.

At the minimum \(u_*\in(0,1)\), \(w(u_*)>0\) and \(0<g''(u_*)<\infty\). The mass within \(h\) above the minimum is bounded above and below by positive constants times \(\sqrt h\) for sufficiently small \(h>0\), by Taylor expansion. The law translated by \(h\) has no mass in that interval. In particular a uniform linear translation bound does not follow from the smooth beta input.

## Size of the beta density

Write \(r=a-1,\ s=b-1\), so \(r,s\ge1/2\), and put \(\sigma=r+s\). The mode is \(u_*=r/\sigma\). Take
\[
 \eta=\frac{\sqrt{rs}}{4\sigma^{3/2}} .
\]
The interval of radius \(\eta\) about \(u_*\) stays at least half the mode's distance from each endpoint, since \(\eta/u_*\le1/(4\sqrt r)\) and \(\eta/(1-u_*)\le1/(4\sqrt s)\). There \(-(\log w)''\le4\sigma^3/(rs)\), so \(w\ge e^{-1/8}M\) throughout the interval. Integrating gives
\[
 M\le 2e^{1/8}\frac{\sigma^{3/2}}{\sqrt{rs}}
 \le C\frac{(a+b)^{3/2}}{\sqrt{ab}}.
\]
For two comparable large shapes this is of order the square root of their sum. For unequal shapes it is at most a constant times the larger shape divided by the square root of the smaller shape.

## Random shifts and an entropy check

Given fixed conditioning data under which the beta proportion has the stated law independently of two coupled shifts, apply the translation bound to their difference and average. A shift \(S\) with conditional standard deviation \(\Delta\) can in particular be compared to its mean by using \(\mathbb E\sqrt{|S-\mathbb ES|}\le\sqrt\Delta\). For any mixture of secret-dependent shifts the same bound applies conditionally to pairs of possible shifts. A disclosure that determines the total \(T\), both limiting coefficients and the other family outcomes must leave this beta proportion independent of the shifts.

An optional entropy bound avoids using the number of secret settings as a multiplier. Normalize \(Z\) by \(L\). Its support is in \([0,1]\). For any fixed \(1<q<2\) its density \(f\) satisfies
\[
 \int f(y)^q\,dy\le C_{p,q}M^q .
\]
On each inverse branch the integral is \(\int w(u)^q|\,(g/L)'(u)|^{1-q}\,du\). Use \(|(g/L)'(u)|\ge p(p-1)|u-u_*|\) and integrability of \(|u-u_*|^{1-q}\). Sum the branch bounds using the convexity inequality for the \(q\)-th power of a sum. Every translate mixture has the same bound by convexity.

To compare entropy on a conditional support interval of length at most \(V\ge1\), let \(f_1,f_2\) have \(L^1\) distance \(\delta\) and each \(q\)-power integral at most \(K_0\). For \(R\ge e\), clipping the function \(u\log u\) at \(u=R\) gives
\[
 |h(f_1)-h(f_2)|
 \le C\,\delta\bigl[1+\log R+\log_+(V/\delta)\bigr]
 + C_q K_0 R^{-(q-1)/2}.
\]
Indeed, for values capped at \(R\), integrate \(|1+\log u|\) between them. At a point of difference \(v\), this bounds the integrand by \(v(2+\log R)+v\log_+(1/v)\). Jensen on the set \(v\le1\) bounds the second integral by \(C\delta[1+\log_+(V/\delta)]\). For each clipped tail use \(u\log u\le C_q R^{-(q-1)/2}u^q\) for \(u>R\). Logarithms here are natural.

At fixed conditioning data with a finite shift range, information in the continuous additive output about the shift is \(h(Z+S)-h(Z)\). With polynomial bounds on normalized support and mode height, a polynomially small translation bound therefore implies vanishing information even for a growing finite secret. Take \(R\) a sufficiently large polynomial and use the \(L^q\) estimate. This result still requires charging states where the noise scale is poor or the shift range bound fails. Conditional mean spread or total variation alone does not settle their contribution.

For an unequal pair of large ordinary stocks, let \(s_+\) and \(s_-\) denote the larger and smaller current sizes. If \(T\) is at least a constant times \(s_+/N\) and the larger part gives a squared coefficient of order at least \(s_+^{2-p}\), then \(L\gtrsim s_+^2/N^p\). The mode bound for shapes \(s_+/4,s_-/4\) cancels the larger size from the translation estimate. For aggregate shift standard deviation \(O(\sqrt N\,N^{-p})\) the resulting total variation bound is \(O(N^{1/4}/\sqrt{s_-})\) on these data. No assumption of separated slopes enters that estimate.
