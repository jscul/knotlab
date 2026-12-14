# A return price that can be used again

**Result.** Under uniform eligible first name and then uniform legal partner, consider every actual loss reachable from a given loss using the [single-omission test](../instrument.md). At each new loss $f$ keep **every** resulting whole part (daughter), not just the one with the new six. The daughter size $c$ is measured immediately after $f$. A later causal loss using this daughter can have any acting size. The following are three separate sufficient conditions for extinction. Use one row throughout a succession.

| Parts admitted immediately | Visit required from a larger daughter before the next causal loss | No minimum delay through initial daughter size | Expected price factor at most |
|---|---|---:|---:|
| through ten | exactly ten | 20 | $199/200$ |
| through ten | at most ten | 18 | $37/40$ |
| through twelve | at most twelve | 14 | $49/50$ |

For instance, in the first row a daughter of 16 can undergo any amount of work, grow, divide and give **several** first tens. Each can be used immediately or later, through all its descendants. An initial part of at most ten already qualifies, so an additional visit to ten in it is unnecessary. These results concern arrivals between consecutive causal losses. The [two-change allowance](../passage/proof.md) and [many-change estimate](visits.md) cover other passages.

The table also allows daughters of **every** greater size with a delay specified below. In fact there is an inequality on all the earlier and later arrivals together. A line within one row eventually making only the specified returns dies almost surely. Arbitrarily many histories leading to the same loss give it just one set of daughters. A single incoming loss buys the price of *all* its competing renewals. If there are several different incoming losses, pay each once to start. This distinction matters at a [shared first ten](../many/proof.md).

## Exact accounting conventions

An entry is a whole part with one usable earlier comparison $h$. Its type is external if the intact six issued at $h$ is outside this part, internal otherwise. Use the actual physical placement, not one inferred from the current ten. A payment ends the old comparison at first use of that six or at a service of an eight containing it. A service first isolating that six can itself be a target but no subsequent target still needs $h$. These are [necessary stopping rules](../../PAY-RETURNS-20261213-001/review/isolation.md). Earlier failure on the literal omitted tape may only lower the price.

For each true direct successor $f$ start a **new** account on every daughter. Also continue the **old** account wherever it is still effective. Thus one never has to decide which of several possible next losses to follow. A daughter through the immediate limit transfers directly. From any other daughter take the first qualifying whole part on each ancestry while $f$ is still effective. Transfer it just once. Its new account covers every later use of $f$ in that part, including after later revisits. An arrival on a service that ends $f$ cannot carry it to a subsequent loss. There is no double charge for a later ten under an already admitted daughter. An actual payment with several restored watches counts only once. Bounds adding prices on different paths can overpay a shared payment. The path sum is only an upper bound on the physical union.

Use the [integer tables](prices.json) in units $10^{-11}$. For a part of size $n$ write $F(n),I(n)$ for the expected allowances for **all** future direct successors of one external or internal comparison. For $n\ge32$ both are $an-b$, using the slope and offset in that table. The entry price $P$ of an admitted part is its allowance divided by its row's $\rho$, plus $1/10000$, except at an exact ten in the first row. There use 1 externally and the listed internal price. The [rational check](check.py) verifies in every case
$$
  1/10000\le P\le n/10,\qquad F(n)\ \text{or}\ I(n)\le \rho P .
$$
Six and eight with the old receipt inside have zero continuation allowance.

## Paying for the first visits

In a daughter of size $c$, count $t$ births in **all** its descendants, including those already transferred. Keep all work outside it on the replay. The family size is $m=c+4t$. Let $U$ be the total unresolved mass still carrying the comparison before the next family service. If external to the family, the chance to act before ending is at most $m/(m+8)$ by racing rates. A service, conditional on the family acting, chooses unresolved names with probability $U/m$. Hence the expected new unresolved mass including new transfers is at most $U(m+4)/(m+8)$. If internal, expected additions are at most $4U/m$ and the loss of all $U$ occurs with probability at least $8/m$, giving at most $U(1-4/m)$, which is smaller. This includes the case where the receipt is in a previously transferred part. Killing and unrelated services stay in the calculation.

Consequently the expected mass transferred, multiplying each transfer by $(c+4t+4)/(c+4)$ **at its creation**, is at most $c$. Indeed multiply the unresolved mass by the same factor, apply the last inequality at each service and retain transfers at their own factor forever. Thus $c/10$ always suffices for unweighted terminal prices.

Use three cases for the allowance $G$ issued at $f$.

1. Through the immediate limit pay $P$.
2. Above that limit through the third column pay the tighter first-visit bounds $U(n),V(n)$ in the last two columns of the saved rows (here $U(n)$ is a price, separate from the unresolved mass). For a qualifying size substitute $P$. For $n\ge32$ use $n/10$ directly by the mass argument. These bounds admit **all** delays, even if the family passes through 32 before visiting. For each intermediate whole part, the external inequality is $n\sum U(s)\le(n+8)U(n)$ over all partitions of $n+4$ with a part for the fresh six. The internal one charges $V$ at the part with the old six and $U$ elsewhere, times the probability $\binom{n-6}2/\binom n2$ of avoiding the old six. If it is isolated discard the entire continuation. Include placements of the two sixes together and apart. For the exact-ten test these checks include smaller, nonqualifying parts arising along the way. At the first part of size at least 32 on any ancestry use the separate mass bound in that part. The remaining finite inequalities can be added using the first-name rates as below.
3. Beyond the third column pay $g=\kappa$ externally and $g=3\kappa/10$ internally, with $\kappa$ the listed large allowance. By the mass calculation this pays $P$ at **every** first qualifying visit with multiplier
$$
                 w(c,t)=\frac{10g(c+4t+4)}{c(c+4)} .
$$
Use multiplier one in the other two cases. For an unweighted result retain all visits with $w\ge1$. Equivalently the minimum family service index in case 3 is
$$
       \max\{0,\lceil(c(c+4)/(10g)-c-4)/4\rceil\}.
$$
In the first row at size 22 this is two services externally and twenty internally. No delay elsewhere counts towards this threshold. The waiting factor still prices **earlier** arrivals with a smaller weight.

The entry rule in case 1 applies to the original daughter. For example a six reached later from a fourteen in the first row must still reach ten. This is why the pending columns are distinct from the live columns even at small sizes.

## The price of all successors, including the continuation of the old cause

These are new constants in the [earlier accounting argument](../../SMALL-RETURNS-20261213-001/accounting/bill.md). In particular one cannot spend the previous allowance for a small immediate entry twice. The following checks replace that entire table.

At a service of an external part of size $n$, write $y$ for the size containing the new six and $s$ for the other part sizes. All are even and sum to $n+4$. Continue the old comparison at cost $F(y)+\sum F(s)$. If at least two outputs have surviving old names, also issue $G(y,\mathrm{internal})+\sum G(s,\mathrm{external})$. The test counts the part of size $y$ here only if $y>6$. These costs even allow false positives. Call their sum $J$.

Require $n\mathbb E J\le(n+8)F(n)$. Through size 30 check every output partition with $y\ge6$. At $n\ge16$ a split with $y=8$ and exactly one other part has conditional probability at most $\lfloor6n/5\rfloor/\binom n2$ by the [small-side proof](../../SMALL-RETURNS-20261213-001/parts/near.md). Charge that fraction of any excess above the worst other cost. This invokes only a pair count at a whole physical service. For $n\ge32$ the checked inequalities
$$
 F(s)+G(s,\mathrm{external})\le as,\qquad
 F(y)+G(y,\mathrm{internal})\le a(y+4)-(1+8/32)b
$$
give $J\le a(n+8)-(1+8/n)b$. They extend from size 32 by the constant fees and linear live allowances there.

In a part containing the old six, a service must avoid it, with probability $\binom{n-6}2/\binom n2$. Otherwise the continuation and target cost are zero. On a safe service charge $I$ for the old receipt part and $F$ elsewhere, or zero throughout for the old comparison if its six separates. Issue the new costs even on that last safe draw whenever two parts each contain one of the $n-8$ surviving old names **other than** the omitted six. A pair involving that six would lack an input. Check the maximum conditional cost times the safe probability against $I(n)$, placing both intact sixes together or apart and partitioning every remaining old name. The calculation starts at ten, since at six and eight no such successor is possible. Above 30 the pointwise external calculation applies since $I\le F$ and the safe probability is at most $1-8/n$.

Add the inequalities in units of rate one per name. For every external part the excess service rate of at most eight times its allowance is canceled by the rate at least eight ending the comparison elsewhere. An internal ending removes these exterior continuations even if the receipt part itself issues new entries. If the receipt is outside the entire counted family the exterior ending still counts. This proves the live allowances by summing the drifts to a finite horizon and increasing it. The same addition with no issuance proves the pending inequalities above. At a new physical loss all comparisons, sizes and initial prices are determined by its prefix, so its conditional first-visit estimates apply even though the old and new accounts overlap on future draws.

For a fixed row start with one entry of price $P$. The expected total of the next prices, each multiplied by its specified arrival multiplier, is at most $\rho P$. Restart separately at each observed entry with its own comparison. By conditioning at these prefixes the expected total of prices times products of multipliers after $r$ changes is at most $\rho^r P$. Summing through finite horizons then increasing them counts even paths selected in hindsight. Prices are bounded below by $1/10000$. Thus on the unweighted subclass the mean number of distinct reached entries tends to zero. Countably many finite starts cover eventual membership. At a starting visit with $k$ different live comparisons the linear sum of their $k$ initial prices suffices. One physical entry is never required to finance an unbounded number of different incoming losses for free.

## A necessary condition on every surviving line

Use the second row with $\rho=37/40$. At every new daughter of size $c>10$, also reserve $G/100$ to allow **immediate** continuation of the new comparison, including paths missing a qualifying visit altogether. At this additional entry take $P_* = F(c)/\rho$ or $I(c)/\rho$ by receipt location and attach multiplier $1/R=G/(100P_*)$. Use the usual live account from it. These prices are bounded below and
$$
             1\le R\le60c,\qquad R\le512\quad(c\le20).
$$
The check covers all the finite rows and compares the linear slope with the smaller constant fee in the tail. This is an extra upper charge for the same physical outcome. It does not create another physical loss or presume independent draws. The factor with both options is at most $(101/100)\rho=3737/4000$.

On a given line consider the daughter followed at each loss before the next one. Count an exception if it starts above ten and either

* the ancestry never visits a whole part of size at most ten **before** the next causal payment, or
* it starts above 18 and first reaches that size with $w(c,t)<1$.

Use the additional account at exceptions and the original account otherwise. Every physical line has such a path. The choice may be retrospective because the bound has already added both costs. If the first covered visit is immediately before the next payment it qualifies. Repeated records of the same unchanged visit are unnecessary.

The expected product sum includes all paths and is at most the finite initial price times $(3737/4000)^r$. As in the [all-length estimate](visits.md), the sum of the probabilities of exceeding $(r+1)^2$ times that bound is finite. Almost surely, on **every** surviving line from the fixed beginning, eventually
$$
       \sum_{\text{exceptions through }r}\log(60c)
          \ \ge\ r\log(4000/3737)-2\log(r+1)-O(1).
$$
A fixed initial loss can start with a finite sum of allowances on its actual daughters. The same assertion holds from each of countably many finite cuts. If the followed daughter sizes eventually stay at most 20, replace $60c$ by 512 after the finite prefix. Since $512(3737/4000)^{100}<1$, eventually **more than one in a hundred** transitions must be exceptions. For unbounded daughter sizes the logarithmic condition alone allows sparse exceptions. Neither is a statement that an infinite path exists.

## Reproduction and limits

Run from this folder with Python 3, no optimized mode.

~~~sh
timeout 12s prlimit --as=134217728 -- python3 -IB check.py
~~~

A floating point search suggested trial coefficients. A preliminary eight-decimal rounding failed the integer check at size 28 by 12 units in the scaled inequality. The saved eleven-decimal tables are checked from scratch with exact rationals. There are 1,771 external placements and 2,419 internal placements per certificate, plus the tail inequalities. The check took under a second. Search feasibility is not a proof of validity, optimality or impossibility. The tables are separate certificates. They do not justify choosing a different row at each service. See the [independent review](../review/recursive.md).

The unresolved issue is **several consecutive changes of cause before a useful small visit**, or repeated early arrivals out of large daughters. A large part somewhere in the intervening work costs no exception by itself. The [necessary bounded visits](../../RENEW-CAUSES-20261213-001/renewal/bounded.md) need not come between every two losses and need not be as small as twelve. A proof for every bounded visit must control the missing passages together with the priced ones, or supply another reason why the necessary exceptions cannot accumulate.
