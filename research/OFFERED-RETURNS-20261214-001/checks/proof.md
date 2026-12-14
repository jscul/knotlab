# Changing causes through eighteen names and the 112 reached kinds

**Statement.** Start with the loss at [birth 35](../../CARRY-CAUSES-20261213-001/replay/check.md), or at any fresh loss of a kind covered below. A kind is the full relation on the acting part immediately before birth together with the pair paid, under one matching of the names. Use [the same drawing and literal test](../instrument.md) throughout. Write $K$ for the union of

* all kinds acting on at most eighteen names, at any age, and
* all [112 kinds reached within four services of the whole family of 35](../roster/check.md), including 35.

There is a positive price $p$ on the nonsterile members of $K$, fixed by the kind. For every such starting loss $h$ the expected sum of the prices of **all distinct direct successors in $K$**, over their full lifetimes of opportunity from $h$, is at most $\rho p(h)$ with **$\rho=99/100$**. A fresh loss can be reached late, the earlier comparison may still be alive, and two comparisons may share the same payment. At every positive fixed family rank the expected number of unused self-copies reached by lines staying in $K$ is at most $\rho$. The mean maximum number of genuine offers for a fixed kind along these lines is finite, over **all** ranks. Such lines die out almost surely.

Unrestricted intervening **births** are included. Using a loss outside $K$ as an intervening **cause** is a separate question. The [bounded visits argument](middle.md) allows some such changes. The [unrestricted sublinear estimate](../causal/pruning.md) always holds.

## Pay one source from issue through effective expiry

We use [whole parts and their reduced descriptions](../../TWO-COUNTS-20261212-001/reduced/proof.md), the [small-part inequalities](../../SMALL-RETURNS-20261213-001/sources/proof.md) and the [ending rule](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate). A whole part of size $s$ acts at rate $s$, uniformly over $\binom{s}{2}$ pairs. This is an auxiliary representation of uniform eligible first name and uniform legal partner. It spends every family service, allows arbitrary waiting in any given part, and removes no competition. Unrelated services interleave without changing a whole part. Its descendants cannot merge with another part.

Protect the six $W$ issued at $h$. A payment spending any of it has missing inputs on omission. At the payment first isolating it as a six, retain the payment's possible reward and then end all accounts for $h$. From an isolated six there is no further influence. In a whole eight, service ends the comparison even on the other pair. Until that service exterior work may still matter. The instantaneous ending rate is at least eight. At $c>8$ names in the protected part just the rate of using $W$ is
$$
 k_c=c\left(1-\frac{\binom{c-6}2}{\binom c2}\right)=12-\frac{30}{c-1}.
$$

For this one source put $V_c$ on the protected part and $U_s$ on **each** exterior part of its family, with $V_6=V_8=0$. On a service the bill consists of the continuing accounts created by that service, plus the price of any possible qualifying direct successor. The two required tests are

1. In an exterior part the average bill is at most $(1+8/s)U_s$.
2. In the protected part sum the bills on safe pairs only and divide by **all** $\binom c2$. The result must be at most $V_c$.

In the second test do not carry forward the earlier untouched exteriors in the bill. While they survive they cancel their own old values. At expiry all of them end together. Thus the sum of their possible positive drifts, at most eight times their total, is paid by that one common ending. The total value plus accumulated rewards has nonpositive conditional drift. Stop at a finite number of services and drop the nonnegative remaining value, then increase the cutoff. No independent expiration times for the different daughters are assumed.

### Two savings at a new issue

A new six still in a part larger than six is mixed with a single attachment by parity. It is represented by a terminal restrictive site with six available slots until touched or separated. For one service use $F_s\le U_s$ in an exterior with such a six, and $R_c\le V_c$ in a protected part with another such six besides $W$. Count pairs touching this extra six as usual. At a size without a checked cheaper entry use the ordinary price. These are [whole-row inequalities](../sizes/check.md). They apply whenever the entire current distribution of next-service outcomes matches a checked row, regardless of how it was reached. The next service retains only discounts verified for its own outputs.

At issue only, an exterior with price $D$ (ordinary or reduced) can be paid at
$$
 d(c,s)D,\qquad d(c,s)=1-\frac{4c-34}{(c-1)(s+c)}
$$
for $c>8$, and $d(8,s)=1$. Race its first service against the first service of the protected part. If the exterior acts first pay at most $(1+8/s)D$ in expectation including that first reward. If the protected part acts first pay at most $D$ on survival and zero on expiry. The combined cost is at most $(s+8+c-k_c)D/(s+c)$. All untouched exteriors can use this argument individually and sum their means. The protected part's bill still pays its own new daughters and current reward. [Independent accounting check](../compete/opening_review.md)

## Which rows were checked

The [integer vector](price18.json) gives all prices in common units with cap $T$. [Exact checker](verify.py) · [Bill calculation](bill.py) · [Independent check by partitions](../review/joint.md)

**Small parts.** The [size tables](../sizes/check.md) cover a superset of all ages. In every outcome record the size containing the old receipt (zero for an exterior), the size containing the new receipt (zero if with the old one) and all other sizes. Subtract both marked sixes that are present from their respective parts. A possible loss of a meeting requires at least two parts with surviving names after those subtractions. Pay even if actual restoration fails. A newly isolated receipt has zero future charge. With two receipts together, each protects its own six in its own account and can use the other one for $R$. If they separate, each may use $F$ on the part with the other six. If the old six isolates, the present reward still counts and only the old continuation vanishes.

For a newly issued kind compute the opening bill from its actual daughters. Use the cheaper price whenever a daughter's own full one-service row belongs to the appropriate cheaper list. Apply the one-time exterior saving above. Set $p$ to this bill divided by $\rho$. This is determined by the paid type. A row that guarantees only some of these discounts charges at least this much. Only the numerical inequality is transferred by equality of next-service rows. Identifying a returned kind still requires equality of the entire marked relation. Every eligible issue has price at most $T$, as witnessed already by its ordinary exterior row. The checks through eighteen cover 2,826 ordinary and 536 reduced exterior rows, 494 ordinary and 51 reduced protected rows.

**Other covered parts.** Four of the 112 use the small calculation. For 64 of the remaining 108 the [mixed predicates estimate](../returns/mixed.md) bounds the mean number of all direct successors by $L\le135/154$. Set $p=LT/\rho$. Every paid target costs at most $T$. The [test](price.py) projects off the new six, factors the remaining relation by checking equality with a product by cardinality, and exempts a predicate only on verified containment of the corresponding projection before payment. It checks the remaining mixed predicates and charged releases explicitly. Failure to find such a factorization costs the ordinary opening. For the other 44 take $p=T$ and check their opening bills directly against $\rho T$. [Individual charges](price.json)

For every full prepayment table represented at these widths, [enumerate pairs](rows.py) under actual exchange symmetries. A matching pair must pass the whole-table test. Any earlier untouched six is inside one exchange class and mixed. Test every eligible class as a placement. Unmatched pairs may still produce arbitrary daughters and pay their continuing accounts. An isolated old six with only one other daughter has no loss of a meeting of common survivors. This covers [22 exterior rows and 61 protected placements](rows.json).

**All remaining services.** With no new target in $K$ pay even the worst division. Up to 34 names, $A_s$ dominates $U_s$ and every sum $A_i+A_{s-i}$. Likewise $B_c$ dominates $V_c$ and $B_j+A_{c-j}$ for $j\ge8$, with $B_8=0$. Check $(s+8)U_s\ge sA_{s+4}$ and $\binom c2 V_c\ge\binom{c-6}2 B_{c+4}$ for $c>8$. For sizes from 36 use $U_s=A_s=Cs$ and $V_c=B_c=C(c-8)$, which dominate the smaller entries in the same proportions. The exterior check then follows from $s+4\le s+8$, the protected one from $(c-6)(c-7)(c-4)\le c(c-1)(c-8)$. Unpriced parts may be arbitrarily large and later yield priced targets.

## From one payment to every rank

Sum the conditional prices from each reached payment. One may assign a child to a shortest path at its actual arrival, breaking ties by a fixed rule for counting. If several accounts offer the same child, their sum only overcharges it. The expected total at causal generation $j$ is at most $p(h)\rho^j$. There are finitely many covered types with positive minimum price $p_{\min}$ after discarding sterile ones. Thus the total number of reached positive-price sources has finite mean. No endless line stays in $K$, even one chosen retrospectively. A zero-price isolated source can have no later successor.

The [fixed-rank induction](../returns/mixed.md#all-family-ranks-and-the-offers-themselves) also gives the expected unused self-copy bound $\rho$ at every positive rank. Conditional on any direct arrival, the allocation of remaining services to its descendants depends only on population increments of four. At zero local services count that arrival, at any positive count use the induction from it alone. Neither waiting nor arbitrary changes to later causes cost additional independent copies. This uses one price per **type** and a fixed observation.

For a direct comparison starting at population $v\le32$, the probability of still being able to make an offer at service count $i$ is at most
$$
  \prod_{j=0}^{i-1}\frac{v+4j-8}{v+4j}.
$$
This sums over $i\ge1$ to $(v-8)/4$ by cancellation. Thus the expected largest population while offers may still be made is at most $2v-8\le56$, excluding names added by the ending payment. A target acting on $a$ names has at most $(a-1)/2$ unordered offers per name in total. Write $W_{K,X}(n)$ for the offers of kind $X$ after $n$ services from $h$, with all earlier causal links in $K$. Then
$$
 \mathbb E\sup_n W_{K,X}(n)
 \le \frac{28(a-1)p(h)}{(1-\rho)p_{\min}} .
$$
The last offer itself may be of any fixed kind. This proves a uniform bound for every covered starting loss and all covered changes of cause. It allows both physical daughters of 35 to act, regardless of whether the first copy expires.

## What fails at twenty

Extend this particular comparison by charging every eligible outcome through twenty its own opening bill divided by $\rho$. Keep size-only bounds beyond twenty where no reward is claimed. Even **without** the cap, rewards at larger sizes, or arbitrary partitions at sizes six through twenty, 32 necessary inequalities of this method already contradict one another. Use [the selected rows and positive integer vector](obstruction.json). They comprise stored size rows, comparisons of ordinary and reduced prices, the two- and four-name replacements and four bounds at 22 and 24. The last four allow the entire safe menu to charge the same division. With $\rho=1$ write these linear inequalities as $x\ge Gx$. Every coefficient is nonnegative. For the stored vector $b$,
$$
  \min_i (Gb)_i/b_i=194076161/188847600>1.027.
$$
A positive solution cannot exist. Multiply $b$ by $\min_i x_i/b_i$ and use monotonicity at an index of equality. This contradicts $x\ge Gx$. Smaller $\rho$ only increases the charge. The [independent coefficient test](../review/joint20.py) verifies strong connectivity on the 32 entries, so any nonzero nonnegative solution there would already be positive. As a check on slack, even dividing new opening bills by $11/10$ gives a contradiction. Four applications, rounding each component down each time, give minimum ratio to $b$ of $104855383/104377856>1$.

**An impossible sequence inside the estimate.** In the exterior row numbered 8336 at twenty (zero based), ten of 190 pairs keep all 24 together. In the protected row 1441 seven safe pairs do so. Both size-only bounds at 24 let every applicable pair then divide as eight and twenty. In fact, paying two members of the last issued six leaves a whole 28 on every one of those arrivals. To see this, keep its four survivors mixed. Both paid orientations then work. Any old name outside the six could already flip with a name in it. Use the same two exterior words and change one letter of the next mixed six to absorb that flip. Each of the four survivors can likewise flip with that letter, keeping the other three mixed. Thus all the names are joined by legal meetings. These fifteen pairs also avoid any older protected six. [Independent proof](../review/joint.md) · [Check on all extra-six rows through twenty](verify.py)

This identifies a loss of information between successive upper estimates. It does not establish that these are the only incompatible rows or that removing them would restore contraction. In particular the other count of possible losses ignores whether omission really restores each meeting. The [reached twenty-name example](../returns/wide.md) pays for genuine entries and has a separate mixed estimate. No physical expected gain above one follows here. A sharper test would retain the actual postpayment and single-omission relations through the next service at 22 and 24 and charge each reached kind by its least verified opening.

## Reproduce

The pilots on the first five catalogue entries took under a second each. The full marked checks took seconds each. The earlier size generator through sixteen took about a minute. See [native reconstruction and timing](../sizes/check.md) for the faster complete calculation. The proof uses integer certificates and rational inequalities. The optional numerical proposals have no authority. Rebuild from the repository root.

~~~sh
set -eo pipefail
d=research/OFFERED-RETURNS-20261214-001
for task in price rows
do
  timeout 120s prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B "$d/checks/$task.py" | cmp - "$d/checks/$task.json"
done
timeout 40s prlimit --as=536870912 -- python3 -B "$d/checks/verify.py"
timeout 40s prlimit --as=536870912 -- python3 -B "$d/review/joint_check.py" "$d/checks/price18.json"
timeout 40s prlimit --as=536870912 -- python3 -B "$d/review/joint20.py"
~~~

[Optional price proposal](propose.py) · [Optional search for incompatible comparisons](seek.py) · [Earlier vector through sixteen](price16.json) · [Catalogue alone](../review/catalogue90.json)
