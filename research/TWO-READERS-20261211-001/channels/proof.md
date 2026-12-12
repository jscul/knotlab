# What two shared bits can transmit to the conditional score

Both selectors occur in the state being sampled. The score conditions on their two values. Under the [stated factorization](../instrument.md), simultaneous complementation, four equal positive selector masses and exact hiding of both complete local registers, every odd-minus CHSH sum has absolute value at most two. In fact one random record, containing each reader's potential registers at both choices of its own selector, reproduces all four conditional register tables. At unequal masses an explicit two-bit model passes both hiding tests with score $32/15$.

## Normalizing the registers

In an ordinary physical split, at each fixed shared word any left completion can be combined with any right completion, and the union is a unique complete assignment. Uniform complete-assignment weighting therefore makes the sides conditionally independent, with the shared word weighted by the product of its two completion counts. All unsigned not-all-equal constraints are complement invariant. These facts give the abstract hypotheses of this section even if some shared words have no completion.

Use sign $s=+1$ for selector index zero, $s=-1$ for index one, and likewise on the right. Denote the two physical output signs on each side by $(A_0,A_1)$ and $(B_0,B_1)$. Form selector-relative registers $X=s(A_0,A_1)$ and $Y=t(B_0,B_1)$. These registers are invariant under simultaneous complementation. Write the two shared signs as $(\eta,c\eta)$, where $c$ is their product. Its support has one or two classes, with probabilities $\pi_c>0$. The sign $\eta$ is fair within each class. Omit classes of zero mass everywhere below.

Put $u=s\eta$, $v=t\eta$. Conditional on $c$, the random pairs $(X,u)$ and $(Y,v)$ are independent, and their laws do not depend on $\eta$. Indeed this follows first at fixed $(c,\eta)$ from the factorization of the two physical sides, and the two conditional kernels coincide across the choices of $\eta$ by complementation. Write $a_c,b_c$ for the conditional probability vectors of $X,Y$ and set
$$
U_{xc}=\mathbb E[u\,1_{X=x}\mid c],\quad V_{yc}=\mathbb E[v\,1_{Y=y}\mid c],\qquad
\bar u_c=\sum_xU_{xc},\quad\bar v_c=\sum_yV_{yc}.
$$
Define probability and signed tables on the two registers by
$$
W=\sum_c\pi_c a_c b_c^\top,\qquad D_{xy}=\sum_c\pi_cU_{xc}V_{yc},\qquad
\rho=\mathbb E[st]=\sum_c\pi_c\bar u_c\bar v_c.
$$
The selector cell $(s,t)$ has probability $(1+st\rho)/4$. Its normalized register distribution is
$$
P_{st}=\frac{W+st D}{1+st\rho}.
$$
To verify this, $st=uv$, and the indicator of $uv=\sigma$ is $(1+\sigma uv)/2$. The independent fair sign $\eta$ selects either of the two orientations of this product equally. All four cells are positive precisely when $|\rho|<1$. Write $P_+,P_-$ for the tables at the two products.

At fixed own selector the transformation from a physical register to its relative register is a bijection. Thus whole-register hiding means $P_+,P_-$ have the same row and column margins. With $a=W\mathbf1$, $b=W^\top\mathbf1$, this is exactly
$$
D\mathbf1=\rho a,\qquad D^\top\mathbf1=\rho b.
$$

## A common distribution when the table difference has rank at most one

Suppose two probability tables $P_\pm=K\pm J$ on complete registers have the same margins, with $\operatorname{rank}J\le1$. The nonnegative matrix $K$ dominates $|J|$ entry by entry. If $J=0$, draw a single register pair from $K$ for every choice of selectors. Otherwise write $J=f g^\top$. Both $f$ and $g$ sum to zero since the row and column sums of $J$ vanish. Let $m=\sum_{xy}|J_{xy}|=\|f\|_1\|g\|_1\le1$.

Use an auxiliary random choice independent of the selectors. With mass $1-m$ use the common table $K-|J|$, normalized if this mass is positive. For the other mass, take an independent fair shared sign $h$. At selector $s$, choose a left register $x$ among the values with $\operatorname{sign}f_x=sh$, in proportion to $|f_x|$. At selector $t$, choose $y$ from $\operatorname{sign}g_y=th$ in proportion to $|g_y|$. The positive and negative parts on each side have equal mass. Multiplying the two conditional probabilities, averaging over $h$, and restoring mass $m$ gives exactly $|J|+st J$. Combining the two choices gives $K+st J$. The construction covers $m=1$ and zero entries.

One can sample all local randomness in advance for both choices of the local selector, then recover the physical answer using its own selector sign and index. This supplies joint potential outputs $A^*_0,A^*_1,B^*_0,B^*_1$. For each draw the four products $A_i^*B_j^*$ multiply to $+1$. Multiplying by any odd-minus sequence changes this product to $-1$, so their signed sum is $+2$ or $-2$. Taking expectations proves the bound for every orientation. The construction is a representation of the conditional tables. The original selectors still belong to the sampled state.

## Equal cell masses

Equal masses give $\rho=0$, $P_\pm=W\pm D$, with zero margins for $D$. In the inner product weighted by $\pi_c$, each row $U_{x\cdot}$ is orthogonal to $\bar v$ and each $V_{y\cdot}$ to $\bar u$. If either mean vector is nonzero, the corresponding orthogonal space has dimension at most one because there are at most two classes. Thus $\operatorname{rank}D\le1$, and the common-distribution construction applies. If both means are nonzero, they are mutually orthogonal and the two sets of rows must be multiples of their respective means. In that case $D=0$.

If both mean vectors vanish, each selector is fair at each shared state $(c,\eta)$. Conditional independence of the two sides makes the selector *pair* independent of the shared state. Sample that state once from its common distribution, then for either selector use the corresponding local register kernel at the sampled state and own selector. This again supplies the four joint potential answers. These cases cover a single surviving complement class, fair or deterministic local kernels, and all patterns of zero register entries.

## Restrictions at unequal masses

For $\rho\ne0$ put $K=(P_++P_-)/2$ and $J=(P_+-P_-)/2$. Then
$$
J=J_1+J_2,\qquad
J_1=\frac{D-\rho ab^\top}{1-\rho^2},\qquad
J_2=\frac{-\rho(W-ab^\top)}{1-\rho^2}.
$$
Both terms have zero margins and rank at most one. For the first term, $D$ has rank at most two, $D\mathbf1=\rho a$, and $(I-a\mathbf1^\top)D=D-\rho ab^\top$ removes the nonzero direction $a$ from its column space. For the second, the covariance of a two-class mixture is
$$
W-ab^\top=\pi_1\pi_2(a_1-a_2)(b_1-b_2)^\top.
$$
It vanishes for one class. Thus a score above two needs a difference of rank **exactly two**, at least three positive relative register values on each side, and distinct register distributions at the two complement classes on *both* sides. Collinearity of the two residual directions on either side also gives the bound of two.

There is a quantitative bound near equality. Let $e=\sum_{xy}|(J_2)_{xy}|$. The tables $(K+|J_2|\pm J_1)/(1+e)$ have the common-distribution construction since $K+|J_2|\ge|J_1|$. When $e>0$ the tables $(|J_2|\mp J_2)/e$ also have it. Subtracting $e$ times the latter tables from $1+e$ times the former gives the original $P_\pm$. For every odd-minus orientation the score is linear in the normalized cell tables. Its absolute value is therefore at most
$$
2+4e
=2+\frac{4|\rho|}{1-\rho^2}\sum_{xy}|W_{xy}-a_x b_y|
\ \le\ 2+\frac{4|\rho|}{1-\rho^2}.
$$
The last inequality follows from $\pi_1\pi_2\le1/4$ and the two probability-vector differences having sums of absolute values at most two each. The algebraic bound of four still applies.

## The supplied unequal-mass example

Order the relative registers as $(-,+),(-,-),(+,-)$, with a fourth $(+,+)$ row of zeros. Use four shared states, interchanged within adjacent pairs by complementation. At selector index zero on each side their multiplicity columns are $(2,2,0),(0,1,0),(2,0,0),(0,0,3)$. At index one exchange each adjacent pair of columns. Form the joint weights by multiplying the local counts at each shared state. Each local side has total count five at each shared state, summed over its two selectors. Thus the 100 paired witnesses give a uniform shared state and product kernels conditional on that state. Simultaneous complementation holds.

Let $H_+$ be the raw three-row joint table for each same-selector cell and $H_-$ the table for either opposite-selector cell. Multiplying columns gives
$$
H_+=\begin{pmatrix}8&4&0\\4&5&0\\0&0&9\end{pmatrix},
\qquad
H_-=\begin{pmatrix}0&2&6\\2&4&0\\6&0&0\end{pmatrix}.
$$
The four masses in index order $00,01,10,11$ are $(30,20,20,30)/100$, so $\rho=1/5$. Each normalized table has row and column margins $(2/5,3/10,3/10,0)$ in the indicated relative order. In physical register order $(-,-),(-,+),(+,-),(+,+)$ the complete marginal is $(3/10,2/5,3/10,0)$ at own index zero and $(0,3/10,2/5,3/10)$ at own index one. These hold at either remote index on both sides.

For the conditional single-bit reading, contract $H_\pm$ with the indexed sign lists for its two sides, multiplying by $st$ to recover physical signs. For the independent-index control retain the same complete state with its original $s,t$, and read the two physical registers at fresh independent indices. Its signed joint measure on $X,Y$ for these contractions is $(H_+-H_-)/50$.

| Quantity, in index order $00,01,10,11$ | Selectors of the sampled state | Fresh independent indices |
|---|---|---|
| Four correlations | $(1,-4/5,-4/5,7/15)$ | $(17/25,-14/25,-14/25,13/25)$ |
| Original orientation $+,+,+,-$ | $-16/15$ | $-24/25$ |
| Four sums with one minus, in order of that minus | $(-32,22,22,-16)/15$ | $(-32,30,30,-24)/25$ |
| Four sums with three minuses | The negatives of the preceding four | The negatives of the preceding four |
| Maximum over all eight | **$32/15$** | **$32/25$** |

This example attains the necessary rank two. In $P_+-P_-$ the upper-left two by two minor has determinant $-1/100$. It also needs all four shared states among *arbitrary* conditional-product explanations of its entire left/right records. In the relative-register order the full table has diagonal blocks $H_+$ and off-diagonal blocks $H_-$. Its rank is the sum of the ranks of $H_++H_-$ and $H_+-H_-$, both two. Their determinants are zero and their upper-left two by two minors are 36 and 4 respectively. A sum of product tables needs at least four summands. Passing back to the physical registers permutes rows and columns. This proves minimal hidden cardinality for these tables, independently of a physical knot separation.

**Positive noise.** Independently on either side, at probability $\epsilon$ replace the relative register by a uniform draw from all four rows. This preserves factorization, simultaneous complementation, the full-register hiding and the cell masses. Every local output at both selectors and every shared state then has positive probability. Every correlation is multiplied by $(1-\epsilon)^2$ since the replacement coordinate has zero mean. The maximum stays above two for $0<\epsilon<1-\sqrt{15}/4$, giving $6534/3125$ at $\epsilon=1/100$.

One can instead preserve the local support of an unsigned ternary reader by replacing uniformly among its three original relative rows. All three then have positive probability in each hidden column at either selector. Both replacement-coordinate means are $-1/3$, and the original relative-coordinate means are $-2/5,-1/5$. For the previously maximizing orientation $+,-,-,-$, multiplication by $st$ gives the coefficients $+,+,+,-$ on the relative correlations. Its new score is
$$
\frac{32}{15}(1-\epsilon)^2+
\frac{8}{15}\epsilon(1-\epsilon)+\frac29\epsilon^2 .
$$
At one percent this is $471641/225000>2$. The original and three-row models project at each reader to all six nonconstant ternary words. The four-row variant also permits the constant ternary words. Independent enumeration of the four shared states, both selectors and both row choices reproduced the two raw tables, the correlations and all eight orientations for each index rule in under a second.

## Arbitrarily small imbalance still permits excess

The same counterexample lies in an exact rational family, with a **uniform shared pair at every parameter**. For any rational $d>1$ put $a=d^2-d$ and $q=d^2-d+1$. Use columns
$$
(a,d,0),\quad(0,1,0),\quad(d,0,0),\quad(0,0,q)
$$
on both sides at index zero, again exchanging adjacent columns at index one. Every shared state has local total $d^2+1$ across both selectors. Clearing one common denominator gives integer multiplicities without changing the distribution. At $d=2$ these are exactly the supplied counts.

The three row sums in a same-selector cell are $(d^2q, d^3+1,q^2)$ and those in an opposite-selector cell are $(d^3,d^2+d,dq)$. They differ by a common multiplier $k=q/d$ because $(d+1)q=d^3+1$. Column sums agree by symmetry. Thus full-register hiding holds. Writing $G=d^4+1+d^2+q^2$ for the same-cell total, the selector imbalance is
$$
\rho=\frac{k-1}{k+1}=\frac{(d-1)^2}{d^2+1}.
$$
The first conditioned correlation is one. The two off-diagonal correlations are $-1+2a/(G/k)$ and the last is $1-4ad/G$, by the two sign lists above. The orientation $+,-,-,-$ consequently has score
$$
2+\frac{4a(d-k)}{G}=2+\frac{4(d-1)^2}{G}>2 .
$$
As $d$ decreases to one, $\rho$ tends to zero and the excess divided by $\rho$ tends to two. Hence no positive tolerance on the cell imbalance guarantees the bound of two, and no uniform upper bound of the form $2+o(|\rho|)$ is possible. The same strict witnesses can be smoothed locally by a sufficiently small positive rational amount at each chosen $d$. This preserves the exact margin equality, uniformity of the two shared bits and, with three-row smoothing, exactly the six ternary reader words.

The unequal cells are the abstract hypothesis which the example drops. Its local multiplicities are supplied. Uniform sampling of their 100 paired witnesses reproduces them, but a joining arrangement of ordinary unsigned not-all-equal knots, each distinction used at most twice and each listed law retaining its full projection, would have to produce those multiplicities or another scoring example. That physical realization is a separate obligation.
