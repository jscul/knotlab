# The fastest actual lines in the last half

Use [the preceding ancestry notation](upper.md). Let \(w(n)=\log n/\log\log n\). For every fixed \(b>1\), almost surely
\[
            \lim_{n\to\infty} L(n,\lfloor bn\rfloor)/w(n)=1 .
\]
For every fixed \(T>0\) this also holds for the longest such line through rank \(n\) with continuing reciprocal expense at most \(T\), even if the expense is measured on its **whole successive families**. It even holds for the intersection of both tests, with the rank interval \((n,\lfloor bn\rfloor]\) for the latter version. These are maxima over different initial losses. The [lower construction](stock.md) pays the preparation on the very same history and excludes older loss shortcuts for the specified watches, while allowing changes to earlier preparations. All the upper limits also bound lines with stricter controls.

## Removing the size of the starting part from the cost

Use an entrance price \(I\) which counts the inherited nonaffine holders with a past internal payment, and charges the seed separately if necessary. In particular the free mixed rosters are genuinely physical sixes with only singles so far. Track them only until the first internal payment or terminal single. The [stock bound](../inherited/moment.md) covers this convention and is used below.

After a terminal single on one such group **no label has to be copied into the released pair**. This uses the [redemption obstruction](../../CROSSED-RETURN-20261214-001/free/barrier.md). The only possible payment in that pair issues a separate mixed even six on every viable single change. It itself has no same-part rival and loses no survivor meeting. The entire family descended from that payment therefore cannot continue an earlier link. The opening loss itself is included among possible changes. No such deletion is made for a different pair just because it is presently opposite. In particular, starting on a later cut does not give an older source a newly declared clean roster.

At a payment let \(e\) be the increment of \(E\), and \(d_i\) the indicator of a first internal double on \(i\) slots. With the physical deletions just justified, at most
\[
                    1+e+d_3
\]
daughters need to inherit labels. Keep the sum of the adjusted label weights \(W\) **without** multiplying by part size, using \(a=\log[2(1+e^t)]\), where \(e^t\) in this formula is the exponential of \(t\). For clarity write \(z=\exp(t)\). One payment now has the following total price over all necessary daughters, relative to \(W\).

* A loss with \(e\ge1\) costs at most \((1+e)(1+z)\exp(-ae)\le1\). A nonloss other than a first internal double costs at most one, too.
* A first internal double on four to six names is lossless. It costs at most \((1+e)\exp(a(1-e))\le\exp a\). On three it costs at most \((2+e)\exp(-ae)\le2\). Together these doubles have probability at most \(5/(c-1)\).
* For a loss at \(e=0\) the same nominations as in [the earlier bound](upper.md#what-can-raise-the-sum) cost at most \(12z/c\) in expected new weight. There is only one daughter to charge.

At the opening this total is at most one, since the source is a loss and starts one label. On later steps the conditional expected factor, given that this part pays, is at most \(1+52z/c\). Thus the preceding two supermartingale calculations (charge on actual service, or probability \(c/N\) of service on a global turn) now give
\[
  \Pr\{\text{qualifying path of length at least }d\mid{\cal F}_i\}
       \ \le\ \exp(aI+52zU-td) .                                      \tag{1}
\]
For the global-rank test the sum is evaluated at the final rank. There is always at least one continuing daughter after dropping the cleared pairs, since the new six must be somewhere. For the expense test use the maximum up to the observation. The assertions use the actual comparison even if this estimate keeps more possible daughters and labels than can ever contribute.

## How often a prepared entrance is actually selected

At global rank \(i\) choose the paying part **before** asking if its draw is a loss. For every fixed \(\gamma<1\) sufficiently close to one the inherited price satisfies
\[
                 \sup_i {\mathbb E}(I!)^\gamma <\infty                 \tag{2}
\]
by the [size-weighted bound](../inherited/moment.md) on physical holders. Restricting later to actual losses only decreases the unnormalized expectation. An upper bound conditional on a randomly selected loss would need different treatment. By maximizing \(ay-\gamma y\log(y/e)\) over \(y\ge0\) and using \(j!\ge(j/e)^j\),
\[
                 {\mathbb E}e^{aI}\le C_\gamma
                       \exp(\gamma e^{a/\gamma}).
\]
Set \(t=(1-\delta)\log\log n\) with fixed small \(\delta>0\). Choose \(\gamma>1-\delta\). The last expression is \(n^{o(1)}\), as is \(\exp(52zU)\) for each fixed \(U\).

At \(n=2^j\) take the whole interval through \(\lceil 2bn\rceil\) for the fixed-expense test and the interval from \(n\) through \(\lceil 2bn\rceil\) for the fixed-rank-ratio test. In the latter the elapsed sum of inverse global sizes is bounded. Sum (1) over \(O_b(n)\) possible sources. For \(d=(1+\eta)w(n)\) rounded up and \((1-\delta)(1+\eta)>1\) the resulting probabilities are summable over \(j\). Every subsidiary interval beginning between \(n\) and \(2n\) is covered. The whole-family expense dominates the continuing one and \(w(n)\) varies by a factor tending to one over each such range. This proves the desired upper limits. Countably many rational \(\eta,b,T\) and monotonicity suffice.

In the same argument a rank interval with \(\log((n+2)/(m+2))\le(\log n)^p\), or expense at most \((\log n)^p\), \(0<p<1\), gives an upper coefficient \(1/(1-p)\) by taking \(t=(1-p-\delta)\log\log n\) and using the enlarged dyadic interval. This extension gives an upper estimate only.
