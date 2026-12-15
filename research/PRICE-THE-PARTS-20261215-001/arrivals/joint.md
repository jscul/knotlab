# One anonymous yes or no can depend jointly on every chosen change

**Claim.** The same event, measurable from payments starting arbitrarily late and with no earlier names supplied, can distinguish all the settings of each of the [finite lists of distinct contributions](../plan/influence.md) constructed in this study by **probability**. Its probability has a nonzero mixed difference at every order on each such list. In particular, even contributions from completely separate parts need not act additively on one future question. A single realized answer has at most one bit. The probability differences need no new preference in growth, but we choose what question to ask.

Here are precise sufficient conditions and the proof. They are useful because a sum of individual changes alone would have zero second and higher mixed differences.

## Independent parts and one common measurement

At a finite cut let the total size be \(N\). In each of \(k\) separate families compare two real alternatives left by changing one earlier legal payment. Work through the cut is common after each change. Assume the family total sizes \(s_i\) agree across settings and the alternatives can be made simultaneously, with all remaining families unchanged. Include all the earlier family outputs still present, or separate off common ones. For a binary setting \(x\) let
\[
       Y=\sum_j\Lambda_j^2
\]
be the sum of squared limiting sizes in the ordinary whole-history units. It is finite and [measurable in every anonymous suffix](../../COUNT-DOUBLES-20261215-001/remote/tail.md). Use [the allocation of services](../../ONE-COMMON-LOSS-20261214-001/unmarked/free.md) at this cut. Conditional on the setting, the law of \(Y\) is that of
\[
                 \sum_i (G_i/T)^{p} Y_i,\qquad
 p=2\alpha>1,\qquad T=\sum_i G_i .
\]
Here include the unchanged families too. The \(G_i\) are independent unit-scale gammas of shapes \(s_i/4\), the \(Y_i\) have the independent local laws of the same sum in their own rank units, and these two collections are independent. The local sums are strictly positive with finite expectation. The total \(T\) has shape \(N/4\) and is independent of the normalized shares, hence also of \(Y\). Indeed changing variables from the gamma values to the sum and the proportions factors the density into a function proportional to \(t^{N/4-1}e^{-t}\) and a function of the proportions. This representation keeps the probability of every competitor.

Assume each varying family changes \(E Y_i\). Write \(b_i=E[G_i^p] (E_1Y_i-E_0Y_i)\). Then the means of \(Y\) differ exactly by the corresponding sums of the \(b_i\), divided by \(E[T^p]\). Thus a common mean distinguishes two settings whenever those sums differ. A zero difference here would not prove equality in law.

## A test for joint dependence

For a real function \(g\) of binary settings and a nonempty set \(A\) of coordinates, fix all coordinates off \(A\) and take
\[
 \Delta_A g=\sum_{z\in\{0,1\}^A}(-1)^{|A|-\sum z_i}g(x_{-A},z).
\]
If \(g\) is a sum of terms each omitting at least one coordinate of \(A\), this difference vanishes by cancellation. For \(t>0\), consider the bounded function
\[
 f_t(y)=\frac1{\Gamma(N/4)}
             \int_0^\infty e^{-t u^p y}u^{N/4-1}e^{-u}\,du .
\]
This is a deterministic test of a number. There is no extra draw in growth. By independence,
\[
 E_x f_t(Y)=\prod_i \phi_{i,x_i}(t),
 \qquad \phi_{i,a}(t)=E_a e^{-tG_i^pY_i}.
\]
Each factor is strictly positive. The difference of the two factors at \(i\) is \(-t b_i+o(t)\) as \(t\) decreases to zero. This follows by domination by the integrable first moment. Consequently
\[
 \Delta_A E_x f_t(Y)=
       \prod_{i\in A}(\phi_{i,1}(t)-\phi_{i,0}(t))
       \prod_{i\notin A}\phi_{i,x_i}(t)
\]
is nonzero for every sufficiently small \(t>0\). The mixed difference of the **probability measures** of \(Y\) is therefore a nonzero finite signed measure. Likewise the difference of laws for every pair of settings with unequal means is nonzero. No assumption about independence of the globally normalized parts was needed. The proof with \(f_t\) permits a different \(N\) or \(t\) in each comparison. Next we remove even this variation in the question.

## A single event for all finite comparisons

Under every finite opening used here the distribution of \(Y\) has no atoms. At a cut with at least two families, fix their local \(Y_i\), all shares except two, and the total share of the remaining two. The fraction \(u\) of that total going to the first has a continuous beta density. Up to positive scaling and an additive constant the sum is \(a u^p+b(1-u)^p\) with \(a,b>0\). Strict convexity gives at most two values of \(u\) for any proposed answer. Every tested cut has multiple separate parts. One may also wait to the first such cut, which is finite almost surely by [free supply](../../WHICH-SEPARATION-20261214-001/free/supply.md), and mix over its countably many histories.

There are only countably many finite histories, settings and compared subsets. List all the nonzero signed measures just proved, over **all** such finite comparisons, as \(\nu_j\). Take a probability \(\mu\) mixing the individual laws with strictly positive summable weights. It is atomless, and each \(|\nu_j|\le C_j\mu\) for a finite \(C_j\), by its finite sum formula.

Construct a Borel set \(D\) as follows. Start with any Borel set. At stage \(j\), if the current set has zero \(\nu_j\)-value, change it by a set of arbitrarily small \(\mu\)-measure to make that value nonzero. Indeed some measurable set has nonzero signed mass. Its intersection with the current set or its complement has nonzero mass. Subdivide that intersection using intervals of arbitrarily small \(\mu\)-mass, then remove or add a piece of nonzero mass. For earlier indices \(i<j\), require each change at stage \(j\) to have \(\mu\)-measure less than \(2^{-(j-i+1)}|\nu_i(D_i)|/C_i\), where \(D_i\) was the set after stage \(i\). Also require less than \(2^{-j}\). All these finite requirements are possible. Membership changes finitely often almost surely. Take the eventual-membership set, for example the lower limit of the sets. The total later change in each tested signed value is at most half its absolute value at its own stage. Hence \(\nu_i(D)\ne0\) for every \(i\).

The event is **\(Y\in D\)**. It is one question common to every cut and every rank, chosen from the law before observing an actual path. For each finite comparison all its strict distinctions also hold for some finite union of intervals to sufficiently fine accuracy, since a finite list of finite Borel measures on the line can be approximated simultaneously by first approximating their sum. For instance the class of sets approximable in symmetric difference by finite unions with rational endpoints contains these intervals and is closed under complements and countable unions by finite measure and truncation. This gives a finite description for any finite list, with no uniform resolution asserted. The construction of one Borel event for the entire program of comparisons provides no effective reading time.

## What the effect means

This is a property of the future **distribution**. The ingredients are the independent local responses and a common nonlinear question of the resulting sizes. The very same mixed difference can occur in a product of independent processes with no further interaction. In particular no payer in one of the permanently separate parts can meet a payer in another. Nonadditivity of the observation cannot itself be evidence of a new binding or of another necessary loss on a causal line. The two-payment event tested separately avoids the need to choose this Borel set, but a change in its leading coefficient alone lacks the mixed-difference conclusion.
