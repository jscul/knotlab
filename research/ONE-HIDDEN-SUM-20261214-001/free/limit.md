# The whole next-birth distribution settles

[Question](../plan/limit.md) · [Law](../context.md) · [Source of the independent sixes](../../WHICH-SEPARATION-20261214-001/free/supply.md)

At global rank n take every current permission part. Give its **complete missing relation up to renaming** mass equal to its number of available names divided by \(8+4n\), adding masses of repeats. This random probability distribution \(\mu_n\) gives the type containing the **next first payer**. The selection within the chosen part is uniform.

**Theorem.** Almost surely \(\mu_n\) converges in total variation to one nonrandom probability distribution \(\pi\). Each part type reachable after the first payment has strictly positive limiting mass. The same conclusion about convergence holds after a further random choice of the paying pair, or after specifying any fixed test of that part and its **entire actual future family**. The test can ask for an infinite future. Its probability under that local law is a mathematical number and need not be computable.

Consequently the [distribution of how many old survivors lose meetings next](../../WHICH-SEPARATION-20261214-001/free/count.md) tends to a fixed list almost surely in total variation. The cost of predicting it to accuracy improving with growth can still diverge. We make no claim of a simple way of calculating the limiting list.

## A common contribution from every part

Start with one part of type x and size v. In auxiliary time define
\[
 (P_t f)(x)={e^{-4t}\over v}\mathbb E_x
   \sum_{C\text{ present at }t}|C| f(C).
\]
Here f is any bounded function of a whole part type and the sum counts all parts of this family. The total size Z rises by four at rate Z. Its first two moments are
\[
 \mathbb E Z_t=v e^{4t},\qquad
 \mathbb E Z_t^2=e^{8t}(v^2+4v(1-e^{-4t})).
\]
So \(P_t\) has probability rows, and independent development of the remaining families gives \(P_tP_u=P_{t+u}\). This averaging does not assert independence of descendants of the same part before it divides.

The [fixed-time supply proof](../../WHICH-SEPARATION-20261214-001/free/supply.md#counting-without-independence-between-attempts) gives c positive, independent of x, such that at a fixed time b there are at least cv untouched independent mixed even sixes **in expectation** from x. This is the estimate before applying concentration across different initial families. It applies to arbitrary finite reachable starting parts. Therefore \(P_b(x,\{E_6\})\ge 6ce^{-4b}=\epsilon>0\). Remove this common mass from every row. The rest, divided by \(1-\epsilon\), has probability rows, so two input distributions get at least a factor \(1-\epsilon\) closer in total variation at each step of b. Successive differences now sum geometrically. The rows converge uniformly to the same probability \(\pi\), the unique fixed distribution. Commutation gives \(\pi P_t=\pi\) for every t and convergence from all x at rate \(O(e^{-\gamma t})\) for some \(\gamma>0\).

The six \(E_6\) has positive mass and can produce the part immediately after the first seed payment. At the seed this is a pair of mixed sixes with odd total. Indeed the six old survivors have to mix when the fresh six is odd and already mix by parity when it is even. From \(E_6\) pay an old double, giving a mixed four and a mixed six at odd total. Cross these groups twice. Put aside the two old survivors of the four, now an opposite pair. This leaves a mixed four and two mixed sixes with even total. Within that four double two disjoint pairs and then cross the receipts. Their two parities cannot both be odd and their simultaneous toggle must also be allowed. Thus the old four has odd parity and the two retained sixes have exactly the required odd total and no further restriction. [Physical double argument](../../ONE-COMMON-LOSS-20261214-001/reverse/proof.md). Each finite legal list has positive probability in any fixed positive time with no further family work. By stationarity every type reachable after the first birth has positive mass. Conversely starting from \(E_6\) all resulting parts are reachable from the original seed, since the six itself occurs there. This gives the support, allowing any overlap with the original seed type.

## From a mean to one unrestricted history

Write \(Z_t\) for the whole population and \(m(t)\) for the number of births. The successive independent holding times at ranks i have means \(1/(8+4i)\) and summable variances. Their centered sum converges almost surely, for instance by the square maximal inequality on successive tails. Thus
\(e^{-4t}Z_t\to W\in(0,\infty)\)
almost surely. This follows first at birth times by summing the means and then throughout, since the successive holding times go to zero.

At time u let the actual sizes be \(v_i\). The [square bound](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together), conditioned on rank (independent of the ranked choices), gives
\[
 \mathbb E\sum_i v_i^2=O\big(\mathbb E Z_u^{2\alpha}\big)
 =O(e^{8\alpha u}),\qquad \alpha=0.87382233467\ldots<1 .
\]
The last bound uses the second moment. For a bounded test f, \(|f|\le1\), condition at \(u=t/2\) and sum the contributions at t of those independent remaining families. With the normalization \(e^{-4t}\), the expected conditional variance is at most
\(e^{-8u}\mathbb E\sum_i(v_i^2+4v_i)=O(e^{-8(1-\alpha)u})\).
The conditional mean differs from \(e^{-4u}Z_u\,\pi f\) by \(O(e^{-\gamma(t-u)}e^{-4u}Z_u)\). Along any fixed equally spaced grid the variance errors are summable. The normalized sum therefore tends almost surely to \(W\pi f\). This holds for every individual type and all rational mesh grids simultaneously.

For passage between grid points, use the following direct bound on current masses. In a mesh interval of length a, a part of a fixed size s has probability \(1-e^{-sa}\) of receiving a service. At the left endpoint count the parts of this particular type which survive unserved to the right endpoint. Their indicators are conditionally independent and their scaled sum differs from its conditional mean by a quantity tending to zero along that grid. Indeed the unscaled count variance is at most \(Z_t\), whose mean is \(8e^{4t}\). Thus for every intervening time the lower limit of this type's share is at least \(e^{-(s+4)a}\pi(x)\). Send a down to zero along reciprocal integers. Since the countable limiting masses sum to one, the lower bounds imply convergence of every share, then convergence in total variation by keeping finitely many types of mass arbitrarily near one. In particular this holds along all actual birth ranks.

Applying a fixed probability rule to a distribution cannot increase its total variation error. This gives the claim for all the stated observations, including conditional chances of future family events. Other parts continue to compete in actual global time. An observation at a specified number of **whole-system** births that depends on further exterior choices is not automatically such a family test.
