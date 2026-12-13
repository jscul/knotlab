# If only one continuation is needed

**Claim.** Under a uniform eligible first name and then a uniform legal partner, consider the [prepared lists with tens](stock.md). At the later cut $h$ suppose each successfully reached eighteen has a common subsequent test of probability $p$, using just its own local sequence. Count the probability that **at least one** arm succeeds by the routes below, giving one success in total however many arms work. As $p$ tends to zero the supremum over the prepared cuts is of order
$$
            p\,\frac{\log(1/p)}{\log\log(1/p)}.
$$
In particular even counting just one success does not give a uniform constant times $p$ starting at these $h$. Starting at the fixed $G_2$ **before** paying for these lists, the corresponding chance has order $p$. These are bounds for an observation of specified routes. They do not give an unrestricted survival probability.

## The experiment being priced

Choose a fixed rule for the finite lists before looking past $h$. Stop counting on any local draw other than the two [specified cases](stock.md#two-possible-physical-draws). At the second case $f$ use all of the $m_i-1$ other tens, with the two specified local payments and the [seventeen protected names](paths.md#from-a-released-ten-to-the-next-actual-loss). At each $g$ use the subsequent test on its complete eighteen. For example, require an exact finite local sequence paying for an increasing number of further renewed losses. Its **actual** local probability tends to zero, since at each renewal another specified choice is required among at least two alternatives. No coins need be added to growth. A local test is fixed before its input sequence is read. All its omissions begin at $g$ or later and retain every outside payment.

Conditional at $f$, let $m=m_i$ and let $X$ count the successful arms. Between disjoint parts the first-name rule is realized by first choosing a family proportionally to its size, then drawing locally. Each family grows by four per service and is eventually served through every finite local prefix almost surely. Thus one can assign independent entire local sequences to the tens. This is the [independent family argument](../../FREE-CAUSE-20261212-001/turnover/frontier.md#why-positive-probability-would-suffice). Which of their services beat the common seventeen-name limit is in general dependent.

Conditional at a successful $g$, the probability of its future test is $p$. Hence $\mathbb E X\ge(m-1)p_*p$, with $p_*>0$ from the protected-draw estimate. Dropping the protection gives individual upper bounds $p$ and pairwise joint upper bounds $p^2$ by the independent local sequences. Therefore $\mathbb E X^2\le(m-1)p+(m-1)^2p^2$. Squaring $\mathbb E[X{\bf1}_{X>0}]$ and using the product inequality gives
$$ \frac{p_*^2(m-1)p}{1+(m-1)p}\ \le\ \Pr(X>0)\ \le\ \min(1,(m-1)p). $$
These constant factors are uniform over the lists. This reasoning also works for an event on an infinite local sequence with probability $p$. It does not establish that any infinite continuation has positive probability.

## How much varying the preparation can add

Write $D_i=\prod_{j\le i}d_j$. Since $(m_i-1)e_i=(3/5)d_i$, the sought probability is between fixed positive multiples of
$$
 \frac35\sum_{i=1}^k D_i\min\{p,1/(m_i-1)\}.
$$
The sum is over disjoint stopping cases. It has already merged all successful descendants of the same case.

For the upper bound put $l=\log(1/p)$ and $\delta=1/\sqrt l$, with $l$ large. Write $x_i=10m_i/n_i$ where $n_{i+1}=n_i-10m_i$ and $n_{k+1}=6k+18$. Then $d_i\le x_i^2$. At indices with $x_i\le1-\delta$, the successive $D_i$ on this subsequence decrease at least geometrically by the factor $(1-\delta)^2$. These indices cost $O(p/\delta)$. At every other index the next size is less than $\delta n_i$. Among these indices with $n_i>40/p$, one has $1/(m_i-1)\le40/n_i$. Their reciprocal sizes sum to $O(p)$ by the same geometric comparison in reverse. Once $n_i\le40/p$, there are at most $1+\log(40/p)/\log(1/\delta)$ remaining such decreases. Each costs at most $p$. This proves the upper estimate uniformly in $k$.

For the lower bound take $k=\lfloor l/(3\log l)\rfloor$ and choose $m_i=20k n_{i+1}$ backwards. Then $n_i=(200k+1)n_{i+1}$, so $\log n_1\le (1/3+o(1))l$ and eventually $p m_1<1$. Also $d_i\ge x_i^2(1-1/m_i)\ge1-1/(4k)$, whence every $D_i\ge3/4$. All $k$ summands now contribute at least $3p/4$ each before the constant. The lower estimate follows. Choosing larger lists as $p$ decreases changes the conditioning history.

## Putting that preparation back

At $G_2$ there is just one earlier four to follow. Count every qualifying separated ten at every eligible $f$ through this $h$, including arbitrary waits. By [the prepayment estimate](bound.md#returning-to-an-outside-entry) their expected number is at most $I_2<0.39$. Conditional at each such ten the probability of the indicated first two local pairs is $1/(45\cdot91)$. Its subsequent local test has probability $p$. Omitting the seventeen-name restriction for this upper bound gives at most $0.39p/(45\cdot91)$ for any success. For a lower bound take one particular finite prefix from $G_2$ through a successful $g$. The [two-list replay](../replay/lists.md) supplies such a prefix and it has fixed positive probability. Its continuation supplies the factor $p$. This bound concerns a test including that fixed prefix. Both estimates allow the same fixed size and roles at $G_2$ for all $p$.

A successful $g$ leaves an eighteen, not a new copy of the prepared state at $h$. One cannot iterate the larger conditional probability by supplying the lists anew. The [all-width analysis](turnover.md) accounts for preparing parts again on that very history.
