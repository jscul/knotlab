# From the placement tests to a classification

The setting is the [previous colored gluing](../COLOURED-COUNTS-20261211-001/moves/proof.md). Use the literature's representation of a closed connected three-manifold throughout. Let $N$ be the number of four-place holders, necessarily even. Write $c$ for all sixteen counts of components on the given subsets of colors, including $N$ on the empty set. The same table $T$ appears at every holder. Its entries are $0,1,-1$. Its nonzero support must itself pass K1–K3. A sign never excludes a physical assignment. Only the sum of products can cancel.

## Actual matched tests

For a nonempty set $I$ of one or two places, choose a place $j$ outside $I$. Begin with two holders sharing all four names. Perform the elementary insertion on color $j$ described in the [preservation proof](../COLOURED-COUNTS-20261211-001/moves/proof.md#the-presentation-and-two-elementary-changes). The resulting two pairs of holders each share the three colors other than $j$. Across the two pairs are the two $j$ links. There are two ways to insert twice more along the **entire** set $I$ of parallel links inside pairs. Insert twice on one side, the second time next to the same original holder, or once on each side. All links to split have a common endpoint on each occasion. These are two eight-holder presentations of the same closed space. They have the same $c$ because the count change of an insertion depends only on $I$. Both presentations admit a consistent orientation. Thus these equalities are necessary even if we test only orientable inputs, and division by any fixed nonzero function of $c$ cannot affect any equality.

Write $F$ for $T$ as a matrix indexed by the words on $I$ and on its complement, and $A=FF^\top$. Each insertion contracts two new holders over every place outside $I$. It puts the matrix $A$ on the parallel links. The parallel links remain parallel up to each successive insertion. For $d=0,1,2$, set $C_d$ to the two-by-two matrix obtained from $F^\top A^d F$ by requiring equal letters on the two copies of each remaining color other than $j$ and summing over those letters. The two counts must satisfy
$$
              \operatorname{tr}(C_2C_0)=\operatorname{tr}(C_1C_1).
$$
The two $j$ links give this contraction even if the endpoints are exchanged since each matrix is symmetric. There are twelve single-place and twelve two-place comparisons.

## What is being identified in the finite test?

Permuting colors just renames the comparisons, and consistently reversing the two letters at any place bijects assignments. Multiplying $T(x)$ by $(-1)^{a+\sum b_i x_i}$ leaves every closed product unchanged. There are evenly many holders and each matched bit of a color occurs twice. Call these changes of signs affine here. For each fixed support, regard the sign choices as a binary vector on its words. Enumerating cosets of the span of the constant vector and the four coordinate restrictions covers every signing. Each coset has the size of that span. The comparisons can also be done without dividing out these changes.

The [integer census](census/check.md) supplies the finite step of this proof. It tests every support and signing or an equivalent representative with its full multiplicity. These are the classes that remain, before quotienting by the displayed equivalences in the count column. All unspecified nonzero entries are positive.

| Representative support | Negative words | Labeled tables | Raw sum |
| --- | --- | ---: | --- |
| Even total | None | 32 | $2^{N+1}$ |
| Even total | $x_0=x_1=1$ | 192 | $2^{N/2+g_{01}+v_0+v_1-1+b_1}$ |
| Even total | Total two | 32 | $2^{N+1}$ for orientable inputs and zero otherwise |
| Odd total or constant | $1111$ | 256 | $2\,5^{N/2}$ |

Here $g_{01}$ counts components on colors zero and one and $v_i$ counts components on the other three colors after omitting $i$. The second row uses the indicated order of colors. The number of binary flat classes is $2^{b_1}$. The first three counts are explained by two parity supports, sixteen affine sign choices on each and respectively one, six and one classes of sign choices modulo affine ones. In three independent coordinates $x_0,x_1,x_2$ the six pair products give the three single quadratic terms and the three sums of two different quadratic terms modulo affine functions. The sign with exponent half the total weight gives the remaining sum of three quadratic terms. The last support has eight translates, one for each complementary pair of exceptional words. There are 32 affine signs per translate. Its representative is symmetric, and translating by the all-ones word just interchanges the two exceptional words, changing signs by an affine function on the support.

## Why the survivors really work

The first row follows by choosing bits freely outside a spanning tree and solving the remaining parity equations. The second follows from the [direct calculation for binary flat assignments](binary/proof.md), including when the presentation has no consistent orientation. In the third row each even assignment has sign $(-1)^{\#\text{links carrying one}}$, because each occupied link contributes twice to the total of the weights of the words at the holders. If the matched graph is bipartite every even assignment uses evenly many links, by summing on one side. Otherwise adding the bits of an odd cycle modulo two pairs all assignments with opposite signs. To find such a cycle, try assigning each holder the parity of the length of a path from a fixed holder. A conflict gives an odd closed walk, which contains an odd cycle by removal of repeated portions. The [color convention](../COLOURED-COUNTS-20261211-001/moves/proof.md) makes bipartiteness equivalent to orientability.

For the last row use the symmetry of the tensor on its four places. Its polynomial on four copies of $(s,t)$ is
$$
    s^4+4s^3t+4st^3-t^4=(s^2+t^2)(s^2+4st-t^2).
$$
The second factor has symmetric matrix with diagonal entries $1,-1$ and off-diagonal entries two. Its eigenvalues are $\sqrt5,-\sqrt5$, with orthogonal unit eigenvectors. Changing all four places to that orthonormal basis leaves contractions unchanged, since the two changes at each match cancel. The transformed polynomial is $\sqrt5(u^4-v^4)$. The coefficients determine the symmetric tensor over the reals. It now has only two constant words. Connectedness propagates either constant throughout, giving the stated sum as $N$ is even.

These calculations use the true support locally. Removing any one holder leaves a connected remainder. Any two of its matched neighbors are connected away from it along the rest of the alternating cycle of the corresponding two colors, or the neighbors coincide. Every other holder reaches some neighbor. On even support every allowed local word extends by solving the remaining equations, since its parity is even and all remaining demands sum correctly. For the last support a prescribed odd word extends by imposing odd totals on the remaining $N-1$ holders and solving toward a root. The parity sum is correct since $N$ is even. A constant row extends by a constant assignment. The stated equivalences preserve these extension tests. For all four representatives local K1 and K3 hold by inspection, and either value of the required parity can be supplied by the last free letter in the relevant parity support, giving K2. This is the projection to one knot, without taking a signed sum.

## Freedom in normalization

In each row the raw sum has the form $A(c)J$, where $A$ never vanishes, and $J$ is respectively one, the number of binary flat classes, the indicator of orientability, or one. If $Z/F(c)$ is invariant, the ratio $A/F$ must be unchanged under all the [matched enlargements](../COLOURED-COUNTS-20261211-001/moves/proof.md) whenever $J\ne0$. Any two presentations can reach the same $c$ by these changes, each in its own represented space. Thus $A/F$ is a single constant on inputs with nonzero $J$. On the others the quotient is already zero. Conversely division by $A$ suffices. This proves the classification up to a nonzero scalar, also on the orientable subfamily, where the third row is constant. In particular no such signing or choice of normalization can distinguish two orientable inputs with the same number of binary flat classes.

The support test and the placement exclusions are finite. The formulas and normalization argument extend to the entire stated family. No step derives a colored presentation from a growth law.
