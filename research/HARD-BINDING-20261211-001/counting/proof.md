# Counting hidden completions of a possible word

**Standard statement.** For the eight-name primitive, counting the completing assignments of a specified possible boundary word on a promised legal history admits a polynomial-time Turing reduction from counting the satisfying assignments of an arbitrary CNF. Every oracle call below has a legal prefix at every birth and a possible input word. Counting uses the actual hidden names once each. [Registered question](../instrument.md)

**Nearest comparison.** The [eight-name update](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) determines possible words after both old inputs are hidden. Here two histories with identical named possible words can have different numbers of physical completions. The unrestricted counting comparison is described in the [prior work](../prior_work.md). The reduction below uses no outside hardness theorem about counting independent sets.

## A legal history from a graph of maximum degree four

Let $G$ be a nonempty simple graph on $n$ vertices with $m$ edges and degrees $d_i\le4$. It can be disconnected. Make physical knots $P_1,\ldots,P_n$ in this order, each after the first spending two names of its predecessor. For each $i$ make a knot $X_i$ spending two further names of $P_i$. For each graph edge $ij$ make a connector spending one name of $X_i$ and one of $X_j$. Every other name in every birth is fresh. The seed is $P_1$. Each physical knot allows an odd number of ones or either constant word.

Use an auxiliary multigraph whose vertices are physical knots. A name used twice is one edge, including two parallel edges for two distinct shared names. The other names are visible and each occurs at just one vertex. This multigraph has

$$
v=2n+m,\qquad e=2(n-1)+2n+2m=4n+2m-2 .
$$

Even at the end each $P_i$ has at least two visible names, each $X_i$ has $6-d_i\ge2$, and each connector has six. At any prefix these lower bounds still hold for the knots already present. The most recently written knot has at least six visible names.

For fixed visible letters at a vertex $a$, write $c_a=1+\sum_{\rm visible} w$ modulo two. Requiring that knot to have odd weight asks that the sum of its incident edge bits be $c_a$. In a connected multigraph all these equations are simultaneously soluble exactly when $\sum_a c_a=0$ modulo two. In that case there are $2^{e-v+1}$ solutions. Indeed, assign the edges outside a spanning tree freely, then set the last available edge at each terminal tree vertex to satisfy it. Only one equation remains at the last vertex, where it holds by the common parity. This includes a single vertex with no edges.

Every physical prefix here is connected. All words with $\sum c_a=0$ therefore extend, so changing one letter of any missing word gives a possible word. This proves K2. To exhibit a missing word, give every knot mixed visible letters and prescribe $\sum c_a=1$. The newest knot has mixed choices of either parity. With all visible blocks mixed, none of the knots can be constant, so the inconsistent parity equations are necessary. This proves K1, and the all-zero physical assignment gives K3. Every write is legal under the original offer test, independently of the word later used for a counting query.

## The two possible queries

Give each $P_i$ mixed visible letters with $\sum_i c_{P_i}=q$, for $q=0$ or $1$. One one at each $P_i$ gives $q=0$. A second one at $P_1$ toggles $q$ while leaving it mixed, since an end has at least four visible names. Put zeros on all visible names at every $X_i$. At each connector put exactly two ones among its six visible letters. Its two input bits must then be opposite.

Let $S$ consist of the vertices $i$ at which $X_i$ uses the extra constant alternative. Only all-zero is possible there. This distinguishes disjoint cases, since odd weight excludes that alternative. Every edge at a selected $X_i$ is fixed to zero. Two adjacent vertices cannot belong to $S$ because their connector needs opposite bits. Conversely, fix any independent $S$. Delete the $X_i$ for $i\in S$ with their incident fixed-zero edges, retaining all connectors. The remaining multigraph is connected. The $P_i$ chain remains, each surviving $X_i$ joins its own $P_i$, and each connector has at least one surviving $X_i$. All remaining requirements are parity equations. Their charges sum to $q+(n-|S|)+m$, since fixed-zero edges make no contribution. In the soluble case there are $e-\sum_{i\in S}(d_i+2)$ unfixed edges and $v-|S|$ remaining vertices.

Consequently the two counts are

$$
N_q =
2^{\,2n+m-1}
\sum_{\substack{S\ {\rm independent\ in}\ G\\q+n-|S|+m\ {\rm even}}}
\ \prod_{i\in S}2^{-(d_i+1)} .
$$

Both words genuinely extend. The empty set and any singleton are independent and supply the two parities. Adding the two answers and dividing by the stated power of two evaluates the independent-set sum $Z(G)$ with vertex activities $2^{-(d_i+1)}$. The positive-word promise applies to each call separately.

## Varying four activities with paths

For any simple subcubic graph $H$ let $n_d$ be its number of vertices of degree $d$, $0\le d\le3$. We recover the polynomial

$$
I_H(y_0,y_1,y_2,y_3)=
\sum_{S\ {\rm independent\ in}\ H}\prod_{i\in S}y_{\deg_H(i)} .
$$

Attach to each degree-$d$ vertex a path of $k_d\ge1$ new vertices. The augmented graph $G$ has degree at most four. Each old vertex now has activity $2^{-(d+2)}$. Along an attached path the final vertex has activity $1/4$ and the other path vertices have activity $1/8$, determined by their degrees in the augmented graph.

Write $a_k$ for the path sum conditional on the old vertex being absent. Then $a_0=1$, $a_1=5/4$ and $a_k=a_{k-1}+a_{k-2}/8$ for $k\ge2$, by deciding whether the nearest path vertex is included. If the old vertex is included, the nearest path vertex must be absent, giving $a_{k-1}$. Thus $r_k=a_{k-1}/a_k$ satisfies

$$
r_1=4/5,\qquad r_{k+1}=(1+r_k/8)^{-1},\qquad
\frac{Z(G)}{\prod_{d=0}^3 a_{k_d}^{n_d}}
=I_H\bigl(2^{-2}r_{k_0},2^{-3}r_{k_1},2^{-4}r_{k_2},2^{-5}r_{k_3}\bigr).
$$

The positive fixed point of the recurrence is $-4+2\sqrt6$, irrational. All iterates are rational. For positive inputs $u,v$ the absolute difference after applying the recurrence is $|u-v|/[8(1+u/8)(1+v/8)]$. The distance to the fixed point strictly decreases, proving that the $r_k$ are all distinct. Independently take $k_d=1,\ldots,n_d+1$ for the four degree classes, with just one choice when the class is empty. Successive univariate interpolation recovers $I_H$, since its degree in $y_d$ is at most $n_d$. This also gives any coefficient of the ordinary polynomial $I_H(z,z,z,z)$. If desired, perform the interpolation separately on the connected components of $H$ and multiply their polynomials. Degrees of the old vertices are unchanged within their components. Every call can then use a connected $G$.

## From an arbitrary CNF

First observe how to count all independent sets of any simple graph $L$, using those subcubic polynomials. Set aside $a$ isolated vertices, whose contribution is $2^a$. For each remaining vertex of degree $d$ introduce a cycle of $2d$ vertices, alternating $d$ designated places with $d$ other places. For $d=1$ use two vertices with a single edge. Assign the old incident edges bijectively to the designated places, with each old edge connecting its two designated endpoints. The resulting graph $H$ is simple and subcubic.

An independent set takes at most $d$ places from the replacement for a degree-$d$ vertex. At equality it takes all designated places or all other places. Going around the cycle, the $d$ gaps between chosen places must each contain at least one unchosen place, hence exactly one. The single-edge case has the same two choices. For $D$ the sum of these original degrees, an independent set of size $D$ must attain equality at every replacement. Its vertices with all designated places chosen form an independent set in $L$, and every independent set of the nonisolated part gives exactly one such filling. Thus $2^a[z^D]I_H(z,z,z,z)$ gives the count for $L$. If $L$ has no edges the count is $2^a$ directly.

Now take a CNF with $b$ variables and $c$ clauses. For each variable make adjacent vertices for its true and false choices. For each clause make a separate vertex joined to every variable choice satisfying a literal in it. Clause vertices have no mutual edges. Repeated literal occurrences may be merged. Empty clauses and clauses containing both signs require no exception. Let $P(x,y)$ be the independent-set polynomial assigning activity $x$ to each variable-choice vertex and $y$ to each clause vertex. Its degrees are at most $b,c$. Choosing $b$ variable vertices fixes exactly one choice for each variable. The free clause vertices are precisely the unsatisfied clauses. Consequently

$$
[x^b]P(x,y)=\sum_{\alpha}(1+y)^{\#\text{ clauses unsatisfied by }\alpha}.
$$

At $y=-1$ this is the number of satisfying assignments, with an empty product equal to one. To evaluate $P$ at positive integers $x,y$, replace every variable-choice vertex with an $x$-vertex clique and every clause vertex with a $y$-vertex clique. Replace each old adjacency by all adjacencies between its two cliques. Selecting a represented vertex gives exactly $x$ or $y$ independent choices for its representative. The unweighted independent-set count of the resulting simple graph $L$ is therefore $P(x,y)$. Evaluate at $x=1,\ldots,b+1$ and $y=1,\ldots,c+1$, interpolate, take the coefficient and evaluate it at $-1$. Graphs with zero vertices and formulas with no clauses may alternatively be answered directly. All actual physical oracle queries still have nonnegative pins and count possible words.

**Size of the computation.** Let $s$ bound the input length including all variables and literal occurrences. An outer interpolation graph has $O((s+1)^2)$ vertices and $O((s+1)^4)$ edges. Its subcubic replacement has $h=O((s+1)^4)$ vertices. Each of at most $(h+1)^4$ path evaluations uses $O((h+1)^2)$ vertices of degree at most four, hence a history with $O((h+1)^2)$ knots and names and two queries. There are at most $(s+1)^2$ outer evaluations. Names can be indexed in binary. Every count has at most one more bit than the number of hidden variables. The $a_k,r_k$ have $O(k+1)$ bits per numerator and denominator, as is seen by clearing powers of eight in the recurrence for $a_k$; also $1\le a_k\le2^k$. Path normalization products and each Lagrange numerator and denominator have polynomial bit length. For example, an interpolation term uses at most $O(h)$ differences of rationals of $O(h)$ bits in each of four coordinates. Summing polynomially many such terms over a common product of their denominators still has polynomial bit length. The outer integer grid satisfies the same bound. This proves polynomial query size, bit work, and number of calls. A completion itself is verified by inspecting each knot's eight physical bits.

## Equal named support with different counts

For connected $G$, deleting any one physical vertex leaves the remaining multigraph connected. Deleting a connector preserves the chain and every $P_i$–$X_i$ connection. Deleting $X_i$ leaves each incident connector attached to its other endpoint. Deleting $P_i$ leaves all the $X_j$ connected through the subdivision of $G$, with each other $P_j$ attached to its $X_j$. This includes the single-vertex graph, for which the remaining physical vertex stands alone.

For any visible word the parity equations suffice when $\sum c_a=0$. When $\sum c_a=1$ and every visible block is mixed they are necessary and inconsistent. In the remaining case, choose a vertex with constant visible block of value $u$ and require all its incident edges to equal $u$. Its constant word is allowed. The odd charges on the remaining connected multigraph now sum to zero. Indeed the change from the former total is $c_a+\deg(a)u=1+8u=1$ modulo two, including all boundary and shared places of this eight-name knot. The remaining equations have a solution. Thus the **entire** missing set consists of the wrong-global-parity words mixed at every visible block. Matching the visible blocks by size gives identical named support, even when the physical connections differ.

For $K_{3,3}$ and the triangular prism, $n=6,m=9$ and all $d_i=3$. Use the same named visible blocks at matching $P_i$, $X_i$ and connector positions. The physical rosters are nonisomorphic. The $X_i$ are distinguished by shared degree five, and their degree-two connectors recover the original graph on them. The prism has a triangle, while $K_{3,3}$ has none. With $q=0$ the independent sets contributing to the query have odd size. Both graphs have six singletons. $K_{3,3}$ has two independent triples, and the prism, covered by its two triangles, has none. Their counts are respectively

$$
2^{20}\bigl(6/16+2/16^3\bigr)=393728,\qquad
2^{20}(6/16)=393216 .
$$

There is also a common reference query on every constructed history. Put one one in every visible block, making it mixed everywhere. All odd charges now vanish, so the count is exactly $2^{2n+m-1}$. Under equal weight per satisfying **physical** assignment, the ratio of the probability of any queried word to that of this reference word is its completion count divided by this known power of two. Exact ratios, or exact word probabilities from which to form those ratios, thus support the same reduction. On the two examples the ratios differ despite the common named support. The result concerns exact counting given the history and pins. Existence of the queried word is promised throughout.
