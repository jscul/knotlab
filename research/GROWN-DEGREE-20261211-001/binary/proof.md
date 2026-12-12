# Exact characteristic-two degree on the doubled tree

**Standard statement.** Grow a complete binary tree of height $h\ge1$, with the root at depth zero. Each child consumes two distinct names of its parent. The two names on each parent–child link are separate Boolean variables, shared by their actual two holders. There are $N=2^{h+1}-1$ physical six-name knots. Each permits the odd words and both constants. Pin every once-used name to the specified visible word. Use one indicator of a full forbidden local assignment for each compatible tuple, as in the [instrument](../instrument.md). Static degree is the maximum degree of a nonzero product in a single polynomial identity for one.

**Nearest result.** For the odd-only strengthening, summing the parity equations in characteristic two gives a constant-degree certificate. Those equations need not hold on the two constants of the original law. We compute their effect directly. The [companion proof](../proof/proof.md) gives a logarithmic upper bound on every legal six-name history and degree at most six if intermediate equations can be reused.

**Theorem.** All missing visible words of the complete doubled tree fall into the following two cases. For $h\ge2$ the entries are the **exact** static degrees over every field of characteristic two.

| Root's two visible letters | Four visible letters of each leaf | Static degree |
|---|---|---:|
| Equal | Every leaf has weight two | $h+5$ |
| Different | One leaf has weight one or three, every other leaf weight two | $h+4$ |

At $h=1$ both cases have degree four. The lower bounds in this table hold over **every** field. For the same pins the odd-only law in characteristic two has exact degree six at $h\ge2$ and four at $h=1$. The original upper certificates below are ordinary polynomial identities. The lower bounds also hold if the degree of each local product is measured after Boolean reduction.

## Which visible words are missing

Cut the two names on one link, temporarily viewing their bits as an interface. Each side is connected. After pinning all its other visible names, either one of the two interface letters may be left free to extend every choice of the other. In fact, fix the other nontree letters arbitrarily and solve up a tree toward the holder of the free letter, using K2 to satisfy each knot at its last unassigned letter. Hence each side permits at least two interface words, and if it permits exactly two, it must permit both equal words or both mixed words. When the full word is missing the two sides are disjoint, so each permits exactly one such pair and the other permits its complement. The two orientations in any permitted class are genuinely attainable.

For a leaf with four visible letters of weight zero or four, three incoming words extend. Such leaves cannot occur in a missing word. At weight two the incoming pair must be mixed. At weight one or three it must be equal. For a subtree write $s_e=1$ when it requires mixed on its link $e$ to its parent, and $s_e=0$ when it requires equal. At a nonroot internal knot whose two child links have required parities $s_l,s_r$, the children can realize their permitted orientations independently. If both are equal, every parent pair is possible: a mixed parent gives odd total, and an equal parent can be extended by choosing both children constant at the same letter. This contradicts the cut condition. Otherwise a child is mixed, the two exceptional constant words are unavailable, and the incoming pair has required parity

$$
 s_p=1+s_l+s_r\pmod 2 .
$$

In particular two mixed children force mixed, and one equal child forces equal. Induction gives at most one leaf of weight one or three below each nonroot knot. It exists precisely when that subtree's incoming pair is required equal.

At the root include its fixed visible pair as the third pair. If the number of mixed pairs there under the two child requirements is odd, the physical word extends. If all three are equal, choose the two child orientations matching the root's letter to extend by a constant. Exactly two mixed pairs, on the other hand, forbid every orientation. This proves both directions of the classification in the table. With $L=2^h$ leaves, the numbers of missing words in its two rows are $2\cdot6^L$ and $16L\,6^{L-1}$. In particular the displayed root-zero, leaf-weight-two pinning is missing. All prefixes of these trees are legal by the [prefix argument](../../HARD-BINDING-20261211-001/blocks/proof.md#existence-projections-and-prefixes).

## A local identity gives the upper bounds

Work in characteristic two. For an actual physical pair with bits $a,b$, its mixedness is the **linear** polynomial $a+b$. For an internal knot use $p,l,r$ for the mixedness of its incoming, left-child and right-child pairs. These involve disjoint pairs of physical names. On every allowed physical tuple,

$$
 E=(p+l)r=0 .
$$

Indeed if $r=1$ the right pair is mixed, so the knot is odd and $p+l=0$. If $r=0$ the product vanishes for both constant alternatives as well. $E$ is multilinear. Any multilinear polynomial $P$ on local bits is exactly $\sum_\beta P(\beta) I_\beta$ as an ordinary polynomial, by expanding in the basis of tuple indicators or interpolating one coordinate at a time. Thus $E$ is a linear combination of the **original** forbidden indicators of this knot, whose degree is six. With a visible pair substituted, the same observation uses the smaller pinned indicators.

For each edge with required parity $s_e$ put $B_e=p_e+s_e$, its wrong-parity indicator. At each nonroot internal knot choose as its right child one requiring mixed. The classification ensures such a child exists and gives $s_r=1$, $s_p=s_l$. The exact polynomial identity

$$
 B_p=B_l+(p+l)B_r+(p+l)r
$$

follows by expanding its right side in characteristic two. At a leaf, $B_e$ is already the sum of its two forbidden pair indicators. The internal identity therefore propagates the wrong-parity indicator to the children with one constant multiplier and one linear multiplier, plus a sum of genuine local generators. Recursive substitution produces a **single static identity**, with at most one extra degree per ancestor. No newly named polynomial is used as an axiom.

In the first row of the table the root's visible mixedness is $p=0$ and both children require mixed. Take its formal required parity to be $s_p=1$. The same identity has $B_p=1$, the child coefficients one and $l$, and local term $lr$. The latter is a sum of forbidden root indicators of degree four. At an internal knot of depth $j\ge1$ the outside multiplier has degree at most $j$, so the cost including its own indicators is at most $j+6$. At a leaf the cost is at most $h+2$. Since $j\le h-1$, the total degree is at most $h+5$ for $h\ge2$, and at most four for $h=1$.

In the second row the root's visible pair is mixed. Its two child requirements have opposite parities, and the actual allowed values at the root obey $l+r=0$ without exception. The identity there is

$$
 1=B_l+B_r+(l+r).
$$

The last term is again a linear combination of forbidden root indicators. **Both** child multipliers are constant at this root. An internal knot of depth $j\ge1$ now costs at most $6+j-1$, and a leaf costs at most $2+h-1$. This gives degree at most $h+4$ for $h\ge2$, and at most four at height one.

## A coefficient forces the required degree

First take the first row, with $h\ge2$. By complementing every physical bit if needed, assume the root pins are both zero. This affine substitution preserves degree and permutes the original allowed words. The orientations of the fixed weight-two words at different leaves are arbitrary.

Place one independent test bit $t_i$ at each knot $i$ of depth $h-1$, the parents of the physical leaves. In this calculation the $t_i$ parameterize actual Boolean assignments to the original hidden variables. They are not available as proof generators. On every link to an actual leaf choose the orientation $(0,1)$. On each remaining link $e$ fix its ordered pair of physical values to

$$
 (0,x_e),\qquad x_e=\prod_{i\ \mathrm{below}\ e}t_i .
$$

The set below such a link is a full descendant subtree of the binary tree ending at depth $h-1$. In particular the link into knot $i$ has $x_e=t_i$. At every nonroot knot above these parents, the three varying bits obey $x_p=x_l x_r$. Their number of ones is zero, one or three. The full six-letter physical word is therefore constant zero or odd, and all of its local generators vanish. Every leaf is also satisfied.

The root fails exactly when every $t_i=1$, because both of its child products must be one. At a parent $i$ of leaves, the six physical letters have weight $2+t_i$. It fails precisely at $t_i=0$, on one fixed forbidden six-bit tuple $\beta_i$. Thus under this substitution the sum of all original certificate contributions at the leaf parents must represent the Boolean function

$$
 1-\prod_i t_i. \tag{1}
$$

At the all-one input these contributions vanish. At every other input they must add to one, since all other physical generators vanish there. This also explains the role of the surviving all-zero physical word at higher internal knots.

Suppose the certificate has degree $D$. A term with the indicator $I_{\beta_i}$ can be written, as a Boolean function of the original names, as $I_{\beta_i}$ times a multilinear polynomial in **exterior** names of degree at most $D-6$. Indeed substitute the corner $\beta_i$ into its multiplier and reduce powers of the remaining variables. The two resulting factors have disjoint variables. For any nonzero exterior multiplier their multilinear product has degree exactly six plus its degree, since the six-place indicator has a nonzero full monomial. This reasoning covers both the ordinary degree convention and the convention that measures the product after Boolean reduction. Boolean axiom terms vanish on the test assignments.

The indicator becomes $1-t_i$. Every monomial of its remaining multiplier becomes either zero or the product over a union of at most $D-6$ full descendant subtrees (constant factors do not contribute). Use the unique multilinear representative in the test bits. The coefficient of $\prod_i t_i$ in (1) is $-1$, nonzero in every field. Therefore at least one term $(1-t_i)\prod_{j\in U}t_j$ must contribute this monomial. It vanishes when $i\in U$. When $i\notin U$ it can contribute only if $U$ consists of **all indices except $i$**.

There are $2^{h-1}$ indices. A union of $d$ rooted subtrees in this complete tree is a disjoint union of at most $d$ maximal ones. Each contains a power of two indices. The binary digit sum of the union's cardinality is therefore at most $d$, since carrying when adding powers of two only decreases their number. The cardinality $2^{h-1}-1$ has $h-1$ binary ones. We conclude

$$
 D-6\ge h-1,\qquad D\ge h+5.
$$

In the second row exactly one root-child subtree has the exceptional leaf. It permits either equal orientation on its incoming link. Fix its link to $00$ and fix all its other hidden names to a satisfying extension. Also fix the incoming link of the opposite child to $00$. The old root is satisfied because its own visible pair is mixed. What remains is exactly a complete doubled tree of height $h-1$ whose top pair is now pinned zero and whose leaves all have visible weight two. Every generator outside that tree vanishes. Restriction of a static identity can only remove terms or lower degrees, including in the Boolean quotient. For $h\ge3$ the first-row result at height $h-1$ gives $D\ge h+4$.

For $h=2$ in this second case, a certificate must have a nonzero contribution from each nonroot internal knot. Omitting any one knot leaves a satisfying assignment at the fixed pins, by the [connected omission argument](../../HARD-BINDING-20261211-001/blocks/proof.md#existence-projections-and-prefixes). Its six hidden names are distinct, so any nonzero contribution from its forbidden indicators costs at least six. At $h=1$ the same argument at the four-hidden-name root costs at least four in either case. These bounds match the upper identities.

## Odd-only control and intermediate tree sizes

Strengthen every local relation to odd weights, at exactly the same pins. In characteristic two the local parity defect is one plus the sum of the six physical bits, with visible values already substituted. It equals one on its forbidden words and zero elsewhere, so it is an ordinary sum of the strengthened local tuple indicators by multilinear interpolation. Add these equations over all holders. Each shared bit occurs twice. In both missing classes of the table the total visible weight is even and the number $2^{h+1}-1$ of holders is odd. The sum of the defects is therefore one. This is a static certificate of degree at most the largest local number of hidden names, six for $h\ge2$ and four for $h=1$. Omitting any one holder again leaves a satisfiable assignment, since odd-only has K2. A holder of that largest local degree must contribute some nonzero multiple of one of its full local tuple indicators. The exterior-multiplier argument used above bounds its degree from below by the number of local hidden names. This proves equality for the strengthening.

The exact first-row examples extend to every intermediate total size. Start at height $h\ge2$ with equal root pins and extend one original leaf by any finite chain of double uses. At each holder on this extension that now has one child, including the original leaf, pin the two remaining visible letters to opposite values. Keep the last leaf's four visible letters at weight two. At each such one-child holder the allowed incoming and outgoing pair parities $p,q$ satisfy $p=q$, since the visible pair is mixed and forbids both constant words. Thus all the old required mixed pairs are still forced and the word is missing. For the lower bound on degree, fix every newly shared pair to $(0,1)$. All added local constraints are then satisfied. At the original leaf its two surviving visible letters and its newly fixed pair together have weight two, recovering the original height-$h$ problem. This restriction preserves the lower bound $h+5$.

In the characteristic-two upper certificate, the identity at each one-child holder is $1+p=(1+q)+(p+q)$, where $p+q$ is a sum of its forbidden four-hidden-name indicators. The multiplier on the outgoing defect is one, so the whole additional chain inherits the multiplier of degree at most $h$ already present at the old leaf. Its local costs are at most $h+4$ and the final leaf costs at most $h+2$. The upper bound $h+5$ therefore holds regardless of the length of this extension. In particular, for every $N\ge7$ select $h=\lfloor\log_2(N+1)\rfloor-1$ and add just enough holders to reach $N$. These legal examples have exact characteristic-two static degree $h+5$. Together with the general upper bound this gives worst-case order $\log N$ at each sufficiently large size. The extension assertion here uses the displayed chain and pins.

## The same upper identity over an arbitrary field

For comparison the mixedness indicator on two bits over any field is $a+b-2ab$. Write $p,l,r$ now for these degree-at-most-two indicators. Let $B_q$ be $q$ if equal is required and $1-q$ if mixed is required. At an internal knot choose $s_r=1$ as above and put $s=s_p=s_l$. Then

$$
 B_p=B_l+(1-2s)(p-l)B_r+(1-2s)(p-l)r.
$$

The last term vanishes on every allowed tuple because $r=1$ forces $p=l$. It is multilinear in disjoint pairs of physical inputs, so interpolation again expresses it as a constant linear combination of local forbidden indicators. The outside multiplier now grows by at most two degrees per ancestor. In the equal-root case take $p=0$, $s_p=1$ as before. In the mixed-root case choose the left child requiring equal, so $1=B_l+B_r+(r-l)$ at the root with both child multipliers constant. This gives upper bounds $2h+4$ and $2h+2$ respectively for $h\ge2$ over every field. In particular the mixed-root case at height two has degree six in every characteristic. Outside characteristic two the preceding bounds do not in general establish exact degree.

A finite check evaluated the sums of the characteristic-two certificate contributions on all $4,096$ hidden assignments at height two, once with equal root pins and once with mixed root pins and one exceptional leaf. Both sums were identically one. The lower-bound test assignments were also checked at every setting of the $t_i$ through height four. These checks supplement the identities above.

## Two missing words on the same eight-name history

Grow the same doubled binary tree, now using eight-name knots allowing odd words and both constants. At height $h\ge2$, one word has characteristic-two static degree exactly $h+5$, and another has degree exactly six. No shared incidence or physical identity changes between them.

For the first word put zeros on both visible names at every nonroot internal knot and all four visible names of the root. Give the six visible names at each leaf a mixed word of weight two. Each leaf forces a mixed incoming pair, and two mixed children then force a mixed incoming pair at their parent. The root forbids its two mixed child pairs, so the word is missing and the history is legal. The first-row upper identity carries over. Whenever the right pair is mixed, the knot cannot be constant, and all additional visible zeros contribute zero to its parity. In the coefficient lower bound, every upper test tuple is odd or all zero, each leaf parent still fails on one fixed physical corner with **six hidden names** when its $t_i=0$, and the root still fails only at the all-one test input. Thus both degree bounds apply exactly. Only the all-zero exceptional word is used by the lower test.

For the second word give every holder exactly one visible one and make all its other visible letters zero. Change one additional zero at the root to one. Every holder still sees both visible letters, since every holder has at least two visible names and the root has four. This removes every constant alternative. The total visible weight is now $N+1$, even, while the required sum of the local odd parities is odd. Each shared name occurs twice, so the word is missing. Summing the local defects gives the degree-six identity in characteristic two. A nonroot internal knot has six hidden places and every omission leaves a completion, so degree six is necessary. Unbounded degree on the exhibited word therefore coexists with a constant-degree missing word on precisely the same eight-name tree.
