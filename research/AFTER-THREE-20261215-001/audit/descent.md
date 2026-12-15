# An exponential price for the actual continuing payments of one direct target

Start at any fixed actual loss \(g\), conditional on its entire physical prefix. Write \(s\) for its prepayment size, \(v=s+4\), and \(D=120v(s-2)\). For every distinct direct target \(f\), let \(L_f\) sum \(1/(c-1)\) over the actual services in the continuing parts from just after \(g\) through \(f\), including \(f\). Then

\[
  \mathbb E\!\sum_{g\to f} \exp(L_f/50000)\ \le\ 2D.
\]

The bound includes every actual daughter, every legal source change and all elapsed family ranks under uniform eligible first name and then uniform legal partner. It also applies if the first three family turns are removed from each expense. A direct target enters once, regardless of its number of explanations. The only previous quantitative inputs are the [single-source time and count moments](../../PRICE-THE-SIX-20261215-001/price/tail.md).

## One clock estimate for all actual descendants

Run the original family's auxiliary clocks, so that a part of size \(c\) has service rate \(c\). In each part store the reciprocal sum through its parent's last service, initially zero. At a service of that part, add \(1/(c-1)\) to the stored value in **all** daughters. If its value was \(H\), the old contribution \(ce^H\) to the sum of such contributions changes to \((c+4)e^{H+1/(c-1)}\). The instantaneous drift divided by its old contribution is thus

\[
  (c+4)e^{1/(c-1)}-c
  \le 4+(e-1)(c+4)/(c-1)\le 4+6(e-1)<15.
\]

This uses \(c\ge2\), and works for every partition produced by the payment. Hence \(X_t=e^{-15t}\sum c e^H\) is a nonnegative supermartingale starting at \(v\). One can first stop at a bounded family size and then remove the stop by nonexplosion and nonnegativity. For \(W=\sup_{t\ge0}X_t\), the maximal inequality and integration give \(\mathbb E\sqrt W\le2\sqrt v\). At the moment \(t_f\) of a target, its daughters' mass already includes the expense of that payment. Consequently \(e^{L_f}\le We^{15t_f}\) simultaneously for every physical target. No daughter has to be chosen, and clocks of other parts are retained.

## Using the all-delay estimate

Put \(Z=\#\{f:g\to f\}\), \(Y=\sum_{g\to f}\exp(t_f/2000)\), and \(\delta=1/8000\). The fixed-source estimates, conditional on the source prefix, are

\[
  \mathbb E Y\le D,\qquad
  \mathbb E Z^{1+\delta}\le(1+\delta)(v/4)^\delta D .
\]

Use \(a=1/50000\) and \(\tau=30000a=3/5\). For a finite set of target ranks, summing their pathwise bounds and applying concavity gives

\[
  \sum_{g\to f} e^{aL_f}\le W^a Z^{1-\tau}Y^\tau.
\]

An empty set contributes zero. Hölder's inequality applies with reciprocal exponents \(2a,(1-\tau)/(1+\delta),\tau\), inserting the constant one for the remaining exponent. Indeed \(2a\le\gamma=(1-\tau)\delta/(1+\delta)=2/(5\cdot8001)\). The resulting upper bound is

\[
  2^{2a}(1+\delta)^{(1-\tau)/(1+\delta)}
    4^{-\gamma}v^{a+\gamma}D^{1-\gamma}\le 2D .
\]

Here every source loss has \(s\ge4\), so \(D\ge v^2\), and \(a\le\gamma\). All bounds are independent of the finite cutoff. Increase it to include all targets. The clock estimate and the target count can depend on each other throughout.

## Applying the cost to delayed links

In either [block argument](../entry/blocks.md) one may use this weight for each unrestricted direct step. To retain its earlier reward for the elapsed whole-family rank \(j_f\) as well, Cauchy–Schwarz on sources' random counting measure gives

\[
  \mathbb E\!\sum_{g\to f}
    e^{L_f/100000}(1+4j_f/v)^{1/16000}
  \le\sqrt2 D .
\]

This buys an explicit penalty for the sum of the continuing-part expenses of the delayed steps, including on a succession repeatedly entering small daughters. Every intervening sister payment still belongs to the matched comparison. The polynomial price depends on the **source** size. This establishes a weighted integrability estimate and leaves unrestricted survival open.

## The same price buys newly inherited exceptional charges

Fix one valid structural presentation at \(g\) using only its prefix. Mark its eligible ordinary rosters and all subsequent fresh rosters, removing each after a terminal single or a first double. Let \(Q_f\) count first doubles at four to six remaining names on the actual continuing ancestry up to \(f\). Conditional on paying in size \(c\), their total probability is at most \(p_c=\min(1,5/(c-1))\) and is zero at two. Each payer can have at most five partners in its own still-eligible roster. This counts all the physical events before asking which can contribute to any residual charge.

In the clock argument give all daughters the additional unit in \(Q\) when this event occurs. For the mass \(\sum c e^Q\) the drift ratio at a size-\(c\) part is at most

\[
       4+(c+4)(e-1)p_c\le4+10(e-1)<22 .
\]

The maximum of \((c+4)p_c\) over the applicable even sizes is ten. Taking \(a'=1/100000\) in the same interpolation, now \(\tau'=22\cdot2000a'=11/25\) and \(2a'<(1-\tau')\delta/(1+\delta)\). Therefore \(\mathbb E\sum_{g\to f}e^{Q_f/100000}\le2D\). Hölder on the random counting measure over actual direct targets gives the joint estimate

\[
 \mathbb E\sum_{g\to f}
 \exp\{L_f/150000+Q_f/300000\}(1+4j_f/v)^{1/24000}
 \le 2^{2/3}D.
\]

One may keep all three exponents positive because the separate estimates do not require independence.

In the [conserved structural charge](../entry/reserve.md), take the minimizing presentation at the known source prefix, with one convention for ordinary rosters throughout. Then \(I(f)-I(g)\le Q_f\). The short-block charge parameter is \(t=[(1-0.99999)0.46]/1200<1/300000\). Thus the displayed price pays the change \(t(I(f)-I(g))\) at the direct step itself. Define late by more than three whole-family turns and let \(\theta\) be the positive short-block exponent of that proof. Giving each bulk block the same factor of one half and summing over the number of late steps now gives, simultaneously over all physical paths of length \(d\) from the fixed loss,

\[
 \theta d+tI(\mathrm{end})
 +\sum_{\text{late }g\to f}
 \left[\frac{L_f}{150000}
       +\frac1{24000}\log\left(1+\frac{4j_f}{s_g+4}\right)\right]
 \le O_\omega(1)+\sum_{\text{late }g\to f}\big[C+\log D(s_g)\big].
\]

Indeed each distinct short-reachable \(g\) enters the block weight with the change from the block opening to \(g\). The direct step supplies the remaining change from \(g\) to \(f\). Their product telescopes through all blocks, retaining the initial charge once. The constant \(C\) absorbs \(2^{2/3}\). In particular, **bounded starting sizes of the late links alone** force positive lower frequency of those links along an infinite path. Their target sizes, the number of other physical descendants and the elapsed ranks may all be unbounded.
