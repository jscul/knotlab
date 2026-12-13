# Reading a four-place invariant restriction from three calibrated branches

**Standard statement.** There is a data-only certificate that three calibrated binary branches can be combined through a four-place invariant restriction $T$. It works with arbitrary unequal branch weights, including one unobservable marginal on an unbiased branch. At every physical $T$, at most one incident arm is unbiased without also having a directly readable marginal. The proof uses the birth rule to establish this bound; the test itself reads the named measurements. A certified combination gives the correct outgoing parameters, even when its representation admits a fixed reversal of the unbiased branch.

**Nearest known result.** In the [normalized tree](../../TWO-COUNTS-20261212-001/reduced/normal.md) a four-place all-invariant restriction allows even sum with the all-zero row removed. Orient each place by setting its defect to one for that original zero. The allowed sets of defects are the empty set and all pairs. A [one-zero site](../../TWO-COUNTS-20261212-001/transfer/vanishing.md) can prevent a triple meeting, whereas $T$ cannot.

## Counts on a proposed branch

Each candidate binary branch comes with its two disjoint sets of words, one for each bit, and no other dependence on the exterior. Its two multiplicities are $m_{i0},m_{i1}$, with ratio $w_i=m_{i1}/m_{i0}$. For a marked name in it, let $\lambda_i$ be the number of its words in mode zero whose marked bit can flip to mode one, divided by $m_{i0}$. The flip bijection gives the same unnormalized count in the reverse direction. Both mode classes have fixed opposite parities. The initial [terminal mixed six](../../TWO-COUNTS-20261212-001/hidden/divisions.md#exactly-one-of-any-number-of-mixed-sixes-is-odd) has $w=16/15,\lambda=1$ and measurable mode-one marginal $\pi$. Branches established by previous exact certificates can also be used. Any simultaneous flip fraction $h$ here is [read from the given two matrices](../../TWO-COUNTS-20261212-001/transfer/proof.md).

At fixed exterior the feasible rows on three candidate branches have one parity. Exclude empty exteriors. Give a row of weight set $S$ the mass $\prod_{i\in S}w_i$. A pair of allowed rows differing in $i,j$ contributes $\prod_{k\in S\setminus\{i,j\}}w_k$ to the numerator of $h_{ij}/(2\lambda_i\lambda_j)$. Divide by the same total mass used for the marginals and sum over exteriors. This is direct counting of the common settings. No assumptions on the predicate outside the three branches are used.

## Three observable marginals

For the three pairs set

$$c_{ij}=\frac{2(w_iw_j-1/3)}{w_i+w_j-2},\qquad
 x_i=\frac{c_{ij}+c_{ik}}2,\qquad b_i=\frac{x_i}{w_i}-1.$$

When at least two $w_i>1$, the denominators are positive and every $c_{ij}>1/3$. Then

$$1+\sum_i b_i\pi_i-\sum_{i<j}c_{ij}\frac{h_{ij}}{2\lambda_i\lambda_j}\ \ge\ 0.$$

**Equality holds exactly when each nonempty exterior allows all four even rows or the three odd singletons.** These are the two restrictions of $T$ at its fourth place. Here is a direct proof of the equality conditions.

* For the four even rows use the complete graph on the empty row and the three pairs. The edge between empty and $ij$ costs $c_{ij}$, and the edge between $ij$ and $ik$ costs $w_i c_{jk}$. From each empty–pair edge allocate an amount $1/3$ to the empty row and the remaining cost to the pair row. Divide the other edge costs equally between their ends. The total allocated to $ij$ is $w_jx_i+w_ix_j-w_iw_j$, exactly its contribution to the linear term. This follows from $c_{ij}(w_i+w_j-2)/2=w_i w_j-1/3$. Each allocation to an endpoint is positive. Every retained row set therefore pays for its internal edges and strictly more if it is nonempty and proper.
* For the odd rows, split the three edges between singletons equally. The contribution of singleton $i$ is $x_i$. The triple row has contribution $w_1w_2w_3(1+\sum b_i)$. This exceeds the total cost $\sum_i w_i c_{jk}$ of all its incident edges by $w_1w_2w_3-(w_1+w_2+w_3)/3>0$, by the same defining identity for $c_{ij}$. Thus including the triple always costs strictly more than its incident edges. Among nonempty sets just the full set of three singletons has equality.

All row sets have nonnegative slack, so equality in the observed average is equivalent to equality at every supporting exterior. This proves a genuine semantic factorization even when a trial grouping differs from the history.

For continued use let the new bit $z=1$ on the even quartet and $z=0$ on the odd singletons. Write $E=1+\sum_{i<j}w_iw_j$ and $O=\sum_i w_i$. Its directed odds and gains are

$$w'=E/O>1,\qquad \lambda'_i=\lambda_i\frac{1+\sum_{j\ne i}w_j}{O}.$$

Indeed a flip between sectors permits all settings of the two other bits except both ones. Any measured marginal $\pi_i$ gives the new marginal $\pi'$ by

$$\pi_i=(1-\pi')\,\frac{w_i}{O}+\pi'\,\frac{w_i\sum_{j\ne i}w_j}{E}.$$

The two coefficients are distinct: after cancelling $w_i$, the difference has numerator $w_j^2+w_jw_k+w_k^2-1>0$. Thus a single known marginal suffices for the outgoing calculation after certification.

## One unbiased branch with an invisible marginal

Let $w_1=1,\ w_2=a>1,\ w_3=b\ge1$. Write $K_{ij}=h_{ij}/(2\lambda_i\lambda_j)$. The first certificate in this case uses only the two measurable marginals. Set

$$C=\frac{2ab+a+b}{a+b-2},\quad
\beta_2=\frac{1+C}{2a}-1,\quad \beta_3=\frac{1+C}{2b}-1.$$

Then $1+\beta_2\pi_2+\beta_3\pi_3-K_{12}-K_{13}-C K_{23}\ge0$. At each exterior forget the first bit. It is determined by parity, and its weight is one. The projected four rows on bits two and three have masses $1,a,b,ab$. In the triangle $00,10,01$ assign half of each edge cost to both ends. The edge costs are $1,1,C$, respectively, with $C$ between the two singleton rows. Assign the full costs $b,a,C$ on the three edges involving $11$ to the $11$ row. The allocated cost there is $b+a+C=ab(1+\beta_2+\beta_3)$. The other allocations also equal the corresponding linear contributions. Therefore equality certifies that every supported exterior permits the entire projected square or just the triangle $00,10,01$.

Let $D(z)$ indicate the full square at exterior word $z$; use $U$ for the set of supported exterior words. The following additional test certifies the requisite parity dependence. For every individual outside name $k$ require

$$(2+b)\frac{h_{1k}}{\lambda_1}=(1+a+b)\frac{h_{2k}}{\lambda_2}.$$

To see precisely what this means, pair outside words in $U$ differing just in $k$. Let $N$ count these unordered pairs, $N_0,N_2$ count those with respectively zero or two full squares, and $S$ sum $D(z)+D(z')$ over pairs. Up to one common positive factor the two observed terms $h_{1k}/\lambda_1,h_{2k}/\lambda_2$ are

$$Y_1=(1+a+b)N+abN_2,\qquad Y_2=2N+bS.$$

For the first flip the other two bits stay fixed; $11$ works only if both endpoints are full. For the second flip a third bit zero admits both orientations; at one the count is $D(z)+D(z')$. Since $N-S=N_0-N_2$, the difference $(2+b)Y_1-(1+a+b)Y_2$ is $b(1+a+b)N_0+b(a-1)(1+b)N_2$. Hence all the comparisons hold exactly when $D$ alternates across every one-bit move in $U$.

The projection $U$ is connected by such moves. In fact forgetting any one name of a physical component leaves a connected one-bit graph of surviving missing words. Root its normalized tree at that free place. With one port free, a $P$ leaves all child-bit patterns, a $Q$ leaves zero or one zero, and a restrictive $C$ leaves a cube minus at most two settings. For $C$ the dimension is at least three; between any two surviving cube points, coordinate-order cyclic shifts give at least three internally disjoint paths when there are at least three differing coordinates. At two differing coordinates the two shortest paths together with a detour through a third coordinate also give three. Neighbors are already connected. Thus these local projections are connected.

To glue the child graphs, each is connected, with its bit switching on every one-name move. Each move in the connected local bit-pattern graph can be lifted using a neighbor of the appropriate child word. The child graphs have both colors, so each word has a neighbor. Within a prescribed local bit pattern, one can change any one child's word to any other of its color. Keeping that child's bit fixed, move the other branches to a local pattern from which its bit can toggle. Such a pattern exists in every fixed-bit component by connectivity and the presence of both values. Traverse an even walk in the chosen child to its desired word and reverse the changes to the other branches. This proves connectivity by induction. Ordinary projections of a connected cube subgraph remain connected, including forgetting all three marked branches. Discard independent outside menu components before applying this argument.

It follows that $D$ is exterior parity up to a constant. Triple parity is also exterior parity up to a constant. Therefore the full square and the truncated triangle describe the two tables of $T$, possibly with the first bit reversed in **every** exterior. The two descriptions have the same outgoing mass and marked flip counts above, since $w_1=1$; either of $\pi_2,\pi_3$ determines the outgoing marginal. If the first orientation matters inside the branch, retain both descriptions. Whenever both survive, permitting a common triple fiber is unaffected: the reversible swap of the two modes preserves its being full and every required marked flip is available in both directions. To compute external permissions or to test further external groupings the contracted counts are exact. These arguments do not assert that an unobserved first-bit marginal has been measured.

## Why at most one unbiased marginal can be invisible

There are two possible origins of a normalized $T$. In both cases one can bound its unbiased arms using the [physical incidence construction](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) and the [strict count on an even incidence](../../TWO-COUNTS-20261212-001/transfer/proof.md#the-isolated-pair-at-r-13).

An original holder with four invariant incidences uses exactly two of its eight physical names on each. Fix that holder $v$. All knots born before $v$ form a connected subgraph: each new birth attaches to the connected prefix. Thus at most one component after deleting $v$ can contain older knots. In any other component take its earliest birth $w$. Both inputs of $w$ must come from $v$. An earlier supplier in that component contradicts minimality of $w$, and a supplier outside the component other than $v$ would join it across the deletion. Those two inputs exhaust the two physical names on the incidence. Consequently the actual block at $v$ in that direction consists of the parallel pair between $v,w$. Its equation reverses the port bit. The strict knot-side count at $w$ gives strictly greater zero than one counts at $v$, hence defect odds strictly greater than one. Substitutions at fixed places and mergers farther on the branch preserve these two counts up to their common factor. Therefore at most one arm of this $T$ can be unbiased.

The other possibility is the [split of a two-changing holder](../../TWO-COUNTS-20261212-001/reduced/normal.md#exactly-two-changing-places). Producing a four-place $T$ takes three original invariant incidences and the two changing positions. The three incidences use at least six physical names. Each changing position uses at least one, reaching the physical maximum eight; a changing internal incidence would need at least three. Hence each invariant incidence uses exactly two and the changing positions are two directly available physical names. The older-component argument applies unchanged to the three original arms. The new fourth arm is an ordinary equation on those two names and the new port. It is unbiased, with two words of each parity. Its defect-one marginal is the probability that those two letters agree, namely $1-u$ in the stated port coordinates. Neither changing position leads to another parity region that could absorb these names in the split.

Both genuinely unbiased arms can occur together. Starting at the seed $S$, write $A=(S,S)$, $v=(S,A)$, $U=(v,v)$, $V=(v,v)$, spending unused names at each occurrence. The earlier block at $v$ has incidence sizes $3,3,2$ at $S,A,v$. Its two odd sides balance its even entrance at $v$. The two new doubles give strictly biased mixed sixes, leaving the two direct names of $v$ for the ordinary equation. All the child sectors are nonempty, and selecting a nonzero tuple of the three invariant bits makes the entire list nonempty, certifying every prefix.

Every physical $T$ therefore has at least two strictly biased arms and at most one unbiased arm with no reading for its marginal. Any three chosen arms contain a strictly biased one. If two unbiased arms occur among the three, one has the explicit marginal just proved. Use the one-invisible test with $a>1,\ b=1$; an available fourth marginal is not required. If exactly one is unbiased and its marginal is missing, use the same test with the two remaining measured marginals. In all other cases with at least two biased arms the first test applies. These applications require calibrated branch counts and marginals at biased arms. The [stated prediction problem](../prior_work.md) supplies only the two named matrices. The recognition is useful precisely because a rival presentation of the same numerical data that respects the previously certified modes must pass the exact per-exterior tests, whether or not those particular branches had the same physical origin.

