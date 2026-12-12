# Two placements of the same insertions force parity

**Theorem.** Use one four-place Boolean knot with no signs or weights. If the count agrees on the twelve pairs of presentations below, the allowed table is even or odd parity. Both parity tables count exactly $2^{E-V+1}$ physical assignments on every connected closed presentation with $V$ knots and $E$ shared names. Here $E=2V$. The tests already lie in the orientable case. They give an obstruction even to an arbitrary common normalization by the numbers of connected components for each set of colors.

Write $T$ for the table taking value one on allowed words, zero elsewhere. For each color $i$ let $T_i$ be its two-by-eight matrix with row index the bit at $i$ and column index the other three bits. Let $A_i=T_iT_i^\top$. Both rows are nonzero by K2. If they were proportional they would be identical, and every column has at least one entry by K2. The entire table would be allowed, violating K1. Hence $A_i$ is positive definite. If any $A_i$ has a zero off-diagonal entry, the two rows partition the columns, giving exactly eight allowed words. At every other position K2 also covers all eight columns. Exactly one word on every one-letter pair is then allowed. Starting at the zero word and flipping letters forces one of the two parity classes.

Assume the table is not parity. Every $A_i$ has positive off-diagonal entry. Fix $i$. Let its two distinct positive eigenvalues be $p>q$ and take orthonormal eigenvectors $u=(u_0,u_1)>0$ and $v=(-u_1,u_0)$. The positive choice follows directly from the two-by-two eigenvector equations, since $p$ exceeds each diagonal entry. Put $H=u^\top T_i$ and $K=v^\top T_i$, viewed as three-place real arrays. In particular $H$ is strictly positive on every triple.

## Two equal-sized tests

Start with the two-vertex graph with one shared name of each color. For a color $j\ne i$ split the $j$ link by inserting two vertices sharing the other three colors. The resulting four vertices consist of two pairs linked internally in all colors except $j$. Two $j$ links connect the pairs. Each pair has one internal $i$ link. In the first test put two insertions of type $i$ in succession on the first such link. In the second put one on each. Both tests use eight vertices, and the [insertion calculation](moves/proof.md) gives equal counts for every set of colors and the same closed space. Do this for each ordered $i,j$.

Splitting an $i$ link inserts the matrix $A_i$ along it, by summing the three bits shared by the new pair. Zero insertions give the identity matrix. For $X=H,K$ let $B_X$ be its two-by-two Gram matrix at $j$, summing products over the other two places. Inside one of the original pairs, after $d$ insertions on its $i$ link, the table remaining on the two $j$ ends is
$$
                         p^d B_H+q^d B_K.
$$
Indeed inserting $u u^\top$ at $i$ contracts the two copies with $H$ at both ends, and similarly for $v$. The full count pairs these two symmetric matrices by taking the trace of their product. The difference, both insertions together minus separate, is
$$
 \mathrm{tr}\big((p^2B_H+q^2B_K)(B_H+B_K)-(pB_H+qB_K)^2\big)
       =(p-q)^2\mathrm{tr}(B_H B_K).
$$
If $L,M$ are the two-by-four matrices of $H,K$ at place $j$, the trace on the right is the sum of the squared entries of $L^\top M$. It vanishes exactly when their column spaces are orthogonal. Neither matrix is zero. Thus if the two counts agree, both are rank one with orthogonal directions at $j$.

## Why agreement fails

Suppose the counts agree for the three choices of $j$ at this $i$. Rank one at every place implies that $H$ and $K$ are products of three one-place vectors. Indeed factoring one direction leaves a two-place matrix, which has rank one by the condition at either other place. Take the vectors in $H$ strictly positive. Each corresponding vector of $K$ is perpendicular to it and has two nonzero entries of opposite signs. Therefore $K$ is nowhere zero and its sign alternates with the parity of the triple.

Some column of $T_i$ is $(1,1)$, since otherwise we have parity. If $u_0=u_1$, this makes $K$ vanish in that column. Otherwise the columns $(1,1)$ all give $K$ the sign of $u_0-u_1$. On the four triples of the other parity, $K$ has the opposite sign. There the column must be the same one of $(1,0)$ or $(0,1)$ throughout. So $H$ is constant on one parity class. A strictly positive product on three binary places with this property is constant everywhere. In the even case the three ratios of second to first entries obey $r_1r_2=r_1r_3=r_2r_3=1$, and the odd case follows by exchanging one bit. This contradicts the value $u_0+u_1$ at a double column. This proves the theorem's necessity. Already fixing one $i$ and using the three comparisons suffices.

Finally every color is a perfect matching, so $V$ is even. Prescribing the same parity at every vertex gives demands whose sum is even. Choose the bits outside a spanning tree arbitrarily, then solve toward its root. The final demand follows by summing all the equations. There are exactly $E-V+1$ free bits. This also proves the stated count without assuming any representation moves. The [gluing proof](moves/proof.md) checks the physical projections and rules out hiding extra information in a normalization. This comparison concerns what the count retains. It does not say that the colored presentation itself forgets the gluing.
