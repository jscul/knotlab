# Carry the unused entry charge through a replacement

The entry charge in [the short-block estimate](blocks.md) can be spent only once. Here take \(I\) to be the minimum **structural** charge over the finite parity-tree presentations of [the rank bound](rank.md), or over those in which every marked ordinary group is a genuinely clean physical roster. Use one of these conventions throughout. A single exceptional table on all the available names always gives a finite structural bound. The separate \(s/2-1\) inequality alone does not construct a conserved presentation.

## Assign the remaining restrictions to actual parts

Fix a finite physical cut. For the moment use the updated presentation on the whole retained family, including daughters put aside. The actual missing relation is a product over its distinct complete permission parts, each of fixed total. Every exterior slot belongs to one part. Each nonconstant internal incidence bit belongs to one part as well. Its value equals, up to a constant, the sum of all exterior letters on one side of that incidence. A part confined to one side cannot change the sum. At most one actual part can straddle this incidence. Indeed if two parts straddled, choose a permitted two-name flip across the incidence in each part, and use their independent product. Making both flips leaves the incidence bit unchanged. Splice the original letters on one side to the twice-flipped letters on the other at this common bit. The tree accepts but two different actual parts have changed their fixed total, an impossibility. A straddling part can change the bit by such a flip. This proves its unique ownership up to the fixed contribution of all other parts.

Propagate forced values as in the rank proof, without arbitrarily freezing the exceptional tables this time. On a tree this finds every constant coordinate. At a stable stage every remaining place has both values locally, and any surviving local tuple extends outwards branch by branch. The resulting marginal at a holder is its own table with the forced coordinates substituted. It is also the product of its sets of coordinates owned by each actual part, since the true assignments in those parts vary independently. Within each owner's set the sum is fixed by the holder parity. Every nonempty set of nonconstant places thus has at least two places. At a table with at most two exclusions there can be only one such owner. Two independent nonempty owner sets would give \(n\ge4\) nonconstant slots and would remove at least \(2^{n-1}-2^{n-2}\ge4\) words from the given parity class. Restricted parity blocks have the same one-owner property.

At an arbitrary old holder of starting arity \(a\), suppose \(n>0\) nonconstant places and \(b\ge1\) owner sets remain. At most \(a-n\) independent pins could have been incurred there. Add the \(b-1\) further within-owner parity equations beyond its local total. Split its table into the exact product of these owner tables. Their total future charge is at most \(\sum_j(n_j-1)=n-b\). The sum of the pin costs, the new parity equations, and the future charge is at most \(a-1\). When \(n=0\), at most \(a-1\) pins are independent and there is no future charge. The bound remains valid if the holder's arity decreased between entry and this cut.

An exceptional table priced at one keeps at most two exclusions under updates. If it incurred an independent pin its remaining local relation is affine, so it costs zero in the future. Otherwise it retains at most its one unit and has at most one owner. An ordinary roster before its terminal single or first double is still a leaf with exactly its mixing condition at the aggregate sum, including when this sum is now fixed. It costs no independent pin. At a terminal single the remaining pair must be opposite and is affine. At a three-name double the issue is forced even and the remaining loose name is free at its old total, so that old holder also leaves no residual nonlinearity. Each event can pay one pin. A first double at four to six can account for one independent pin by the cut **or** leave one exceptional holder in a later part. Neither the same unit nor the same old holder is allocated twice.

Deleting fixed incidences and separating the owner tables leaves a forest of actual-part presentations. Each nonempty component has a fixed exterior parity by summation of its local equations. Each actual part lies in just one component because any two of its names can meet. The number of independent actual part-sum equations is bounded by one plus all independent pins and all the within-owner parity equations just added. Adding the surviving structural charges to the rank bound for \(C\) therefore gives
\[
 C-1+\sum_{\text{current parts }p} I(p)
       \le I(h)+P+D_3+D_4+D_5+D_6 .
\]
Use only the new first doubles if the entrance had no counted ordinary rosters. Otherwise include first doubles of those rosters too. All are actual draws. The \(P\) and \(D_3\) increments already made at least their own number of divisions. In particular, on the physical ancestral tape through just before a later \(f\),
\[
                   I(f)-I(g)\le D_{456}(g,f),
\]
where the right side counts first doubles on the continuing paid parts from \(g\) through the payment preceding \(f\), using the selected minimizing presentation at \(g\) and the subsequent issues. All side daughters are put aside for this inequality only. Any prior paid preparations that remain in several separate parts share the initial charge. If one wants literal physical doubles throughout, use the genuine-roster convention.

## Conditional price including the unused stock

In the whole three-service observation starting at \(h\), let its \(n\)th union hit admit \(g\). Retain all earlier admissions and their physical ancestors, and the ancestors of this \(g\), but stop the rank calculation just **before** \(g\) pays. Its full actual prepayment part is thereby still present. The stronger rank inequality gives the earlier exceptional weights and used surplus **plus \(I(g)\)** at entry cost \(I(h)\) plus the retained four-to-six doubles. Each such double has already earned its charge by the actual hit \(g\) at latest because its first reached descendant exists among the earlier admissions or is \(g\) itself. All tests use the full prefix through \(g\). All earlier clean weights were also paid in the actual accounts. One may lose at most the weight of the just-admitted \(g\), at most two, in using this earlier cut.

Use the same nonpositive-drift account \(Z_n\) as in [the five-price proof](../../PAY-FOR-A-LOSS-20261215-001/earnings/three.md#why-the-price-decides-every-line-at-once), with \(Z_0\le4\), absolute increments at most 20, and constant padding after exploration ends. At a hit admitting \(g\) the preceding estimate gives
\[
       Z_n\ge a n-b_1+I(g)-I(h),\qquad
       a=(1-\rho)0.46/3,\quad b_1=2+(1-\rho)0.46 .
\]
The bounded-increment exponential estimate underlying that proof gives \(\mathbb E e^{tZ_n}\le\exp(4t+200t^2n)\). Put \(t=a/400\), \(\theta=a^2/1600\), so \(ta-200t^2-\theta>0\). Since \(j(g)\le n\) and there is at most one new admission per hit, summing this bound over \(n\) gives an **absolute constant** \(C_1\) such that
\[
  \mathbb E_h\sum_{g\ {\rm short\ reachable}}
        \exp[\theta j(g)+t(I(g)-I(h))]\le C_1 .
\]
The opening \(g=h\) contributes one. Neither its size nor its structural charge enters \(C_1\). The initial reserve is retained in the exponent and is paid only when it actually decreases.

Repeat the conditional block sum of [the unrestricted-link estimate](blocks.md#buy-an-unrestricted-link-at-its-own-source) with these endpoint weights and this absolute allowance. Short-block exponents telescope except across the late links. At every fixed start, almost surely on all paths,
\[
 \theta d +t I({\rm end})
       +\epsilon\sum_{r(g,f)>3}\log(1+4r(g,f)/(s_g+4))
 \ \le\ O_\omega(1)
     +\sum_{r(g,f)>3}\big[C+\log D(s_g)+t(I(f)-I(g))\big],
 \qquad C=\log(2e^\theta C_1).                                           \tag{1}
\]
The random term includes \(tI(h_0)\) once. An upper estimate may replace each signed increase by the actual count \(D_{456}(g,f)\) above. A particularly large part on an exceptional interval is irrelevant unless it enlarges the carried charge, raises the all-delay direct-successor price at the source, or both. No uniform estimate is proved here on the total of those expenses across all late links.
