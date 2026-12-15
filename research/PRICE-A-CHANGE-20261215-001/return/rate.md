# The exact growth rate and a test that allows already used returns

[Design](../plan/main.md) · [Why one kind suffices](../../CHANGE-THE-LOSS-20261215-001/visits/certificate.md) · [Growth from a successful restart](../../MANY-VISITS-20261215-001/visits/growth.md)

Work from the whole fourteen-name loss \(J\) as sole source, with a fresh comparison at each link on the later watch, after all six outputs have paid. All intermediate kinds are allowed. Include every legal draw under uniform eligible first name then uniform legal partner. Count the **entire family** of the original payment, including work in separated descendants. The family has \(18+4n\) available names after \(n\) further payments. At any reached copy its family has eighteen at birth, even when the rest of the original family is much larger.

Let \(F_n\) count reached payments of this exact kind with all resulting parts still unused after \(n\) further payments. Let \(R_n\) count the distinct reached payments of that kind so far, **including those since used**. Count the starting payment itself in both at zero. Let \(m_n=\mathbb E F_n,\ r_n=\mathbb E R_n\); \(m_0=r_0=1\). Put \(a=18/4\) and
\[
 u_n(q)=\prod_{i=0}^{n-1}\left(1+\frac q{a+i}\right),\qquad
 B_n(q)=u_n(q)+\sum_{i<n}\frac{a}{a+i}u_i(q)
       =\begin{cases}
 1+\sum_{i<n}a/(a+i)& q=0,\\
 u_n(q)+(a/q)(u_n(q)-1)& q>0 .
 \end{cases}
\]
For any \(0\le q<1\) the following tests are equivalent.

* At some fixed \(n\ge1\), \(m_n>u_n(q)\).
* At some fixed \(n\ge1\), \(r_n>B_n(q)\).
* The eventual power of the mean total count is strictly larger than \(q\), in the precise sense below.

At \(q=0\) either finite test is equivalent to **positive probability of survival**. Thus a calculation need not keep track of unused copies to certify survival. It must pay the logarithmic allowance for spent copies. No earlier copies may start separate trials merely by being counted in \(R_n\).

## The exact bill, including simultaneous replacement

Each unused payment is spent at the next draw with probability \(18/(18+4n)\), conditional on the observed history. The next draw may itself be a reached copy. Linearity, without any independence assumption between these two changes, gives
\[
                     r_n=m_n+\sum_{i<n}\frac{a}{a+i}m_i.                  \tag{1}
\]
Consequently a crossing of the second threshold requires a crossing of the first at or before that rank. In particular extinction would force \(r_n\le B_n(0)\) **at every rank**, by the [fixed-kind criterion](../../CHANGE-THE-LOSS-20261215-001/visits/certificate.md). That criterion supplies a strict crossing of the first threshold at zero power whenever survival has positive probability. It does not assert a crossing at any specific positive power.

## What one strict crossing buys

Suppose \(m_j>u_j(q)\) for some \(j\ge1\). In the independent clocks the elapsed time \(D\) for these \(j\) payments is independent of all ranked choices. It is a sum of exponentials with rates \(18+4i,\ 0\le i<j\). Thus
\[
              m_j\mathbb E e^{-4pD}=m_j/u_j(p).
\]
There is a unique \(\rho>q\) making this ratio one. In fact \(\rho\le1\), since unused copies occupy disjoint families and \(m_j\le(18+4j)/18=u_j(1)\). Run this same \(j\)-payment rule in each accepted fresh family. Keep only its unused reached \(J\)'s, comparing with the source at the start of this application. All links are legal in the original family, even when there is activity outside. Each new source is tested against its own same-part rival, for which external work remains independent. This gives an observable rule with no influence on the draws.

For \(l\) repetitions let \(S_l\) be a sum of \(l\) independent copies of \(D\) with the tilted law \(m_j e^{-4\rho t}\Pr(D\in dt)\). This is a probability law of finite positive mean \(\mu\) and finite variance. The expected number accepted in generation \(l\) at elapsed times in a fixed interval \(I\) is
\[
                     \mathbb E [e^{4\rho S_l}{\bf1}_{S_l\in I}].
\]
Indeed only the individual first moments are used at the end of each application. Siblings may have exactly the same arrival time. The identity follows by induction using the conditional expectations starting in each accepted family. Each finite number of repetitions requires finitely many tests, since the offspring at a fixed rank are bounded.

Choose any \(q<p<\rho\). Take \(0<\delta<1\) so small that \(4\rho(1-\delta)-18\delta>4p\). For a large deterministic \(T\), take \(l=\lfloor (1-\delta/2)T/\mu\rfloor\). The probability that \(S_l\) is in \([(1-\delta)T,T]\) tends to one by the variance bound. Keep these generation-\(l\) copies only if still unused at time \(T\). Waiting until then costs at worst \(e^{-18\delta T}\) for each copy separately. The mean available count therefore exceeds \(e^{4pT}\) for some fixed \(T,l\). This assertion uses a lower bound by a subset and includes all discarded draws in the probability space.

Restart at successive multiples of \(T\) in every retained family. At each boundary the offspring are independent bounded counts with one common law by the independent clocks, including the no-use observation. Stop looking at uncaptured families for this lower bound, without making any change in the ranked process. For any \(h\) strictly between \(e^{4pT}\) and the mean there is a positive probability of maintaining at least a constant times \(h^d\) families at every sufficiently large boundary \(dT\). To see this, at least two offspring are possible. Reach an arbitrarily large finite number by several generations of these successes. With \(k\) parents, variance gives failure probability \(O(1/k)\) for the next count to reach \(hk\). The sum along the requested growth can be made less than one. Moreover at least a fixed positive fraction can be required to stay unused throughout each next interval and to have an infinite line from their own payment. At any boundary the probability per fresh family is \(e^{-18T}\) times the positive survival probability supplied by the original rank test. A variance bound gives the same summable error along the requested growth. This last assertion is a union bound at each fixed boundary, conditioning **only** on the present population there. It does not condition on later survival or demand that a retained family also reproduce in an interval in which it remains unused.

At rank \(n\) the auxiliary elapsed time equals \((\log n)/4+O_\omega(1)\) almost surely by summing the independent waits and their summable variances. Hence with positive probability, at every sufficiently late family rank there are at least \(n^p\) simultaneously unused reached copies which themselves have infinite continuations. These are properties of the ranked history. They do not require observing the clocks.

On survival the conclusion holds almost surely. Indeed the [recurrence theorem](../../CHANGE-THE-LOSS-20261215-001/visits/returns.md) gives arbitrarily late reached \(J\)'s. At any such payment, the chance of the stronger \(h\)-growth event just obtained in that family is bounded below by the same positive constant. Shifting the elapsed origin by a finite amount does not change the resulting lower bound \(n^p\) at all sufficiently late **original-family** ranks, since \(\log h>4pT\). Thus on the complementary event the conditional probability would tend to zero while staying bounded below along these observed births. Conditional probability convergence excludes that case. This proves a lower rate without choosing a surviving line in advance.

## The rate, with both directions

Put
\[
 \gamma=\sup\big(\{0\}\cup\{p\in[0,1]: m_j>u_j(p)\text{ for some }j\ge1\}\big).
\]
At \(\gamma\) there is no strict crossing, by continuity at each finite rank and the bound at one. Thus \(m_n\le u_n(\gamma)\) and \(r_n\le B_n(\gamma)\) for every \(n\). Since \(\log u_n(p)=p\log n+O_p(1)\), these are power bounds, except for the logarithmic allowance on \(r_n\) at zero. The preceding lower bound at every smaller positive power, on an event of fixed positive probability, gives
\[
 \lim_{n\to\infty}\frac{\log r_n}{\log n}
  =\lim_{n\to\infty}\frac{\log(1+m_n)}{\log n}=\gamma .
\]
It also gives a crossing of \(B_n(q)\) at every sufficiently large \(n\) when \(q<\gamma\). The reverse direction follows from (1). Almost surely \(\limsup \log R_n/\log n\le\gamma\) by Markov's inequality at powers of two and monotonicity in between. Thus on survival, almost surely the logarithmic rates of both the total and the simultaneously fresh continuing count are **exactly** \(\gamma\). Use countably many lower powers. Extinction gives a finite total almost surely, as each payment has finitely many replacements expiring at the first use of a stolen original, each of rate two.

This sharpens the earlier simultaneous growth requirement by specifying the kind, the full-spending criterion and the rate forced by the best finite test. It also replaces unused counts by additive counts with an explicit charge. The zero-power case leaves open the possibility of large finite totals on extinction. The estimates are for every intervening kind and every path reaching the same payment, counted once. They do not decide which side holds for this law.
