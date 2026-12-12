# Restrictions imposed by the ordinary not-all-equal law

**Standard statement.** Give each complete satisfying assignment of the finite unsigned not-all-equal presentation in the [instrument](../instrument.md) equal weight. Assume all four selector cells are populated and both complete local registers hide the remote selector. At arbitrary cell masses the maximum odd-minus score is at most two in each of the following cases.

- Both shared names occur at the same holder on at least one side.
- At least one answer name on each side occurs only once.
- The two answer names of one reader have identical holder incidences.
- Every holder of one selector contains both of that reader's answer names. In this case the cell masses must actually be equal.

With just one once-occurring answer on one side, the bound is $8/3$. With at least one ternary reader it is $10/3$ regardless of how often the answer names occur. These statements allow any number of additional holders and arbitrary other sharing allowed by the instrument.

**Nearest known result.** The earlier [ordinary completion and one-shared-name results](../../FOUR-READINGS-20261120-001C/results.md#with-settings-inside-the-state-ordinary-not-all-equal-cannot-give-that-perfect-table) rule out a perfect ordinary score and bound the score by two across one shared name. The [two-bit calculation](../channels/proof.md) supplies the equal-mass theorem and an unequal-mass example with supplied weights. Here the occurrence and exchange tests use physical names in the ordinary presentation.

## The two conditional tables

Use signs $s,t=+1$ for index zero and $-1$ for index one. Let $A_0,A_1,B_0,B_1$ be the answer signs. Normalize by the local selector to get $X_i=sA_i$, $Y_j=tB_j$. Global complementation preserves this pair of normalized registers. Denote their joint table in either equal-selector cell by $P$, and in either opposite-selector cell by $Q$. Full hiding means $P,Q$ have the same row and column margins. The physical correlations use the diagonal index pairs from $P$ and the off-diagonal index pairs from $Q$, multiplying the latter two by $-1$. Changing both off-diagonal signs preserves the family of eight odd-minus orientations. We may therefore bound the two diagonal and the two off-diagonal products in normalized signs.

**When the two shared names occur together.** Call the two hidden bits $h,k$. Each occurs once on each side since it is shared and has at most two occurrences in all. If they occur in the same holder on the left, swapping them there preserves every left completion count at every fixed selector and register. More generally the argument works for any left symmetry interchanging $h,k$ and fixing the marks. The two mixed hidden words $+-$ and $-+$ have identical left columns. Complementation exchanges them and exchanges $++$ with $--$. At local index zero write $l_w,r_w$ for the left and right count vectors of the relative registers for each of the four hidden words $w$. At index one use the vectors for the complemented hidden word, denoted $\bar w$. The raw equal-cell table is $\sum_w l_w r_w^\top$ and the opposite-cell table is $\sum_w l_w r_{\bar w}^\top$. Their difference is

$$
(l_{++}-l_{--})(r_{++}-r_{--})^\top+
(l_{+-}-l_{-+})(r_{+-}-r_{-+})^\top.
$$

One factor of the second term vanishes when either side has the symmetry. Write $a,b$ for the two raw table masses and $p,q$ for the common normalized margins. For $a\ne b$, the difference $D=aP-bQ$ has total $a-b$, row sums $(a-b)p$ and column sums $(a-b)q$. A matrix of rank one and nonzero total equals its row-sum vector times its column-sum vector transposed, divided by its total. Hence $D=(a-b)pq^\top$.

If $a>b$, the larger-mass table $P$ is a mixture of $Q$ with weight $b/a$ and $pq^\top$ with the remaining weight. To realize all four selected product correlations with a common ensemble, use a single joint register draw from $Q$ on the first part. On the second part draw $(X_0,Y_1)$ and $(X_1,Y_0)$ independently with their two marginal laws under $Q$. This retains the two off-diagonal pair laws and gives product laws on the diagonals. If $b>a$, exchange the roles of the tables and draw the two diagonal pairs independently on the second part. A single quadruple of potential answers obeys every odd-minus bound of two. The equal-mass case follows from the [equal-mass theorem](../channels/proof.md#equal-cell-masses). Empty hidden states cause no difficulty in the count vectors.

**When the answer names are interchangeable.** Suppose the two left answers have the same holder incidences. Their transposition preserves every complete physical word count with the other marks fixed, in particular within each individual selector cell. In products with a right answer we may replace either left answer by $V=(A_0+A_1)/2$. Complementing every name changes $V$ and both right signs together. Thus the two diagonal terms in any signed score combine as an expectation of $\pm V(B_0+\epsilon B_1)$ in cell 00. The off-diagonal terms combine as an expectation of $\pm V(B_0-\epsilon B_1)$ in cell 01, for the same $\epsilon=\pm1$ because the four coefficients have product $-1$. Now $|V|\le1$. The probability that $B_0=B_1$ is the same in cells 00 and 01. Indeed full hiding on the right equates 00 and 10 at right index zero, and complementation equates 10 and 01 for this event. The sum of the two bounds on the absolute expectations is consequently two. The same argument applies with readers exchanged.

**When one selector can flip on differing answers.** Suppose every holder of $s$ contains both $A_0,A_1$. This includes a selector occurring only in the reader's holder. On the event $A_0\ne A_1$, flipping $s$ alone preserves every ordinary constraint. This event has positive weight since the reader retains all its allowed local words. Hiding and complementation give the event the same probability in all four normalized cells. The flip is a bijection between its unnormalized counts in the two cells at fixed $t$. Equal positive probabilities and equal event counts force equal cell masses. There is a related test if $s$ and a single answer $A_i$ have identical incidences. Their interchange gives $\mathbb E[st]=\mathbb E[A_i t]$. Hiding and complementation imply $\mathbb E[A_i\mid s,t]=s\,\mathbb E[A_i s]$, so $\mathbb E[A_i t]=\mathbb E[A_i s]\mathbb E[st]$. The two distinct marks can disagree in a legal local word, giving $\mathbb E[A_i s]<1$. This again forces equal masses.

## A once-occurring answer and a ternary reader

Suppose $A_0$ occurs only in its reader's holder. Condition on every other physical name. If every other letter of that holder agrees with $s$, $A_0$ must be $-s$. Otherwise $A_0$ is fair, since both values preserve every constraint and each complete assignment has equal weight. Write $u$ for the indicator of the first case. The conditional mean of the normalized answer $X_0$ is $-u$, and $u=1$ requires $X_1=+1$. For computing any selected cross-reader product we can replace the left register by a pair with just three possible numerical values,

$$
\mathcal D=\{(-1,+1),(0,+1),(0,-1)\}.
$$

Its row margin still agrees in $P,Q$. The total probability of $u=1$ is $-\mathbb E X_0$, fixed by hiding, and this event lies entirely in $X_1=+1$, whose probability is also fixed. These two probabilities specify the three row weights. For a singly held right answer the same substitution works on the right. The two once-occurring answers are conditionally independent given all the other physical names because their holders are distinct and have no marks from the other reader. Hence the two substitutions preserve even the expectation of the product involving both. A singly held answer at index one gives the coordinate-reversed alphabet.

Separately, at a ternary reader the actual two relative signs take values in $\mathcal T=\{(-1,-1),(-1,+1),(+1,-1)\}$ because the reader rejects all three letters equal. A general reader's pair alphabet is $\mathcal B=\{-1,+1\}^2$.

Here is the finite calculation for these bounds. For any two tables $P,Q$ with the same margins, send the mass $P(x,y)$ from a row to a column and the mass $Q(x,y)$ in the reverse direction. The resulting finite array is balanced at every row and column. Repeatedly follow positive entries to a simple directed cycle and subtract the smallest weight there. This terminates since an entry vanishes at every subtraction. Thus the two tables are a common mixture of uniform alternating cycles. A cycle uses distinct rows $x_1,\ldots,x_r$ and distinct columns $y_1,\ldots,y_r$, taking $P$ on $(x_i,y_i)$ and $Q$ on $(x_i,y_{i+1})$, indices cyclic. The other orientation is obtained by enumerating the lists in reverse order.

For such a cycle let $v_{jk}=\sum_i x_{i,j}y_{i,k}$ for $j=k$ and $\sum_i x_{i,j}y_{i+1,k}$ for $j\ne k$. Its largest signed numerator is $\sum_{jk}|v_{jk}|$, less $2\min_{jk}|v_{jk}|$ if the product of the four $v_{jk}$ is positive. A zero coordinate lets one choose the required sign for free. Dividing this numerator by $r$ gives the score. The table lists the largest integer numerators before division.

| Left and right alphabets | $r=1$ | $r=2$ | $r=3$ | $r=4$ | Maximum score |
|---|---:|---:|---:|---:|---:|
| $\mathcal D,\mathcal D$ | 2 | 4 | 6 | | 2 |
| $\mathcal D,\mathcal B$ | 2 | 4 | 8 | | $8/3$ |
| $\mathcal T,\mathcal B$ | 2 | 4 | 10 | | $10/3$ |
| $\mathcal B,\mathcal B$ | 2 | 4 | 10 | 16 | 4 |

The following reproduces each table entry for the indicated lists, including for a coordinate-reversed $\mathcal D$ on either side.

~~~python
from itertools import permutations, product
from math import prod

def largest_numerator(left, right, r):
    largest = 0
    for x in permutations(left, r):
        for y in permutations(right, r):
            shifted = y[1:] + y[:1]
            values = [
                sum(a[j] * b[k] for a, b in zip(x, y if j == k else shifted))
                for j, k in product(range(2), repeat=2)
            ]
            loss = 2 * min(map(abs, values)) if prod(values) > 0 else 0
            largest = max(largest, sum(map(abs, values)) - loss)
    return largest
~~~

The mixture proves the first three score limits for actual stages using the indicated physical premises. The cycle maxima are taken over all tables with these alphabets and equal margins. Their numerical attainment can use tables that have no ordinary realization. Even at a general reader there is a quantitative consequence. If $m$ is the smallest of the eight normalized row probabilities across the two readers, cycles with $r=4$ have combined mixture mass at most $4m$, since each uses every row on each side with weight $1/4$. Every other cycle has score at most $10/3$. Thus the score is at most $10/3+8m/3$, including zero row probabilities.

## Exact signed-pair expansion for the physical weighting

A single unsigned not-all-equal holder of arity $d\ge3$ under uniform allowed words has vanishing odd spin moments. Every nonempty even subset has moment $-1/(2^{d-1}-1)$, by removing the two constant words from the uniform cube. Let $k=\lfloor d/2\rfloor$ and choose uniformly a partition into $k$ pairs, leaving a single unmatched place for odd $d$. For the signs $\sigma_1,\ldots,\sigma_k$ specifying the products within these pairs, take the probability

$$
q_d(\sigma)=2^{-k}\left(1-
\sum_{\varnothing\ne J\subseteq[k]}
\frac{\binom d{2|J|}}{(2^{d-1}-1)\binom k{|J|}}\prod_{j\in J}\sigma_j\right).
$$

These weights are nonnegative since the sum of the positive coefficients inside the parentheses is $\sum_{\ell=1}^k\binom d{2\ell}/(2^{d-1}-1)=1$. They sum to one by cancellation over signs. The sole zero is the all-positive pattern, as all singleton coefficients are strictly positive. Give each pair one independent fair spin, its other spin determined by the signed product, and give the unmatched place an independent fair spin. A fixed set of $2\ell$ places is a union of whole pairs with probability $\binom k\ell/\binom d{2\ell}$ by permutation symmetry. Otherwise its product has mean zero. When it is such a union, multiplying the displayed formula by its sign product and summing over all signs leaves only the term for that subset, with its negative coefficient. Multiplying by the probability of being such a union gives exactly the required even moment. All odd moments vanish. The spin products form a basis for tables on binary words, so the proposed mixture equals the uniform allowed law. Direct rational summation over all matchings verified every word at each arity from three through eight.

For a whole presentation sample these choices at each holder. The imposed pair equations join physical names into paths, isolated names or cycles because each name occurs at most twice. Two parallel equations are possible. Discard any signing with negative product around a cycle. For each consistent signing there are $2^c$ solutions, one independent fair sign for each of its $c$ components. Its probability in the resulting global mixture is proportional to its product of local choice probabilities **times $2^c$**. Indeed the local pair law is a constant $2^{-(d-k)}$ on each satisfying local row for a fixed choice. Multiplying the local decompositions and summing over a single assignment to the actual shared names gives this reweighting, with factors depending only on the fixed arities canceling in normalization. Deleting the false rows returns exactly uniform complete physical assignments.

Marks can lie anywhere in their signed components. For each fixed consistent choice the selectors have independent fair signs if they belong to different components. In a common component their product is the fixed relative sign $\gamma$ along it. Consequently $\mathbb E[st]$ in the whole physical law equals the signed mixture mass of common-component choices, positive for $\gamma=+1$ and negative for $\gamma=-1$. Conditioning on one specified selector cell gives likelihood $1/4$ for a different-component choice, $1/2$ for a compatible common-component choice, and zero for an incompatible one. Using the unconditional mixture after observing the two selectors would give incorrect cells.

There is a direct limitation on an argument that keeps only signed paths and independent fair component signs. On one side take a path from one shared name through all three local marks to the other shared name, with marks allowed in its interior. Its four relative signs determine all five local letters up to their common flip. Any complement-invariant nonnegative table on the five names can be represented by weighting these choices proportionally to its entries. Doing this on each side and gluing the two paths at their endpoints gives exactly the product of the two prescribed side tables at fixed shared names. In particular this relaxation admits the [supplied excess](../channels/proof.md#the-supplied-unequal-mass-example). An ordinary physical realization must also produce the individual $q_d$, the specified incidence of marks in actual holders and the reweighted consistency conditions above.

## An ordinary comparison at the supplied unequal cell masses

Use four ternary holders on $(a_0,a_1,s)$, $(s,h,k)$, $(t,h,k)$ and $(b_0,b_1,t)$. Every holder retains its full not-all-equal projection. For a prescribed reader word one can choose $h,k$ opposite. For a prescribed middle-holder word one can fill the other selector, then choose two allowed reader words. The two readers have no co-held marks and the displayed middle division shares precisely the two unmarked names $h,k$. Isolating either reader also gives a division sharing only its marked selector, so the minimum over all divisions separating its two reader holders is one.

There are three choices for $(h,k)$ at equal selectors and two at opposite selectors. Each reader independently admits three answer pairs given its selector. The four cell counts are $27,18,18,27$ out of 90, exactly the same proportions as the supplied example. Full hiding holds, each conditional answer has mean $-s/3$ on the left or $-t/3$ on the right, and the four correlations are $(1,-1,-1,1)/9$. Their maximum odd-minus score is $2/9$. With fresh independent indices on the same physical words, every correlation is $\mathbb E[st]/9=1/45$, giving maximum $2/45$. Enumerating all 256 physical words verified the counts, both correlation tables and all four support projections. The canonical checker gave K1–K3 on their common six-row ternary projection.

The unequal-mass physical question remains for separated placements outside the proved classes. A strict excess would require the two shared names to occur in distinct holders on each side of every qualifying two-name split, both selectors to resist the flip test, and at least one reader to have both answer names used twice. Each reader must also distinguish its two answer names beyond the incidence symmetry tested here. These are necessary conditions on an ordinary witness. No score above two on such a physical placement is established by the signed-pair expansion or by the supplied weights.
