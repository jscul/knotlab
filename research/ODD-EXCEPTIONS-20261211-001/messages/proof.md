# One parity bit per holder and incident block

**Standard statement.** Let a finite connected collection have one binary relation at each holder. Names occur at one holder or at two distinct holders. Each local relation has K2, meaning that every assignment to all but one of its places extends. Fix a word on all names occurring once. It is missing exactly when the two tests below accept a labeling by one bit per incidence of a holder and a block. There is exactly one accepted labeling for a missing word. This gives polynomial-time counting of distinct missing words for explicit local truth tables, as well as an existence test for any proposed two-input birth.

**Nearest known result.** The [one-free-name and complementary-parity arguments](../../HARD-BINDING-20261211-001/blocks/proof.md#a-parity-obstruction-inside-every-block) identify a parity class on the shared places from a holder into a single component after its removal. The new claims are the simultaneous block equations, their converse and uniqueness, the count over distinct visible words, and the criterion for using a single exceptional local row under parity with exceptions. We use the physical sharing and alphabet of the [instrument](../instrument.md).

## The two tests

Use the ordinary multigraph $G$ for bookkeeping, with holders as vertices and one edge for each twice-occurring name. Distinct names with the same two holders give parallel edges. Names occurring once are exterior. In the statement below all exterior names are pinned, and each shared name is one unknown bit wherever it occurs.

For at least two holders, use the maximal connected blocks on two or more vertices that remain connected after deletion of any one vertex. A single bridge is a two-vertex block, as are two vertices connected only to one another inside a block by several parallel names. Each shared name belongs to exactly one block. The incidence tree has a node for **every** holder and a node for every block, joined when the holder belongs to the block. At its incidence $vB$ write $I_{vB}$ for the nonempty group of shared names at $v$ in $B$. Write $p(x)$ for the sum of bits modulo two.

A certificate assigns bits $y_{vB}$ subject to these tests.

1. At each holder $v$, its pinned local relation forbids the **entire** product of the classes $p(x_{I_{vB}})=y_{vB}$ over its incident blocks. Every hidden row with these group parities must be forbidden at the given exterior letters.
2. At each block $B$,
   $$
   \bigoplus_{v\in B}y_{vB}=(|V(B)|-1)\bmod2 .
   $$

For a single holder there are no blocks. The product on the empty list of groups contains the sole empty hidden assignment. The first test says precisely that the pinned local word is forbidden. The unique candidate labeling is empty.

For completeness, the incidence tree can be obtained by splitting a connected multigraph at any holder whose deletion disconnects it, retaining that holder in each resulting piece. A connected subgraph surviving every one-vertex deletion cannot meet two components of such a split. Iterate until no further split exists. This partitions the edges into the maximal blocks just defined. Each nonsplit piece has a star as its incidence tree. Identifying the repeated splitting holder in the trees of the separate pieces preserves a tree, proving the assertion by induction. A block of size two requires no internal cycle for this argument. Removing a holder $v$ from the incidence tree gives one branch per incident block $B$. In the physical graph $G-v$ this branch is a single component $C(v,B)$, because $B-v$ is connected and each further block joins through its common holder. Its interface to $v$ consists of exactly $I_{vB}$. Removing a block *node* from the incidence tree instead separates the outward branches at its distinct holders.

## Necessity

In a connected set of holders with at least one free exterior name, prescribe all other exterior letters arbitrarily. Choose a spanning tree rooted at a holder of the free name. Fill all other still unassigned names except that free name and the tree edges arbitrarily. From the leaves up, use K2 to meet the relation at each nonroot by choosing its edge to its parent. Use the free exterior name at the root. This includes a one-holder component. It applies to exterior interfaces created by deleting holders, as well as to originally loose names.

Suppose the full exterior word is missing. Fix $vB$ and keep all original exterior pins. Let $D$ be the words on $I_{vB}$ extendible in $C(v,B)$. They project fully after forgetting any one interface bit by the preceding spanning-tree argument. In each other component of $G-v$, independently select a satisfying assignment with its interface to $v$ free. Such an assignment exists by the same argument. Fix its interface values at $v$. The resulting allowed slice $A$ at $v$ on $I_{vB}$ also projects fully after forgetting any one bit, by local K2. The sets $A,D$ are disjoint. A common word would glue all the assignments to a full completion.

For any coordinate, partition the interface cube into pairs of words differing only there. Each pair must meet $A$ and $D$, so it contains exactly one word of each. This holds in every coordinate. Starting at the zero word and flipping coordinates shows that $A,D$ are precisely complementary parity classes, including for a one-name interface. The class $D$ is determined by the component alone. Set $y_{vB}$ to its parity. For **any** jointly feasible choice from the other components, the allowed slice at $v$ is the opposite parity.

All components of $G-v$ have disjoint assignments apart from the names they offer to $v$, which are distinct for different components. Every tuple of interface words of their respective parities $y_{vB}$ is jointly attainable outside $v$. The pinned relation at $v$ must therefore forbid that whole product, giving test 1.

Now fix a block $B$. At each $v\in B$ fill all its outward branches, those at blocks other than $B$, retaining the values they present at $v$. The outward branches for distinct $v$ are disjoint by the incidence tree. The allowed slice on $I_{vB}$ is exactly parity $1+y_{vB}$. On any finite connected multigraph a system of prescribed vertex parities on its edge bits has a solution exactly when their sum is zero modulo two. Necessity counts both occurrences of every shared name. Sufficiency fixes the nontree names arbitrarily and solves up a spanning tree, with the last equation following from the total. If $\bigoplus_{v\in B}(1+y_{vB})=0$, this would fill $B$ and complete the whole pinned word. Its value must be one, giving test 2 at every block.

## Sufficiency and uniqueness

Suppose both tests pass and an allowed physical completion exists. At every holder at least one actual group parity must differ from its incidence bit by test 1. On each block all actual group parities sum to zero, since each shared name is counted twice. By test 2 the number of agreements in that block is odd, hence at least one. For $n$ holders and $b$ blocks the tree has just $n+b-1$ incidences. There is no room for at least $n$ disagreements and at least $b$ agreements. This proves sufficiency.

For two accepted labelings of the same exterior word, keep just the tree incidences on which they differ. The parity test rules out exactly one differing incidence at a block. It is also impossible at a holder. Choose any actual row of the product for the first labeling, respecting its exterior pins, and flip one shared name in the single differing group. The resulting row belongs to the second forbidden product. These two forbidden rows differ in one place, contrary to K2. Every group used here is nonempty, so every stated parity class can be realized. A nonempty finite subforest has a leaf. The labelings are equal.

Pins on shared names are also allowed for a **fixed feasibility question**. Substitute each such bit at both of its holders and delete its edge from the graph of unknown names. The resulting components are independent given the fixed pins. A component with any genuinely free exterior name is feasible by the spanning-tree argument. In each other component use the tests on the reduced graph, including a singleton whose entire local word is fixed. The restricted relation retains K2 on its remaining places. Uniqueness above is per obstructed connected component. If several components are impossible they are separate reasons the original pins fail.

## Counting, representations and the pair menu

Write $l_v$ for the number of exterior letters at $v$, $h_v$ for the number of shared letters there, and $k_v$ for its number of incident blocks. The local arity is $r_v=l_v+h_v$. For an exterior word $a$ at $v$ and a $k_v$-bit vector $j$, set $F_v(a,j)=1$ precisely when test 1 holds at that holder. To build this table initialize all entries to one. Each local allowed row gives its exterior word and its vector of group parities. Clear that entry. There are at most $2^{l_v+k_v}\le2^{r_v}$ entries. For partial exterior pins $P_v$ put

$$
 C_v(j)=\sum_{a\ \mathrm{agreeing\ with}\ P_v}F_v(a,j).
$$

The number of distinct missing exterior words extending these pins is

$$
 \sum_y\ \prod_v C_v\bigl((y_{vB})_{B\ni v}\bigr)
 \prod_B {\bf1}\!\left\{\bigoplus_{v\in B}y_{vB}=(|V(B)|-1)\bmod2\right\}.
$$

Indeed each tuple of local exterior words assembles uniquely since each exterior name has one holder. Existence of a certificate counts a missing word, and uniqueness counts it exactly once. Whenever an exterior name is still free, the partial pins themselves admit a completion, even if some full exterior words extending them are missing.

Evaluate the sum up the incidence tree. The message across its parent incidence has two entries indexed by its bit. A holder multiplies the child messages into $C_v(j)$ and sums over their bits at each parent-bit value. A block multiplies the incoming messages while keeping just two totals, indexed by the partial XOR, and selects the final XOR required for the parent bit. At a root sum with its full local test. A block with many holders therefore takes time proportional to its number of incidences, with no exponential enumeration of block words. The number of possible exterior words is the total $2^{\#\text{unpinned exterior}}$ less the missing count. After pins on shared names disconnect the problem, multiply the possible-word counts of its components and subtract from the global total if a missing-word count is desired.

A direct splitting algorithm using repeated connectivity tests finds the blocks in polynomial time. For dense truth tables the local preprocessing takes $O(\sum_v(1+r_v)2^{r_v})$ elementary bit inspections and holder sums within this bound in arithmetic operations. The parity passes take $O(n+b)$ arithmetic operations. Every unweighted intermediate count has $O(1+\sum_v l_v+n+b)$ bits, from the total number of exterior and incidence-bit assignments. For fixed arity the local tables cost a constant per holder. Explicit tables permit varying arity. A sparse list of forbidden rows also works in time polynomial in its input length. For each $(a,j)$ the corresponding product has exactly $2^{h_v-k_v}$ rows. Group distinct listed forbidden rows by this signature and keep only the signatures with that full count. The holder sum can use just its nonzero entries. An explicit list of allowed rows of positive arity already has at least $2^{r_v-1}$ entries by K2.

A succinct circuit at unbounded arity is a different input convention. For a Boolean formula $f(x)$ one holder can forbid exactly the words $(x,t)$ satisfying $f(x)$ and $t=p(x)$. The forbidden words all have even parity, giving K2, and their number is exactly the number of satisfying assignments to $f$. The local relation has a circuit of size polynomial in the formula length. Thus the explicit-table hypothesis has computational content.

Given a proposed two-input write, add the proposed copy on its specified two old exterior names, retaining their actual identities, and compute the missing count on the new exterior. This test also covers two shared names from the same earlier holder. For a connected result with a nonempty exterior, its allowed projection always has K2 by the free-name argument, and hence is nonempty. It meets K1 precisely when the missing count is positive. If the particular definition of a knot requires at least three observed names, check that arity as well. On an empty exterior the only two possible projected relations are empty and full, and neither is simultaneously nonempty and constrained. When distinct possible pairs are the offers, enumerating all $\binom{l}{2}$ pairs on a list of size $l$ gives the complete menu in polynomial time for an explicit new primitive and specified placement of its two inputs. Repeating for separately admitted ordered placements is also polynomial in their number.

The unweighted formula counts each visible word once. Multiplying each summand $F_v(a,j)$ by a specified local weight on $a$ gives the exact weighted sum for product weights over holders, including independent visible-letter weights. Rational weights can be cleared with one common denominator per local table, whose bit length is at most the sum of the stated denominator lengths. Exact conditional counts also permit sampling uniformly among distinct missing or distinct possible visible words by successively fixing each bit. Uniformly drawing one of the actual legal physical pairs uses the menu count. Giving each complete physical assignment equal weight on the other hand weights *possible* words by their hidden completion counts. The [eight-place reduction](../../HARD-BINDING-20261211-001/counting/proof.md) proves counting those completions hard even on its promised legal histories. The present sum counts certificates of missingness and never sums hidden witnesses of possible words.

**Parallel names next to a bridge.** Let the first holder require $p+q=a$, the second forbid exactly $p+q=b$ together with $r=1$, and the third require $r=c$, using binary sums. The exterior is $(a,b,c)$. Each relation has K2. Direct enumeration of the hidden bits and, independently, of all four incidence labels gives just two missing words $001,111$, each with one certificate. The parallel $p,q$ belong to one block and $r$ is a bridge. For a proposed four-place even-parity write at $a,b$ with fresh $t,u$, direct enumeration gives just the missing words $100,111$ on $(c,t,u)$. The canonical checker gives K1–K3 for both projected tables.

## Parity with arbitrary exceptions

The following criterion applies after arbitrary pins and to any prescribed sets of exceptional local rows. Work on one connected component of the **unfixed** shared names. Pins have been substituted at both holders. If an exterior letter remains free, the all-parity law itself can be filled using that letter last. Otherwise let $q_v$ be the required ordinary parity of the remaining shared names at $v$, with all pinned contributions already subtracted. Assume every assignment of that parity is allowed. Any additionally allowed row of parity $1+q_v$ is called an exception. Retain only exceptions compatible with the pins. Set $q=\bigoplus_v q_v$.

If $q=0$, ordinary equations alone suffice. If $q=1$, a completion exists exactly when some holder $v$ has a compatible exceptional row $e$ for which **every** component $C$ of $G-v$ satisfies

$$
 \bigoplus_{w\in C}q_w
   =\bigoplus_{\substack{\text{free shared names }a\\\text{from }v\text{ into }C}} e_a .
$$

When this holds one may use just that exception. Fix its incident names to $e$ and solve all ordinary equations separately in each remaining component by a spanning tree. The displayed tests are exactly their consistency conditions. If $G$ has just $v$, there are no component tests. Repeated links count with their distinct assigned bits.

For necessity, any completion has an odd number of exceptional holders, because the sum of the actual shared parities is zero. Take any spanning tree and its smallest subtree containing all exceptional holders. If there is more than one, a leaf $v$ of this subtree is exceptional, and all the other exceptional holders lie in a single component of $G-v$. Their number there is even. With the actual row at $v$ fixed, sum the old vertex equations inside each component. Every internal name appears twice and cancels, so the discrepancy for its ordinary equations equals the parity of its number of old exceptions. Every component therefore satisfies the displayed test. If there is only one exception, fixing it gives the same conclusion directly.

For any proposed exceptional row of the wrong parity at $v$ when $q=1$, the XOR of all the component discrepancies is $q+q_v+p(e)=0$. Consequently if the test fails it fails in at least two distinct components. In a missing instance every compatible exception at every vertex has at least two such failed components. A smaller one can be chosen from each incompatible proposal. In particular it has at most $(n-1)/2$ vertices when the component containing $v$ initially has $n$ vertices. This is a statement about the individual proposed row.

At a missing exterior word the general certificate can be read directly from these ordinary charges. For every incidence $vB$,

$$
y_{vB}=\bigoplus_{w\in C(v,B)}q_w .
$$

Every interface tuple of this parity extends in $C(v,B)$ with all holders ordinary by the connected parity equations. Necessity in the general theorem showed that the complete feasible interface is a single parity class. It must therefore be this one, even with the additional exceptional words present. Given explicit lists of compatible exceptional words, the single-exception criterion can be tested in polynomial time by precomputing these component totals and checking the group sums of each candidate.

With disconnected free shared names, a completion can require one exception in each odd component. For example use three copies of the eight-name odd-or-constant law in a chain with two shared names at each meeting, and pin every name to zero, including the four shared names. Each resulting singleton requires its all-zero exception. Treating the original connected graph as connected after those pins would give an incorrect one-exception conclusion.
