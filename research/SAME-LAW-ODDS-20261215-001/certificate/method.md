# Certifying an anonymous forecast for one fixed law

**Standard statement.** Fix an even arity $r\in\{4,6,8,10\}$, one admissible missing-weight set $F$, and a number $0\le n\le4$ of successful payments from its single seed. Consider the two indexed Boolean readings $S,I$ of the present missing set $H$. A source of different anonymous odds requires two distinct permutation classes of reached $H$ at that same $(r,F,n)$, a **single** name bijection preserving both readings, and unequal probabilities for the same event under the same free future draw. Below is an exact finite criterion for checking all three conditions. It also shows why supplying the individual slot numbers of freshly observed issues would give the same comparison. [Design](../design.md)

**Nearest established result.** The earlier within-law comparison checked the first two conditions through three payments. Its eight-name example changes a marked pair's future while using the same opening twice. Its common-continuation price example uses two different seeds. The present question compares unmarked futures inside one law, with one equal-rank bound beyond that census. [Earlier comparison and controls](../../BEYOND-EIGHT-20261215-001/cases/proof.md) · [Earlier draw and projections](../../BEYOND-EIGHT-20261215-001/forecast.md)

## The complete set of candidate relations

Write $r=2m$. Selecting $F$ means selecting a nonempty subset of $\{0,\ldots,m\}$ with no consecutive indices and reflecting it about $m$. Reflection imposes no further adjacency condition. The numbers of subsets on intervals of lengths $j$ obey $a_j=a_{j-1}+a_{j-2}$, by absence or presence of the final index, with $a_0=1,a_1=2$. Subtracting the empty subset gives $4,7,12,20$ laws respectively. Compare within each of the 43 separately. The number $N=r+n(r-4)$ of living names determines $n$ when $r>4$. At arity four the equal-rank restriction must be imposed explicitly.

Let $q=r-2$. For a proposed pair and fixed assignment $z$ of the old surviving names, write $H_{ab}(z)$ for membership in the old missing set with the two inputs set to $a,b$. At fresh weight $t$ the new word is missing if and only if

$$
\bigl[H_{00}(z)H_{11}(z)\ \text{and}\ t+1\in F\bigr]
\quad\text{or}\quad
\bigl[H_{01}(z)H_{10}(z)\ \text{and}\ t,t+2\in F\bigr].
$$

Indeed the two excluded input sections together must cover all four fillings. Nonconsecutive missing weights, and then the proper-projection condition at later stages, allow each section at most two fillings. The only two-element possibilities are the equal and the opposite input pairs. Proper projections persist after joining. On forgetting an old exterior letter, first choose shared inputs satisfying the fresh copy, then extend the old copy in the forgotten letter. Forgetting a fresh exterior letter works in reverse. Thus a nonempty new missing set certifies a legal payment. When both fresh-weight alternatives exist, current payment eligibility equals $S$. A first self-meeting can occur only if both alternatives exist. A law failing that seed test has its seed at rank zero and empty higher ranks. This exception matters even if the seed has supported reversals. [Physical completion test](../../BEYOND-EIGHT-20261215-001/forecast.md)

Keep the sets of surviving names from each supplier, including the seed, as a temporary means of enumerating histories. They have sizes $g_1,\ldots,g_k$. All permutations inside a supplier preserve $H$, by induction from the symmetric seed and the displayed join. Thus the set of **all** missing group-weight vectors determines the entire relation because every choice of named bits with a listed vector is missing. For each two-group type of payers test one actual pair if it exists. Its named multiplicity is $g_i g_j$ for $i\ne j$ or $\binom{g_i}{2}$ for $i=j$. The within-group permutations are transitive on each type. For an accepted payment remove the two positions, apply the displayed condition at every remaining weight vector and every $t$, and append the new $q$-name issue. Direct projection of the native copies along a stored representative history is a separate way to check the resulting set.

Only exact **full relation** isomorphism can identify two presentations for further expansion. Any isomorphism gives a bijection of their actual eligible pairs, and extends across each matched payment by any bijection of the $q$ new names. Projection commutes with those relabelings. Induction therefore gives every reachable permutation class, including when the chosen representative and the path it replaces have different supplier descriptions. A stopped state contributes no child. A stored path with a specified pair of actual names at each step, or a supplier recipe with a deterministic convention for choosing its two names, witnesses reachability.

There are three counts here. The number of representatives counts distinct anonymous relations. The number $L_n(H)$ of named histories counts sequences of unordered payers starting from a fixed naming, using a fixed fresh roster at each step. Let $M(H,K)$ be the number of eligible unordered named pairs of a representative of $H$ yielding the anonymous successor $K$. It is the sum of the above type multiplicities with that successor, and is independent of representative. Then

$$
 L_0(\text{seed})=1,\qquad L_{n+1}(K)=\sum_H L_n(H) M(H,K).
$$

The probability of reaching $K$ uses the corresponding **sum of pair prices** in place of $M(H,K)$. No probability of the history used to reach $H$ enters a comparison of futures from that given opening.

## Two exact comparisons using only one name map at a time

For a structure on the present names, put $x,y$ in the same class when exchanging just them preserves that structure. Transitivity of this equivalence follows because conjugating $(y\,z)$ by $(x\,y)$ gives $(x\,z)$. Every permutation within a class preserves the structure. An isomorphism maps whole classes to classes of equal size. Define these classes separately for the full relation and for the reading. They need not coincide.

* On $H$, test the transposition on the entire missing predicate. Zero numerical exchange loss computed from the entire predicate is equivalent. After merging, keep the sizes and the complete set of missing weight vectors on the resulting classes. Such vectors recover the set because all their named realizations are equivalent inside classes.
* On the reading, test a transposition on every $S(p)$ and every $I(p,t)$ under that *same* permutation. A query uses two distinct names for $S$, three for overlapping pairs, or four for disjoint pairs. Within an enumerated physical presentation fix all marked bits, with as many distinct positions from each supplier as the query actually uses. A single vector of unmarked weights and one assignment to the marked positions must give the required three memberships and the failed fourth for $I$. This suffices because unmarked positions stay fixed and are interchangeable within each supplier. There is no multiplication of witness counts. Between queries the witnessing word can change.

For either comparison, try class bijections respecting sizes and retain the entire data in a deterministic order. One can, for example, sort the sizes and take the lexicographically least complete representation over permutations preserving that size sequence. Equal codes give a whole-class matching. Match the individual names within corresponding classes in any fixed order and retain that name bijection. Conversely any valid name isomorphism appears among those trials. Equality of exact codes therefore characterizes isomorphism. A hash may select candidates for comparison. The decision uses the codes themselves.

There is a small complete description of the *reading* at the frozen bound. With $k$ measured transposition classes let $t=k(k+1)/2$. There are at most $t$ single-pair bits. The overlap bits have at most $kt$ types, given the class of the repeated name and the unordered two classes of the other, distinct names. The disjoint bits have at most $t(t+1)/2$ types, given the unordered pair of pair types, with all four names distinct. The class sizes identify the impossible queries. Any two actual queries of one type correspond by within-class permutations. Every surviving supplier lies in a single measured transposition class, so $k\le n+1\le5$ even when the supplier partition itself is hidden. Consequently the class sizes and at most **210 Boolean entries**, compared under at most $5!$ class orderings, suffice for an exact reading match here. The measured classes can be computed from $S,I$ alone. The bound concerns the representation after finding them.

For a cheaper sufficient test of *separation*, use the sorted measured class sizes together with the three totals of true $S$, true overlapping $I$ and true disjoint $I$. These totals count actual named queries. They are preserved under any name bijection. If every full relation representative in a given $(r,F,n)$ has a distinct such tuple, that bucket is already certified to separate, without a complete search for name correspondences. A tie calls for a complete code comparison.

A second exact description uses two sorts of objects, names and unordered pairs. Mark each pair by $S$, link it to the two names it contains, and record the symmetric binary relation $I$ on the pair sort. A sort-preserving isomorphism necessarily acts by one name map, as the two individual endpoints determine each pair. Dropping the endpoint incidences would break this proof. For example on four names, taking each pair to its complementary pair preserves which pairs overlap, but sends the three pairs incident to one name to three with no name in common.

## Every forecast outcome through three payments

Use tag 0 for every name present at the observation cut. Tag names issued by the $j$th observed payment with $j$. A payment records an unordered pair of tags, including two equal tags when two different names have the same origin. Each spent name is hidden at once, so it cannot reappear as an input. An earlier supplier or a particular earlier name never appears in the record. For a state $X$ retaining $H$ and these public tags, write $E_X$ for its eligible unordered pairs, $d_i$ for the number of partners of $i$, and $a_X$ for the number of names of positive degree. If $E_X$ is empty there is a stop. Otherwise the probability of pair $p=\{i,j\}$ is

$$
w_X(p)=\frac{1}{a_X}\left(\frac{1}{d_i}+\frac{1}{d_j}\right).
$$

These prices sum to one by counting once from each eligible first name. Write $X_p$ for the colored successor with its new issue bearing the next chronological tag, $\tau_X(p)$ for the unordered tag pair of $p$, and

$$
T_X(u)=\sum_{p\in E_X:\ \tau_X(p)=u}w_X(p).
$$

Define $T_X$ to be zero on a stopped state. Equivalences used to merge future states or pair types must preserve $H$ **and** the tags. Permutations within each intersection of a supplier and a tag suffice. A full uncolored isomorphism at an intermediate state can wrongly exchange new names with old ones.

If $X$ is the opening, the first payment, when possible, records $00$. The first diagnostic has the exact unconditional price

$$
P_X(D)=\sum_{p\in E_X}w_X(p)T_{X_p}(11).
$$

The empty sum is zero. A useful local check needs only the common degree $d_U$ of the $q$ new names at $X_p$ and whether one new–new pair is eligible. Fresh-name symmetry implies all such pairs have the same answer. When they are eligible,
$T_{X_p}(11)=q(q-1)/(a_{X_p}d_U)$, and otherwise it is zero. The denominator includes *every* competitor.

Through three payments there are at most 23 record types. Write
$u\in\{00,01,11\}$ for the second payment, and
$v\in\{00,01,02,11,12,22\}$ for the third. One record stops before the first payment, one stops after the first, three can stop after the second, and 18 reach the third. An impossible use of a depleted issue has zero probability. The full distribution is

$$
\begin{aligned}
P_X(\mathrm{stop}) &= {\bf1}\{E_X=\varnothing\},\\
P_X(00,\mathrm{stop}) &= \sum_{p\in E_X}w_X(p){\bf1}\{E_{X_p}=\varnothing\},\\
P_X(00,u,\mathrm{stop}) &=
 \sum_{p\in E_X} w_X(p)
 \sum_{\substack{s\in E_{X_p}\\\tau_{X_p}(s)=u}}
 w_{X_p}(s){\bf1}\{E_{(X_p)_s}=\varnothing\},\\
P_X(00,u,v) &=
 \sum_{p\in E_X} w_X(p)
 \sum_{\substack{s\in E_{X_p}\\\tau_{X_p}(s)=u}}
 w_{X_p}(s) T_{(X_p)_s}(v).
\end{aligned}
$$

The 23 probabilities sum to one by the one-step normalization at each nonterminal state and the unit stop mass at each terminal state. After a third payment the horizon has been reached. A later stop is outside the record. In particular the $u=11$ mass, summed over every third payment **and** the stop after two, recovers $P_X(D)$.

### Publishing fresh slot numbers is an equivalent refinement

Suppose each issue during observation also gives its $q$ slots arbitrary distinct public numbers $1,\ldots,q$. The observer may now recognize which particular fresh slots pay later. Pre-observation names still appear only as tag 0, the order of payers within a payment stays hidden, and no extra mark controls the draw. Conditional on any possible origin-only record, **all compatible slot-number refinements have equal probability independently of the opening**.

To see this, for each recorded issue $j$ let $c_{js}$ be how many of its names are consumed at payment $s>j$ and let $k_j=\sum_s c_{js}$. A refinement chooses, for each $j$, disjoint subsets of its $q$ named slots of the specified sizes $c_{js}$. There are

$$
L(\omega)=\prod_j\frac{q!}{(q-k_j)!\prod_{s>j}c_{js}!}
$$

refinements of a possible record $\omega$. Any two choices correspond by independent slot permutations, one per chronological issue. Apply the permutations at issuance and carry them through the subsequent history. The native join is symmetric in the fresh slots and all pair prices are equivariant. The resulting bijection fixes the opening, preserves the probability of every underlying history and carries one refinement to the other, including early stops. Each refinement therefore has probability $P_X(\omega)/L(\omega)$. Every compatible refinement of a positive-probability record is itself possible. Thus publishing these slot numbers can neither create nor erase an anonymous odds difference between openings of this fixed law. This argument gives no such equivalence for publishing pre-observation name identities.

The *order of the two payer draws* is a separate issue. Conditional on unordered pair $\{i,j\}$ the chance $i$ was drawn first is $d_j/(d_i+d_j)$. If the two degrees agree for every eligible pair at every state in the window, the ordered draws are fair orientations of the unordered path. The symmetric join then makes recording these orientations another opening-independent refinement. The stipulated observer forgets that order, so the two-term price above applies without a degree-equality hypothesis.

## Decision and evidence grades

At each fixed law and opening rank, group every distinct full relation code by its exact reading code. A singleton bucket has only one possible anonymous relation. Any full-relation isomorphism couples identical stops, pair draws and new issues by induction, so all its anonymous future probabilities agree at **every** horizon. The coupling may use a different map from one proposed reading matching. Neither a failed reading map on a marked payment nor an automorphism of one opening price-compares two anonymous openings.

In a multiple-relation bucket take actual reached paths to the representatives and retain one simultaneous reading map per proposed pair. First compare the rational $D$ prices. On a tie compare the full rational record vectors above. A differing coordinate names the event directly. A tie at both tests leaves the rest of that bucket and the other laws to check. Comparing each vector against a common representative suffices for all-pairs equality by transitivity. If matched distinct relations have identical vectors, that establishes equality through three payments only. A search with no multiple-relation bucket has no target odds to price.

The roster count, quotient arguments, bounded 210-bit representation, probability identities and slot-number refinement are mathematical results. Their ingredients are the stipulated symmetry, projection, weighting and observer. The first figure requiring a new enumeration is coverage of the actual relations at rank four. It requires the stored legal histories, ranks, exact codes or rigorous separating invariants, and a check that all eligible extensions were represented. A machine replay using the producer's decisive code is V0. A separate method by the same author is V1. A separately authored reconstruction without calls to the decisive producer routines can supply V2 for the assertions it checks. External replication is V3. A positive price witness additionally requires direct projection of both physical histories and a separate price check. The predecessor's finite exclusion through rank three supplies a comparison dataset. The certificate here supplies no new census result and no conclusion beyond the tested opening ranks.
