# Different times for the different families

**Question.** If an observer is allowed to identify the useful copies as they arise, is an estimate made at just one later birth too restrictive? It can miss many individual successes. The sign test over **all** fixed horizons is unchanged.

Use the [physical test](../instrument.md). Start just after one specified loss of type $X$ with $v$ names in its whole family. A copy is a strictly later loss of that same type, reached by an actual path from this start. Count every physical birth once. An observer may accept a copy any time **before any of its daughters have worked**, using the history observed so far. After accepting a copy, do not accept a second one within its family. Keep every actual payment there, including when testing another omission. Acceptance observes, and never reserves a draw. One unit is earned per acceptance.

The following conditions on **this type** are equivalent.

1. Some fixed family rank gives a mean above one for unused copies.
2. An observer as above can earn more than one in expectation, even allowing arbitrary waits.
3. In some interval $(j,2j]$ of family services, skipping all earlier payments and accepting the first copy **at birth** on each as yet unclaimed ancestry earns more than one in expectation. In fact its mean is unbounded as $j$ increases.

The [finite survival test](finite.md) requires this for some type reachable from the opening. An opening could enable a different type to repeat while failing to repeat itself.

## Taking them at separate times

Suppose an observer has mean above one. Truncate at a finite family rank and at a finite auxiliary time, with an acceptance cap, keeping a mean strictly above one. These truncations are possible by monotone convergence. Each accepted family is fresh at its own acceptance. The trial can be repeated from any such family. Observations outside a fresh root may be simulated if desired as independent randomness. The exterior before that root never affects a physical omission of the root or its later descendants. Actual work **inside** it, even within already accepted daughters, is always retained when observing this trial.

Choose $\beta>0$ so small that the expected sum $b$ of discounts $e^{-\beta t}$ at acceptance, measured from the start of this trial, still exceeds one. Repeat recursively upon each acceptance. At any individual acceptance the future law in its whole family is fresh. Other decisions by its parent observer may use that very future. Conditional expectation at this individual time is enough. The expected sum of discounts from the original root at generation $k$ is $b^k$ by induction and additivity. Different acceptances in a generation select physically separate families. Successive generations use strictly later copies. We did not condition a child on the identity or total number of its later siblings.

Discount at actual birth is at least as large. The expected sum over **all** reached $X$ births is therefore infinite. By [unused residence](rate.md#the-mean) the unused-copy rate is at least $\beta$. This yields the first condition. Conversely one may accept the whole set seen at any fixed rank. This argument applies to choices using the past. It makes no claim that knowing future draws before accepting a copy preserves a fresh law.

## One late interval suffices

Let $d_i$ be the mean unused count just after $i$ services, counting the initial payment only at zero. Let $b_i$ be the probability that service $i$ is a reached copy. With $S_i=v+4i$ we have exactly
$$
    d_0=1,\qquad d_{i+1}=(1-v/S_i)d_i+b_{i+1}.
$$
Every unused whole family loses that status at its first service. A reached copy born on that same service enters the count. Thus if all fixed ranks fail, at most
$$
                 1+\sum_{i=j}^{2j-1}v/S_i
$$
copies are born in expectation in $(j,2j]$, even if they are nested. This follows by summing the equality and using $d_i\le1$.

If a fixed rank succeeds instead, the positive rate proof gives growth faster than logarithmic in the cumulative expected number of copies. Indeed a positive rate of the unused count in auxiliary time would be impossible if the expected cumulative count up to service $n$ were $O(1+\log(n+1))$. Average this last bound over the independent service count at time $t$ and use concavity of the logarithm and mean population $ve^{4t}$. Consequently the mean birth counts in the intervals $(j,2j]$ with $j$ a power of two are unbounded.

Accept greedily in such an interval. Each skipped copy in it is inside an already accepted family. Conditional on acceptance at rank $i$, that whole family has expected population $v S_{2j}/S_i$ at the end, by the factor $1+4/S_k$ per service. So its mean number of later services during the interval is at most $v/4$. The expected raw count is at most $1+v/4$ times the expected accepted count. This proves the third condition, which in turn implies the second. [Independent proof and the price for an observer](../qreview/adaptive.md)

## A concrete target on the fourteen at birth 35

At rank $i$ take every actual fourteen matching the [prepayment relation](idle.md#what-can-make-another-copy). On every matching pair test the **proposed** next payment against the observed reached causes by single omissions. Count the pair if it would produce a reached copy. Count each pair only once even if several earlier causes qualify. Write $W_i$ for the total over the family. This is a measurement on an actual prefix, with no selection among offers.

With $v=18$, every counted pair has probability $2/(13 S_i)$. Consequently
$$
 b_{i+1}=\frac{2\,\mathbb E W_i}{13 S_i},\qquad
 d_{i+1}-d_i=\frac{2}{13S_i}(\mathbb E W_i-117d_i).
$$
For example $\mathbb E W_i\le117$ at every rank would suffice for $d_i\le1$. **Any uniform finite bound**, even much larger than 117, would exclude a successful test for this type. Indeed the expected numbers of its births in doubling intervals would then be bounded. One can even allow a sum growing more slowly than every positive power in those intervals by the [rate argument](../qreview/adaptive.md). These are sufficient tests. No such all-rank estimate has been proved. The older [obstruction to counting all physical copies](idle.md#a-limit-on-every-calculation-that-discards-the-later-links) explains why the proposed-payment check matters at every step.
