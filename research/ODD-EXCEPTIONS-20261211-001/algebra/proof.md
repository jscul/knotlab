# Degree from the parity classes at the blocks

**Theorem.** Pin a missing visible word in a finite connected collection of Boolean K2 holders, with every physical name occurring once or at two distinct holders. Use the [original forbidden-tuple indicators](../instrument.md) after pinning. Let $n$ count holders, $d_v$ count hidden names at $v$, and $d=\max_v d_v$. Let $k_v$ count the blocks incident to $v$, including bridges as blocks, and $k=\max(1,\max_v k_v)$. Over every field of characteristic two the minimum reusable polynomial degree is exactly $d$. The minimum static degree $D$ satisfies

$$
 d\ \le D\ \le d+k\lfloor\log_2 n\rfloor.
$$

For a single pinned missing holder both degrees are zero. The upper bounds are ordinary polynomial proofs on the original hidden variables. Static degree charges the degree of each nonzero multiple in one identity. Reusable proofs may take linear combinations and multiply an earlier line by one variable. Both measures count the axioms actually used.

The arity dependence is necessary even at $n=2$. Let two holders share $m\ge1$ distinct names, give each a private bit, and require even local parity. Pin the private bits to opposite values. This connected missing word has one block and largest hidden arity $m$. Its two affine parity defects sum to one, each interpolating at degree $m$, and the omission lower bound below gives exact degree $m$ for both measures.

## An identity already present in the original variables

Use the [block certificate for the missing word](../messages/proof.md). The block–holder incidence diagram is a tree. Each incident pair $v,B$ has a nonempty set $P_{vB}$ of hidden names of $v$ in $B$. These sets partition the hidden names at $v$. The certificate gives bits $y_{vB}$ such that the simultaneous parity classes $y_{vB}$ form an entirely forbidden local product at each holder, and $\sum_{v\in B} y_{vB}=|B|-1$ modulo two. Put

$$
 z_{vB}=1+y_{vB}+\sum_{e\in P_{vB}} x_e,\qquad
 G_v=\prod_{B\ni v}z_{vB}.
$$

Here $z_{vB}$ is one exactly when that port's letters have the indicated parity. It denotes an affine polynomial, not an extra proof variable. In every block

$$
 \sum_{v\in B}z_{vB}=1
$$

as an ordinary polynomial identity. Each actual shared bit occurs twice and cancels, including each of any parallel names separately. At a holder, $G_v$ is multilinear because its factors use disjoint sets of names. It equals one on its indicated product and zero elsewhere. Thus

$$
 G_v=\sum_{\beta\text{ in the indicated product}} I_{v,\beta}
$$

as ordinary polynomials, by multilinear interpolation on the Boolean cube. All $2^{d_v-k_v}$ summands are original pinned forbidden-tuple indicators of degree $d_v$. The singleton has an empty product and its missing tuple gives the generator one.

Omitting any holder makes the remaining constraints satisfiable at the same visible pins. Every connected component of the rest has a formerly shared bit free at its contact with the omitted holder. Fix spare names and solve up a spanning tree toward that bit, using one-place completion at each last choice. Thus every refutation uses some generator from every holder. A used generator from a holder of largest hidden arity costs $d$, even in a reusable proof. For a static certificate measured after Boolean reduction the same lower bound holds. On the local corner $\beta$ restrict the multiplier to the exterior names and take its multilinear representative. Its nonzero product with the full indicator on disjoint names has degree at least $d_v$.

## Reuse and a bound from the height

Root the incidence tree anywhere. A nonroot holder proves that its parent-port $z_0$ vanishes. A nonroot block proves that $1+z_0$ vanishes. At a root the corresponding conclusion is one. Indeed, at a block the parent defect, or one at the root, is the sum of its child holders' $z_i$ by the block identity. At a holder with child ports $1,\ldots,m$ use

$$
 z_0=G_v+\sum_{i=1}^m z_0\!\left(\prod_{j<i}z_j\right)(1+z_i).
$$

At a root holder take $z_0=1$. The formula follows by telescoping the partial products. It includes a leaf. With reuse, each child's already derived line is affine, and its displayed multiple has degree at most $k_v\le d_v$. Multiplication by an affine port form is implemented by multiplying the current line separately by each named variable and taking a linear combination with the current line. The largest degree used is therefore $d$. Given the bits $y$, the construction uses $O(\sum_v(2^{d_v-k_v}+k_v(d_v+1))+\sum_B|B|)$ arithmetic inference lines. A big block may require a long sum of linear polynomials. This counts lines separately from symbols.

Alternatively substitute the child identities recursively without reuse. Each strict holder ancestor $u$ of a local summand contributes a multiplier of degree at most $k_u-1$. A block contributes none. This gives the additional ordinary static bound

$$
 D\le\max_v\left(d_v+\sum_{\text{strict holder ancestors }u\text{ of }v}(k_u-1)\right).
$$

For $n>1$ this is at most $d+(k-1)H$ when $H$ bounds the number of strict holder ancestors. A bound on the rooted incidence-tree height therefore suffices even when individual blocks contain arbitrarily many holders. The sum over ancestors here uses the unrestricted physical decomposition before balancing.

## Balancing when the height is unrestricted

There is a second static construction. Temporarily treat the ports of any connected subtree as abstract Boolean edge labels $z_i$. Require $\sum z_i=1$ at each remaining block, and write $g_v$ for the product at a holder over its remaining ports. We construct one multiplier $P_v$ per holder so that

$$
 1=\sum_v P_v g_v
$$

on every assignment satisfying the block sums. The zero-holder subtree, an isolated block, has no such assignment. An isolated holder has $g_v=1$. For a subtree of positive holder weight choose a centroid, giving weight one to each holder and zero to each block. It leaves no component of weight more than half the total. Walking toward a side of weight greater than half while one exists proves existence.

* At a holder centroid with incident labels $z_1,\ldots,z_m$, write one as $g_v+\sum_i(\prod_{j<i}z_j)(1+z_i)$. Multiply the certificate for component $i$ by its summand in this sum. Whenever that multiplier is nonzero, $z_i=0$. Deleting this incidence preserves the neighboring block sum and all child holder products. If the multiplier is zero its contribution is already correct.
* At a block centroid, one equals $\sum_i z_i$. Multiply component $i$'s certificate by $z_i$. When this multiplier is nonzero, $z_i=1$. Deleting it from the neighboring holder leaves that holder's product unchanged on the assignment. The other block sums are intact.

These two inductions give the desired identity as a Boolean function under the block equations. They do not assume independent values for ports of the eventual physical system. Each holder occurs exactly once as a centroid with a local contribution, and its final $P_v$ is a product of ancestor selectors. A holder separator contributes at most $k$ linear factors, a block separator one. On a path ending at a holder centroid there are at most $\lfloor\log_2 n\rfloor$ strict ancestors with positive weight, since successive remaining weights at least halve. Hence every multiplier has degree at most $s=k\lfloor\log_2 n\rfloor$.

Substitute the physical affine forms. Every physical Boolean assignment satisfies the required block sums, so the identity holds on the whole physical cube. Replace each $G_v$ by its original tuple sum. In each resulting product $P_v I_{v,\beta}$, fix the local letters in $P_v$ to $\beta$ and reduce powers in its other letters to obtain a multilinear exterior multiplier. This preserves the product on the cube and costs at most $s$ exterior degrees. Each new product is itself multilinear on the physical names. Their sum agrees with one on the cube and hence is identically one as an ordinary polynomial. This proves the static bound without any formal port generator or uncharged Boolean reduction.

There are at most $\sum_v2^{d_v-k_v}$ tuple multiples in this construction. Each multiplier begins as a product of at most $s$ affine forms with at most $d+1$ physical terms apiece. Fixing local letters, expanding and merging equal Boolean monomials gives at most $(d+1)^s$ terms per multiplier for $d\ge1$. All coefficients may be kept in the two-element subfield. For fixed arity this is polynomial in $n$, even if the multipliers are listed as ordinary expanded multilinear polynomials. Variable indices use $O(\log(2+nd))$ bits. These length statements concern producing the algebraic certificate once the interface bits are known. When arity varies the bounds retain their displayed dependence on $d$ and $k$.

## Testing an exception directly

Suppose each local table contains its prescribed parity class and permits any stated extra tuples of the opposite parity. First test the parity-only system, which on a connected collection is consistent exactly when its total required hidden charge is even. Spanning-tree leaf elimination proves this in either direction. If the parity-only total is odd, the original system is satisfiable exactly when **one** pin-compatible exceptional tuple can be imposed at some holder and every component after deleting it is parity-consistent at the resulting boundary bits.

For necessity start from any solution. Its number of exceptional holders is odd by summing parities. In a physical spanning tree take a leaf $v$ of the minimal subtree containing all exceptional holders, using the sole holder if there is only one. It is exceptional. Deleting it leaves all other exceptional holders together in one component, or leaves none. Every remaining component therefore has an even number of exceptions. Keeping $v$'s actual tuple and the visible pins makes the parity-only charge in each such component even, so its ordinary parity equations can be solved there. Sufficiency follows by combining those solutions with the proposed tuple. This argument permits arbitrary specified opposite-parity exceptions.

For any particular exceptional tuple in an odd-charge instance the number of components having odd remaining charge is even. The old total defect is one, the exceptional holder contributes one, and summing all component defects counts the prescribed boundary bits once on the remaining side. On a missing word each component's exact set of achievable boundary words equals the class achievable by parity alone. Indeed every word of that class extends by the ordinary parity equations. If one component could also achieve a boundary word of opposite parity, take parity-only solutions in all other components. Reversing that single boundary parity makes the deleted holder's own total ordinary, so the whole word would extend. Thus each pin-compatible proposed exception on a missing word leaves at least two components impossible even with their own exceptional alternatives. The smaller of two has at most half the other holders. For the eight-name odd-plus-constants law this applies to either permissible constant, even when it can be proposed at many holders.

This smaller component gives a direct static certificate for parity with exceptions, independent of the block construction. In characteristic two the affine local parity defects sum identically to one. Interpolate each defect as the sum of the indicators of *all* wrong-parity tuples. Keep each genuinely forbidden indicator. For an allowed exceptional tuple $\beta$ at $v$, pin it, choose a failed component $C$ of size at most $(n-1)/2$, and use its recursively constructed identity for one. Multiply that identity by $I_{v,\beta}$. A restricted forbidden tuple at $w\in C$ lifts to an original forbidden tuple by adjoining exactly the letters of $\beta$ shared with $w$. Move those literal factors from $I_{v,\beta}$ into the restricted indicator. The equality is ordinary and all original factors are accounted for once. Each lifted product costs at most $d_v$ more than the corresponding child product. A missing singleton has one pinned forbidden tuple. Induction thus gives degree at most $d(1+\lfloor\log_2 n\rfloor)$ for this parity subclass. Distinct exceptional proposals may choose different smaller components.

## Sharpness at eight, with both constants still present internally

At height $h\ge2$ start with the doubled full binary tree, with four visible root zeros and six visible letters of weight two at every core leaf. Give every nonroot internal core knot a third child, an auxiliary leaf using its last two names. Pin the six visible letters at each auxiliary leaf to weight one. It permits both equal orientations of its entering pair and excludes both mixed orientations. All eight bits at each nonroot internal core knot are hidden. Both constant local words are available at each such knot through $h-1$ generations.

The ordinary core leaves force their entering pairs mixed. At each core internal knot, two mixed children and one equal auxiliary pair force the incoming pair mixed. The root then sees forbidden weight two. This missing word certifies legality at all prefixes by the [one-place completion and prefix argument](../../HARD-BINDING-20261211-001/blocks/proof.md#existence-projections-and-prefixes). There are $3\cdot2^h-3$ physical knots.

**Exact degree.** In characteristic two write $p,l,r,t$ for the sums of the two actual letters on the incoming, two core-child and auxiliary links. The local polynomial $(p+l+t)r$ vanishes on every allowed tuple, since a mixed right pair forces odd total. It is multilinear and interpolates in the actual eight-hidden-name forbidden indicators. The auxiliary leaf derives $t=0$ with its two-name indicators. The ordinary identity

$$
 1+p=(1+l)+(p+l)(1+r)+(p+l+t)r+tr
$$

propagates the incoming defect to the children. At the root take $p=t=0$, with no auxiliary leaf, and use the analogous local term $lr$. At a core leaf $1+p$ already interpolates in its two hidden letters. Expanding gives degree at most $h+7$. Indeed a local core indicator at depth $j\le h-1$ receives at most $j$ linear ancestor factors, a core leaf receives at most $h$, and the auxiliary defect receives at most one extra factor from its own attachment.

For the converse the [binary coefficient test](../../GROWN-DEGREE-20261211-001/binary/proof.md#a-coefficient-forces-the-required-degree) applies with an eight-variable local corner. Here are the details that change the degree. Put an independent test bit $u_i$ at every core parent $i$ of ordinary leaves. Assign $(0,1)$ on those leaf links, $(0,0)$ on every auxiliary link, and $(0,\prod_{i\text{ below}}u_i)$ on the remaining core links. Each auxiliary leaf is satisfied. Above the leaf parents the varying input is the product of its two varying children, so every nonroot upper tuple is all zero or odd. The root fails only at all ones. Each leaf parent fails precisely at $u_i=0$, in one fixed eight-hidden-letter corner. Consequently the combined contributions of those corners in any refutation give $1-\prod_i u_i$ on the test cube.

If the degree is $D$, the exterior multiplier of such a corner may be made multilinear of degree at most $D-8$ by restricting its local coordinates. Each exterior monomial then maps to zero or the product over a union of at most $D-8$ complete descendant subtrees. The corner itself maps to $1-u_i$. To contribute the full monomial in all $u_i$, the union must contain all indices except $i$. Removing nested subtrees leaves at most $D-8$ disjoint sets of power-of-two sizes. Their total is $2^{h-1}-1$, whose binary digit sum is $h-1$. Thus $D\ge h+7$ over any field, also with products measured after Boolean reduction. This matches the characteristic-two upper certificate.

Any further number of knots can be added in a doubled chain from one ordinary core leaf. Give every resulting one-child holder four mixed visible letters of weight one and the last leaf six visible letters of weight two. At a one-child holder the two pair parities $p,q$ must agree, so $1+p=(1+q)+(p+q)$ with the local last summand interpolated in four hidden bits. Its outgoing multiplier is one. The attached chain therefore adds local costs at most $h+4$. Fixing every newly shared pair to $(0,1)$ satisfies all added knots and restricts the former leaf to six visible letters of weight two, so the old lower bound survives. For every $N\ge9$, take $h=\lfloor\log_2((N+3)/3)\rfloor$ and pad to $N$. These legal histories and pins have exact static degree $h+7$ in characteristic two and exact reusable degree eight. In particular the worst-case static order $\Theta(\log N)$ is sharp at every sufficiently large size.

On the sparser [eight-name doubled binary trees](../../GROWN-DEGREE-20261211-001/binary/proof.md#two-missing-words-on-the-same-eight-name-history), the earlier setting with two extra visible zero pins at each internal holder has exact degree $h+5$. Padding as above preserves that value, since the internal generator cost there is six and the one-child costs are at most $h+4$. On the same padded history another pin has exact degree six. Give every holder one visible one and change one extra zero to one at the root. Every holder still has a visible zero, so the permitted tuples are precisely odd there. The total visible weight is $N+1$, opposite in parity to $N$. Adding the local affine defects gives one with local cost at most six, and omission of a six-hidden-name holder gives the lower bound. This applies at each $N\ge7$ using $h=\lfloor\log_2(N+1)\rfloor-1$.

## Changing the field on the uniformly drawn eight-name history

For a field of characteristic different from two, the [signed parity calculation](../../GROWN-DEGREE-20261211-001/proof/proof.md#what-an-inconsistent-odd-only-system-forces) applies to every missing word of the eight-name law. A degree-$D$ static proof gives a walk from the empty set of holders to all holders, changing one holder per step and crossing at most $D$ physical names at each step. For every fixed subset $U$ of at least two holders, restrict this walk to $U$. It attains a size between $|U|/3$ and $2|U|/3$. Its crossed names internal to $U$ are among the same $D$ names. Thus $D$ bounds the maximum over $U$ of its minimum balanced cut, the physical quantity of the [history count](../../RANDOM-WIDTH-20261211-001/count/proof.md#one-proof-splits-any-induced-subset).

Under uniform draws among eligible unordered pairs this quantity is almost surely $\Omega_\omega(N)$ at every sufficiently large size. This follows from the count's equation (1) and the [quadratic offer estimate](../../RANDOM-WIDTH-20261211-001/consequence.md). It is a statement about the physical cuts themselves. The direct assignment identity gives degree at most $2N-2$ on every history by querying all its hidden bits. Therefore all missing words on every sufficiently late stage have static degree $\Theta_\omega(N)$ simultaneously in every characteristic different from two. In characteristic two the root-height bound above and the [bounded height under uniform pair draws](../random.md#consequences-for-degree) supply one finite sample-dependent upper degree for every stage and every missing word.

## Focused controls

I generated all labelled trees on two through six nodes from their leaf-removal sequences and used both possible holder/block colourings. For each of the 2,882 coloured trees I constructed its centroid multipliers and tested every port assignment satisfying the block equations. All 12,226 assignments gave one, and all multiplier factor counts met the logarithmic bound. Allowing degree-one blocks also exercises the zero-weight components that occur during splitting.

At a fully hidden eight-place core knot I checked the local identity on all 256 tuples and the vanishing of its local summand on every allowed tuple. I then checked the root and leaf-parent failures on all coefficient-test assignments at heights two through five, respectively 4, 16, 256 and 65,536 assignments. Each root failed only on all ones. The height-two and three-node pilots each took under a millisecond. The expanded checks took 0.26 and 0.11 seconds, respectively, under a 192 MiB limit. These checks cover the finite instances just named.
