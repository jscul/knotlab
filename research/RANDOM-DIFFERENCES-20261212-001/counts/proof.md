# A finite expected number under uniform first names

**Standard statement.** For the two Boolean relations and the common random extensions in [the comparison](../instrument.md), choose a uniform eligible first input and then a uniform permitted partner. The expected total number of consecutive disjoint-output comparisons in which their four inputs were mutually eligible before both extensions, and their outputs admit zero cross pairs in the first relation versus 36 in the second, is finite. In particular, almost surely only finitely many occur, even counting overlaps between successive reports.

**Nearest known result.** [Uniform first names eventually serve each eligible name](../../EIGHT-MAKERS-20261211-001/names/proof.md). This allows an infinite hierarchy of acting parts. The present result bounds service on two **successive** draws inside parts where the two preparations can still differ. The disjointness requirement concerns the two outputs of one comparison. We do not require different comparisons to be disjoint.

## Counting pairs from distinct sets

Use the [common grouping](support.md) and the [marks](../names/proof.md). The marks are used to count, never to select. Put $N=N_n=6+4n$ and $M=M_n$ for the total and marked populations before the next draw. Each first-history menu of size $m$ acts with probability $m/N$, then chooses a uniform unordered pair out of $\binom m2$. If marked, it consists of collections of mixed groups and single remaining letters $z$. A pair between different collections or touching $z$ is a between pair in the sense of the grouping. For each such menu let

$$
 D=\#\{\text{collections}\}+2|z|,\qquad R=\#\{\text{between pairs in this menu}\}.
$$

For a collection containing only one group the same definition applies. The potential is $\Phi_n=\sum mD/N$, summing over marked menus. It is finite and nonnegative.

After a draw in a marked menu, all marked successor menus together have at most $m+4$ names. Their total $D$ changes as follows, directly by the [tracking updates](../../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words).

* A between pair lowers it by at least one. Two collections combine, or one $z$ letter disappears, or two $z$ letters give one collection.
* A pair within the same group adds at most nine. At most four remaining letters go into $z$ and at most one new collection starts.
* Two different groups of the same collection leave it unchanged or lower. Any released mixed pairs are dropped from the marked population.

A collection cannot be counted twice after a split, since all pairs in it remain offered. Other menus keep their terms in the numerator. If $J$ indicates a between draw and $K$ a within-group draw, the change to the numerator is at most
$4D+(m+4)(9K-J)$
in the acting marked menu. The expected $4D$ term summed over draws is $4\Phi_n$, precisely the increase needed for the change of denominator from $N$ to $N+4$. Within the menu at most $5m/2$ pairs are within-group. Thus $(m+4)\Pr(K\mid m)\le 5(m+4)/(m-1)\le30$. Here conditioning on $m$ means selection of that particular menu. Also
$(m/N)(m+4)\Pr(J\mid m)=2(m+4)R/[N(m-1)]\ge 2R/N$.
Consequently

$$
 \mathbb E(\Phi_{n+1}\mid\mathcal F_n)
 \le \Phi_n + \frac{270 M-2\sum R}{N(N+4)}.
$$

The mark calculation proves $\sum_n\mathbb E[M_n/N_n^2]<\infty$. Telescope the last inequality in expectation using $\Phi_n\ge0$ and $N+4\le2N$. This gives
$\sum_n\mathbb E[\sum R/N_n^2]<\infty$.

## Two successive draws

A new report requires both old pairs in a single marked menu at stage $n$. There are three possibilities for its first draw.

1. **Between sets or within one group.** The chance of this first draw in the specified menu is at most $(m/N)(R+5m/2)/\binom m2$. The second draw must be among descendants of that menu. Whatever the split, its chance is at most $(m+4)/(N+4)$. The product is at most a constant times $(R+m)/N^2$. This includes all four inputs lying in a single group.
2. **From different groups in one collection, with a report still possible.** At least three sets of the earlier partition must be hit by the [four-input bound](support.md). The second draw must therefore use one of the $R$ old between pairs. After the first draw the menu, apart from at most two released mixed pairs, is still complete. Indeed in this update the old argument for the collection parity is replaced by the new one plus a constant. All other arguments remain unchanged. The new collection contains the fresh six and realizes either parity. Hence every old two-argument flip among the collections and $z$ letters persists, and the tracking offer calculation gives every pair between their remaining names. The resulting menu has size $m'=m+4-2d\ge m$, for $d\in\{0,1,2\}$ released pairs. Neither released pair supplies a between pair. The two-draw probability is at most
$$
 \frac mN\frac{2R}{(N+4)(m'-1)}
 \le \frac{4R}{N^2}.
$$
3. **Unmarked, or a second draw outside the original menu.** No new difference can result. Each unmarked family has identical offers in both preparations. Two originally separate menus already lacked the tested input meetings.

Summing over the marked menus and the stages now bounds the expected number of new reports by a constant times $\sum_n\mathbb E[(M_n+\sum R)/N_n^2]$, which is finite. This includes genuine transfers as a subset. It does not bound comparisons that merely show an earlier separation again, nor the number of differences one might see by discarding intervening births.
