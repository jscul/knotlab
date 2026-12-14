# Can many earlier causes pay for many new ones?

**Claim.** Take the [eligible-name drawing and literal replay](../instrument.md). Observe the whole descendant parts on their **first strictly later** visit to size at most $b$, for any fixed finite $b\ge2$. On each return count the actual earlier losses that may still act, with the necessary tests below. A payment which is the consequence of several of them enters the new list once.

Let $k$ be the entering count, $a\le b$ the entering size, $0<\epsilon<1$, and for large $k$ put
$$
                 d(k)=\left\lfloor (1-\epsilon)\frac{\log k}{\log\log k}\right\rfloor .
$$
At the next visits count the inherited losses and the new ones reached in at most $d(k)$ successive changes from **any** entering loss. If $s$ is the new size and $l$ this count, then the conditional expectation satisfies
$$
          \mathbb E\sum s l
             \le ak\frac{a+4}{a+8}+ k^{1-\epsilon/2+o(1)}.               \tag{1}
$$
All constants and the error are uniform in the entering record given $b,\epsilon$. In particular this costs strictly less than $ak$ for all sufficiently large $k$. There is no numerical claim at three. This estimate keeps the costs of getting to the next visit even when a transfer passes through an exceptionally favorable preparation.

## What is on the list

Start from one loss after a fixed finite history. Record a loss at its own payment when reached by at least one direct link from an already recorded loss. Each link separately withholds its single earlier payment, with every intervening physical operation retained. A missing input cannot qualify. At a split, put the candidate in each whole resulting part where it can still have an effect. Use the following observed upper list throughout, never a list chosen by whether a draw will work later.

* Remove the comparison at the first spend of its six, service of a whole eight containing it, or first isolation of that six. Keep a possible last link on the isolating draw. The [rate bound](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate) is at least eight units of expiry per unit time when each eligible name has rate one.
* At the initial fixed loss mark its whole resulting family. For later payments use the [necessary marks](../../PAY-RETURNS-20261213-001/accounting/depth.md#which-payments-could-matter), based on a minimum maximum list width, ties fixed from the actual present. For inputs in the same list mark that payment's entire resulting family. Across lists mark the surviving names in those two lists. Two marks spent together mark the new six. One mark spent alone gives no new marks. No marks spent gives none. A direct target must spend a mark and the omitted comparison cannot influence a part already independent of the one in which it occurred. A part with no remaining mark for an earlier loss therefore discards it permanently on that ancestry.
* These upper tests may count explanations that have already lost their effect. Exact links are tested on the full tape. When several histories of links reach the same payment, count its identity once. For the next visit in a given descendant use the shortest number of necessary links from the entering list along that ancestry. Here this means the shortest path of **actual** links, not just touches of marks. A payment outside the entering family made after this cut cannot first enter it. Its omission would leave the family independent. A payment in a waiting part is never inferred from its current relation.

Start the next search with **all** entries retained at the observed visit. Stop each descendant on the first whole part with $s\le b$ after at least one service in the entering part. Include all children if it happens on that first service. A part that has merely been waiting is still the same visit. Outside work and work in earlier arriving children continue, including in each omitted tape. No timing choice is imposed by this accounting.

## Inherited comparisons

Fix one earlier loss and overpay every current name for it. In units of rate one per name, a service of $m$ unresolved names has rate $m$ and can add four. A hard end removes their mass everywhere at rate at least eight. At a service offering a terminal transfer, move only the surviving terminal mass to the paid total. This is the [first-visit mass inequality](../../DELAYED-VISITS-20261213-001/accounting/renew.md#paying-for-the-first-visits), without using any gain from an early failure. The sum of unresolved and paid mass cannot increase in expectation. It applies from the cut right after the first service, even with the receipt in a child already paid.

The mandatory first service costs extra. With an exterior receipt, the chance of servicing this part before expiry is at most $a/(a+8)$ through arbitrary exterior work. With an internal receipt it is at most $1-8/a$ to survive that service when $a\ge8$. An isolated internal six has already expired. The new total is at most $a+4$. Hence each entering comparison transfers at most $a(a+4)/(a+8)$ in expectation, even when one event removes many together. Add these bounds for $k$ distinct earlier payments.

## New comparisons, early births

Index services in the **whole** actual family, including work below the parts already paid. Its population after $t$ such draws is $a+4t$. Take $J=\lceil k^{1-\epsilon/2}\rceil$. Over the first $J$ services charge every possible physical issuer $f$ once, ignoring how it was reached. A single issuer can appear in several different terminal parts. Its expected number of such appearances, conditional at its issue, is at most its initial number of marks. Indeed retain unspent marks in unpaid descendants. If both inputs were marked, the increase is four and the event rate is at most the number of retained marks, since the first name must be one of them. A hard end at rate at least eight removes all retained marks. At a terminal arrival bank the marks there, keeping none of them in the running sum. Previously banked branches do not feed back into the others. The resulting expectation bound follows to any finite horizon and then by increasing the horizon. This also covers an arrival at the issuing birth. Cost each such appearance at most $b$.

Before a draw, suppose the largest list in each menu has size at most $D$. For a payment in size $m$, the different-list initial charge is at most $2D$. The same-list event has probability at most $(D-1)/(m-1)$ and costs at most $m+4\le6(m-1)$. These are bounds before conditioning on any true target. Apply the [uniform list estimate (4)](../../PAY-RETURNS-20261213-001/first/menus.md#an-arbitrary-observed-starting-part) with $D=C_b\log(J+2)$ at least six. The exceptional probability over the prefix is $O_b(J^{-3})$, on which even charging $J(a+4J)$ marks is harmless. Equivalently stop the regular count on the first violation, without conditioning any draw on future success. This gives $O_b(J\log(J+2))$ for the early bill. It pays for all later terminal arrivals carrying these issuers, with no restriction on how many changes have already happened.

## New comparisons, late births

Every new issuer born later than $J$ is carried to a visit created later than $J$. Start the [all-visit bound (1)](../../DELAYED-VISITS-20261213-001/accounting/visits.md#the-cost-of-creating-small-visits) from each entering loss, overpaying it initially with every name of this part. Its new losses use the same fixed list choices as here. For each length $i\le d(k)$ and each block $[n,2n)$ of local service numbers this costs at most
$$
              \frac{C_b}{n}\left(1+
                     \frac{(C_b\log^2(2n+2))^i}{i!}\right)
$$
entries in expectation per start. This overpays repeats, longer explanations and meetings reached by several causes. It never treats them as independent new births.

Sum over the $k$ starts, multiply by $b$ and take successive blocks doubling from $J$ (rounding to a power of two below it is harmless). With $d=d(k)$ the largest factorial term at $J$ is at $i=d$ for large $k$. The bound $d!\ge(d/e)^d$ gives $(C_b\log^2(2J+2))^d/d!\le k^{1-\epsilon+o(1)}$. On doubling the block size, the relative growth of the numerator is at most $\exp(O(d/\log J))=1+o(1)$, uniformly at later blocks too. The denominator doubles. The late bill is thus at most $k^{1-\epsilon/2+o(1)}$. This proves (1). For a fixed positive integer $d$, instead balance the bills at $J$ of order $\sqrt k\log^{d-1/2}(k+2)$ to get a new bill $O_{b,d}(\sqrt k\log^{d+1/2}(k+2))$.

## What repetition requires

Let $k'$ be the **full** upper count in a child, including every longer route. For $k>0$ write $\lambda_a=(a+4)/(a+8)$. At large $k$ an error $\delta(k)\to0$ in (1), divided by $ak$, can be chosen uniformly. Multiply a child's full price $s k'$ by
$$
             \frac{l/k'}{\lambda_a+\delta(k)}
$$
and ignore empty lists. The expected sum of the multiplied prices is at most the parent's price. Stop at low counts. Applying this conditionally at each actual visit bounds the expected sum of prices times accumulated multipliers in every generation by the initial price. This follows first for finite subsets of the observed stopping prefixes, then for the increasing union. Later conditional prices include the actual exterior history. Separate stopping times in competing branches need no independence.

In particular, choose any $\alpha>(b+4)/(b+8)$. Almost surely no endless succession of visits keeps the count sufficiently large and retains $l/k'\ge\alpha$ at every late return. Such a path would give exponentially increasing multipliers and prices bounded below. This exclusion also holds after any finite prefix by countability. More generally, the probability that any path at generation $j$ exceeds $j^2$ times the opening price after multiplication is at most $1/j^2$. Summation gives the simultaneous logarithmic constraint on hindsight paths with positive fractions. Zero fractions reflect completely deeper replacement. A large loss of shallow comparisons on a few returns can affect the logarithmic constraint disproportionately.

This calculation leaves small counts, including the actual three at the prepared visit, and arbitrarily deep intervening changes unpaid. It supplies an explicit count-sensitive test independent of any particular return shape. Separate estimates may strengthen it in those regimes.

## Count only opportunities if desired

The same proof works with the exact **possible-use** list. Count a reached earlier loss in a part if some finite legal continuation from the observed prefix gives a genuine direct successor in that family. Existence here quantifies over all extensions, and so is fixed by the finite prefix. It is not conditioning on the sampled future. A possible use requires the stated marks. A possible use of an older cause at a later visit was possible already on entry, by prepending the intervening draws. The same reasoning applies to the first realized link in a chain. No estimate of the fraction of marks that work is needed. See the [separate check](../qreview/pooled.md).

For these possible uses, the [longer argument](all.md) removes the restriction on the number of changes when the size threshold is sufficiently large. It uses information about whole parts dropping out of larger ones. The bound above applies also to smaller thresholds and to upper lists based on marks alone.
