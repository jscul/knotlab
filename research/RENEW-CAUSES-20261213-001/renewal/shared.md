# Charge a shared payment once

**Theorem.** Under uniform eligible first names followed by uniform legal partners, allow **all** lines of actual losses from a fixed reachable loss, including selection in hindsight. There is a count that pays for waiting on arbitrarily many incoming comparisons and charges each realized successor at most once in its part. With $k$ earlier comparisons on a part of size $m$, the allowance for all subsequent services in its family before their last expiry is of order $m k^{2/3}$ as an upper bound. New comparisons have an explicit additional cost. We derive a necessary rate on **every surviving path** and show that equality of the allowance and costs at every later step would still give extinction. The needed inequality at all cuts is false.

**Nearest result.** A [single cause](../../REMEMBER-CAUSES-20261213-001/union/observe.md) pays for its own life. For [two competing causes](../compete/choices.md) there is a test for prefix observers. Here keep all the alternatives, with the full [omission comparisons](../information/update.md) available to recognize actual links.

## Exact history kept for the count

Copy the given loss into every permission part left by its action. Give every other part the empty list. When a receipt is touched, drop its cause from every list. On a service in a part $P$, inherit the remaining list in every child and add **one** new cause to each if this service was a loss needing any of the old causes in that part. A spent cause cannot certify the new loss on the draw spending it. Use the original membership and the actual physical comparison through the draw. A loss may have many restored meetings and many earlier causes. The surviving list plus the one new receipt has no repeated member inside a child.

An actual link stays in the descendant family of the part acting at its source. The receipt must survive through the link. Therefore induction keeps every possible path from the given loss and introduces no false links. A list can include sterile comparisons. Once every list is empty there are no future links from the given loss. Each receipt expires almost surely by the first-name hazard, so remaining nonempty for all time is equivalent almost surely to an infinite line. For the converse direction, only finitely many direct successors can occur before the expiry of each comparison. A finite collection of reachable payments would lose all its receipts, and an infinite finitely branching collection has an infinite path.

## A price before renewal

Write $k$ for list length. Put
$$
 F(0)=1,\quad F(k)=\frac{k}{k-2/3}F(k-1),\qquad
 v(k)=F(k)-1,\quad d_k=F(k)-F(k-1).
$$
Then $6k d_k=4F(k)$ and $d_{k+1}/d_k=k/(k+1/3)<1$. Also $F(k)$ has order $k^{2/3}$, by summing $\log F(k)-\log F(k-1)=2/(3k)+O(k^{-2})$.

The value of a part is $m v(k)$, zero at an empty list. Temporarily stop admitting new receipts. At global size $N$, a service has probability $m/N$, increasing the total family size by four. If $l$ receipts expire on a draw, the loss of value per name is at least $l d_k$ by the decreasing increments. Every individual receipt has rate at least six in units of $1/N$. Thus the conditional mean change, multiplied by $N/m$, is at most
$$
                       4v(k)-6k d_k=-4
$$
for a nonempty list. Sum over descendants started with the same $k$ receipts, stopping each at an empty list. The value divided by four gives the following bound (for one receipt $v(1)=2$):
$$
 \mathbb E[\text{services in the family through the last expiry, starting at this cut}]
 \le m (F(k)-1)/4 .
$$
This counts a service on the expiring draw if it occurs in the family. The proof is by summing to a finite horizon and taking an increasing limit. When no receipt is inside the family and each has its own independent menu consisting of just its six, each expiry rate equals six and no two expire together. In this auxiliary waiting comparison the price is exact. Indeed in the [independent exponential representation](together.md#how-much-a-list-of-causes-buys), the maximum $T$ of $k$ such waiting times has $\mathbb E e^{4T}=F(k)$ by the successive rates $6k,6(k-1),\ldots,6$. A family started at $m$ has expected size $m e^{4t}$ at auxiliary time $t$ by its pure birth rates (or by summing its linear rate equation first stopped at a size limit and then taking that limit). This last equality illustrates the price for clocks. It does not claim the sixes are simultaneously useful physical causes.

## Count new payments by their union

For a receipt in a menu of size $c_i$, its exact touch rate is $\lambda_i=12-30/(c_i-1)$, by the two endpoints. Let $I_i=1$ if its menu is $P$ and zero otherwise. Define the nonnegative amount
$$
                E(P)=\sum_{i=1}^k\left[(1+4I_i/m)\lambda_i-6\right].
$$
The extra four in this calculation reflect a receipt being spent at a service of its own part. Among the $\binom m2$ local payments let $a_0$ count those creating a reachable new cause with no incumbent receipt spent, and $a_1$ those creating one with one or more incumbents spent. The tests use the whole physical comparison. Put
$$
 U(P)=\frac{m+4}{\binom m2}\left(\frac{k}{k+1/3}a_0+a_1\right),
 \qquad \delta(P)=\frac{d_k(U(P)-E(P))-4}{v(k)} .
$$
This is defined at live parts only. If the new cause arrives with no expiry, its price per name is $d_{k+1}$. If at least one expires and the new cause is made, the net decrease is at least $(l-1)d_k$. After allowing $l d_k$ for expiry it therefore suffices to charge $d_k$ for this new cause. Adding the conditional changes, including all services outside $P$, gives
$$
 \mathbb E\left[\sum_{\text{children of }P}m'v(k')\ \middle|\ \text{actual past}\right]
             \le m v(k)(1+\delta(P)/N).
$$
An unserviced part counts as its own child. The formula assumes neither independence nor disjointness of the histories carrying the same cause. In particular one external expiry may remove a label in many parts on the same draw.

## Retrospective consequence

Along an ancestry of parts write $P_n$ for its part after $n$ physical births and $N_n=8+4n$. Start at the given cut $s$. On every infinite live ancestry almost surely
$$
 \sum_{n=s}^{t-1}\frac{\delta(P_n)}{N_n}
 \ \ge\ \log(m_t v(k_t))-O_\omega(1).
$$
The left side must also be **unbounded above**. Here and below a negative or zero allowance to continue forces zero value at the next draw by nonnegativity.

For the first assertion multiply each child's value by its inherited factor divided by $1+\delta(P)/N$, starting with factor one. Sum over the entire tree at each physical cut. The result has nonincreasing conditional expectation. Stopping at a first crossing of any level up to a finite horizon bounds the chance of crossing by initial value divided by level. Hence the sum has finite supremum almost surely. Each term is at most that supremum. Taking logs and using $\log(1+x)\le x$ proves the bound simultaneously for all live ancestries.

For the stronger assertion, prune an ancestry whenever its running sum would first exceed a fixed integer $L$. Pruning affects observation only. All retained terms have inherited factor at least $e^{-L}$. The total unscaled live value in this pruned family is therefore bounded almost surely. Here is why **no** surviving pruned family can have bounded value.

At a cut of bounded live value there are boundedly many live parts and boundedly many distinct receipt names, even if originally there were many repeated records. Consider just draws servicing a live part or touching a listed receipt. Each still-listed receipt will be touched eventually. While the value is bounded by a fixed constant, the total rate of these relevant draws is bounded by another constant, since live parts contribute at most their total size and receipt touches at most twelve per receipt. At every such cut one can choose a particular remaining receipt. If its menu is outside the live parts, any first name in it belonging to the receipt deletes that comparison without adding a new one in the retained family. A pruned or inactive part cannot regain membership. If its menu is live, insist on two names of that receipt together. That rate is $30/(c_i-1)$, bounded below at bounded live value.

Such an internal double of an intact receipt **cannot lose an old meeting**. Before first use its mixing guard and its parity are the only appearances of the six, by the two-completion identity. On the four remaining names choose a mixed word that stays mixed through the watched flip, holding the two untested letters opposite if necessary. Match the required old parity by the parity of the new mixed six: both watched rows differ by precisely the watched flips on the four, so the same new parity works in both rows. Both completions of the payment now satisfy the old mixing guard, and the old parity seen by other conditions is unchanged. This preserves each old meeting on surviving names.

Consequently each of these chosen draws removes at least one receipt and adds none. For a bounded number of such draws the active size can increase by at most four per draw and the total number of distinct receipts cannot increase. The same lower bounds with these enlarged constants apply through arbitrary waits, during which pruning can only discard possibilities. Thus from any nonempty cut with value below a fixed bound there is a uniform positive probability to empty the pruned family within a bounded number of relevant draws. Repeated visits to that bound allow repeated trials by conditioning at successive observed returns, so the chance of survival with infinitely many such visits is zero. Take the countable union over bounds and over $L$. This proves the second assertion.

In particular **no** surviving path can have $d_k(U-E)\le4$ eventually, including equality, even after choosing that path in hindsight. Nor can a path survive by staying at bounded size with increasingly long lists: $U\le m+4$ while $d_k$ tends to zero. The [bounded visits](bounded.md) do not tell us how long the part stays small or what happens when it grows again.

## A second, linear consequence

The same proof works with $v(k)=k$ and $d_k=1$. In this case replace $\delta$ by
$$
                 \delta_1(P)=-2+\frac{R(P)-E(P)}k,\qquad
                 R(P)=\frac{m+4}{\binom m2}(a_0+a_1).
$$
This follows directly from the budget of four new names per service and at least six units of expiry per cause. It is the exact drift for this list update. Thus every infinite line must meet
$$
 \liminf_{t\to\infty}
 \frac{\sum_{n=s}^{t-1}(R(P_n)-E(P_n))/(k_n N_n)}
      {\sum_{n=s}^{t-1}1/N_n}\ \ge\ 2
$$
and the cumulative excess over two in these units must be unbounded above. In particular $m+4>2k$ must hold arbitrarily late on the line. This is a constraint on every ancestry, without keeping a fixed number of causes or counting the number of paths arriving at a birth.

## The inequality really fails, even at the smaller cut

Use the [actual 40-name part](../replay/check.md) just before birth 15 and take $G$ as root. The two intervening preparations each shortened two mixed fours to triples and lost no surviving meeting. There is just one comparison in the 40 and in the separate opposite pair resulting from $G$. The receipt is in the 40 and has rate $146/13$. Here $a_0=318$, $a_1=0$. For this part the **actual** mean increase in the first price divided by its old price, in units $1/N$, is
$$
             4-\frac{44}{40}\frac{146}{13}
                +\frac34\cdot44\frac{318}{780}=\frac{51}{10}.
$$
There is no slack at $k=1$. The separate two has relative change $4-146/13$. Even including it, the conditional mean change in total price multiplied by $N$ is $4928/13>0$. Ignoring repeated witnesses and using the exact receipt hazards do not cure this increase. It reflects physical opportunities, including actual restorations of lost meetings. A fixed first-name rule does not keep the menu in this state.

The missing estimate can now be put narrowly. A continuing path would revisit bounded parts indefinitely but also have unbounded cumulative excess in the sums above. One needs to price **re-creating** the cuts with positive excess on the descendants of a small visit. Counting only earlier comparisons at entry fails by [the common-six example](together.md). Counting all later losses as independent trials fails because the same incoming test can be their shared condition. Neither the increase at one cut nor the necessary cumulative inequalities decide survival.
