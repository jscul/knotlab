# Recovering which knots share names from visible pair statistics

**Standard statement.** Fix any finite history of the six-name rule allowing odd words and the two constants. At each birth two distinct names occurring once are reused in a new copy, with four fresh names. Suppose each knot retains at least two names occurring once. Choose a full satisfying assignment uniformly, then reveal just the letters of the once-used names. The statistic for two different visible names is $\rho=2\Pr(\text{agreement})-1$. The restriction on visible names is a hypothesis on the history supplying the samples. [Frozen comparison](../instrument.md)

**Nearest result.** The [chain calculation](../../LEARN-PAIRING-20261211-001/proof/proof.md) identified the original pairing from complete-assignment samples using the form of one chain. Here one set of thresholds works without knowing the incidence pattern. It applies also immediately after the chain's two ends meet. Its old ends then retain three visible names each, its earlier interior knots retain two, and the new one has four.

**Theorem.** For every such history the following intervals contain the true statistics. The endpoints written as rational numbers are inclusive. The strict decimal inequalities are outward bounds proved below.

| Holders of the two visible names | Range of $\rho$ |
|---|---|
| Different, no shared name | $0\le\rho<0.003013$ |
| Different, one shared name | $1/289\le\rho<0.006130$ |
| Different, two shared names | $1/145\le\rho<0.010133$ |
| Same holder | $0.041274<\rho\le1$ |

With $v$ visible names, $O(\log(v/\delta))$ independent samples identify the entire physical incidence up to renaming hidden names and knots with probability at least $1-\delta$. Consequently they suffice for the next menu after any specified common legal write. For fixed success probability $2/3$, the worst-case sample order $\Theta(\log v)$ is sharp even for the latter decision. Sampling is over assignments on one fixed history. No weighting of histories is needed.

## Counting full physical assignments

For bookkeeping let $G$ have one vertex per physical knot, with one edge per shared name. A new vertex has two edges to earlier vertices, possibly two to the same vertex. There are no loops, the multiplicity between two vertices is at most two, and a vertex $u$ has degree $d_u=6-p_u\le4$ where $p_u\ge2$ is its number of visible names. Counts of edges include repeated joins. For every nonempty vertex subset $W$,

$$
 e(W)\le 2(|W|-1).
$$

The earliest member of $W$ has no incoming edge from within $W$ and each later member has at most two. Globally there are $2(n-1)$ edges for $n$ knots, and hence $v=2n+4$ visible names.

Let $S$ be exactly the set of knots taking a constant word. They are distinct alternatives to the odd words since the arity is six. Write $e(S)$ for the number of edges with both ends in $S$ and $c(S)$ for the number of its connected components, with both zero at the empty set. Give each component one common letter. Edges between it and an odd knot then have fixed letters. Each edge between two odd knots has an arbitrary letter. At an odd knot $u$ there are exactly $2^{p_u-1}$ completions of its visible word regardless of the prescribed shared letters. Thus the number of assignments with exactly this $S$ is

$$
 2^{c(S)+ e(V\setminus S)+\sum_{u\notin S}(p_u-1)}.
$$

Dividing by the count at $S=\varnothing$ gives the relative weight

$$
 w(S)=2^{-5|S|+e(S)+c(S)},\qquad Z(G)=\sum_{S\subseteq V}w(S).
$$

Indeed the degrees at vertices of $S$ count each internal edge twice and each edge leaving $S$ once. Conditional on $S$, the component letters and all odd-to-odd edge letters are independent fair bits. Given these, the odd knots choose their own visible completions independently and uniformly.

Write $s_x=(-1)^x$ for a visible spin, so $\rho=\mathbb E[s_xs_y]$. At an odd knot with at least two visible names a single visible spin has conditional mean zero given all shared letters. Consequently, when the two names have different holders $u,v$,

$$
 \rho=\Pr(u,v\text{ belong to the same connected component of }S).
$$

When the holders coincide at $u$ and $p_u\ge3$, two specified visible bits at an odd knot are uniform together, so $\rho=\Pr(u\in S)$. For $p_u=2$ the two spins at an odd knot have product minus the product of the four shared spins, since the six spins have product $-1$. If any neighbor is odd, a free odd-to-odd edge spin averages this product to zero. If all neighbors are constant, the product averages to one precisely when $u$ has an even number of edges to each component of $S$. In particular the exact correction is

$$
 \rho=\Pr(u\in S)-
 \Pr\big(u\notin S,\ N(u)\subseteq S,\
          \text{each component of }S\text{ meets }u\text{ an even number of times}\big).
$$

Here $N(u)$ counts distinct neighbors. Parallel shared names still contribute separately to the spin product.

## Bounding the probability of a constant component

With the status of every other vertex fixed, suppose $u$ has $k$ edges to $h$ distinct components of the constant set. Its odds of being constant against being odd are $2^{k-h}/16$. It adds $k$ internal edges and changes the number of components by $1-h$. Since $k\ge h$, the conditional probability that $u$ is constant is at least $1/17$. This remains true after prescribing only some of the other statuses, by averaging. It follows that the chance all vertices of any specified set of size $m$ are odd is at most $(16/17)^m$.

For a nonempty connected vertex set $T$, let $N(T)$ be the distinct adjacent vertices outside it. The chance that $T$ is exactly one component of $S$ equals

$$
 w(T)\frac{Z(G-(T\cup N(T)))}{Z(G)}
 \ \le\ \frac{2^{e(T)-|T|+1}}{17^{|T|}}
                 \left(\frac{16}{17}\right)^{|N(T)|}.
$$

The quotient is the probability that $T\cup N(T)$ are all odd. Inserting the full $T$ into any such configuration multiplies its weight by $w(T)$. The remaining constant subsets have exactly their own weights in the indicated induced graph. These statements follow directly from the formula for $w$.

Put $a=11/10$ and let $b(P)$ count edges from $P$ to its complement. For every nonempty connected $P$ we claim

$$
 \Pr(P\subseteq S)\le \frac{2^{e(P)-|P|+1}}{17^{|P|}}\,a^{b(P)}. \tag{1}
$$

Sum the preceding component bound over connected $T\supseteq P$. To do this, start with $P$ included and inspect vertices in a fixed order among the undecided neighbors of the included set. If the next vertex has $k$ edges to the included set, excluding it contributes $16/17$, and including it contributes $2^{k-1}/17$. The latter is the change in the first factor of the bound. At a terminal choice the excluded vertices are exactly $N(T)$. The rule inspects each connected completion once, with precisely its displayed weight.

During this exploration let $b$ count edges from included vertices to **undecided** vertices. Exclusion changes $b$ to $b-k$. Inclusion changes it to at most $b+4-2k$, since the new vertex contributes at most $4-k$ further edges to undecided vertices. Thus the remaining sum of branch factors is at most $a^b$, by backward induction on the number of undecided vertices. The terminal factor is one, and at a branching vertex the required inequality is

$$
 \frac{16a^{-k}+2^{k-1}a^{4-2k}}{17}\le1,\quad 1\le k\le4.
$$

The four left sides are $17331/18700$, $1842/2057$, $1200/1331$ and $240000/248897$. This proves (1). It also holds for the same weights on any induced subgraph of $G$, since the degree bound persists there.

## One or two shared names

Suppose distinct holders $u,v$ share $m\in\{1,2\}$ names. They belong to one constant component precisely when both are constant. The lower probability bound for each single activation gives $\rho\ge1/289$. For $m=2$ condition on all other statuses and write $w_{ij}$ for the relative weights of the four choices at $u,v$, with one denoting constant. When the other endpoint is constant there are at least two links to its one component. Thus $k-h\ge1$ in the odds calculation, giving $w_{10},w_{01}\le8w_{11}$. Also $w_{00}\le16w_{10}\le128w_{11}$. After normalization the conditional probability of both constant is at least $1/(128+8+8+1)=1/145$, hence so is the unconditional one. The two-knot history attains that lower bound.

For the upper bound use $P=\{u,v\}$ in (1), with $e(P)=m$ and $b(P)\le8-2m$. Thus

$$
 \rho\le \frac{2^{m-1}a^{8-2m}}{289}.
$$

The two upper bounds are $a^6/289$ and $2a^4/289$.

## No shared name

For nonadjacent $u,v$ to belong to one constant component there must be a shortest path of constant vertices between them. It has $\ell\ge2$ edges and no joins between nonconsecutive vertices, since such a join shortens this very path. Parallel joins between consecutive vertices are permitted. For any such sequence of vertices $P$, let $D$ count the steps with two parallel choices. Then $e(P)=\ell+D$, $|P|=\ell+1$, and $b(P)\le 2\ell+4-2D$. By (1) its inclusion probability is bounded by

$$
 \frac{a^{2\ell+4}}{17^{\ell+1}}\frac{2^D}{a^{2D}}.
$$

For $\ell=2$ let $t$ be the number of distinct common neighbors and $m_j,n_j$ their respective edge multiplicities to $u,v$. Here $t\le4$. If $t=4$ every multiplicity is one by the degree bound. Otherwise the subset formed by $u,v$ and the $t$ neighbors has at most $2(t+1)$ internal edges. Consequently $\sum_j(m_j+n_j-2)\le2$. The contribution to the path count above is

$$
 \sum_{j=1}^t (2/a^2)^{m_j+n_j-2}\ \le\ 2+4/a^4 .
$$

For $t\le3$, with base $2/a^2>1$, concentrating both extra occurrences at one neighbor is the largest possible sum, as $2b\le1+b^2$ for any $b$. For $t=4$ the sum is four and satisfies the same bound. The empty case contributes zero.

For $\ell\ge3$ discard $a^{-2D}\le1$ and count the edge choices on every candidate path, which accounts for $2^D$. There are at most four choices for the first edge, at most three at each of the next $\ell-2$ steps because an immediate reversal is forbidden, and at most two at the final step into the specified vertex $v$. This bounds the number by $8\cdot3^{\ell-2}$. Allowing extra walks in this upper count does not change the bound on the candidate paths. Taking the union bound and summing the geometric series, with $z=3a^2/17<1$, gives

$$
 \rho\le\frac{a^8}{17^3}
 \left(2+\frac4{a^4}+\frac{8z}{1-z}\right)
 =\frac{989347259109}{328434050000000}<0.003013.
$$

## Two names of one holder

The remaining issue is the subtraction when $p_u=2$. In any induced remaining graph (1) at a single vertex bounds its activation probability by $a^4/17$. For two distinct vertices $v,w$ of the full graph, the chance both are constant in **different** components is at most $(a^4/17)^2$. Indeed, first condition on the exact component $T$ of $v$. If $w\in T\cup N(T)$ the specified event is impossible. Otherwise the conditional law on the remaining vertices has exactly the weights in $G-(T\cup N(T))$. Apply the single-vertex bound to $w$ there and sum over $T$, using the same bound for activation of $v$. The chance $v,w$ are in the **same** component is at most $2a^4/289$ by the three distinct-holder cases just proved.

As $p_u=2$ implies degree four and no pair of holders shares more than two names, $u$ has at least two distinct neighbors. The correction event requires any two chosen such neighbors to be constant. Therefore

$$
 \rho\ge\frac1{17}-\frac{2a^4}{289}
                         -\left(\frac{a^4}{17}\right)^2
 =\frac{1192821119}{28900000000}>0.041274.
$$

When $p_u\ge3$ the earlier lower bound $1/17$ suffices, also for the isolated seed. This proves the four stated ranges.

## From measured statistics to the next choices

Use the three fixed thresholds $13/4000$, $13/2000$ and $1/40$ in increasing order. Every permitted true value is more than $1/5000$ from its nearest threshold. Classify each pair of visible names by the interval containing its empirical mean spin product. On the event that all estimates err by less than $1/5000$, the highest interval partitions the visible names by their unique holder. Every holder appears, since each has at least two visible names. Between two recovered groups any cross pair gives the number of shared names, zero, one or two. These multiplicities and the named visible groups determine the entire family of six-name constraints. Assign one distinct hidden name to each indicated shared occurrence between holders. Different choices of those hidden labels give isomorphic physical records.

For a single pair its products in $t$ rows are independent signs. For any sign $Y$, the log moment generating function of $Y-\mathbb E Y$ and its first derivative vanish at zero. Its second derivative is the variance of a sign under the reweighted probabilities, at most one. Thus $\log\mathbb E e^{z(Y-\mathbb E Y)}\le z^2/2$. Applying the exponential Markov inequality on each side and choosing $|z|=\varepsilon$ bounds the chance of absolute error at least $\varepsilon$ by $2e^{-t\varepsilon^2/2}$. Taking a union bound over the $\binom v2$ visible pairs shows that

$$
 t\ \ge\ 2(5000)^2\log\!\left(\frac{2\binom v2}{\delta}\right)
$$

suffices. Products from different column pairs in the same row may be dependent. The decoder accumulates $O(tv^2)$ signed increments with $O(v^2\log(t+1))$ bits for the counters. Inconsistent empirical classifications can be declared a failure.

Once the physical record is known, add the specified legal knot, hide its reused names and test candidate pairs by their exact physical projections. Exhaustive enumeration of assignments suffices for this implication. The two-name visibility assumption is used at the time of sampling. The reconstructed constraints also determine later menus after legal continuations that leave fewer visible names at a knot. The sampling bound gives no running-time bound for efficient menu simulation. Birth order is extra information. For instance, start with one knot and attach two others in either order, each at a different pair of the seed's names. The same identified visible groups and shared incidences can result. Both writes are legal in either order by the doubled-chain projection, and the assignment law is identical.

For the lower bound choose the doubled chains with two groups of four visible names and $m$ pairs between them, so $v=2m+8$. All these histories retain at least two visible names per knot. Give their interior columns arbitrary fixed names, hide the matching and prescribe one common write joining the two ends. On the interior names alone its next menu is exactly the earlier matching. Indeed the missing words before the common write have every group balanced except one differing from balance by one. To remain missing after the write the two end groups must exchange this exception, forcing every interior pair to contain opposite letters. Swapping the two letters of such a pair makes an offer, while changing a single letter of each of two pairs does not. The [common-write proof](../../SIX-CHOICES-20261211-001/memory.md#one-common-write-can-disclose-an-entire-matching) supplies the exact projections. One may even disclose the two four-name groups to the observer.

There are $M=(2m-1)!!$ possible named matchings. For a uniform hidden matching, average success of any decoder with $t$ entire visible rows is at most $2^{vt}/M$. For each possible data set its conditional probability given any matching is at most one, and the probabilities of guessing the different matchings sum to at most one. Now sum over the at most $2^{vt}$ data sets. Because $\log M$ has order $m\log m$ (at least half the factors are at least $m-1$), success $2/3$ requires $\Omega(\log v)$ rows. This argument allows the decoder to use every statistic of the observations. It proves the same lower order for the stronger incidence target.

## Direct checks on small histories

Enumerating the bits of the physical names, keeping a word when every six-letter restriction has weight outside $\{2,4\}$, gives the following checks. Spin products are averaged over the retained physical words, including all full extensions of the same visible word.

| Physical history | Full satisfying assignments | Selected pair statistics |
|---|---:|---|
| Seed | 34 | Two of its names give $1/17$. |
| Two knots sharing two names | 290 | Across the knots $1/145$, within either knot $9/145$. |
| Three consecutive knots with double joins | 2,474 | Nonadjacent ends give $1/1237$, adjacent knots $9/1237$, the two visible names in the middle $77/1237$. |
| Two knots sharing two names, then one knot meeting both | 2,466 | A single join gives $5/1233$, the double join $9/1233$. |

In the three-knot double chain the middle knot is constant with probability $81/1237$. The two ends are constant with the middle odd with probability $4/1237$. Both incident multiplicities are even. The difference reproduces the measured $77/1237$ and exhibits the nonzero correction at two remaining names.

With just one visible name at an odd knot, its sign is fixed by the shared letters. The conditional cancellation used for distinct holders therefore depends on the two-visible-name hypothesis.
