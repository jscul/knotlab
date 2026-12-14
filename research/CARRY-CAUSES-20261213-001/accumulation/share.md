# Even an endless succession would occupy a vanishing share

**Theorem.** Fix any finite opening ending at the source loss. Let $I_j$ indicate that the $j$th further **global** birth is a loss genuinely reached from that source by one or more literal links. Let $H(n)=\sum_{j\le n} I_j$. With the [uniform eligible first name and then uniform partner](../instrument.md), some universal $\delta>0$ satisfies
$$
                  \sum_{j\ge1}j^{-(1-\delta)}\Pr(I_j=1)<\infty.
$$
Consequently $H(n)=o(n^{1-\delta})$ both almost surely and in expectation. This statement makes no assumption about the survival probability. It allows the [many separate families required on survival](population.md). No usable numerical value of $\delta$ is claimed.

## Charge the available names and the earlier causes together

Use the large fixed threshold $b$ of the [small-visit theorem](all.md). At an observed part of size $a\le b$ let $k\ge1$ be the exact number of possible earlier causes in that part. Use every strict first return of every descendant, stopping a part's account when it has no possible cause. Count each actual whole part once at each such visit, with its full list. A comparison is possible when some legal continuation gives a literal direct successor in the family. An empty list cannot start a new chain. The outside remains in the physical history throughout.

Start rate-one clocks at this entry. For generation $i$ of the visits let $U_i$ be the expected sum of $s e^{-4t}$ over active arrivals, with $s$ their size and $t$ their elapsed auxiliary time of arrival. Define $V_i$ the same way with $s$ multiplied by the number of possible earlier causes there. Initially these are $a,ak$. The current size of an unresolved part increases by four at rate equal to its size, summed over any children. Therefore discounting by $e^{-4t}$ exactly offsets growth in mean. Bank each terminal price at the time of arrival and remove those names from the unresolved sum. This gives $U_i\le a$. One can stop at finite time and population first, then sum the nonnegative banked amounts. There is no assumption on correlations between the arrivals.

For $\rho=(b+4)/(b+8)<1$ use [inequality (2)](all.md) conditionally at every active parent, without discounting its additional waiting time in that inequality. Since its size is at least two,
$$
                 V_{i+1}\le\rho V_i+(C_b/2)U_i,\qquad
                 V_i\le\rho^i ak+C_*a,\qquad C_*=\frac{C_b}{2(1-\rho)} .
$$
This is the first use of the two charges together. The first inequality alone for $U_i$ need not save anything. The inequality for $V_i$ alone can be large at small $k$.

## A simultaneous chance of losing every cause

Choose an integer $K>2C_* /(1-\rho)$ and put $L=1+\lfloor b/6\rfloor$. For $k\le K$ there is a fixed positive chance $p$, uniform over the whole entering history, of the following event.

* Keep the entering family idle until time one. By then require each exterior receipt on the list to have been used. Take one designated name in each and ask that its independent initial first-name clock ring by time one. If another payment already took it, the receipt has already been touched. The lower probability for this first interval is $e^{-b}(1-e^{-1})^K$.
* During the next unit of time retire every remaining internal receipt by a double of two of its own names, taking no other local service. There are at most $\lfloor b/6\rfloor$ such doubles. A still intact six stays together. Each prescribed pair has a positive probability bounded below in terms of $b$ and the family sizes during the prescription are bounded by $b+4L$. The joint probability of the required services within the interval with no extra one is therefore uniformly positive. They lose no surviving meeting by the [neutral double argument](finite.md#positive-survival-would-require-many-independent-new-starts).

On this event all possible sources in the entering family are gone. None could be newly imported by outside work. This is an event at time two. There have been fewer than $L$ local services, so no active generation-$L$ transfer was previously banked and none can arise later. In the size calculation retain the mass until generation $L$ even along branches that cease being useful earlier. Discard the family at time two on the stated event, charging its lost mass at least $a e^{-8}$ besides all active transfers on the other histories. Thus $U_L\le (1-c)a$ for $k\le K$, where $c=p e^{-8}>0$. It would not suffice to assume all receipts can be spent before the **first** visit.

## A uniform saving and conversion to global ranks

Give the entry price $a(1+\eta k)$ for a fixed small $\eta>0$. If $k>K$, then
$$
 U_L+\eta V_L \le a(1+\eta k)-a\eta k(1-\rho)/2.
$$
For $1\le k\le K$, choose $\eta C_*<c/2$. The saving is then at least $ac/2$. The ratios are uniformly below one in both cases.

The same holds with the discount rate reduced from four to some fixed $\lambda\in(0,4)$. To see this, the difference of the two discount factors tends uniformly to zero over $t\ge0$ as $\lambda$ tends to four. The expected **undiscounted** generation-$L$ sum of prices is at most $C_{b,L}a(1+\eta k)$, by iterating (2) for this finite number of generations, since on active terms $s\le s k'$. This supplies the uniform continuity needed even for unbounded waiting times. No repeated reduction to rate zero follows from this step.

Restart every $L$ generations. The total expected discounted price of the active visits is finite by geometric summation, including the $L-1$ intervening generations by the same finite-step bound. The [candidate service bound](../turnover/large.md#what-is-integrable-and-what-is-uniform) pays an expected constant for **all** new reached issuers in each interval, regardless of the entering causes. Each can be discounted at the previous entry instead of at its own later time. From an arbitrary fixed opening the one-off cost to reach these visits is finite by the same large-part proof. Consequently the expected sum of $e^{-\lambda t}$ over all later reached losses is finite.

The time $\sigma_j$ to global birth $j$ is independent of its ranked history. For initial population $N$,
$$
           \mathbb E e^{-\lambda \sigma_j}
           =\prod_{i=0}^{j-1}\frac{N+4i}{N+4i+\lambda}
           =\Theta_N(j^{-\lambda/4}).
$$
The last equality follows by taking logarithms and summing the square-summable remainder after the linear term. This proves the series assertion with $\delta=1-\lambda/4$. The random weighted series too is finite almost surely by nonnegativity. In either series divide the partial unweighted count by $n^{\lambda/4}$, split off any fixed initial segment and let the remaining weighted tail tend to zero. This proves both conclusions. [Review](../qreview/discount.md)
