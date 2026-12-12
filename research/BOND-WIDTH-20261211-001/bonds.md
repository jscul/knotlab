# Which readings are the bonds?

**Finite theorem.** In the [two-input law](instrument.md) with $r\ge5$, use a vertex per written knot. Join two vertices for each name they share, keeping parallel names distinct. Join a name occurring once to an auxiliary outside vertex. This is bookkeeping. The bonds defined from the allowed assignments alone are exactly the **nonempty minimal disconnecting sets** of the resulting graph. Moreover, for two distinct physical names $x,y$ at $d$ steps apart,
$$
 (r-4)d+3\ \le\ \text{bond distance}(x,y)\ \le\ (r-2)d+1.
$$
Both bounds are attained at every $d\ge1$. In particular the table of numerical pair distances recovers all the original supports. The result requires no ordering of them from the observer.

## Allowed assignments first

A set of names has a missing word when some assignment on it cannot be completed to all physical names. A minimal such set automatically satisfies K2. K3 follows from a solution on the whole record. We verify the minimum size below.

Take any nonempty connected set $S$ of ordinary vertices, and let $\partial S$ consist of the names with just one end in $S$, including the links to the outside. The subsystem on $S$ has a missing word on $\partial S$. Otherwise prescribe the entire exterior of the full record arbitrarily. Each remaining component of ordinary vertices has a name shared with $S$, still free. Fix all other unassigned names except one such free name and the names on a spanning tree of that component. Work towards the free name, satisfying each knot at its last unassigned place by K2. Now extend through $S$ by the supposed freedom of its boundary. This would free the entire exterior of the full record, contrary to the test for legal growth. When $S$ is the whole record the contradiction is immediate.

Conversely let $F$ be a set of prescribed physical names. If deleting the corresponding links leaves every vertex connected to the outside, every component under unprescribed ordinary links still has a free exterior name. The same tree argument completes every prescription. If deletion disconnects the graph, the boundary of any remaining component away from the outside lies in $F$ and has a missing word by the previous paragraph. Thus the minimal constrained sets are precisely the minimal disconnecting sets. A boundary is minimal exactly when both sides are connected. Indeed either disconnected side gives a smaller nonempty boundary, and when both are connected restoring one crossing joins them. For such a boundary its entire relation is just the relation forced by its ordinary side. The other side can extend every boundary assignment since every ordinary component there has access to a free exterior letter. This reasoning uses the global binding condition in addition to the single-place completion property.

## Counting names on a shortest route

Among any $m\ge1$ ordinary vertices there are at most $2(m-1)$ internal names. Each after the first in birth order brought at most two from the earlier ones. Thus the size of any boundary with $m$ vertices on its ordinary side is at least $(r-4)m+4$. This is at least $r$, so the minimum arity causes no exceptions. If a bond contains both names, its connected ordinary side gives a route from one to the other using at most $m$ knots. Hence $m\ge d$. Subtract one for the stated lower bound.

Choose a shortest sequence of knots from $x$ to $y$. It uses $d$ distinct vertices. Its first vertex is the only one in the sequence holding $x$, and likewise at the last for $y$, since any other occurrence shortens the route. The boundary of the sequence therefore contains both names. It has size at most $rd-2(d-1)$. To be a bond the opposite side must still be connected.

Suppose a nonempty component $D$ of size $m$ were left away from the outside. All its external links meet the route. Consider the part of the route from its first to its last such meeting, inclusive, containing $p$ vertices. Going through $D$ instead would take at most $m+2$ vertices including the two ends, so $p\le m+2$. Write $e(D)$ for the number of internal links of $D$. Together $D$ and that route segment have at least
$$
 rm-e(D)+p-1\ge(r-2)m+p+1
$$
internal names. There can be at most $2(m+p-1)$, so $p\ge(r-4)m+3$, impossible for $r\ge5$. This excludes the earlier [problem of a detached group](prior_work.md), including the case of a single point of attachment. The upper bound follows. At $d=1$ this argument also shows that each written support retains its full original local relation.

## Sharpness

A chain using two names of its immediate predecessor at every birth attains the lower bound between loose names at its ends. For the other extreme take a sequence $u_1,\ldots,u_d$. Between $u_i$ and $u_{i+1}$ first attach a helper $a_i$ by two names from $u_i$, then $b_i$ by two names from $a_i$. Make $u_{i+1}$ using one name each from $u_i$ and $b_i$. No holder needs more than five places for all its shared names. Choose one loose name at each end. Every connected ordinary side containing their holders contains all $u_i$. These alone give size $(r-2)d+2$. Adding just $a_i$, just $b_i$, or both changes this by $r-4,r-2,2r-10$ respectively, all nonnegative. This attains the upper bound. For $d=1$ use two different names at the seed. A pure parity primitive witnesses legality at all these arities. Adding the local equations cancels every shared name, leaving a prescribed parity on the exterior. Every one-letter omission extends by the tree argument.

Both extremes also occur under the odd-or-constant rules at six and eight. At either arity one can shorten each detour to the single helper $a_i$ attached twice to $u_i$, taking one name from $a_i$ and one from $u_i$ to make $u_{i+1}$. The cost of including the helper is $r-6\ge0$.

* On the doubled chain use mixed visible pins at every knot, with total parity different from the number of knots. Each has at least two visible names and the ends have at least four, so choose the overall parity at one end. This removes the constants everywhere and leaves an impossible sum.
* For the single-helper history at eight each holder has at least three visible names. The same test applies.
* At six and $d\ge2$ give $u_1$ a visible triple of weight two and each helper a visible triple of weight one. Give every intermediate $u_i$ its single visible bit one. The three outgoing shared bits of $u_1$ must have odd sum, and the helper's three hidden bits must have even sum. Thus the two bits going to $u_2$ are mixed. Each intermediate $u_i$ then has a mixed input, so it cannot be constant. With that bit one, the outgoing three bits again have odd sum. Hence the last input is mixed. Four visible letters of weight one at the last knot demand an equal input. These pins are impossible.

In every case a missing word at the end certifies all earlier prefixes. A completely free exterior at any one prefix would remain free, since the next knot can always be filled from its output letters by K2. Solutions exist throughout and any one-letter omission extends as above.

## Recovery without the birth record

The two bounds say $x,y$ share a physical knot exactly when their distance is $r-1$. One can even read $r$ from the minimum. Every physical support is therefore a set of $r$ mutually co-knotted names. Conversely represent each name by the one or two **ordinary** holders in which it occurs. Pairwise intersecting sets of size at most two either have a common holder or are pairs among three holders. To see the latter, two pairs with just one common holder force a set avoiding that holder to be the pair of their other two holders. Any set meeting all three is one of these same pairs. Parallel copies count, but at most four shared names can lie among three holders by the birth count. Thus any $r$ mutually co-knotted names with $r\ge5$ must be the complete support of one knot. Neither the initial member nor its assignment table is asserted recoverable from distance alone.
