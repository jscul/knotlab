# Every part of at most twelve names, with all its earlier work

**Theorem.** Take any actual loss $h$ and any one whole part of at most twelve names immediately left by it. Follow every later loss needing $h$ in this part or any of its descendants. At each such loss take **all** the parts of at most twelve left by its payment, whether or not they contain its new receipt. Repeat from each of these entries with its own new comparison. Under uniform eligible first name then uniform legal partner, the expected total price after one such step is at most $596795/602895$ times the entering price. This applies with arbitrarily much intervening growth, parts of unbounded size in between, and retrospective choice. No assumption on the missing table beyond actual reachability is needed.

In particular the expected **unweighted** number of distinct returning payments after 500 steps is less than one, uniformly at every such start. The number is a convenient proof bound. Even a path selected after all the draws has probability zero of continuing this way forever. This is a restriction at successive causes. [Visits between them](#the-limit) are a different test.

**Previous estimate.** The [supplier argument](../../REBUILD-SPLITS-20261213-001/mix/proof.md) required specified starting relations and particular presentations of the receipt. The present proof uses only sizes, whether the old receipt is present, and one check on sixteen. It uses neither an age cutoff nor a claim that one can reconstruct a past cause from the present.

## Accounts on the actual process

Write $W$ for the six new names of $h$. A direct successor needs the [same surviving meeting on the single omission](../instrument.md). Thus none of its required names may come from $W$. A meeting removed by that successor requires two different resulting parts with surviving old names **other than** $W$. This is necessary only. We charge possibilities that fail other tests too.

During the comparison with $h$, retain its entire starting family across every division. Let $F(n)$ be the allowance at one current part of size $n$ not containing $W$, and $I(n)$ the allowance if it contains $W$. Add these over the current parts. End the entire comparison on first use of $W$, on service of its whole eight, or immediately **after** the service isolating $W$ as its own six. Include that isolating service. These conventions follow from the [omission and expiry proof](../../PAY-RETURNS-20261213-001/review/isolation.md). If already isolated there is no later charge. For an original outside $W$ the comparison can likewise expire by outside work. Ignore earlier failures that would only reduce the true count.

| Names | $F$ | $I$ |
|---:|---:|---:|
| 2 | 39515 | — |
| 4 | 100641 | — |
| 6 | 197374 | 0 |
| 8 | 301723 | 0 |
| 10 | 460340 | 51458 |
| 12 | 596795 | 140169 |
| 14 | 794801 | 384438 |
| 16 | 994459 | 543490 |
| $n\ge18$ | $100000n-551227$ | $100000n-551227$ |

At a direct successor $f$, its own outputs cost the following in addition to continued comparison with $h$. Charge each part of at most twelve exactly its tabulated allowance **plus 6100**, using $I$ for the part containing the receipt of **$f$**, $F$ for any other. This is the price of the entry $(f,\text{part})$. Even a sterile entry costs at least 6100. A payment with many explanations and watches still issues one list of destinations. A payment with several small daughters can transmit through any of them. One cannot charge only the best daughter after seeing what follows.

## Why size alone almost suffices

For the outside part use the bill consisting of the sum of $F$ on all outputs of a payment there, plus the indicated prices if there are at least two groups with old names. Its conditional mean given service of this part is bounded by
$$
                             (1+8/n)F(n).                       \tag{1}
$$
Indeed there are $n+4$ names in even parts, the new six together in a part of size $y\ge6$. The other $n+4-y$ names can be assigned **any** partition into positive even sizes. Count the receipt part among the old groups precisely if $y>6$. [Integer check](bill.py) maximizes this bill for $n=2,4,\ldots,16$, allowing unreachable partitions. Only for $n=16$ does the maximum need a restriction.

At sixteen at most **18 of 120 pairs** can leave a receipt part of eight with just one separate twelve. The [two-part count](../parts/near.md) proves this by finding the only site separating the two groups. Its short branches have either four or five names and contribute at most four or six pairs respectively. Their sets of names are disjoint, so $4q+5c\le16$ implies $4q+6c\le18$. The bound is attained. All pairs in a whole part have equal probability given service. Charge 18 shares at the full maximum and 102 at the maximum excluding that split. This is the only structural input beyond whole receipts, the expiry test and even complete parts.

For $n\ge18$, let $a=100000$, $b=551227$. Each output $s$ other than the receipt part, including its entry fee if any, costs at most $as$. The receipt part costs at most $ay+4a-26b/18$. These two inequalities follow directly from the table through eighteen, then from the linear formula. The total is at most
$$
 a(n+4)+4a-26b/18\ \le\ (1+8/n)(an-b).
$$
This proves (1) even for the worst payment at every larger size.

## When the old receipt is present

A service in the part of $W$ avoids it with probability
$$
 q_n=\binom{n-6}2/\binom n2 .
$$
Otherwise every comparison omitting $h$ ends, and the service gives no link. Six and eight have already been dealt with. At $n=10,12,14,16$, place the $n-8$ surviving old names other than $W$ in every possible way among the whole $W$, the new receipt and any other children. The two receipts can be in one part. Each group of old names placed is even in size. Two nonempty such groups are necessary for a true successor. For example on ten only two of these names remain. They must stay together. The service may change other permissions but cannot give the link.

Price every new entry whenever this necessary test passes. For the continued comparison with $h$ pay $I$ at the child with $W$ and $F$ on all other children. If $W$ is isolated as a six the continued bill is zero. The maximum of the total times $q_n$ is at most $I(n)$ by the same [integer check](bill.py). For $n\ge18$, $I\le F$ everywhere and (1) holds payment by payment. Use $q_n\le1-8/n$ and $(1-8/n)(1+8/n)\le1$.

To combine these estimates, multiply the expected changes per global draw by the number of eligible names. Each outside part of size $n$ contributes at most $8F(n)$ in these units by (1). While the comparison can still matter, ending services in the part containing $W$ have rate at least eight. At them the other parts' allowances are discarded, covering the sum of those increases simultaneously. The bill local to the part of $W$ has nonpositive expected change by the preceding paragraph. If $W$ is outside the starting family, that part has no local bill. Every other exterior service is retained with zero charge. There is no independence assumption between competing payments. Summing through any finite horizon and discarding terminal allowances proves the expected total bound. Increase the horizon to cover all subsequent payments.

## Repetition and the actual count

At any qualifying entry of price $w$, the conditional expected total of all next entry prices is at most $w-6100$. Since $6100\le w\le602895$, this is at most $\rho w$ with $\rho=596795/602895$. Work first to a finite physical horizon. Every reached entry is determined by the prefix through its payment. Sum the conditional inequalities at the actual entries and iterate, then increase the horizon. For different paths reaching the same entry, counting it separately on the paths gives an upper bound on the pooled count. No multiplicity changes the drawing. A single target reached by different comparisons is counted once in the actual union. All the roots left by one starting payment can likewise be included at their summed initial price.

Thus from a single entry the expected number of distinct payments producing a return at step $j$ is bounded by $602895\rho^j/6100$. Here $\rho<0.99$. At $j=500$ the exact bound using even $0.99$ is less than $2/3$. This proves the claimed unweighted contraction. In fact the same bound tends to zero. Take the countable union over starting entries to exclude even a final infinite run of such returns. No lower bound on the waiting time or prescribed schedule is used.

## The limit

An entry must be the part **used for the next link**, just after its source paid. A small sibling that the line leaves behind does not qualify it. Work before the source, growth up to the next loss and intervening payments of any kind are all allowed. Changing cause in an unpriced large daughter and then reaching a small part is a further question. A line may pass through a small part between successive losses without using such a daughter immediately after the source. The [necessary visits theorem](../../RENEW-CAUSES-20261213-001/renewal/bounded.md) does not force any particular bound of twelve.

The displayed allowances were found by linear inequalities. Correctness uses only the exact check. One run took under 0.03 seconds with a 128 MiB cap.

    timeout 4s prlimit --as=134217728 -- python3 -B research/SMALL-RETURNS-20261213-001/accounting/bill.py
