# Two reconstructions with no size bound

**Standard statement.** When every internal incidence changes under complementation, the pair flip probabilities determine the full normalized tree among trees of that kind. A second result recognizes, among **all** physical components, the complete named relation consisting of mixed sixes with exactly one six of odd parity. The number of sixes is unbounded. Both results use equal weight on the missing words.

**Nearest known result.** The [pair transfer](../transfer/proof.md) gives the simultaneous flip probability $h_{ij}$ and the sign correlation $r_{ij}=1-2u_{ij}$ from the two specified measurements. The [reduced description](../reduced/proof.md#why-the-descriptions-cover-every-age) suppresses two-place equations and merges adjacent ordinary parity regions. We use the [further exact simplifications](../reduced/normal.md), including the table $Q$ requiring exactly one zero.

## When every internal incidence changes

Work on one independent component. Apart from the isolated odd pair, all normalized nodes have degree at least three. Every place changes, so local complement symmetry makes every degree even. Write $s_v=1$ at an ordinary parity table $P$. At a restrictive table $C$ of degree $q\ge4$, write

$$s_v=1-\frac{1}{2^{q-2}-1}.$$

Each odd branch has equally many fillings at either value. On the $q$ slots the local table at $C$ therefore has $2^{q-1}-2$ equipotent even nonconstant rows. Flipping any specified pair can spoil exactly two, the preimages of the constants. The [transfer product](../transfer/proof.md#transfer-on-one-pair) gives $h_{ij}=\prod_{v\in[i,j]}s_v$, the product over the intervening nodes. Opposite-value joins preserve this probability.

Give the incidence from an available name to its node $v$ weight $\sqrt{s_v}$. Give a link between nodes $v,w$ weight $\sqrt{s_vs_w}$. Now $h_{ij}$ is the product of the weights from $i$ to $j$, and every internal link has weight strictly below one since adjacent $P$ tables have been merged. For four names compare the three products obtained by pairing them. If the division is $ab\mid cd$, then $h_{ab}h_{cd}$ exceeds the other two equal products. Those two each contain the square of the product on the nonempty link sequence between the two branching nodes. If all four branches meet at one node the three products are equal.

A division $A\mid B$ with at least two names on each side is an actual link precisely when every $a,a'\in A$, $b,b'\in B$ with distinct members displays the strict division $aa'\mid bb'$. Indeed this is equivalent to the smallest two subtrees containing the respective name sets being disjoint. They exhaust the leaf names, and no retained node has degree two, so exactly one link lies between them. All these divisions specify the tree. For instance root it at one named leaf and order the sides avoiding that leaf by inclusion. This also recovers nodes with four or more incident branches, even when every quartet of their direct branches has three equal products.

At a $C$ at most two changing slots can lead to other nodes, since each such incidence consumes at least three of its eight physical places. Hence every $C$ has at least two directly exposed names. Their pair has $h=s_v<1$, while two names at the same $P$ have $h=1$. A node with fewer than two directly exposed names must be $P$. This labels all the reconstructed nodes. The reduced equations and their join signs then specify the full missing set on the given names. A single-node tree is covered by the same type test. This first result compares histories within the stated all-changing class.

## Exactly one of any number of mixed sixes is odd

Fix $m\ge3$. The named missing relation requires every one of $m$ groups of six to be mixed and exactly one group to be odd. Its measurements are

| Two names | $r_{ij}$ | $h_{ij}$ |
| --- | ---: | ---: |
| Same group | $-(m-1)/(15m)$ | $1-(m-1)/(15m)$ |
| Different groups | $0$ | $15/(8m)$ |

The odd group is uniform among the $m$ choices. Inside an odd six all 32 words are admitted, giving $u=1/2$ and $h=1$. A mixed even six has 30 words, 16 with the pair unequal and 28 retaining membership under its flip. Different groups have zero correlation by complementing one six. A flip across them must move the unique odd parity from one marked group to the other. In the formerly odd group 30 of 32 words stay mixed when one bit changes, and every such change in the formerly even group works. This proves the table. Every division into two unions of entire groups has a constant cross matrix for $h$ and zero cross matrix for $r$. Vanishing cross minors alone therefore do not specify the single $Q$.

Consider any other physical component with these same named entries. The negative-correlation pairs identify the groups. For such a pair $h=1+r<1$. The [transfer identity](../transfer/proof.md#recognizing-the-counted-knots) gives $1-2d=h-(2^k-1)r$, where $k$ counts the restrictive tables with at least four changing places on the path. Zero such tables would give $h=1$, and two or more would give $1-2d>1$. Thus $k=1$ and $d=0$. Each pair in the six has a third correlate there. The representative calculation in that proof gives a common counted table for pairs sharing a name, with absolute ordinary transfer one on their approaches to it.

In the normalized tree these approaches directly expose the six names at the same $C$. To see this, a $Q$ or an all-invariant $C$ cannot lie on a nonzero correlation path. Another counted $C$ would contribute a multiplier of magnitude at most $1/3$. At an intervening $P$ with more than two changing places the ordinary transfer vanishes. With just two changing places such a $P$ has at least one additional viable side arm. Both parities then occur among its independent side fillings, giving ordinary transfer of magnitude strictly below one. Two-place transmissions have already been suppressed. The six exposed names leave capacity for exactly one even incidence at the $C$, since other groups exist and each internal incidence costs at least two original places. Thus the six form a terminal group. Its attachment is its parity, and for any permitted parity it admits all mixed words of that parity.

It follows that the competitor consists of these mixed groups together with some unknown set of allowed group-parity strings. No extra dependence on their individual letters remains. In group $j$ its within-group share is

$$u_j=\frac12\pi_j+\frac8{15}(1-\pi_j),$$

where $\pi_j$ is its probability of being odd in the uniform missing list. The observed entries give $\pi_j=1/m$ for every group. If $N_s$ counts admitted parity strings with $s$ odd groups, each such string has $30^{m-s}32^s$ words. The expected number of odd groups is one, hence

$$N_0\,15^m=\sum_{s=2}^m (s-1)N_s\,15^{m-s}16^s.$$

The right side is even, while $N_0$ is either zero or one. Thus $N_0=0$ and every term on the right vanishes. Only strings with exactly one odd group occur. Every such string occurs since each $\pi_j>0$. This establishes the full named relation against unrestricted physical competitors.

These components occur at arbitrary size. Reach an [independent mixed-even six](../../READ-THE-NEXT-SIX-20261212-001/policy/proof.md#reading-the-opening) and spend its three disjoint pairs. For mixed outputs of parities $a,b,c$, its old parity was $1+a+b+c$. Its three spent pairs could all be made constant together exactly when $a=b=c=1$. At even entrance the permitted outputs thus have exactly one odd parity. This gives $m=3$.

To pass from $m$ to $m+1$, spend three disjoint pairs of any one group and use the [five births requiring odd entrance](../../FIXED-PARENTS-20261212-001/criterion/proof.md#how-outside-writes-can-erase-the-difference) on the third new six. Now $c=1$, so the old group's parity is $a+b$, and the forbidden triple gives $ab=0$. An even old group is replaced by two even groups and an odd old group by exactly one odd among the two. All mixed words consistent with these parities occur. The five-birth descendant is independent and nonempty. The final product has witnesses, certifying legality of all prefixes by the two-completion rule. Thus the cross-minor ambiguity persists at unbounded size while the two named measurements still determine the relation and every future permission for this family.
