# Many powers can read many independent signs

[Question](../plan/many.md) · [Fixed lists](noise.md) · [Signs made by growth](../../MANY-VISITS-20261215-001/information/proof.md#many-separately-grown-opportunities) · [Their limiting sizes](../../COUNT-DOUBLES-20261215-001/remote/proof.md)

Under the same unrestricted drawing from one knot let \(S_n\) be the whole current relation up to renaming, \(B_n\) its unordered permission-part sizes, and
\[
 Y_p=\sum_j\Lambda_j^p,\qquad {\bf Y}_d=(Y_2,\ldots,Y_{d+1}),\qquad
 \theta=\alpha/(2+\alpha).
\]
Here \(\Lambda_j\) are all the limiting sizes in the shared units and \(\alpha=0.87382\ldots\). The observer receives only this anonymous list of sums with its powers known. The results are as follows. All information is measured in bits. Logs in the choices of \(d\) are natural.

* With \(d=\lceil\log n/\log\log n\rceil\), for any fixed \(0<\beta<1/2\),
  \[
         I(S_n;{\bf Y}_d\mid B_n)\ge c_\beta(\log n)^\beta .
  \]
* For \(d\ge C\log n\),
  \[
         I(S_n;{\bf Y}_d\mid B_n)\ge c\min(d,n^\theta).
  \]
  A power above the required list can always be ignored. These are lower bounds, with no claim of optimality.
* Both assertions hold if each of the used sums is reported with at most \(C'(d\log(d+1)+\log n)\) bits, including its integer part and a possible overflow. This is a sufficient length for this argument. In the first assertion it is \(O(\log n)\) per sum. This is about measuring the limiting values. The result gives no bound on how long it takes for growth to exhibit them to this accuracy.

In particular the uniform-in-\(n\) upper bound for every **fixed** list does not extend to all growing lists. Information comes from many separately growing parts on the same free history. This test does not identify one loss that keeps making further losses.

## A sign and an interval

Allow any \(b\to\infty\) up to \(\kappa n^\theta\), with \(\kappa>0\) small. Put \(Z_j=(b+2)^\alpha\Lambda_j\) and \(w=((b+2)/(n+2))^{\alpha/2}\).

Use the [free sign comparison](../../COUNT-DOUBLES-20261215-001/remote/proof.md#what-is-varied-in-the-proof). At rank \(b\) mark \(\lfloor eb\rfloor\) separately available mixed even sixes, skipping if there are too few. Here \(e>0\) is the supply constant. Near \(n\), using either a four or a six changes the composition of a leading part at equal draw weight with the same size. Given the past class and its flags, the signs of the binomial counts at flagged indices are independent and fair. The class determines \(B_n\).

The [preparation](../../MANY-VISITS-20261215-001/information/proof.md#many-separately-grown-opportunities) works for \(b\to\infty,\ b=o(n)\). Each good family has leading size comparable to \(((n+2)/(b+2))^\alpha\) at the observation, between polynomial bounds here. Its local rank tends to infinity in probability. The marginal stabilization argument in the linked comparison identifies the selected continuation with that family's leading limit apart from a probability tending to zero at each index. By [individual precision](../../COUNT-DOUBLES-20261215-001/remote/precision.md) the leading limit \(z\) of that family lies above its disclosed midpoint \(a\) by between \(c_0w\) and \(C_0w\) on a positive sign, or below by that amount on a negative sign, with fixed high confidence. Take \(a,z\) inside \([v,V]\subset(0,\infty)\). First choose the conditional error below \(1/32\), then the fixed binomial band wide enough to dominate this noise, retaining flag probability at least \(p_*>0\) at each index.

Use \(h=\eta/b\) with \(\eta>0\) small and choose \(\kappa\) small enough that \(C_0w<h/4\). This also holds eventually in the first case. Apart from a further arbitrarily small **marginal** error there is no other limit within \(2h\) of the target. The estimate in [competing values](../../COUNT-DOUBLES-20261215-001/remote/proof.md#competing-values-at-the-limit) applies to this window. Its error after compact truncations is at most \(C b h\), plus a term tending to zero from within-family near ties. Choose each marginal error small relative to \(p_*\). A positive sign then gives one point inside \((a,a+h)\), while a negative sign gives none.

## A question answerable from the powers

Let \(D=\lfloor(d-3)/2\rfloor\). Ask if the following expression takes a positive value over real polynomials of degree at most \(D\):
\[
               \sum_j Z_j^2 (Z_j-a)(a+h-Z_j) P(Z_j)^2 .                       \tag{1}
\]
Expanding gives a quadratic form using exactly the supplied powers or a subset, since \(2D+4\le d+1\). It cannot be positive in the empty interval case. For the other sign take all competitors \(y\ne z\) above a cutoff \(\tau<v/2\) and let their number be \(r\). We will use
\[
                 P(x)=x^{D-r}\prod_{y>\tau,\ y\ne z}(1-x/y).
\]
This polynomial witnesses the sign of a form. The witness itself is never supplied to the reader.

## Many competitors and their combined effect

The [expected size count](../../MANY-VISITS-20261215-001/information/size-entropy.md), passed to limiting sizes as in the earlier comparison, gives \(\mathbb E\#\{Z_j>t\}\le C (b+2)t^{-1/\alpha}\). Use a deterministic threshold each time. Moreover, except at arbitrarily small marginal cost,
\[
             Y_2\le C,\qquad
             \sum_{y\ne z}\log^-\!|1-z/y|\le C b .                            \tag{2}
\]
Here \(\log^-x=\max(0,-\log x)\). The first assertion follows from finiteness of \(Y_2\). For the second only \(y>v/2\) can contribute. Retain the first \(C_1b\) values of other families except on a small event by the count bound. Order them after taking out the common multiplier \(((b+2)/T)^\alpha\) of the gamma allocation, where \(T\) is the gamma total. Condition on those other values and on the local growth of the target. Without that multiplier \(z=U G^\alpha\) in the ratio, where \(U\) is the target family's own largest local limit and \(G\) has shape \(3/2\), independent of those data. Restrict \(U,G\) to fixed compact subintervals of \((0,\infty)\) at small marginal cost. Each retained competitor gives bounded expected loss on this event: \(U G^\alpha\) has bounded density there, and the integral of the logarithmic singularity is uniformly bounded over competing values in a compact range. Outside that range the integrand is bounded. No conditioning on a flag or on the gamma total enters this estimate. Apply Markov's inequality. Ratios to members of the target family have a fixed local law. Their negative-log sum is finite almost surely since the leader is unique and only finitely many values reach half its size. Take a fixed upper quantile. This proves (2).

Use \(P(x)=(x/v)^L\prod(1-x/y)\), the same witness rescaled, where \(L=D-r\). At a positive sign the target contributes at least \(c w h\exp(-C b)\). All other terms above \(\tau\) vanish. Below or at \(\tau\) the root factors have absolute values at most one. The entire adverse contribution costs at most
\[
                 C(b+2)^{2\alpha}(\tau/v)^{2L}.                               \tag{3}
\]

## How few powers suffice

One bound covers both ranges. Cap \(d\) at \(\lfloor n^\theta\rfloor\) if larger. Fix \(\gamma>1/2\) and use
\[
                 b=\left\lfloor c_1 d\exp(-\gamma\log n/d)\right\rfloor
\]
whenever this tends to infinity. Choose \(\delta>0\) small enough that \((1-3\delta)\gamma>1/2\). Set \(\tau=C_2((b+2)/d)^\alpha\). By the count bound choose \(C_2\) large so that \(r\le\delta d\) with the required marginal confidence. Set \(c_1\) small last. Then \(b\le\kappa n^\theta,\ \tau<v/2\) and \(2L\ge(1-3\delta)d\) for large \(n\). Also
\[
  2L\log (v/\tau)
  \ \ge\ (1-3\delta)\alpha\gamma\log n+C_3 d
\]
where \(C_3\) can be made as large as desired by decreasing \(c_1\). In contrast \(\log(1/(wh))\le(\alpha/2)\log n+O(\log(b+2))\). Thus (3) costs less than half the signal for large \(n\), including the loss in (2). This comparison is why (1) prices the **sign** between a midpoint and a farther endpoint. Requiring error smaller than a squared gap would lose a factor of two in the logarithmic threshold.

For \(d=\lceil\log n/\log\log n\rceil\) choose \(1/2<\gamma<1-\beta\). The resulting \(b\) exceeds \((\log n)^\beta\) for large \(n\). In fact for \(d=\lceil c_4\log n/\log\log n\rceil\) every fixed \(c_4>1/2\) works with any \(0<\beta<1-1/(2c_4)\). At \(d\) at least order \(\log n\), \(b\) is at least a constant times the capped \(d\).

## Accuracy and what the reader receives

Maximize (1) over coefficient vectors with sum of absolute values at most one. The witness above has coefficient norm at most
\[
        \max(1,v^{-L})(1+1/\tau)^r
                \le\exp(C d\log(d+1)).
\]
After normalizing, the positive maximum is at least \(\rho=\exp(-C'(d\log(d+1)+\log n))\) for suitable constants. An empty test has maximum zero. Each absolute error \(\epsilon\) in the **unscaled** moments perturbs this maximum by at most \(C\epsilon(b+2)^{\alpha(d+1)}\), since the interval endpoints are bounded and \(\|P^2\|_1\le1\) in coefficients. Use enough fractional bits to put this below \(\rho/4\) and decide at \(\rho/2\). On the retained event \(Y_p\le Y_2^{p/2}\le C^{p/2}\), so \(O(d)\) integer bits suffice as well. The test is a mathematical function of the readings and disclosed midpoint. This proof does not bound the work of a numerical implementation.

All marginal errors, including overflow and the competing sizes, can be fixed to sum to less than \(p_*/16\) at each index. Together with the error of the limiting signal this leaves conditional error below \(1/8\) given that the index is flagged, averaged over the classes. There are \(\lfloor eb\rfloor\) indices and no need for simultaneous success. By conditional subadditivity the expected entropy decrease for the fair signs is at least
\[
               p_*\lfloor eb\rfloor[1-h_2(1/8)]
\]
where \(h_2\) is binary entropy. The signs and the disclosure \(D'\) are functions of the ranked past. The law of the anonymous future list \(Y\), rounded or exact, depends on this past only through \(S_n\). Hence
\[
 I(S_n;Y\mid B_n)=I(\mathcal F_n;Y\mid B_n)
 \ \ge\ I(\mathrm{signs};Y\mid B_n,D').
\]
This is where it matters that the observation is the same in every comparison. Both the disclosure and the chosen measurement intervals are absent from the list of numbers itself. The proof allows giving earlier alternatives separately to interpret the list. It proves a lower bound on information rather than a procedure to name the past payers from the numbers. The list can be read from any infinite suffix by the [suffix recovery result](../../COUNT-DOUBLES-20261215-001/remote/tail.md). Earlier names eventually all pay under this drawing. Their effects can remain statistically distinguishable without requiring that any one changed cause have an endless line of successors.
