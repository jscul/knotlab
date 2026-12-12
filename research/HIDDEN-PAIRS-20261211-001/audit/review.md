# Independent review of hidden-pair recovery

**Verdict.** The [reconstruction](../recovery/proof.md) and [testing lower bound](../lower/proof.md) meet the frozen target. On doubled six-name histories, exact two-letter agreement probabilities determine the unrooted physical incidence on the visible labels, up to renaming spent names. For all sufficiently large numbers $n$ of knots and $0<\delta\le1/3$, the worst-case number of independent projected samples for success at least $1-\delta$ is

$$
  \Theta\!\left(n^{\,2\log_2(65/2)}\log(1/\delta)\right).
$$

The weighting gives every satisfying assignment of the physical names equal mass **before** projection. The probability of a visible word can depend on how many such assignments give it. The lower bound concerns the complete visible row, even with the four parts and their internal incidences already disclosed. The upper bound has no oracle for these parts. Chronology, the choice of seed and the identities assigned only to spent names are outside the recovery target.

## Present and later choices

At a doubled prefix each knot of degree $d$ has $6-2d$ visible names. The missing words have one visible group at weight half its size plus or minus one, with all others at half. Spending two names from one group splits off an ordinary fresh quartet, or transfers the exception to that quartet. This proves the description at every doubled prefix by induction. It gives a missing word, and the all-zero solution is allowed. To fill an arbitrary prescription after dropping a single visible letter, work toward its knot, using one name of the pair toward the next knot for the odd completion. At the last knot the omitted letter is free. In particular, the lower-bound trees can be grown one knot at a time in either switched arrangement. Every same-maker choice actually made is offered.

The current full six-name menu is complete. Conditional on the choice of exceptional group, independent complementation of each group in the uniform missing list makes the cross-group spin product average zero. For distinct names in a common group of size two or four the averages given in the reconstruction are negative, since there are at least two quartets beyond the seed. Hence the missing list recovers the visible partition. It also determines the number of hidden three-neighbor knots by the tree degree sum. It can lose their attachment to the named parts.

For the query about **all** later legal decisions one must permit trials from the same initial relation. In the full six-name law the trial taking two names from different groups leaves an untouched group independently ordinary whenever a third group exists. Its next menu excludes pairs with one name inside that group and one outside. A same-group trial preserves completeness. With exactly two quartets, a cross trial leaves two triples in one paired set. Every second trial on old names either shortens a triple and makes the fresh quartet independently ordinary, or uses both triples and makes two independent ordinary pairs. A same-group first trial still has a same-group second trial leaving a complete menu. These distinguish the partitions using general legal continuations. Identical starting supports give identical supports and menus along *every* common legal continuation, by adjoining the same constraint and eliminating the two old names. An observed single sequence of choices need not supply all these trial answers.

If the same-maker condition is also imposed on the future **offers**, its present menu consists of the pairs within individual visible groups. It discloses the partition immediately. Later such writes only split off a quartet and shorten the previous group. Under either meaning of the future menu the switch between four labelled quartets at two fully hidden middle knots remains invisible. The full six-name menu and this restricted menu have different meanings of “offered.”

## Reconstruction and simultaneous sampling error

I checked the signed transmission at one knot directly. Under an entering equal pair, terms with a marked equal child have opposite signs for its two equal fillings, cancelling the odd part. The constant filling transmits the off-path equal count. An entering mixed pair gives zero transmitted sign. Thus an unmarked rooted part permits the two symmetric completion counts, while a marked child's conditional mean is multiplied by $E_aE_b/E_{a+b}$. The two linear forms with $4z^2-z-4=0$ diagonalize the **unmarked** product. A fixed visible word can distinguish the two equal assignments and needs the additional signed count in the lower proof.

Two names at one holder may always be paired together for the calculation, giving correlation at least $1/17$. A different-holder pair has at least two intervening holders and correlation at most $1/((8+\sqrt{65})\sqrt{65})$. The threshold $1/40$ strictly separates them. Attaching terminals after this grouping retains degree-two knots with two visible names and degree-three knots with none. Choosing a root terminal is an algorithmic reference on the known labels. The output forgets this choice. For two already identified disjoint parts their conditional interiors are independent given the entering pair assignments. The derived centered-sign test for a shared attachment has a positive absolute gap for every tested split, including highly unequal sizes. The test uses only linear combinations of entries in the original matrix of two-letter spin products.

Here is a second proof of the bound on all the rooted parts that can occur. Set $\alpha=\log_2(65/2)>1$. The conditional second-moment budget obeys $F_v\le C s^\alpha$ for a part of $s$ terminals. In the balanced case the two-child bound uses $a^{-\alpha}+b^{-\alpha}\ge65(a+b)^{-\alpha}$, and the correction factors $e_j^{-2}$ have a bounded product. In an unbalanced split $a<(a+b)/4$, one child suffices since $65e_1^{-2}4^{-\alpha}<1$. The offset of four in $F$ covers the conditional cross moment even when both child signs have the same sign.

The one-child option works for *either* child. Hence at an internal vertex with child sizes $a,b$ it also gives

$$
 F_v\le K\min(a,b)^\alpha,\qquad K=65Ce_1^{-2}.
$$

For $a\le b$, $(a+b)^\alpha-a^\alpha-b^\alpha$ increases with $b$ and is at least $(2^\alpha-2)a^\alpha$. Induction, adding the two child subtree sums and $F_v$, gives

$$
 \sum_{u\text{ in the rooted subtree of }v}F_u
       \le C'(a+b)^\alpha,qquad
 C'\ge\max(F_1,K/(2^\alpha-2)).
$$

In particular the reconstruction's pruning count also has a direct proof valid for every rooted shape. Fix the deterministic pairing from the *true* visible partition and the root. Until a wrong decision, every part considered belongs to this one family. For $t$ independent rows, the sum of fixed-gap error bounds over its tested disjoint pairs is at most a constant times $(\sum F_u)^2/t$. This bounds the probability of the first erroneous adaptive merger using the same rows throughout. Include the initial $O(n^2/t)$ term for wrongly learning the visible grouping. A constant multiple of $(n+2)^{2\alpha}$ rows thus gives whole-tree error at most $1/4$. Independent blocks amplify this to $\delta$ with $O(\log(2/\delta))$ blocks. There is no additional $\log n$ in the combined result. The resource count in the reconstruction is in arithmetic operations, with bit precision left separate.

## The four-part testing argument

In the lower proof every physical observation has strictly positive reference mass $Q=E+kM$ on each part. The factor $1+\epsilon d_1d_2$ in a merger is at least $1-\epsilon>0$, so this statement also holds for the nonuniform shapes used to attain prescribed sizes. The completed visible law of the two middle knots can still have zero mass on a word. Thus a pointwise bound dividing by arbitrary observed-word probabilities would require extra justification.

The reference measure is a product only *before* each merger. In the second-moment calculation its change of density cancels precisely one denominator from the square. Uniform sign complementation makes $\mathbb E(ad)=\mathbb E(td)=0$ in each child. Bounding the remaining positive reciprocal first gives a summable correction, after $\mathbb E|t|$ has been made summable by (5) of the lower proof. With $a_*=z/(z+1/z)$ one obtains $2\epsilon^2 a_*^2=2/65$. This is the rate for $\mathbb E d^2$. For $\mathbb E t^2$ the self term is quadratic in its earlier value and the forcing is $O((2/65)^{2h})$. Once that earlier value is small the claimed stronger rate follows. The initialization includes both the bare pair and its one-knot extension.

The part of the four-part switch polynomial containing no $d_i$ has coefficients $17,4,16,0,16$ by the number of $b_i$ chosen. In particular two $b_i$ at the same middle knot and two split across the middle give the same coefficient 16. Every remaining monomial uses a $d_i$ from at least two distinct parts. Its mean vanishes under the four-part product reference, and its square expectation is $O((2/65)^{2h})$. The normalizers therefore agree exactly. Where all $t_i$ are near zero and the $d_i$ uniformly small, both densities are bounded below. Elsewhere the reference probability is $O((2/65)^{2h})$ and the densities are bounded above. This gives the Hellinger bound on whole observations without dividing at a zero.

The equal-depth base shape uses $4\cdot 2^h-2$ knots. Choose $h=\lfloor\log_2((n+2)/4)\rfloor$ and replace exactly the required number of its bare terminals by one-knot extensions in both candidates. The required number is in $[0,4\cdot 2^h)$, and every arm still has $h$ common merger levels. For large $n$ both middle knots are completely hidden. A representative labelled end in each of the four arms identifies a different split in the two incidences. The disclosed arms can have different shapes or sizes and convey no information about which switch was made.

For one-row affinity $\mathcal A$, the product affinity is $\mathcal A^t$, and testing error at most $\delta$ on each candidate implies $\mathcal A^{2t}\le4\delta(1-\delta)$. The ratio $\log(1/(4\delta(1-\delta)))/\log(1/\delta)$ is bounded below by a positive constant for $0<\delta\le1/3$. Combining this with $1-\mathcal A=O((2/65)^{2h})$ and $(n+2)/8<2^h\le(n+2)/4$ proves the stated power and confidence factor for every sufficiently large integer $n$.

## Independent finite check of the zeros

I counted observations by their four integer completion counts at each entering pair. A terminal with observed pair $p$ has a one at $p$ and zeros at the other three assignments. To merge two such vectors I summed their products over the 16 literal child pair assignments for each entering pair, testing odd weight or a constant six-letter word directly. I kept exact multiplicities for identical vectors. For the middle pair I took the ordinary four-term dot product of the two middle vectors, in both arrangements. This calculation uses neither the normalized lower-bound recurrence nor the reconstruction code.

| Physical knots | Visible words | Complete assignments per arrangement | Words absent from each | Words absent from both | Words with different counts | Squared Hellinger distance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2, four bare pairs | 256 | 290 | 96 | 80 | 32 | $0.0551724$ |
| 6, four one-knot arms | 65,536 | 1,536,098 | 6,912 | 6,912 | 1,764 | $1.83857\times10^{-5}$ |
| 7, one arm extended | 262,144 | 13,104,650 | 16,416 | 16,416 | 12,024 | $1.43898\times10^{-5}$ |
| 14, two levels in each arm | 4,294,967,296 | 43,099,372,238,114 | 17,915,904 | 17,915,904 | 198,759,716 | $3.31046\times10^{-8}$ |

The two-knot switch changes the visible holder groups, which allows one-sided zeros. At six, seven and fourteen knots the middle knots are hidden and the support is identical. Common zeros remain. The table uses exact integer counts and rounded distances from the squared differences of their square roots. The first two comparisons took 0.002 seconds and the larger two 0.012 seconds with a 256 MiB address-space cap. These controls verify the boundary cases, shape substitution and counting interpretation. The asymptotic results rest on the proofs.
