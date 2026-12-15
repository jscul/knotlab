# How many earlier causes can matter after their outputs have been spent?

**Result.** Use the [unchanged rule and weighting](../context.md) from one knot. Each time a payment removes a meeting of two surviving names, consider that **one** meeting. Mark earlier payments satisfying all these conditions.

* Just before the earlier payment its part had at most $B$ names. All six names it issued were spent before the final payment.
* Change that payment alone to a different legal pair **in the same part**. Keep every later input and its order, matching the changed issue by slot. Every payment through the final one must still be legal. The very same watch must be offered both before and after the final payment on this replay.
* For each mark choose one extra input of its rival, meaning a name the actual pair did not use. Require these chosen names to be different across the marks. We count each actual payment at most once. Simultaneous changes need not be legal.

Let $J_n(B)$ be the largest such count through birth $n$, allowing the watch, earlier payments, rivals and extra names to be chosen in hindsight. For every fixed integer $B\ge14$, almost surely for all sufficiently large $n$,

$$
 c\,\frac{\log n}{\log\log n}\ \le\ J_n(B)\
 \le\ (1+o(1))\frac{\log n}{\log\log n}
$$

for some deterministic $c>0$. The lower examples even allow every combination of changes. Each actual mark is itself a loss, and changing it alone keeps the watched meeting open at **every** later listed loss. All six of its outputs have already been spent by the next such loss.

The [previous maximum](../../PASS-THE-ODDS-20261214-001/free/proof.md) concerns **omissions**. Every omitted issue had to remain untouched. Here all those omissions fail on absent inputs. A different name is at risk instead. The [two-supplier example](../supplier/proof.md) illustrates why requiring different extra names is a restriction. Two separate comparisons there can reuse one old spare. The theorem is about different extra inputs, including any collection of individually effective rivals also payable together on the same later tape. The sharper estimate requires distinct extra names. A separate logarithmic bound below allows arbitrary reuse.

## Counting all possibilities at once

At total size $N$ the family of a part consists of everything subsequently made from that part, retaining **all** divisions. Its size $m$ gains four with probability $m/N$ and otherwise stays fixed. By the [part and product rules](../context.md), each marked part must contain the ancestry of the final payment. The rival is internal to the earlier part. Outside that family nothing can change in the replay. In particular the final payment could not acquire a different effect there. The chronological list is therefore nested, even if no one preceding loss is needed for the very next one. Each chosen extra must remain untouched on the actual tape through the test. Its first later use would require an input already spent in the comparison.

Count a larger collection. Allow any chronological list of marks at prepayment sizes at most $B$, nested as above. At each mark choose any one then-present name in that part outside the actual pair and different from all previously chosen names. Keep the list alive until any chosen name is spent. Demand no evidence of any rival or final loss yet. Write $S_j$ for the sum over all live lists of length $j$ of their latest family sizes, measured now. Put $S_0=N$ and $G=B(B+4)$.

For one old list of size $m$, the first name alone kills it with probability at least $j/N$. Its expected increase counting death as zero is at most $(4-j)m/N$. This uses the full growth allowance even on a killing draw. New length-$j$ lists extend old length-$(j-1)$ lists. A predecessor family of size $m$ is served with chance $m/N$. There are at most $B$ choices of extra and at most $B+4$ names in each new family. No independence of lists is assumed. With $S'_j$ measured one birth later,

$$
 \mathbb E[S'_j\mid\text{past}]\ \le\
 (1+(4-j)/N)S_j+G S_{j-1}/N.
$$

Thus $\mathbb E S_j\le N G^j/j!$ simultaneously at each birth. It starts true. For $j\le N+4$ substitution gives $(N+4)G^j/j!$, and for larger $j$ there are not enough distinct names. Count also lists that were created but have since died. Their expected number **created** at any step is at most $B\,\mathbb E S_{j-1}/N$. Consequently

$$
 \Pr[J_n(B)\ge j]\ \le\ \min\{1,\ nB G^{j-1}/(j-1)!\}.
$$

One list suffices, regardless of how many watches or final times it explains. For $n=2^i$ and $j$ rounded up from $(1+\epsilon)\log n/\log\log n$, the log of the second bound is $-\epsilon\log n+o(\log n)$ by summing logarithms. The tail sum tends to zero. Use monotonicity between successive powers of two, then positive rational $\epsilon$ decreasing to zero. This proves the upper bound. The calculation did not need the earlier outputs spent. If each extra can instead be used at most $d$ times for fixed $d$, select one mark per different extra, giving an upper bound multiplied by $d$.

**Two relaxations.** For distinct extras even a bound on the geometric mean of the actual factors $s(s+4)$ suffices. Weight each prefix by the product of $1/[s(s+4)]$ at its own marks, summing mass times size in $S_j$. The extension term now has coefficient one in place of $G$, even with unbounded sizes, and expected total weight newly created at any step is at most $1/(j-1)!$. Therefore the chance of a length-$j$ list by $n$ with product at most $G^j$ is at most $nG^j/(j-1)!$. This gives the same leading upper coefficient for fixed $G$.

For **arbitrary reuse** of one or many extras, a weaker bound still follows. In every current part count the payments at sizes at most $B$ on its ancestry, including all the payments in an undivided part, and call that count $r$. On division give the updated count to all children. Sum $s\,2^r$ over parts of sizes $s$, giving $Z$. Service of one part increases $Z$ by $(s+8)2^r$ when $s\le B$ and $4\cdot 2^r$ otherwise. Hence the conditional mean of the new $Z$ is at most $(1+(B+8)/N)Z$. From $Z=8$ the mean grows at most as $O_B((n+1)^{(B+8)/4})$, by taking logs of the product. The sum never falls. A watch with $j$ such earlier causes requires $Z\ge2^j$, since all are ancestors of its paying part. At powers of two the probability of more than $((B+8)/4+1)\log_2 n$ ancestors has a summable bound. Thus even without distinct extras the maximum is $O_B(\log n)$ almost surely. Sharpness here is open. This argument counts ancestry as an upper bound only.

## A legal replacement at each earlier payment

Start with an independent mixed even six. Apply the [four payments](../../PASS-THE-ODDS-20261214-001/switch/proof.md) as follows. On the current mixed six make two doubles to issue $U,V$, leaving two names $T$. Cross $(U_1,V_1)$ for $W$, with legal rival $(U_1,U_2)$. Watch one member of $T$ against $U_3$. Before paying $T$ to obtain the new source, spend **all** of $W$ in three disjoint doubles on its slots in order. No other new groups are used. Start again on the six from $T$.

Here is why those payments work in every comparison. Write $b$ for the possibility of odd parity on the current source in some missing word. Its exterior sees only its parity, in addition to the requirement of mixing. The two remaining names $T$ have parity $t$. Before the third payment the condition on mixed $U,V$ is $(t=1\lor p(U)=0\lor p(V)=0)$ and source parity $t+p(U)+p(V)$. After a cross put $n=p(U')+p(V')+p(W)$ with the two mixed remainders. The condition becomes $(t=1\lor n=0)$ and source parity $1+t+n$. So with only even input $T$ must be opposite and the watch is lost. With odd input $t=n$ can flip together. The watch was available before the cross in both cases by taking $V$ even and keeping unwatched letters mixed. Paying $T$ gives the next source parity $1+t$, with odd possible exactly if $b=1$. On the double in $U$ take $V$ even, leave the remaining four of $U$ mixed and use $p(W)$ to fit the incoming parity. Both $t$ are possible and the watch can flip, so an odd next source is always possible. These payments and all their rivals are legal by the two-completion test.

On either route $W$ enters as $M(W)H(p(W),e)$. Paying its three pairs issues three mixed sixes of parities $z_i$ and replaces this condition by

$$
 (z_1,z_2,z_3)\ne(1,1,1),\qquad H(1+z_1+z_2+z_3,e).
$$

Every old completion mixes if at least one old pair is opposite. Otherwise a constant completion exists. Each old parity can be realized, and one realization works for both words of any outside meeting since global parity is fixed and only the two outside names flip. Every intermediate double is legal. Complete to one allowed triple of new parities and work backwards by the payment test. All restrictions on later watched inputs are therefore exactly as before the spending. New mixed sixes enter through their parity in turn.

Thus the one-bit update is $b'=b\lor r$ where $r$ records use of the rival. Starting at zero and using actual crosses, every watch is lost. Any single change preserves every later watch, on the **same** later inputs. Each reserve $U_2$ is new and separate. All subsets of changes are payable, although changing two has the same eventual effect as changing one. Literal omission cannot even pay the first pair of $W$. This is dependence on many decisions with only one surviving answer.

## Full competition and the two kinds of repetition

On actual crosses the new source is an independent mixed even six. The seven actual acting sizes are bounded by 24. The first three are $6,10,14$, the released pair remains separate, and on its other side at most $16,20,24$ names can pay the three doubles. Redeeming the pair costs a service of a two-name part. For $k$ complete rounds followed by the next three payments, specify physical slots in advance. Require these to be the **entire** next $7k+3$ services of the original family, including every separated descendant. This pays for work that could compete in a part disconnected only on the actual route. Other families separate at entry can do anything at any time. Their histories are identical in every replay. At service $i$ from zero there are $6+4i$ names in this family, and every possible partner in the selected part competes. Thus with some constant $C$ the trial chance is at least

$$
 \prod_{i=0}^{7k+2}\frac{2}{23(6+4i)}
 \ \ge\ \exp(-7k\log k-Ck)\qquad(k\ge2).
$$

The [independent trial argument](../../PASS-THE-ODDS-20261214-001/free/proof.md) applies without changing the drawing. In detail, give each eligible name rate one. The birth order is the prescribed weighting and independent of the holding times of the whole family, whose size increases by four at each internal payment. By the separate-sibling construction and its growth estimate there are constants $T<\infty$, $\rho>1$ and, almost surely, some finite starting time $t_0$ with at least $\rho^j/2$ reserved independent even sixes by $t_0+jT$ in each sufficiently large generation $j$. The selection uses none of the reserved futures. One can apply the argument separately to each possible initial multiplying family on its own growth event, then discard a countable union of null sets.

Take $k=\lfloor\eta j/\log j\rfloor$ with $7\eta<\log\rho$. The expected duration of the trial is $\sum_{i=0}^{7k+2}1/(6+4i)=O(\log k)$, so at least half its probability completes within another $j$ auxiliary time units for large $j$. Conditional on designation of these reserves the probability all fail is bounded by $\exp[-\rho^j\exp(-7k\log k-Ck)/4]$, summable in $j$. The time at physical birth $n$ is $(1/4+o(1))\log n$ almost surely by the same holding-time argument. Taking $j=\lfloor\log n/[8(T+1)]\rfloor$ gives the lower bound claimed. Auxiliary time is only a way of calculating the probabilities.

**With new private choices every round.** The [collective return](../collective/proof.md) gives the same order for an explicitly different route. For each actual round take two new A choices, pay high, spend its six and redeem the old pair. In the replay replace one high by the older same-part alternative sharing one payer. Its other input $B_6$ is fresh in that round and is never requested again. This keeps every subsequent watch offered. The actual paying part at the high has size 54. The entire actual round has 28 payments, maximum acting size 58, and leaves the same independent starting six. Thus for $B\ge54$ one can even demand this sequence in the lower bound. Replace 7 by 28, the final three by 24, and 23 by 57 in the trial estimate. The powers of $k$ change but the order of the maximum does not. This statement counts finite histories present in a single unrestricted run. It supplies the individual roles and the pattern of payments to look for.

**From one start.** Either route can be specified for ever from one reachable even six. Repeating their common opening at successive sources requires each time that after a first double, the next service there use two of the remaining four old names. On an even start there are only six such choices among 45. The [collective calculation](../collective/proof.md) explains why the next source is fixed by the old pair, even allowing internal permutations. In these recipes the earlier opening and its restart cannot be sustained indefinitely with positive probability. Each fixed rival's extra name also expires almost surely, since the chances $1/(8+4i)$ of drawing it first have divergent sum. A line asking only for a new cause at each step need not keep a fixed rival available for ever. Whether **other** freely occurring payments can keep such a line alive from one origin remains open.
