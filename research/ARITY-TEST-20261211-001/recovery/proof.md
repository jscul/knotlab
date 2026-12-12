# Recovering a least-arity realization

**Theorem.** Given the complete list of $m$ distinct missing Boolean words on $n\ge3$ measured names, the least possible maximum arity can be found by a subset algorithm. For **each fixed cap $r\ge3$**, deciding whether arity at most $r$ suffices and constructing a witness both take polynomial time in $n,m$. In particular, at cap three one can repeatedly compress **any** permitted pair. The proof also shows that every permitted split belongs to some optimal tree. A specified family of mutually conflicting splits need not belong to one tree.

Use the [tree characterization](../criterion.md). Let $M$ denote the nonempty missing list. K2 means no two of its words differ in just one coordinate. At a split $A\mid B$ collect the set of $B$-patterns accompanying each occupied $A$-pattern. There must be at most two distinct nonempty sets, disjoint if there are two. Grouping equal sets gives the unique rectangles, up to labeling,
$$
                     M=\bigcup_{t\in T} L_t\times R_t ,
           \qquad T=\{0\}\ \text{or}\ \{0,1\}.
$$
Both side families are disjoint. Sorting the actual projections and grouping their supports tests this in polynomial time in the list length without materializing either coordinate cube.

## A subset algorithm for unrestricted arity

Anchor one measured leaf and use masks on the other $n-1$ names. Precompute permission of every nonempty mask as a split against its full complement, which always includes the anchor. At a proposed cap $r$, an arm on $A$ has its own permitted parent link, and is either a single leaf or a vertex with between two and $r-1$ child arms partitioning $A$. Suppressing a degree-two vertex preserves its split, so this describes all candidate trees.

In increasing mask size compute $f(A)$, whether $A$ can be one arm, and $c(A)$, the fewest realizable arms partitioning $A$, with infinity allowed. Singletons have $f=1,c=1$ by K2. For $|A|\ge2$ put
$$
     c_2(A)=\min_{\varnothing\ne D\subsetneq A,\ f(D)=1}
                         \bigl(1+c(A\setminus D)\bigr).
$$
This counts partitions with at least two parts. Set $f(A)=1$ precisely when the split is permitted and $c_2(A)\le r-1$. Set $c(A)=1$ in that case and $c(A)=c_2(A)$ otherwise. Induction on $|A|$ proves the two meanings simultaneously. The mask of all nonanchor leaves must be one arm. Keeping the minimizing parts recovers the tree. The cap ranges from 3 to $n$, with the star giving the upper endpoint. Permission preprocessing costs $2^{n-1}\operatorname{poly}(n,m)$. A threshold pass uses $O(3^{n-1})$ subset comparisons and $O(2^{n-1})$ stored entries. Binary search on the cap gives the minimum.

## Imposing any one permitted split

Suppose $|A|,|B|\ge2$ and their split is permitted. Give the two resulting lists one new class name apiece:
$$
  M_A=\{(\ell,t):\ell\in L_t\},\qquad
  M_B=\{(t,b):b\in R_t\}.
$$
Each is a nonempty missing list with no two words differing in one coordinate. This follows for a fixed $t$ by appending a common representative from the other side. Across the two labels it follows from disjointness on the side retained.

Trees for these two lists join by removing the two class leaves and connecting their former neighbors. The new link realizes the prescribed split. At any inherited split, replace a class value on the side that contained its leaf by all words representing that value on the opposite piece. Distinct old side words expand to disjoint sets of new ones, because the representative families are disjoint. Hence the inherited rectangles are still permitted. No local degree increases.

For the converse start with **any** permitted tree for $M$ of maximum degree $r$. Fixing a coordinate to a particular value preserves every surviving split. Intersect its rectangles with the slice, delete empty rectangles and project away any fixed coordinate to be removed. That projection is injective on the fixed slice. Prune its leaf and suppress resulting vertices of degree two. Each remaining split comes from one in the old tree. We use the following second operation.

**Deleting a copy of the class bit.** Suppose two leaves $a,b$ carry a common variable bit $t$, allowing independent flips of the two letter conventions. Assume that the remaining coordinates also distinguish the two classes, meaning their two sets of words are disjoint. Then one can delete $b$, keep $a$ as the class bit, and obtain a permitted tree of no greater maximum degree.

On the path from $a$ to $b$ list the internal vertices $1,\ldots,k$. Let $J_i$ consist of all leaves in the branches attached off that path at vertex $i$. At a path cut $a$ and $b$ are on opposite sides. Every nonempty rectangle has just one value of $t$, since crossing two different values would violate their copy relation. Both values occur, so there is exactly one rectangle for each. For fixed $t$ the relation on the $J_i$ therefore factors across every prefix cut. It follows that it is $\prod_i Q_{i,t}$, where $Q_{i,t}$ is its projection to $J_i$. Indeed the first cut separates $J_1$, and projecting away $J_1$ retains each subsequent prefix factorization. Iterate. This also covers the one-vertex path with no internal cut.

Since the two full products on the remaining coordinates are disjoint, some $J_i$ has disjoint $Q_{i,0},Q_{i,1}$. Rearrange the path vertices with their attached branches intact, placing this particular group at the end opposite $a$. Delete $b$ there. Every new cut along the path has $a$ identifying $t$ on one side and this entire distinguished group identifying $t$ on the other. The product formula gives exactly the two required rectangles. At a cut inside or attaching an off-path branch, the two original copies were on the same side. Erasing $b$ on that side is injective because $a$ is retained, and the off-branch leaf set does not change under the rearrangement. Such cuts therefore remain permitted too. No vertex gains an incidence, and a new degree-two vertex can be suppressed. This proves the operation even when one path vertex has several off-path branches. A combined group $J_i$ need not itself have been separated by any single link in the starting tree.

To recover $M_B$ when both rectangles occur, choose $p\in L_0,q\in L_1$ of minimum Hamming distance over all cross-class pairs. Fix their common coordinates. Only $p$ and $q$ remain as possible $A$-patterns. Indeed on the differing coordinates they are opposite at every place. A third pattern $w$ there has distance strictly less than $d(p,q)$ to each of $p,q$, contradicting minimality of its distance to the representative of the opposite class. Thus every unfixed $A$-coordinate is a copy of the same class bit up to a flip. If there is just one such coordinate, retain it. Otherwise apply the copy deletion until one remains. At every deletion the unchanged $B$ coordinates distinguish the two classes by disjointness of $R_0,R_1$. Relabeling the retained bit gives exactly $M_B$. The same argument with $A,B$ exchanged gives $M_A$.

For a single rectangle pin all of $A$ to one representative and erase all but one of its fixed leaves. Relabel the one remaining constant to zero, producing $M_B$. The reverse gives $M_A$. Together with joining the two trees, this proves the exact equality
$$
                  \operatorname{arity}(M)
                = \max\{\operatorname{arity}(M_A),\operatorname{arity}(M_B)\}.
$$
All three lists in this display have at least three measured names. The artificial class labels are used in recovery and become a single genuine twice-used name in the physical witness, by the reversal at one endpoint in the tree characterization.

## Polynomial recovery at any fixed cap

At $n\le r$ use a star. Otherwise a permitted tree of cap $r$, if it exists, has a terminal vertex in the tree of its internal vertices. It has between two and $r-1$ immediate measured leaves on one side, with at least two measured leaves elsewhere. Hence at least one permitted split $A\mid B$ with $2\le|A|\le r-1$ must exist. Try the subsets in any order. If no such split exists, reject. If one exists, use the star on $A$ and its class label. It has at most $r$ places. Recurse on $M_B$, then join the witnesses. The equality above proves that choosing the first permitted subset loses no solution. The number of names strictly decreases and the compressed list has at most as many words as the previous input.

This takes $O(n^r\operatorname{poly}(n,m))$ work for fixed $r$. To reconstruct the physical tables, label the chosen tree's links for each listed word, collect the incident label tuples at every internal vertex, and apply the single-end reversals of the physical construction. Each local table has at most $2^r$ rows even if its whole allowed list is requested. In particular the cap-three search tests only pairs, requiring $O(n^3)$ pair tests over all rounds. It works with a fixed column, an independent factor, or a pair whose two classes contain only antipodal representatives. It needs no promise of a unique tree. The unrestricted subset algorithm does not give a polynomial bound when the sought cap grows with the input.

## Cartesian factors and their physical connection

Independent factors need not be extracted for this algorithm. They can also be found in polynomial time on a sparse list. A set $D$ is a factor split precisely when
$$
                     |M|=|\pi_D M|\,|\pi_{\bar D}M|.
$$
Equivalently one may replace the $D$ coordinates of any listed word by those of any other listed word. Factor splits are closed under complements, and under intersections by first copying the second set, then copying the first set from the result back into the starting word. The atoms of this finite algebra of coordinate sets give the unique finest product partition. The product across its parts follows by successive independent copying.

Here is an algorithm that finds those atoms without listing all subsets. For one word all coordinates are singleton factors. Otherwise choose a nonconstant coordinate $v$ and take its smaller nonempty value slice $Q$, dropping $v$. Recursively find the prime parts of $Q$. For each such part $D$, test the displayed cardinality equality in the full $M$. Every prime part of $M$ away from $v$ survives intact in $Q$, since the pin affects only its independent complement. Its own projected relation is unchanged and prime. Conversely a tested part passing in $M$ has exactly the same projection in $Q$, since $v$ is elsewhere and independent of that part. It cannot split further in $M$ since it was prime in $Q$. All parts away from $v$ have therefore been recovered, and the remaining coordinates comprise precisely the one part containing $v$. The recursion halves the number of words and each stage performs at most $n$ cardinality tests on distinct projections. Fixed columns cause no difficulty.

The product of two missing lists is realized by an actual connection. For two factors each on at least three names, subdivide one link in each witnessing tree and join the new subdivision vertices. Each new vertex has three places. Its missing-label table copies the old link value between its two halves and takes a fixed class value zero at the new port. At the joined link, reverse the interpretation at one endpoint exactly as in the physical construction, and take the complements of the local missing-label tables. The shared name then has two occurrences at distinct physical knots and the global missing list is exactly the product. For a two-name factor use a single ternary vertex with its two measured letters and the constant port. A singleton factor of a no-neighbor missing list fixes its letter and can be attached directly as the constant measured leaf at a subdivision vertex, or incorporated in the star if the combined list has three names. Conversely pinning either factor to one of its words and pruning its fixed leaves recovers the other factor's permitted splits. Simply placing two disconnected **physical allowed** systems side by side would multiply their allowed lists and give a different missing list.

## A necessary rearrangement and finite checks

Take seven positions in the order $a,x_1,x_2,c,y_1,y_2,b$. There are five missing words. When $a=b=c=0$, let the two $x$'s agree and the two $y$'s agree independently. When $a=b=c=1$, take all four $x,y$ positions zero. The path with endpoint leaves $a,b$ and successive off-path groups $X=(x_1,x_2),\{c\},Y=(y_1,y_2)$ has maximum degree four and permitted splits. Dropping $b$ in this order leaves the cut before $Y$ with column neighborhoods $\{00,11\}$ and $\{00\}$ on $Y$, which overlap properly. In the reordered path $X,Y,\{c\}$ the retained last leaf $c$ distinguishes the classes and every cut passes. Direct sparse-row checks verified both starting cuts, the failed cut after plain deletion, and both reordered cuts. The canonical checker with erasure by forgetting returned the 123 allowed words and passed K1–K3.

A separate check compared the unrestricted subset optimum with the maximum of the two compressed optima at **every** permitted nontrivial split of each sampled table. It used seed 8546901 and 24 lists at each size five through eight, alternating random even-word subsets with a scan of randomly ordered words that accepts a proposed word only if no neighbor was already accepted. The respective acceptance parameters were drawn from $0.06,0.13,0.24,0.5,0.82$. Across 96 nonempty tables, all 450 permitted decompositions preserved the optimum. The observed optimum counts at caps three through eight were respectively $23,2,9,19,19,24$. A six-table, five-name pilot took 0.0005 seconds and the full check took 0.054 seconds under a 192 MiB address-space cap. This finite cross-check supplements the split proof. Recovery here relies on the complete distinct missing-word list. Bounds for other observation models are addressed in the [separate observation test](../observation/proof.md).

The optional product-factor algorithm was compared with intersecting **all** passing factor splits on 180 lists at sizes three through eight, including 96 with several factors. The prime coordinate partitions agreed in every case. This used seed 22405 and included deliberately formed products. Its three-name pilot took 0.0002 seconds and the full check took 0.046 seconds under a 128 MiB cap. The [separate physical controls](../controls/check.md) enumerate all four-name readings and check 17,204 permitted pair compressions of nontrivial five-name ternary projections.
