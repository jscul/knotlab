# Arbitrarily many prepared arms under one price

**Claim.** Give price $r=k-2$ to a marked crossing of two different original arms in the [one-odd table](proof.md). The following sources and targets can all alternate at successive causal links.

* For $k\ge3$, admit all four two-payment preparations and all the interarm marks described there.
* For $k\ge6$, admit any $q\le k$ physical preparatory payments confined to individual original arms, including their issued names. Require the entire resulting $6k+4q$ names to be one actual complete part just before the interarm payment. All earlier or intervening work in other already separate parts remains free.

Conditional on each such source, the expected sum of the prices at its distinct direct targets in the class, over all later times, is at most $17077/17388$ times its price. A lineage in the class dies out almost surely. At every fixed positive family rank the mean number of reached and wholly unused copies of the starting marked type, reached along paths in the class, is strictly below one. The number of previously prepared names, the family rank and the number of links have no upper cutoff in this claim.

**Quantity charged.** Within any one arm the physical preparations transform its independent local predicate and carry forward its original parity as the sum of its current names plus a known bit. At the marked cross, both paying parities toggle in the two orientations. Therefore all $r$ other arms are even and independent. Each has at least one nonpair part, since its most recent six is intact at the cut or it is still an original six. For the paying arms their joint parity is odd at the prepayment comparison with even spectators. Their local predicates at the marked cross are intersected over the two possible values of their respective paid letters. The resulting family, including the new six $W$, is exactly what would follow by starting these two mixed original sixes at a single odd joint total, doing their respective preparations, and paying the same cross. The virtual start uses an ordinary parity equation joining the two original mixing predicates. All these computations preserve the named missing table under subsequent physical operations. Nonempty final sections ensure the corresponding earlier payments were legal on the required fixed-parity entrances. More complicated arms can have additional separated parts. All are charged.

Every admitted target puts at least $r$ new nonpairs aside in addition to its receipt part. Let $U$ count nonpair parts. On any draw outside a pair, $U$ increases by the number of extra nonpairs newly put aside. Redeeming a pair only increases $U$. Thus all targets before the first use of the source receipt can be charged to increases of $U$, even if different sources could explain them. Stop also when the receipt is isolated or when the other two names of an eight containing it are paid. The first isolation payment can be a target and is included. All other effective endings are excluded. The stopping rate in rate-one first-name units is at least eight. [Physical receipt endings](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate)

Use the earlier supplier bound separately in each exterior arm family and in the combined paying family. Each original mixed list has one restrictive supplier. Each physical preparation issues one more, with six original letters. The odd joint parity equation is unrestricted apart from that parity and carries no supplier charge. At a finite stopping cut the cumulative increase in $U$ from a one-part start is bounded by the number of its suppliers left with at most one original loose name. When a virtual start predates the actual source, this includes every supplier already sufficiently shortened at the actual cut. Including their prior contribution just overestimates the subsequent increase. The new $W$ never qualifies. [Nonpair supplier proof and virtual starts](../../REBUILD-SPLITS-20261213-001/mix/proof.md#a-stronger-charge-when-more-than-a-pair-separates)

For a supplier now having $j$ loose letters, the probability bound for reaching one or zero before the effective end is
$$
 V_0=V_1=1,\qquad (V_2,V_3,V_4,V_5,V_6)
   =(1/3,2/9,1/9,5/63,1/21).
$$
Indeed if its internal double rate is $d$, its single rate is $2j-2d$. Maximize $[(2j-2d)V_{j-1}+dV_{j-2}]/(8+2j-d)$ at $d=0$ or $2\lfloor j/2\rfloor$. Removing overlapping disqualifying draws only increases this estimate. From actual family size $v$ the expected number of future chargeable issues is at most $(v-8)/4$. Its successive survival bounds are $(v+4i-8)/(v+4i)$, whose products telescope on summation. This includes service first isolating the receipt. Give each new supplier $V_6$ at its issue, independent of whether an earlier one has already been billed. [Rates and summation](../../OFFERED-RETURNS-20261214-001/positive/proof.md#direct-successors-of-any-arity-over-all-time)

**Unbounded preparation.** There are $k+q$ existing suppliers besides $W$. The $q$ internal payments and the last cross have spent $2q+2$ of their original slots in all. The inequality $V_{6-d}\le1/21+4d/21$ holds for each $0\le d\le6$. The current family has $v=6k+4q+4$ names. Its entire expected future charge is at most
$$
 \frac{k+q+4(2q+2)}{21}+\frac{6k+4q-4}{84}
   =\frac{10k+40q+28}{84}.
$$
For $q\le k$ and $k\ge6$ this is at most $(41/42)(k-2)$. The operation count and the number of slots consumed may be known from the physical preparation. The price $r$ can be assigned to a specified representation of a target. If a full marked type has more than one admissible representation with different $r$, use the **largest** such $r$ as its price. It is at most its number of extra nonpairs for every representation, and one may use the maximizing representation to bound its outgoing charge. There are only finitely many choices at any fixed width. This keeps the estimate valid for full marked-type matches reached by another history.

**Two preparations.** Here $k+2$ initial suppliers have lost six slots among them. If no supplier has lost more than four, inspection of the partitions of six into parts of size at most four gives
$$
 \sum_i V_{6-d_i}\le (k+2)/21+22/63.
$$
For instance $4+2$ and $3+3$ attain the excess. The total including later receipts is bounded by $(k+2)/21+22/63+(6k+4)/84$. Its ratio to $k-2$ is largest at $k=3$, giving $107/126$.

The only way to spend five slots of one supplier is two disjoint doubles of one original six followed by paying a remaining member across to a simple six. The leftover name $s$ is in a 24 with the other paying six's mixed five $F$, both mixed sixes $T,U$ of those doubles and $W$. Its only additional restriction apart from the total is that $T,U$ cannot both be odd. Indeed the old guard was “the two old names differ, or at least one receipt is even.” Both values of the paid old name must work. This 24 stays together until its own first service, regardless of outside draws.

We can discount the existing one-letter supplier whenever there is no nonpair division at all in that 24's family before receipt expiry. Other original families have their own disjoint supplier proof. Of its 276 possible first local choices, only $\binom{18}{2}=153$ avoid $W$. Among those are 40 internal doubles in $F,T,U$. Each leaves one unbroken 28. For a double in a six, one may keep its four remaining letters mixed, keep the other six even to allow its mate to change parity, and use $s$ to fit the total. The other six itself can flip while its mate's original parity is held even. A double in $F$ leaves three names whose mixing can be maintained by fixing two opposite companions, or whose letters can change freely with the new six even. Every name can therefore meet $s$ or $W$. The fixed original $W$ remains intact. Its use on the next local service, one of $\binom{28}{2}-\binom{22}{2}=147$ choices, ends the entire causal comparison before any nonpair division in this family. Earlier expiry only improves the bound. Thus the special supplier contributes at most
$$
 \frac{153}{276}-\frac{40}{276}\frac{147}{378}=\frac{1237}{2484}.
$$
The remaining $k+1$ suppliers have one five and $k$ sixes. Adding all later issues gives
$$
 \frac{1237}{2484}+\frac5{63}+\frac{k}{21}+\frac{6k+4}{84}.
$$
Dividing by $k-2$ is worst at $k=3$ and gives $17077/17388$. The enumeration and fractions are reproduced by the rates option of the [exact check](returns.py).

**Iteration.** Sum the conditional outgoing bound at each reached payment, allowing overcount when explanations meet. The mean price in generation $j$ falls at least geometrically. Every price is at least one. For a fixed whole-family service count, at a direct target the allocation of subsequent services to its entire descendant family depends only on its size, which increases by four on every service. Conditional on that allocation its internal ranked choices have their original law. If no service goes there, the new target is unused at its price. Otherwise use induction on the smaller remaining count, with that target as the sole starting cause. This is the fixed-rank inequality for every path contained in the class. An unadmitted loss used as a causal intermediary can escape this iteration. All physical payments that are not links of the tested path are unrestricted. [Fixed-rank induction](../../OFFERED-RETURNS-20261214-001/returns/mixed.md#all-family-ranks-and-the-offers-themselves)
