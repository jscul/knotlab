# The two measured tables determine what the next birth permits

**Standard statement.** Take any two finite stages grown by the [unchanged eight-name law](../../TWO-COUNTS-20261212-001/instrument.md). Let $H$ denote the nonempty list of missing words, with all entries weighted equally. The data on distinct available names $i,j$ are

* $d_{ij}$, the share of $H$ leaving $H$ on exchanging those letters,
* $u_{ij}$, the share on which the two letters differ.

Fix **one** bijection of all available names preserving both tables. For every permitted pair $i,j$ and every surviving name $k$, a new name after this birth can meet $k$ exactly when it can meet its image after the corresponding birth. This applies also to a symmetry within a single stage. In fact the bijection identifies the normalized, typed description with its individual names. No grouping, setting of outside letters, choice of root or earlier birth is an input.

**Nearest known result.** [Earlier work](../../TWO-COUNTS-20261212-001/transfer/vanishing.md) proves the decision if at least one of the three disagreement shares differs from half. It also recovers one of the two possible kinds of refusal, at a restriction on four changing places. The [physical example](../replay/check.md) shows why ties of three products cannot settle the other, a requirement of exactly one zero. The task is to tell it from a parity equation or another restriction, even after many such requirements have been joined.

## What counts as a recovery

Within each part found by $d<1/2$ use the [overlap proof](../../TWO-COUNTS-20261212-001/transfer/proof.md) to read $h_{ij}$, the share of $H$ surviving a flip of both letters. Remove the other independent parts from every argument below. The two matched stages can have different physical growth histories. The [physical reductions](../../TWO-COUNTS-20261212-001/reduced/proof.md#why-the-descriptions-cover-every-age) and [two further identities](../../TWO-COUNTS-20261212-001/reduced/normal.md) give each a tree with available names at the ends. Every remaining internal site has at least three places. Each internal link has both values possible and a bit uniquely determined by the names in either of its two branches. A permitted local row extends by independent fillings on the incident branches. There are four kinds of sites.

| Site | Restriction |
|---|---|
| $C$ | Even sum excluding zero and the row with ones precisely at the changing places, of which there are at least four |
| $P$ | Ordinary parity equation |
| $Q$ | Exactly one place zero |
| $T$ | Four invariant places, even sum excluding zero |

There are no adjacent $P$ sites or adjacent $Q$ sites. On a direct link between restrictive sites the bits are opposite. A changing place has an odd number of available names beyond it. The case of just two available names is the lone opposite pair. These facts include bits transmitted through suppressed two-place equations.

We prove uniqueness by proceeding in one actual tree and showing that **the same grouping is forced in any competitor**. Thus a reader can search for any successful sequence of the finite tests below. Test all pairs and triples of current lower terminals, keeping the upward terminal out of the proposed groups. A correct next grouping exists whenever there is an intervening site, and every certified grouping leaves actual branches. Thus no hidden description or membership oracle is needed. In the direct procedure only comparisons of the two given tables, exact arithmetic and records of previously proved groups are needed.

## Separate the sites with changing places

Apply the [changing-place theorem](../changing/proof.md) in both trees. It finds the same direct names at each $C$, at least two of them. It gives the partition of all remaining names into the arms of that $C$ with one possible exception. In the exceptional case take $C$ and its tied neighboring $P$ together. The test detects exactly this event and gives **all** outward arms of the combined site. No $P$ can be used twice. Its other incoming arms in a tie have odds greater than $11/4$, while the odds sent by another $C$ on such a link are at most $4/3$. Call these single or combined sites the marked sites for this proof.

Their positions relative to each other are specified by the recovered partitions. To see this, temporarily root at any one of them. At another such site the upward arm is the one containing the root's direct names. Its complement is precisely the subtree there. These subtrees are disjoint or nested and strict containment orders the marked ancestors. In one downward arm of a marked site take the maximal next marked subtrees in it. Regard each as one terminal. All remaining individual names there are free terminals. Include the upward direction back to the site as one more terminal, whose internal data will not be needed. What remains between these terminals uses only $P,Q,T$. There could be no intervening site, just a link. Both presentations give the same terminal sets and the same designated upward direction. If there are no marked sites use the entire part and designate one available name as the upward terminal.

We work from the ends toward this root. The proof needs the following two facts. First, one can recover a tree between terminals whose parameters have been recovered below, even with the single uncalibrated direction. Second, one can then process a marked site with only its upward direction uncalibrated. Together these facts prove recovery by induction.

## The information carried by a branch

At a boundary use 1 for the more numerous mode among the two possible fillings of a branch with that boundary free. Put $a=m_1/m_0\ge1$. For a probe name in the branch put $\lambda$ equal to the fraction of mode-zero words that flip to mode one by changing that name. There are equally many successful words in the reverse direction. The unconditional free flip share is $w=2\lambda/(1+a)>0$. When $a>1$ we also carry $\pi$, the probability of mode 1 in the uniform missing list of the **whole** part. At $a=1$ we call the branch balanced, either orientation can be used and no marginal is required. A single free name starts at $a=\lambda=1$.

Use the following conventions on received messages. At $Q,T$ take 1 to mean that a place is zero. At $P$ take 1 to be the bit one on a restrictive neighbor. Messages are either balanced or biased in the indicated direction. To verify this, a restrictive site with a free output has a surplus of ones in its own coordinates or equal counts. For $C$ this follows from deleting its two rows, for $Q$ from summing the other zero odds, for $T$ from the even and odd counts below. Two restrictive neighbors use opposite bits. With only restrictive neighbors $P$ requires an odd number of zeros and favors zero on output. An individual free input makes that output balanced. A reversal of a balanced mode leaves all the parameters used here unchanged. When partially grouping several children of $P$ the equality bit on two children counts as one input, preserving the parity of the zero count. At $Q$ their sum of zero indicators is again one such indicator. This explains the conventions also when a grouping leaves a site of degree two to be suppressed.

All the tests concern *actual disjoint terminal branches* in each competitor. Their conditional word sets need not initially be identified across the two descriptions. At a fixed exterior only one parity of their modes is possible. For a pair with odds $a,b$, row masses are proportional to $1,a,b,ab$ on $00,10,01,11$. In these units the numerator of $K_{ij}=h_{ij}/(2\lambda_i\lambda_j)$ counts one for each pair of feasible rows differing at both positions. The analogous rule on three terminals includes the weight of the unflipped terminal. This uses the full relation to justify the identities only.

## Reconstructing an interval of ordinary, one-zero and four-place sites

If there is an interior site, an end site away from the upward terminal has its remaining directions all calibrated children. In the first presentation choose two of these at $P$ or $Q$, and all three at $T$. The following arguments force the grouping in the other presentation. There is no obligation to select a unique sequence of tests. At each proposed contraction require a positive mass in both outgoing modes. In particular, reject a fitted marginal outside the open interval $(0,1)$. The true grouping always has both values because the upward direction remains and each of its boundary values is viable.

### A parity equation

The [two-row equality](../decompose/biased.md#two-identities-with-exact-equality-tests)
$$K_{ij}=\frac{(1-\pi_i)+\pi_i/a}{1+b}$$
uses the right side $1/(1+b)$ if $a=1$. It holds exactly when all supported exteriors give a complete two-row parity class. It is necessary at $P$. Conversely both terminal bits can then toggle together everywhere. An intervening $Q$ can forbid this by placing its zero off the path. At $T$ place the two zero indicators on its two off-path arms. Either row extends, and toggling both path bits fails. Thus the entire path uses $P$ and there can be only one. This proves the true common site in either presentation.

Replace the two children by their equality bit. The new odds are $(1+ab)/(a+b)$ and the new probe fraction at $i$ is $\lambda_i(1+b)/(a+b)$. With either balanced child the result is balanced. Otherwise obtain its marginal from the distinct child probabilities in the [same identity](../decompose/biased.md#two-identities-with-exact-equality-tests).

### A requirement of exactly one zero

With both odds strictly above one, equality in $2K_{ij}\le\pi_i/a+\pi_j/b$ gives the two opposite rows or the singleton $00$ at each supported exterior, by the [two-row proof](../decompose/biased.md#two-identities-with-exact-equality-tests).

With $a=1$ and $b>1$, test
$$K_{ij}=\pi_j/b,\qquad
 h_{ik}/\lambda_i=h_{jk}/\lambda_j\quad\hbox{for every outside name }k.$$
Both equalities hold at a common $Q$. For the converse project the local two-row sets onto the second bit. The first equality charges one unit for a two-row set and on the right one for every occurrence of the second bit one. Thus only $\{0\}$ and $\{0,1\}$ can occur. The first bit is determined by parity. Along a pair of exterior words differing just at $k$, the first normalized comparison counts the weighted intersection and the second counts the two possible opposite orientations. Up to one common positive factor their difference contributes $1,0,b-1$ for two singletons, one of each, or two full sets. It follows that the set types alternate on every such pair. The [exterior connectivity argument](../decompose/four.md#one-unbiased-branch-with-an-invisible-marginal) implies that the full sets occur on one exterior parity and the singletons on the other. A fixed orientation of the balanced bit now gives exactly the same rows as in the strict case.

In either case there is a pair of mode values which never coexists. Consequently the terminals really do meet at one $Q$. On a path through $P$ or $T$, the two path places at that site have full two-place projection. Each terminal value can extend up to the site on its own, and the two arriving values can then be joined. Such a path cannot lose a pair. Adjacent $Q$ sites have been merged.

For two balanced children use the [individual comparison test](../review/twins.md). Divide comparisons by the two terminal probes' free flip shares, writing $\widehat h_{ij}=h_{ij}/(w_iw_j)$. The conditions
$$H=\widehat h_{ij}<1,\qquad h_{ik}/w_i=h_{jk}/w_j\quad\hbox{for every outside }k$$
force the two children to be at the same $Q$ or $T$. For a terminal with unknown parameters its normalization cancels. On the remaining terminals join $k,l$ when
$$\frac{h_{ij}h_{kl}}{h_{ik}h_{jl}}\ \ge\ \frac{3H}{2}.$$
The [connectivity computation](../review/fair.md) gives one connected set exactly at $Q$ and separates the two other directions at $T$. A single outside terminal counts as connected. The upward side is one terminal for this graph even if it has many names. Check the preceding exterior equalities on individual names outside the proposed group. Neither side of this test needs an outside orientation. Each of these two balanced inputs has zero-indicator marginal $H/2$ in its actual site convention.

Once $Q$ is established, combine the two children by the sum of their zero indicators. The new odds are $a+b$ and the new $\lambda$ is $\lambda_i$. The new marginal is the sum of the two old zero-indicator marginals, or equivalently $(a+b)K_{ij}$. This latter expression uses no invisible marginal.

### Four invariant places

A true $T$ has at most two balanced incident directions, by the [physical eight-place bound](../decompose/four.md#why-at-most-one-unbiased-marginal-can-be-invisible). Actual terminal grouping has not changed any free counts on these four directions. Thus at least one of the three children is strictly biased. For two balanced children the preceding test puts both at the same $T$ in both presentations and supplies both their marginals in the correct convention. For one balanced child use no marginal for it.

Apply the [four-place certificates](../decompose/four.md), using the three-marginal version for three biased children and the one-invisible version otherwise. With two balanced children use one of their known marginals as the third entry of that latter test. They force every supported exterior to allow either the full even quartet or the three odd singletons, up to a fixed reversal of a balanced bit. Both sectors occur in the first presentation since the fourth direction has both values. In the other presentation the same holds by the outgoing marginal calculation, which uses a strictly biased child. In particular, across all exteriors the triple projection has exactly seven rows.

These must be three genuine siblings. On any leg to their meeting site an intervening $P$ or $T$ makes the marked terminal independent of the other two in the projection, by the same full two-place argument as before. The projection would then have even cardinality. An intervening $Q$ can have its zero fixed on a third arm. Extend this row to a whole word. At that exterior the terminal would be fixed, impossible in either certified set of rows. Thus all three are incident directly at the meeting site, which must be $T$ by the seven rows. At $P$ the projection has four or eight rows, at $Q$ at most four. Use the certified even and odd masses, flip ratio and marginal to pass the new branch upward.

### Finish the interval

Save every grouping with its type. When a grouping leaves only two directions at a site, pass the aggregate through to the next site. Otherwise it is a terminal child at the same site. Either way it is a true branch in both descriptions. Its word mass and probe data are exactly those just computed. Decreasing the number of lower terminals therefore completes the induction. With just one lower terminal and the upward terminal, an interior site of degree at least three is impossible. Undo the intermediate binary groupings, merging contiguous equal $P$ sites and contiguous equal $Q$ sites. In each original tree those were exactly the subdivisions of one site. Every $T$ has been taken as a whole. The record of groupings fixes the identical typed tree between these terminals, without having to decide earlier which grouping was the last one at a site.

## Passing a marked site

Process all child intervals first. The [outward message calculation](../review/outgoing.md) shows how the direct names of $C$ supply a probe and how its child messages determine its output. The only possible tie of two sites has one smaller arm on the $C$ side and all others strictly larger on the $P$ side. The numerical threshold is known at the tied site. Every arm except possibly the upward arm has been calibrated. This locates the smaller one even if it is the upward arm. Thus the marked site's own grouping agrees in both presentations and the induction can continue. At the root no further message is required.

## What follows

The full normalized tree is now common under the original matching, for every independent component. It determines the three-name decision: if a survivor is outside the spent pair's component it fails. Inside that component [the common four-row test](../../TWO-COUNTS-20261212-001/reduced/normal.md#what-a-three-name-failure-now-means) fails exactly when the three routes meet at a $Q$ or at a $C$ with just four places, all changing. A $T$ permits the triple. This answers the old–new meeting question with no extra measured quantity.

The tree also fixes the signs of the normalized equations. Use opposite bits on links between restrictive sites, equality with the incident bit at ordinary equations, and target number of restrictive neighbors minus one modulo two at each $P$. The targets are fixed by [the sign proof](../../TWO-COUNTS-20261212-001/reduced/proof.md#why-the-descriptions-cover-every-age) and [normalization](../../TWO-COUNTS-20261212-001/reduced/normal.md). The changing places are determined by the parity of the number of names in each direction. Hence the two *named missing lists* coincide. Temporary balanced-mode reversals in the proof are irrelevant to the original sites and their forced signs.

As a consequence one could tabulate the resulting measurements after each chosen legal birth, using the same correspondence of all surviving names and any bijection of the six fresh names. The [growth operation](../../EIGHT-MAKERS-20261211-001/proof/identities.md) is equivariant under these bijections. This gives mathematical determination of the full update, without claiming a small or fast implementation. It does not select the proposed pair, force a productive order, or equate a prescribed history with self-renewal.
