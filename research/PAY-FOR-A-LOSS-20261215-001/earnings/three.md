# No endless line with three payments per link

**Theorem.** Start from any one loss in any finite reachable history. Use uniform eligible first name then uniform legal partner. A legal change of one earlier loss must save the same meeting of surviving names at the later loss, retaining every intervening payment as in [the test](../plan/main.md). Count the payments from the entire part in which the source acted, following every daughter. Give each source its next three such payments, including the target. Almost surely the **entire set** of losses reachable this way is finite. Its size has an exponential upper tail at a fixed start. This holds with changes of cause, shared work, and the line selected after seeing the draws. By countability there is almost surely no infinite line that eventually keeps to this limit, wherever it starts.

This covers every size and every actual relation, including small repeated returns. It also covers stricter tests that imply these same comparisons. It does not count an omission which need not admit the corresponding legal change. It says nothing about extinction with arbitrary gaps. Our proof does not require testing every alternative payment numerically.

## The five charges

Use the [source assignment](source.md) of useful internal doubles and the [fourth-single prices](fourth.md). Use one unit for a source of kind \(B\). At a source of kind \(A\), use the four weights below for its possible other contribution. Use the extra division unit only in the cases described below. All numbers in the table are in **ten-millionths**. The last column gives the size of the acting part, the size containing its issue just after payment and all remaining candidates on a maximizing row of the upper estimate.

| Source | Base weight | Maximum charge less any extra unit | Maximizing row |
| --- | ---: | ---: | --- |
| A with no candidate | 4,677,775 | 4,676,775 | 10, 12, none |
| A with five left | 4,677,775 | 3,584,686 | 10, 12, five |
| A with four left | 5,274,334 | 5,273,501 | 8, 10, four |
| A with three left | 6,521,593 | 6,521,371 | 12, 14, three |
| B | 10,000,000 | 8,011,821 | 16, 18, three and three |

These are bounds over enlarged choices. They need not all be attainable. In particular they are not predictions of the mean number of direct successors.

For a source acting on \(s\) names there are \(s+4\) names in its full family. It divides the paying part because two survivors lost a meeting. The new six all stay together, so its part has even size \(6\le c\le s+2\). No loss acts at two or four. With two old survivors, complementation and the fact that only the parity of the fresh mixed six enters the old test let both survivors flip together at fixed fresh setting. For larger sizes count every compatible list of zero, one or two nominees from three through five alongside the six. An \(A\) leaves a separate two, and when it also has a nominee, any third part earns an extra unit. A \(B\) having two nominees does not itself complete any fourth. It earns an extra unit if three or more parts result. For a price with no extra unit in that last case the remaining names must all be in a single part. In the other cases maximize the appropriate residual price over all even partitions after reserving any compulsory pair. These options cover every actual division by the [surplus and common-sum proof](../../PRICE-THE-PARTS-20261215-001/arrivals/surplus.md). The extra units are part of the positive source weight, paid at most once per source.

## Reproduce the inequality

The [calculation](price.py) checks 25,025 rows through 108 acting names at threshold two. It combines the [useful double bounds](../replay/check.md) through two services with the separate weighted fourth count through three. Both bounds use conditional draws from the same whole family. Adding expectations requires no independence. Each rounded charge is rounded **up**, including every positive recursive fourth price. A small group can pay from either side of a new pair, and a shared fourth gives one charge in a given source account. For the infinite tail use the double price \(10/(s+8)+20/(s+12)\) and at most \(w_3\sum_{j=1}^3 6/(s+4j)\) per nominee. Both decrease from \(s=110\). The maximizing rows include this comparison.

Run from this directory with Python 3, using the [predeclared limits and pilots](test.md).

~~~sh
timeout 80s prlimit --as=2147483648 -- python3 -B price.py --mode walk --end 108 --gate 6 2 --out /tmp/all-prices.json
cmp /tmp/all-prices.json all.json
~~~

The [two full gates](all.json) took 17.15 seconds and 430,988 KiB. The [intermediate sweep](walk.json) at 12, 10 and 8 took 26.28 seconds and 641,124 KiB. The [earlier version](kept.json) retained only groups known untouched after service one. The main calculation also updates shortened groups. The iteration finds trial weights. Only its last test with the weights fixed is used. The [independent named control](../audit/twins.md) explains why two ready candidates cannot simply be dropped.

## Why the price decides every line at once

Write \(W\) for total positive source weight of all admissions after the opening. Open just one account at each admission. An account collects the base weights of the possible clean fourths it supplies, and one for every first double in its first two services for which a later physical loss occurs in that double's descendants through service three. It need never know which incoming rival caused that later loss. These rewards use only the source's actual family, its issued and earlier physical groups and its own three services. At every prefix their cumulative sum over all accounts is at least \(W-(s_0/2-1)\) by the [count at the cut](source.md), including the extra units. This is why ignoring a useless double is legitimate even with older comparisons still active.

The minimum slack in the table is \(222/10^7\), and even with a surplus a source weighs at most two. Thus the conditional mean future charge at opening is at most \(\rho=0.99999\) times its source weight, except for the initial source, where four units suffice. For each account keep its true conditional expected total through its own three services, finished rewards included. Subtract \(\rho W\) from the sum. As in the [conditional accounts proof](../../PRICE-THE-PARTS-20261215-001/arrivals/credit.md#pricing-only-successes-without-steering-the-draw), this has nonpositive conditional drift on observing a hit in the union of all active families. A family not hit does not change. Conditional on a hit in any given family, its own pair has exactly the law priced above. At most three old accounts can be hit at once by nesting. No later observation is used to steer a draw or to choose the only line to explore.

The resulting quantity is at least \((1-\rho)W-(s_0/2-1)\) at each cut. The increments are bounded by 20 since each old conditional charge lies in \([0,4]\) and one new account opens. At \(t\) hits there must already be at least \(t/3-1\) new accounts, each with weight above \(0.46\). Applying the [bounded-increment estimate](../../COUNT-DOUBLES-20261215-001/payments/proof.md#all-routes-at-once) with these constants gives
\[
 \Pr(T\ge t)\le
 \exp\left[-\frac{\big((1-\rho)0.46(t/3-1)-s_0/2+1-4\big)_+^2}{800t}\right].
\]
Here \(T\) counts hits and we pad with constant steps after exploration stops. In particular the number of admissions, at most \(T\), has the claimed bound. Quantitative decay from this conservative choice of prices is very weak. No free growth frequency is estimated.

The [structural check](../audit/prices.md) examined the eligibility of physical charges and the conditional argument. A [separate exact recursion](../replay/weights.md) lists payer roles directly at the fixed weights. It verified the same five maximizing rows with rational values below the rounded bounds and checked the tail. It uses the same double allowance, whose safe cases were checked independently. This separates agreement on the arithmetic from review of the mechanism.
