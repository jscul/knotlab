# Recognizing two fair branches at the same restriction

**Standard statement.** In one normalized $P,Q,T$ tree, suppose its terminal branches are given with their two free counts and with a positive free flip probability $w_i$ for a chosen probe in each. Both modes of every incidence extend, the sites have at least three places, and neighboring one-zero sites have been merged. Write $\widehat h_{ij}=h_{ij}/(w_iw_j)$. For two terminals $i,j$ with equal free counts in both modes, the following are equivalent:

* $\widehat h_{ij}<1$ and $\widehat h_{ik}=\widehat h_{jk}$ for every other terminal $k$.
* $i,j$ are directly incident to a single one-zero restriction $Q$ or a single four-place restriction $T$.

In the orientation where a defect is one, both terminal marginals are $\widehat h_{ij}/2$. The test and this numerical conclusion use the calibrated data only.

**Nearest known result.** The [alternating-tree transfer](../alternating/proof.md) gives the local $P,Q$ comparisons. The [four-place calculation](../decompose/four.md) describes $T$ as allowing an empty defect set or a set of size two, and proves that an actual $T$ has at most two fair arms. We also use the physical direction of branch counts: at a restrictive site the free defect-to-nondefect odds supplied by every neighbor are at least one. Every row considered below that satisfies its one site extends through the other branches, whose two counts are positive.

## An endpoint test

Replace every branch by its weighted terminal bit. A successful probe flip pairs its two orientations bijectively. Thus dividing by $w_i$ puts the arithmetic mean of its two free counts at either orientation in the flip numerator. For a fair terminal this is its original count. This reduction applies even if the original probe can flip on only a proper fraction of its terminal words.

Suppose $j$ lies in direction $e$ from the site of $i$. In that free direction let the more and less numerous entrance counts have ratio $a\ge1$. Write $\lambda$ for the conditional fraction of minority fillings that support flipping the virtual fair bit $j$ and the entrance bit together. The free fraction over both modes is $2\lambda/(1+a)$, since flipping the fair $j$ preserves weights. These fractions refer to the branch with its entrance free. In particular $0\le\lambda\le1$. If $a=1$ and $\lambda=1$, every filling in either mode permits the flip.

Select $k$ in a third direction at the endpoint site of $i$. Its internal flip fraction cancels. At a $P$, $i$ is fair, so the free probability of the parity row is $1/2$. Flipping two places always preserves that row. Thus

$$ \widehat h_{ij}=2\lambda/(1+a)=\widehat h_{jk}/\widehat h_{ik}. $$

Exterior equality would give $\widehat h_{ij}=1$. Neither endpoint can therefore be on a $P$, including a $P$ with any number of fair branches. A two-terminal component with only a parity join also has $\widehat h_{ij}=1$.

At a $Q$, two marked flips succeed locally precisely when all the other places have no defect and the marked bits are opposite. The ratio for marking $i,k$ instead of $j,k$ is

$$ \widehat h_{ik}/\widehat h_{jk}=1/\lambda. $$

Indeed the comparison changes the unmarked nondefect probability from $1/2$ to $1/(1+a)$ and removes the free factor $2\lambda/(1+a)$. At $T$, let $d\ge1$ denote the defect odds in the fourth direction, outside $i,e,k$. The other two places must avoid both being defects, after which half the marked orientations work. The same comparison gives

$$ \widehat h_{ik}/\widehat h_{jk}=\frac{1+a+d}{\lambda(2+d)}. $$

Equality forces $\lambda=1$ at a $Q$, and both $a=1$ and $\lambda=1$ at a $T$.

## What saturation forces

If *all* fillings at both values of a free entrance permit its simultaneous flip with $j$, the route from that entrance to $j$ traverses no restrictive site. A $Q$ can put its unique defect in a third direction. A $T$ can put both defects in its two unmarked directions. In either case flipping the two marked places fails at that row; positive branch counts extend it to a filling at the free entrance. A route of any number of ordinary parity sites can transmit a flip without loss. A remote $j$ reached only through these sites is directly at a $P$, already excluded.

If $i$ is at $T$, the preceding endpoint comparison gives saturation on both modes because $a=1$. Hence $j$ must be directly at this same $T$.

If $i$ is at $Q$, suppose $j$ is remote. The next site in its direction is a $P$ or a $T$, since neighboring $Q$ sites have been merged. At $P$, every filling of the child toward $j$, in either mode, occurs in a filling of the upstream minority mode: at least one other child has both values and can fit the requested parity. At $T$, its one-to-zero message is strictly greater than one. Explicitly in defect odds $b,c,d\ge1$ on the three children, its empty-or-two count divided by its singleton count is $(1+bc+bd+cd)/(b+c+d)>1$. The minority mode from this $T$ therefore sets its entering defect to one. The children may have their single defect in any one position, so again every filling of the child towards $j$ in either mode occurs. Saturation $\lambda=1$ at the upstream minority then requires the simultaneous flip in **every** filling of that child. By the full-mode argument just given, $j$ either attaches directly at this next site or has a $P$ endpoint. A $P$ endpoint was excluded; a $T$ endpoint requires $i,j$ at that same $T$ by the previous paragraph. This rules out a remote $j$ when $i$ is at $Q$.

Conversely, at a common $Q$ or $T$ the two fair terminal bits are interchangeable; their normalized exterior comparisons agree. The blocking rows of the full-mode argument have positive weight, so $\widehat h_{ij}<1$. At a $Q$ with sum $s$ of the other defect odds, a given fair twin has defect marginal $1/(2+s)$ and $\widehat h_{ij}=2/(2+s)$. At $T$ with other defect odds $a,b$, the weights sum to $Z=2+2a+2b+ab$. The corresponding numbers are $(1+a+b)/Z$ and $2(1+a+b)/Z$. This proves the marginal claim, including when the terminal's own internal comparison cannot measure it. If the bit labeling within a fair branch is supplied only up to reversal, this identifies the marginal in the site's defect orientation.

## Use after contraction

The proof applies after replacing any actual terminal subtree by its two mode counts and probe flip fraction. Such replacement preserves every normalized comparison used here. It therefore also applies to comparisons of different physical trees admitting the same already calibrated terminal branches. A purely semantic grouping of several pieces needs its own proof that the remaining relation admits this tree representation or its own per-exterior certificate.

The observed equalities alone give co-location and both marginals. For three or more pairwise qualifying fair terminals, the common physical site must be $Q$ because a physical $T$ has at most two fair arms. At a known $Q$ two fair defect arms may be replaced by their indicator of exactly one defect. The other mode contains just the two nondefects, so the free odds are $2$, its defect marginal is $\widehat h_{ij}$ and a retained probe has the original conditional flip fraction from the smaller mode. For exactly two fair siblings, co-location alone does not justify that operation. At $T$ an exterior with zero other defects permits both $00,11$, while one with two other defects permits only $00$. The [three-branch certificate](../decompose/four.md) can instead use the newly determined fair marginals when a third suitable arm is available.
