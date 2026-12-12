# Recovering an order the visible possibilities never disclose

Consider the [two sampling rules](../instrument.md) on the same history. Distinguish the left and right end quartets. Apart from those two names for the ends, give the observer no direction along the sequence. Within a group the positions are interchangeable.

## What even the complete visible table misses

For a given pairing of the $2m$ interior names, all $m!$ placements of the pairs between those endpoints give the **same set of allowed visible words**. Indeed the [missing-word criterion](../../SIX-CHOICES-20261211-001/memory.md) asks only if exactly one group is one away from half while the rest have half ones. Its answer ignores the order. Any common write takes a conjunction with the same physical relation followed by the same projection. This preserves equality of the two visible relations, hence of every future menu under common writes. Thus if the order is uniformly hidden, even the exact visible support and answers to arbitrarily many such menu queries give at most $1/m!$ probability of naming that order. One can first give the observer the pairing for free. This stronger loss of order does not prevent predicting future offers.

## Witness counts specify adjacency

Give each full satisfying physical assignment one vote. Encode a visible letter $b$ by $2b-1$. We derive an extra result using the notation of the [pairing proof](../proof/proof.md). In the order $00,01,10,11$ for a shared pair, put
$$v=(9,8,8,9)^\top,\quad T=2J+\mathrm{diag}(1,0,0,1),\quad
D=\mathrm{diag}(-1,0,0,1),\quad a=(-1,0,0,1)^\top.$$
$J$ has all entries one. Summing one signed visible letter at an interior knot replaces $T$ by $D$. At an end it replaces $v$ by $a$. Indeed the parity choices cancel, leaving just the extra constant word. In particular $Ta=a$.

Number the groups temporarily $0,1,\ldots,m,m+1$, including the two ends. These indices are for the calculation. For two **different** groups let $d$ be their separation in this numbering. Choose any one visible letter at each. For two interior groups, sum the surrounding knots to obtain two positive vectors $L,R$ of the form $(c,e,e,c)^\top$ with $4c/5\le e\le c$. This holds for $v$, and multiplying by $T$ replaces $(c,e)$ by $(5c+4e,4c+4e)$. The expected signed product is
$$\frac{L^\top D T^{d-1} D R}{L^\top T^{d+1}R}
=\frac{2c_Lc_R}{L^\top T^{d+1}R}.$$
For adjacent groups the denominator is at most $4\cdot9^2c_Lc_R$ by row sums. For groups two or more apart it is at least $4(4/5)^2\cdot8^3c_Lc_R$. If one group is an end the numerator is $2c_R$ and denominator $v^\top T^d R$ with the vector on the opposite side, exchanging sides if needed. The corresponding bounds are $4\cdot9^2 c_R$ and $4(4/5)\cdot8^3 c_R$. For two ends the numerator is 2 and the denominator is $v^\top T^m v$, between $4\cdot8^{d+1}$ and $4\cdot9^{d+1}$.

Thus adjacent groups always have correlation at least $1/162$ and nonadjacent ones at most $25/16384$. The marginals are balanced by complement symmetry. Thresholding at $1/250$ distinguishes the two cases even with error $1/500$ on every estimated product. Within an interior pair the [larger signal](../proof/proof.md) first recovers the pairing. A single simultaneous error bound on all pairs allows data-dependent choice of representatives. It gives the same order $O(\log m)$ of samples for the two steps together. With the groups known, the recovered adjacencies form a path with named ends. Following it from the left determines the whole order. Without a distinguished left end the description would only be up to reversal. Within-pair swaps and arbitrary names for hidden witnesses are outside the claim.

Conversely, even supplying the pairing and hiding only its order gives $m!$ alternatives. Each sample has at most $2^{2m+8}$ values. For a uniform order, any fixed deterministic decoder of $s$ samples succeeds with probability at most $2^{s(2m+8)}/m!$ by summing over possible transcripts. Randomization averages this bound. A fixed positive success probability requires order at least $\log m$ samples, since the last half of the factorial terms are at least $m/2$. This proves a matching lower bound for learning the order.

**Limit.** Nothing about causal time has been inferred. The recovered object is the order along a supplied chain of physical knots, as it affects counts of hidden completions. Even within that family multiple birth orders may realize the same final meetings. The common future menu uses just the pairing. The two observation protocols differ in what they count, not in which visible words are possible.

## If even the end labels are hidden

The [independent check](../audit/review.md) suggests a stronger control, added after the registered comparison. For $m\ge1$ all pairs from a single physical knot, endpoints included, have the same correlation under physical weighting. Indeed the within-interior signed transfer in the matching proof acts on $(e,o,o,e)$ exactly as $T-8I$, by direct multiplication. Its numerator is thus $Z_m-8Z_{m-1}$, where $Z_m=v^\top T^m v$. At an end the two-letter signed vector is $(1,0,0,1)^\top$: fixing two of the four visible letters gives equal counts of parity completions, leaving only the extra constant. Since $v=8\mathbf{1}+(1,0,0,1)^\top$ and $T\mathbf{1}=v$, this gives the very same numerator. For two different groups, including ends, the row-sum argument above bounds the product mean by $2/[4(4/5)^2 8^2]=25/2048$. That is below $1/32$ by more than $1/64$. Thus the same threshold recovers **all** groups. The only groups of four are the ends. Adjacency recovery then determines the order up to reversal. The unlabelled chronological question is unchanged. This control still supplies the family of laws.
