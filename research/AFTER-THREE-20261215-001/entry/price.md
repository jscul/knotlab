# Sparse delays require long waits from large parts

Under the [actual drawing and single-change test](../plan/main.md), start at any fixed loss. Write \(r\) for a link's whole-family rank, \(s\) for its source's actual paying size, and \(L\) for its full reciprocal cost on the **continuing physical parts only**. The target and all other draws retain their actual order in every test. For absolute constants \(\theta,t,\lambda,\varepsilon,C>0\), almost surely on all paths of \(d\) links,
\[
\begin{split}
 \theta d+t I({\rm end})+
 \sum_{r>3}\!\left[\lambda L+\varepsilon\log\left(1+\frac{4r}{s+4}\right)\right]
 \le O_\omega(1)+
 \sum_{r>3}
 \left[C+
 \log\min\left\{120(s+4)(s-2),\
          r(1+\log r)^2(1+4r/(s+4))^\xi\right\}\right].
\end{split}                                                            \tag{1}
\]
Here \(I\) is the [conserved structural reserve](reserve.md), \(t=a/400,\ \theta=a^2/1600,\ a=0.46(1-0.99999)/3\), and one may take \(\lambda=1/150000,\ \varepsilon=1/24000\) and \(\xi=9t/2+11\lambda/4+\varepsilon\).

In particular, fix any finite \(B,R\). On lines where **every** step later than three starts at size at most \(B\) **or** occurs by rank \(R\), such steps must occupy a strictly positive lower fraction. Sizes and waits can each be unbounded across the line. Their maxima on different steps cannot pay this bound. There is no condition on the relation or size at the late targets. More generally sparse delays would need unbounded combined prices at steps whose source size **and** rank are large. Finite caps on all waits give a size-uniform frequency bound with denominator of order \(\log(R+2)\). This is a necessary price with small constants. Survival for lines meeting it remains open.

## An actual draw at an exact family rank

Choose a minimizing presentation at the starting loss \(g\), and evolve it in its full family from just after \(g\). Put \(v=s+4\), \(v_j=v+4j\). In each current part of size \(c\) store \(F_p\), the number of eligible first doubles at size four to six of the paying roster along its descent since \(g\). At a service add one to its tally only for that event, passing its total to all its daughters. The opening loss itself cannot be such a double. The [reserve bound](reserve.md) ensures \(I(f)-I(g)\le F_p\) just before the target in \(p\). This count is prospective even if many of the preparations never influence any meeting.

In a part of size \(c\) the chance of such a double is at most \(\min(1,5/(c-1))\), since the still-eligible rosters have at most six members each and are disjoint. There are none at \(c=2\). For \(M_j=\sum_p c e^{F_p}\), size-biased choice of the paying part gives
\[
 \mathbb E(M_{j+1}\mid{\cal F}_j)\le M_j(1+22/v_j).
\]
Indeed the bound on the drift coefficient for a given part is \(4+(e-1)(c+4)\Pr(\text{double}\mid p)\le4+10(e-1)<22\). All its daughters keep the tally and their sizes add to \(c+4\). At the next paid part of rank \(r\), conditional mean \(e^{F_p}\) is \(M_{r-1}/v_{r-1}\). Telescoping and using one first term plus the integral bound on \(\sum_j1/(v+4j)\) yields
\[
   \mathbb E e^{F_p}\le
    \frac{v}{v_{r-1}}\prod_{j=0}^{r-2}(1+22/v_j)
       \le e^{22/v}(1+4r/v)^{9/2}.
\]
The same proof for the previously accumulated reciprocal sum \(H_p\) uses \(4+(c+4)(e^{1/(c-1)}-1)<15\) and gives exponent \(11/4\). The target's own reciprocal expense adds at most one, so \(L\le H_p+1\). Hölder's inequality for \(t+\lambda\le1\) bounds \(\mathbb E\{\exp(tF_p+\lambda L)(1+4r/v)^\varepsilon\}\) by a universal constant times \((1+4r/v)^\xi\). At most one distinct target can occur at a given rank. Since \(\sum_{r\ge1} [r(1+\log r)^2]^{-1}\le2\), the conditional total expected weight of all delayed direct targets is at most one when using the numerator
\[
  \exp\{t[I(f)-I(g)]+\lambda L\}(1+4r/v)^\varepsilon
\]
and denominator \(C_2r(1+\log r)^2(1+4r/v)^\xi\), for some absolute \(C_2\).

## Use the cheaper price on the same step

For the very same numerator a separate denominator \(2D(s)=240(s+4)(s-2)\) suffices. The [all-delay interpolation](../audit/descent.md) bounds the conditional sums of \(e^{F_p/100000}\) and \(e^{L/50000}\) over actual distinct direct targets by \(2D(s)\) each. The [family-rank bound](../../PRICE-THE-SIX-20261215-001/price/tail.md) bounds the sum of \((1+4r/v)^{1/8000}\) by \(D(s)\). Apply Hölder with three exponents equal to three on the random counting measure on distinct genuine targets. Its hypotheses hold because \(3t\le1/100000,\ 3\lambda=1/50000,\ 3\varepsilon=1/8000\). Repeated explanations of the same target have no role here.

Dividing by twice the smaller of the two valid denominators gives conditional mean total weight at most one, since the pointwise larger weight is at most their sum. This allows either saving to apply at the actual outcome. In the [conditional block sum](reserve.md#conditional-price-including-the-unused-stock), each short endpoint brings \(e^{\theta j(g)+t[I(g)-I(h)]}\) at a uniform expected price. The delayed step now carries the same reserve weighting through its target, along with the two positive rewards above. The reserve telescopes along the entire path. The budgets per block sum geometrically as before. Taking logarithms gives (1), with constants absorbing the two-way price and the fixed initial reserve.
