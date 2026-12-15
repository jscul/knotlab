# The large losses in the limiting forecast

[Plan](../plan/limit.md#large-parts-and-large-losses) · [Limit for the whole acting part](limit.md) · [Actual frequencies](frequency.md)

Let \(S\) be the size of the next acting part under the limiting distribution \(\pi\) of a uniformly eligible first name. Let \(B\) be the number of old survivors that lose any meeting at that payment. Use
\[
  \lambda=4\alpha,\qquad p=4/\lambda=1/\alpha,\qquad
  \alpha=0.87382233467\ldots
\]
from the [size estimate](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size). Let \(\tau\) be the limiting fraction of names in ordinary triples on a continuing largest-child succession. Put \(b_*=1-(1-\tau)^2\). There is a constant \(K\) strictly between zero and infinity such that
\[
 \Pr_\pi(S>x)\sim K x^{1-p},\qquad
 \Pr_\pi(B>x)\sim b_* K x^{1-p}.
\]
These limits take the rank to infinity first, then x to infinity. The exponent \(p-1\) is about 0.1444. There is no finite mean for either variable in the limiting distribution. At any particular finite rank the variables are bounded.

## What a division gives up

On every payment select a largest child, using an independent uniform choice in ties. This only groups the observations. Let \(\nu\) be the mean **counting** measure of all other children at one payment with incoming part law \(\pi\) and the specified uniform draw inside the part. Children are recorded with their entire actual part type. We first prove
\[
                         \int |D|^p\,\nu(dD)<\infty .
\]

Use [the weight V and the one-service estimates](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together) from the actual seed. No tracking marks are needed at stationarity. In a part of size s the inequalities are \(s/10\le V\le s/4\). Apart from at most two newly separated pairs, the sum of the child weights is \(V+D\) with bounded D and
\(s\mathbb E[D\mid\text{current part and tracking}]\le\lambda V+C\).
Here D in this estimate denotes an increment. The exceptional pairs have bounded weights. No lower bound on the mean increment is used.

For \(R\ge2\) let \(f_R(v)=v^p\) through R, continued linearly by its tangent there. It is convex, increasing, zero at zero, hence superadditive. Its derivative is uniformly Hölder of exponent \(p-1\), by the same property of \(p v^{p-1}\) followed by truncation. Thus a bounded increment has Taylor error bounded independently of R. Pool the nonexceptional children. In time at rate s, the conditional drift of their summed f minus its old value, including the exceptional pairs separately, and subtracting \(4 f_R(V)\) for exponential normalization, is at most
\[
   \lambda V f'_R(V)-4 f_R(V)+C_1s
     = -4(p-1) R^{p-1}(V-R)_+ + C_1s .
\]
The error \(C f'_R(V)\) is bounded by a constant times s.

For \(s\le R\) we have pooled weight at most \((s+4)/4\le R\). Keep the saving from convexity: for \(a\ge b\), \((a+b)^p-a^p-b^p\ge(2^p-2)b^p\). Pool the largest nonexceptional weight first, then each of the others. The sum of size powers excluding a **largest size** is at most the sum excluding this largest weight. The latter is at most \(10^p\) times the nonleading weight powers plus the bounded cost of the two pairs. If there is no nonexceptional child, the same bound with that cost suffices. Hence, for constants independent of R, the normalized drift estimate above can be strengthened by **subtracting**
\[
        c s\,{\bf1}_{s\le R}\;\mathbb E\left[
           \sum_{\text{other children }D}|D|^p
             \ \middle|\ \text{part}\right]
\]
after increasing \(C_1\). The expectation is intrinsic to the incoming type even though the weight used to bound it can depend on a tracking convention.

Sum over parts, multiply by \(e^{-4t}\), integrate to time T and divide by \(8T\). The initial contribution is bounded by a constant over T. The terminal weight sum is nonnegative. The error term is bounded since the mean total size is \(8 e^{4t}\). Each finite-interval calculation is integrable by the second moment of total size. For fixed R the function in the last conditional expectation restricted to \(s\le R\) is bounded. The [mean distributions](limit.md#a-common-contribution-from-every-part) converge to \(\pi\), so the time averages do too. Let T tend to infinity, then R to infinity. This proves the moment assertion with no assumed moments of \(\pi\).

## Counting the age of each part

Let \(L_D(t)\) be the size obtained by always following a largest child from D for t units of time. Use the previously proved [growth of each such succession](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md#follow-one-current-part-and-control-all-later-ones) with the [largest-child proof](../../RENEW-CAUSES-20261213-001/escape/proof.md) and the rank clock. Then for each reachable type
\[
       e^{-\lambda t}L_D(t)\longrightarrow U_D,\qquad
       0<U_D<\infty \quad\text{almost surely}.
\]
One may condition on a reached part at a finite cut and restart its clocks locally. The local population has a positive finite limit after scaling by \(e^{-4t}\). The same largest-child arguments apply after conditioning on the independent tie rules, since each is fixed before future births.

Write \(H_D=\sup_{t\ge0}e^{-\lambda t} L_D(t)\). We have \(\mathbb E_D H_D^p\le C |D|^p\) uniformly. Indeed start a family with that part and assign initially untracked weight to all its names. The [sum of squares estimate](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together) applies to an arbitrary entrance by keeping its entire older predicate. With F the sum of squared weights, its rate of increase in expectation given the present is at most \(2\lambda F+C Z\), where Z is the total family size. Hence
\(e^{-2\lambda t}(F+C Z/(2\lambda-4))\)
is a nonnegative supermartingale, starting at most \(C'|D|^2\). Stopping at a first crossing gives \(\Pr(H_D>h)\le\min(1,C''|D|^2/h^2)\), since size is at most ten times weight. Integrate using \(p<2\).

For a bounded nonnegative test f, stationarity and the use of one largest child give
\[
 \pi f=\int_0^\infty e^{-4t}\int \mathbb E_D[L_D(t) f(C_D(t))]\,\nu(dD)\,dt,
\]
where \(C_D(t)\) is the part being followed. To see it start a single family at time zero integrated against the finite measure \(\pi(dx)/|x|\). At each time u the normalized expected mass is exactly \(\pi\). The mean birth count of nonlargest children of given types in \(du\) is therefore \(e^{4u}\nu(dD)du\), because a part of size s pays at rate s. Every part at T continues exactly one of these starts along largest children, or continues the original start. Divide its weight by \(e^{4T}\), use \(t=T-u\), and sum. The original start has vanishing contribution for each x by the maximal bound and \(\lambda<4\). Its normalized contribution divided by \(|x|\) is bounded by \(\|f\|_\infty\) in mean by counting the entire family. Dominated convergence over \(\pi\) and monotone convergence of the age integral give the identity.

Take \(f={\bf1}_{s>x}\) and substitute \(z=xe^{-\lambda t}\). With \(U_D(t)=e^{-\lambda t}L_D(t)\) this gives
\[
 x^{p-1}\pi(S>x)=
 {1\over\lambda}\int\nu(dD)\int_0^x z^{p-2}
   \mathbb E_D\!\left[ U_D(t){\bf1}_{U_D(t)>z}\right]\,dz .
\]
For almost every path and z the integrand converges, since the possible exceptional value \(z=U_D\) is a single point. The pathwise majorant \(z^{p-2}H_D{\bf1}_{z<H_D}\) integrates to \(H_D^p/(p-1)\). Both moment estimates above apply. Hence
\[
                  K={1\over4-\lambda}\int\mathbb E_D U_D^p\,\nu(dD).
\]
There are divisions with positive probability. For example the common comparison J has positive limiting frequency. So the coefficient is positive.

## The loss and the weighting

At any payment in a part of size s, either no old meeting disappears or **each of the \(s-2\) old survivors** loses some meeting. If the survivors are in more than one part, every one loses every former partner now in another part. They originally all met. Write \(b(C)\) for the conditional chance of any loss in that part. Along a largest-child succession it tends almost surely to \(b_*\).

Indeed the [ordinary proportions](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size) and the [eventual tracking](../../ESCAPING-CAUSES-20261214-001/gap/proof.md) leave negligible probability of using an untracked name or drawing twice from one group. Two different ordinary groups shorten by one each and the new six mixes, with the same total-parity connection to the exterior up to its prescribed shift. Using a triple puts aside its last two as an independent pair. A draw on two triples counts too. With neither a triple all old meetings remain. A mixed group of at least three can accommodate one flip with the other letters held mixed. There are spare groups to fit the parity needed by any old exterior witness. The exterior predicate is unchanged at the corresponding total, so exterior flips and old meetings with that exterior remain available. Thus the limit of the event that at least one payer comes from a triple is \(1-(1-\tau)^2\). The event with **just one** separated pair used in the [two-payment prediction](../../ONE-COMMON-LOSS-20261214-001/renewal/odds.md) has a different multiplier.

In the age integral take \(f(C)=b(C){\bf1}_{|C|>x+2}\). The same domination proves the asserted second tail. For a part selected uniformly **among parts** rather than by its first name, the limiting size law is instead weighted by \(1/S\) and normalized by \(\pi(1/S)\). Integrating the tail yields the asymptotic \(\frac{p-1}{p}\frac K{\pi(1/S)}x^{-p}\). This last reweighting changes the observation only.
