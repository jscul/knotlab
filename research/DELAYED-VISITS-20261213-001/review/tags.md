# Independent check of bounded visits between changes of cause

Under uniform eligible first name followed by uniform partner, both the fixed-source bound and the restart at a bounded whole part hold. They count actual entries into newly produced parts. Merely observing an unchanged ten throughout a sequence of exterior draws would count the same entry many times.

## Why the tags cover the losses

Fix a source loss and its observed history. Give each later physical loss the least number of true, named omission links by which it is reached. This number is settled when the loss occurs. Use one deterministic pre-draw description of each menu minimizing the greatest list size, with ties fixed independently of the horizon. Use the marks and receipt stopping rule of the [depth proof](../../PAY-RETURNS-20261213-001/accounting/depth.md). The two-list argument there requires a true successor to spend a mark. On actual descendants of a part with no marks, future unmarked payments cannot introduce one for that comparison. Separate parts never rejoin. Conversely, one mark suffices to register the candidate, without promising an eventual restoration. Count a possible target on the draw that first isolates its receipt. [Effective expiry](../../PAY-RETURNS-20261213-001/review/isolation.md)

Register a tag for every live reached loss with a mark in a newly formed part of size at most $b$. The tag ends on the part's first service or expiry of that comparison. For a single loss with $y$ marks, its pending parts are disjoint and contain at most $by$ names in total. Thus their service probability is at most $by/N_t$, where $N_t=N_0+4t$. At expiry their number is at most the comparison's immediately preceding mark count. Given registers created in a block, every one is served, expires, or is present at the end. The expired and terminal counts together cost at most the opening mass plus all positive increments **per loss**, including the full initial masses of newly reached losses. A cancellation between the death of one loss and the birth of another cannot pay this charge.

Write $x_i(t)$ for the expected mass at minimum depth $i$. In a block $n\le t<2n$ stop at the first pre-draw width greater than $D=C\log(2n+2)$. The ledger bounds the block's mean tag count at depth $i$ by
$$
 x_i(n)+\sum_{t=n}^{2n-1}
     \frac{(b+4)x_i(t)+16D x_{i-1}(t)}{N_t}.
$$
Here $x_{-1}=0$. A two-mark draw adds at most four, with probability at most $y/N_t$. The injection estimate charges each new physical child to its predecessors of depth $i-1$, even when there are several. A final deletion at the width stop uses the remaining stock. With $L_n=\log(2n+2)$ and $A_i=(C L_n^2)^i/i!$, the depth bound therefore gives $O_b((A_i+D A_{i-1})/n)$ for the stopped count. Constants here may depend on the fixed start. Set $A_{-1}=0$.

On the bad event there are $O(n^2)$ possible tags at all minimum depths combined. Indeed, producing $r$ parts consumes one and increases the current number by $r-1$. The number created between the cuts is at most $n+N_{2n}/2$, and there are at most $2n+1$ earlier losses. The probability $O(n^{-3})$ thus suffices. This counts actual causes and whole parts even when the number of connecting paths is much larger. [Simultaneous width estimate](../../PAY-RETURNS-20261213-001/first/menus.md)

## Many causes at one entry

Let $\ell$ be the number of distinct registered losses of depth at most $d$ at the entry. An entry with $\ell\ge k$ occurs at $t\ge k-1$. Summing dyadically gives the following expected bounds for fixed $d,b$, with $L=\log(k+2)$.

| Count over these entries | Upper bound |
|---|---|
| All their tags | $O(L^{2d}/k)$ |
| Distinct physical entries | $O(L^{2d}/k^2)$ |
| Distinct later direct target payments in their descendants needing any entering cause | $O(L^{2d}/k^{3/2})$ |

For the last row, start at a single observed entry of size $m\le b$. For any one cause the chance its comparison can reach the $s$-th family service as a target is at most
$$
 T_m(s)=\prod_{a=0}^{s-1}\frac{m+4a}{m+4a+8}
       =\frac{m(m+4)}{(m+4s)(m+4s+4)}.
$$
For an exterior receipt, race each family service against its exterior termination rate of at least eight. For an interior receipt, the non-target terminating draws have probability at least $8/(m+4a)$ while the receipt is effective, and $1-8/u\le u/(u+8)$ for $u\ge8$. This still permits a last target on the draw first isolating the receipt. A union bound gives $\sum_{s\ge1}\min(1,\ell T_m(s))=O_b(\sqrt{\ell})$ candidate target payments. No independence among causes is required. Apply this conditional estimate in the original process at each observed entry, before any future choice or width test. On the selected entries $\sqrt{\ell}\le\ell/\sqrt{k}$. The same upper bounds hold upon requiring at least $k$ true explanations, since the registered causes include them.

With $d=\lfloor(1-\delta)\log k/\log\log k\rfloor$, $0<\delta<1$, the three respective bounds are $k^{-\delta+o(1)}, k^{-1-\delta+o(1)}, k^{-1/2-\delta+o(1)}$. Indeed $D A_{i-1}/A_i=O(i/L_n)$ and $i!\ge(i/e)^i$; the summed numerator through $(1-\delta)\log n/\log\log n$ is $n^{1-\delta+o(1)}$. The dyadic bound is summable even for all entries with one tag in this depth range. A renewed cause chosen at a later target has depth at most $d+1$. The same ledger at $d+1$ bounds its subsequent visits after the cut. A subsequent visit carrying just that one cause has no extra multiplicity discount.

## Restart at a bounded part with an earlier cause

Start at an observed whole part $A$ of size $b'\le b$ and one earlier effective loss $h$. Charge all of $A$ to $h$. Count services in the entire descendant family, whose size is $m_t=b'+4t$. If the receipt of $h$ is exterior, $T_{b'}(t)$ bounds its chance of still running at service $t$. Thus its expected mass is at most $b'(b'+4)/(m_t+4)$. If internal, use the ordinary expiry argument. Every new reached loss is born in the family and its receipt stays there. Exterior physical work remains on the literal comparison. A payment in an already separate exterior part cannot become an intermediate loss on a causal route that ends inside $A$. The local width bound (4) in the [menu estimate](../../PAY-RETURNS-20261213-001/first/menus.md#an-arbitrary-observed-starting-part) is uniform over these entrance histories. Take its $D$ large enough for fixed $b$. The ledger now gives constants depending only on $b$. Start the telescoping recurrence after the first two services to allow $b'=2,4$. These services have bounded total population and can create at most two levels. Multiplication by this bounded initial polynomial costs at most an exponential factor in $i$, which enlarges $C^i$ in $A_i$.

For one passage let $j\ge1$ be the minimum number of new causal links, and $t$ the local family service index of the new bounded visit. For each $j$, multiply the block bound by $(1+2n)^{1-\varepsilon}$, $0<\varepsilon<1$. With $n=2^a$ the resulting sums of $(a+1)^{2j}2^{-a\varepsilon}/j!$ and $(a+1)^{2j-1}2^{-a\varepsilon}/(j-1)!$ are bounded by $C_{b,\varepsilon}^{j+1}j!$. To see this, integrate the exponential tail and use $(2j)!/j!\le4^j j!$. The bad-event term sums geometrically as well. This proves the uniform bound on expected total $(1+t)^{1-\varepsilon}$ over distinct new tags at level $j$.

Choose $L_*>1$ large enough that $\sum_{j\ge1}(C_{b,\varepsilon}/L_*)^{j+1}\le 1/2$. Each tag is identified at its creation and its minimum depth is known then. Restart separately at every such tag. Conditional expectation and summation over these observed cuts give expected total product weight at most $2^{-r}$ after $r$ passages, with per-passage weight $(1+t)^{1-\varepsilon}/[L_*^{j+1}j!]$. Overlapping observations or shared future services do not require independence. Distinct internal witnesses between the same two entries can be pooled. Substituting the length of any actual witnessing route for its minimum only reduces its product weight.

Almost surely every succession from the start therefore satisfies, simultaneously for all $r$,
$$
 (1-\varepsilon)\sum_{a=1}^r\log(1+t_a)
 \le\sum_{a=1}^r\big[(j_a+1)\log L_*+\log(j_a!)\big]
       -r\log 2+2\log(r+1)+O_\omega(1).
$$
Indeed the sum over $r$ of $2^r/(r+1)^2$ times the total generation weight has finite mean. In particular passages whose individual weight is at least one cannot continue indefinitely, and every infinite succession would need infinitely many below-threshold passages. Unbounded $j$ permits a single such passage to pay a large deficit. This proves neither a positive frequency of short passages nor extinction of all successions. The elapsed index counts family services, so an arbitrarily long wait spent solely outside the family has no such cost. All estimates here use the first-name weighting.
