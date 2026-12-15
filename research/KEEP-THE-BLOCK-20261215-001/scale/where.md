# Which later uses still need pricing?

[All timings](ranks.md) · [The first touch](first.md) · [Fixed block and genuine departures](../attached/routes.md)

Work under the class, drawing and single fixed start of the rank estimate. Put \(b_i=N_i^{3/8}\log N_i\) at reached payment i. The following counts have **finite mean**, allowing competing continuations in hindsight.

* Links to an older guard's U at which E, the six of i, has its first touch in a part of size at least \(b_i\), counting a first private payment too.
* Links of that same kind for which at least \(b_i\) other names are in the [attached groups](first.md) when i has just paid, even if the later first touch comes in a much smaller part.
* Links from an earlier single through its own subsequent double on four, when that double takes place in a part of size at least \(b_i\). Allow both R and U exits, including an immediate first use. This last item counts exits from either of the two paying suppliers of i, without any limit on other draws.

For the first two counts let \(K_i\) count all intact older guards present in the acting part just before i. The [unconditional tail](../../FRESH-RETURNS-20261215-001/stock/birth.md) gives
\[
 \sum_i\Pr(K_i>\log N_i)<\infty
\]
by \(r!\ge (r/2)^{\lfloor r/2\rfloor}\) with \(r=\lfloor\log N_i\rfloor+1\). Conditioning on the fixed finite starting tape costs at most its reciprocal probability. No such estimate conditioned on *being reached* is needed. There is at most one qualifying first crossing per E. On all other cuts with \(b_i\ge6\) the [two prices](first.md) conditional on the entire post-i history are \(O(N_i^{-3/8})\) since \(K_i\le\log N_i\). Multiply by the already observable reached indicator and sum by [the rank estimate](ranks.md). The finitely many smaller ranks present no problem.

For the last count follow each involved clean supplier to its four, stopping if that possibility is lost. At size c the conditional share of doubles among pairs touching the four is \(6/(4c-10)=3/(2c-5)\). Summing over all still-eligible cuts with \(c\ge b_i\) bounds the chance of that double by \(O(1/b_i)\), since the total first-touch chance is at most one. Only one first exit per such double need be counted. The rank estimate again applies.

The threshold uses the whole roster **at the source**. Nothing asserts that all later parts are large, or that a line's acting part becomes large just because the whole roster does. These conclusions do not yet price the same-branch first R use or a fresh opening after a separation.

For a change through an older R instead, see [the cost of leaving the physical block](departure.md).
