# Independent check of the many-power information test

[Proof under review](../powers/many.md) · [Earlier matched signs](../../COUNT-DOUBLES-20261215-001/remote/proof.md) · [Opening size count](../../MANY-VISITS-20261215-001/information/size-entropy.md)

The proof in [Many powers can read many independent signs](../powers/many.md) gives the claimed information lower bounds and rounding guarantee. There is also a larger proved lower bound at its first, logarithmic count of powers. The parameter improvement below uses the same polynomial test and the same physical comparison.

## Interval test, competitors and information

For a coefficient vector indexed by \(u,v\), the interval test matrix entry uses the scaled powers at \(4+u+v,\ 3+u+v,\ 2+u+v\), with coefficients \(-1,\ 2a+h,\ -a(a+h)\). The highest power is at most \(d+1\). Each sum converges by the squared summability of the limiting sizes. With no size in the open interval \((a,a+h)\), the form is nonpositive for every polynomial. Maximizing over the unit ball of the coefficient absolute-sum norm then gives exactly zero, since the zero polynomial is permitted.

The earlier sign argument applies at polylogarithmic \(b\) as well as at \(b\) of order \(n^\theta\). The rank-\(b\) supply still tends to one, and the target's assigned family services tend to infinity in probability. On a good compact class the opening size is polynomially large. The marginal stabilization error from the earlier comparison is needed here: the conditional precision estimate concerns the continuation of the selected part, and the selected part stands for the rank-\(b\) family's leading limit except on that vanishing error. The binomial flag probability and its conditional sign law then apply with the same order of constants.

On the negative sign the interval is empty unless an unrelated size lies within \(h+C_*w\) of the accurate target. This compares directly to the true target and avoids integrating a gamma variable conditional on its rank-\(n\) midpoint. With \(h=\eta/b\), choose \(\eta\) and then \(\kappa\) small so that \(b\le\kappa n^\theta\) implies \(C_*w<h/4\), and the marginal collision cost \(O(b(h+w))\) is small. The own family's lower entries cannot displace the negative sign when the target is its leading size. For the positive witness the log cost from those lower entries has a finite fixed-law bound, since only finitely many reach half the leading size and the values are distinct almost surely.

An independent way to check the other-family log cost uses the unnormalized list \(\widetilde Z_j=Z_j(T/(b+2))^\alpha\), where \(T\) is the common gamma total of shape \(b+2\). Conditional on the rank-\(b\) opening, \(T\) is independent of the normalized shares and the internal family paths. Its distribution is the same for every opening at that rank. Thus \(T\) is independent of the whole normalized list, and \(\mathbb E\#\{\widetilde Z_j\ge x\}\le C(b+2)x^{-1/\alpha}\) follows from the corresponding normalized count and \(\mathbb E[T/(b+2)]=1\). Only normalized entries above \(v/2\) can contribute to the negative logarithm. On the compact event for \(T/(b+2)\) they correspond to unnormalized entries above a fixed positive cutoff, with expected count \(O(b)\). Conditional on the other paths and gammas and the target's local path, integrate \(\log^-|1-U G^\alpha/y|\) over the compact for the free target gamma. For each fixed competing value \(y\) above the cutoff this cost is uniformly bounded: the log singularity is integrable against the bounded density of \(U G^\alpha\) on its compact range, and for \(y\) above twice the upper endpoint the cost is at most \(\log 2\). This proves the \(O(b)\) bound after Markov, with arbitrarily small fixed marginal error. The proof's version using a truncated raw list gives the same conclusion.

The chain rule used in the proof is valid because the conditional law of the full anonymous observation given the ranked past is a function of \(S_n\). Adjoining the pre-\(n\) disclosure to \(S_n\) therefore leaves the information unchanged before the chain rule is applied. This permits the decoder to use different midpoints supplied by the disclosure while the actual future observation remains the same list of moments. Applying conditional entropy subadditivity to the flagged signs requires only the individual conditional error bounds averaged over classes.

## A sharper choice of cancellation budget

Write \(A=\log n/d\), \(m=\lfloor d/(4+A)\rfloor\) and \(D=\lfloor(d-3)/2\rfloor\). For fixed constants \(c_0>0\) large and \(t>0\) small, set

\[
 \tau=v e^{-c_0-\alpha A/2},\qquad
 b=\left\lfloor \min\!\left\{\kappa n^\theta,\;
                      t\,\frac{d}{4+A}e^{-A/2}\right\}\right\rfloor .
                                                               \tag{1}
\]

Use this where \(b\to\infty\) and \(A=o(d)\), which includes \(d\ge(1/2+\varepsilon)\log n/\log\log n\) for any fixed \(\varepsilon>0\). For \(d\) larger than a fixed multiple of \(n^\theta\), retain only the first such multiple of powers. The mean count above \(\tau\) is at most \(C(b+2)e^{c_0/\alpha+A/2}\), and is an arbitrarily small fraction of \(m\) by taking \(t\) sufficiently small after \(c_0\). Thus all competitors above \(\tau\) can be canceled within budget \(m\) with the required marginal confidence. Use witness \(P(x)=(x/v)^L\prod_j(1-x/z_j)\) over those competitors, keeping \(L=D-m\). Its squared value at the target is at least \(e^{-Cb}\). Its squared value below \(\tau\) is at most \((\tau/v)^{2L}\). The total negative tail is at most \(C(b+2)^{2\alpha}(\tau/v)^{2L}\) apart from a small marginal error. The positive term is at least \(cwh e^{-Cb}\).

By construction \(A m\le d\), \(m\le d/4\) and \(2L\ge d-2m-4\). Therefore

\[
 \begin{split}
 2L\log(v/\tau)
 &\ge (d-2m-4)(\alpha A/2+c_0)\\
 &\ge \tfrac{\alpha}{2}\log n+
                     \big(c_0/2-\alpha-o(1)\big)d .
 \end{split}                                                   \tag{2}
\]

This pays \(Cb+O(\log(b+2))\) as well as \(\log(1/(wh))\), with strict slack by the constant choices. At \(d=\lceil\log n/\log\log n\rceil\), (1) supplies

\[
                      b\asymp\frac{\sqrt{\log n}}{(\log\log n)^2}.
                                                               \tag{3}
\]

Each of the order \(b\) flagged opportunities then gives the earlier constant marginal information contribution. When \(d\) is at least a fixed positive multiple of \(\log n\), (1) yields \(b\asymp\min(d,n^\theta)\). In particular the improved bound bridges the same range and improves the first asymptotic order. No upper bound on distinguishable signs follows from this calculation.

## Rounding and scope

The witness in (1)–(2) has coefficient absolute-sum norm at most \(\max(1,v^{-L})(1+1/\tau)^m=\exp(O(d))\), since \(m(1+A)=O(d)\). The slack leaves an unnormalized positive value at least \(cwh e^{-Cb}/2\). After normalizing its coefficient norm, the maximum over that unit ball therefore has a deterministic positive lower bound \(\exp[-C(d+\log n)]\). An empty interval gives maximum zero. If each unscaled moment has absolute error at most \(\epsilon\), the size of the perturbation on the entire unit ball is at most \(C\epsilon(b+2)^{\alpha(d+1)}\) by the coefficient absolute-sum norm and the compact midpoint. Thus \(O(\log n+d\log(b+2))\) fractional bits per moment suffice for this sharpened bound. On a fixed high-probability \(Y_2\) bound, the unscaled power \(Y_p\le Y_2^{p/2}\) costs only \(O(d)\) integer bits, using an overflow symbol for the exceptional cases. This precision is sufficient rather than necessary, and does not price extracting powers from a finite later history.

The rounded or exact future powers are determined by any infinite anonymous suffix, by the earlier recovery of the limiting list. Thus the same information bounds survive arbitrary delay and spending of the old names. This is a statement about statistical information from separate grown contributions. It yields no conclusion about survival of a particular earlier causal loss.
