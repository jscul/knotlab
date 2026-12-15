# When the ordering determines current permission

Suppose two finite histories from the eight-name seed give the same raw allowed-word disagreement counts and the same ordering of all exchange losses, with all ties, under one matching of the names. No part sizes are supplied. The current permissions can differ only on the single greatest loss level. On either side **all** the pairs at that level have the same permission. We give tests that decide this last bit at arbitrary ages. In particular they decide it on every observation with at most two distinct levels. Independently, every level with any nonzero sign correlation can be assigned its exact numerical loss. If all remaining levels can be priced, the earlier inverse recovers the entire named relation. [Design](../design.md)

## The two possible current menus

Let $Z$ be the number of missing words. At the seed it is 126, and the count of allowed words is 130. Otherwise let $b$ be the value of $C$ appearing at least $N-6$ times in some row off the diagonal. Such a value exists and is unique. Complementing all six newest letters preserves the relation and pairs off the equal and unequal settings at every new–old pair. The six new rows have at most five exceptions to $b$, and every old row has at most $N-7$. Since $N\ge12$, only $b=|R|/2$ qualifies. Thus $Z=2^N-2b$. In all cases the observed counts determine

$$
K_{ij}=2^{N-1}-C_{ij},\qquad u_{ij}=K_{ij}/Z,\qquad r_{ij}=1-2u_{ij}.
$$

Here $K$ counts missing words with differing letters and $r$ is the mean of the product of the two signs $(-1)^{x_i},(-1)^{x_j}$ in the uniform missing list. Set $r_{ii}=1$. The least loss is zero because all transpositions inside the latest six preserve the relation. All seed pairs have zero loss as well. This obtains the absolute anchor from the law. [Normalization proof](../../PAIR-FORECAST-20261215-001/inverse.md)

In the physical law every pair with $d<1/2$ can meet, and every refused pair has $d=1/2$. The parts of the current menu are disjoint complete menus. Their nonempty missing factors are independent, fixed-parity and individually complement-symmetric. In particular their sizes are even, their one-letter marginals are fair, and every pair crossing between them has $r=0$. These properties concern missing words over the entire current roster, without fixing an exterior. [Threshold](../../READ-THE-NEXT-SIX-20261212-001/exchange/threshold.md) · [Physical factorization](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)

Let $G$ join all pairs **strictly below** the greatest observed level. The only two possible answers are

1. Every pair can meet.
2. Exactly the pairs of $G$ can meet. Its connected sets are the actual parts.

This gives uniform-first-name, uniform-partner prices as soon as the last bit is known. If part sizes are separately supplied, there is no further ambiguity about current permission at any finite rank. A one-entry size list selects the first case and a longer list selects the second, with the actual sets of names read from $G$.

With the primary data alone the following tests all have proofs.

* If $G$ is not a disjoint union of complete sets of even size at least two, or any greatest-level pair has $r\ne0$, select case 1. The same holds if there is only one level, whose loss must be zero.
* In a possible case 2, call the sets $S$. There must be integers $z_S$ in $[2,2^{|S|-1}]$ with $\prod_S z_S=Z$. Moreover $z_S$ must be divisible by twice the least common multiple of the reduced denominators of all the $u_{ij}$ internal to $S$. Indeed fixed parity gives the upper bound and on every pair the counts of $01$ and $00$ in this factor are $z_Su_{ij}/2$ and $z_S(1-u_{ij})/2$. Incompatibility selects case 1. This argument uses the actually recovered total, including every spectator.
* A null vector $a$ of the measured matrix $(r_{ij})$ with two coefficients of unequal magnitudes selects case 2. Its mean squared sign sum $a^\top r a$ is zero, so $\sum_i a_i(-1)^{x_i}=0$ for **every** missing word. Two words differing only at $i,j$ can both satisfy this equation only if $|a_i|=|a_j|$. Unequal magnitudes therefore exhibit a refused pair and declare the greatest loss to be half. A pair with $u=0$ or $1$ in a larger roster is an elementary example. The linear equation belongs to the uniform missing words themselves.
* A proper subset of names certified to have fixed parity also selects case 2, if it and its complement are nonempty. A flip at one name inside and one outside would violate that parity. The saturation test below gives a further such certificate from the measured data.

### Every case with two loss levels

The zero-loss pairs define equivalence classes because swapping such names preserves the entire relation and these transpositions compose. With just two levels $G$ consists of precisely these complete classes. Suppose first case 2 were true. Each class would be a completely interchangeable physical part. The existing characterization says that such a part of even size $s\ge4$ is either all odd words or the nonconstant even words. Their within-class disagreement shares are respectively

$$
\tfrac12,\qquad \frac{2^{s-2}}{2^{s-1}-2}.
$$

A two-name part is exactly the opposite pair. The characterization uses the physical reductions. In particular the full even parity factor is excluded by their sign rule. Thus an odd class, a singleton, or any marginal inconsistent with these choices already selects case 1. [Interchangeable physical parts](../../TWO-COUNTS-20261212-001/hidden/proof.md)

If a candidate class is an opposite pair with $u=1$, it really does have fixed parity in **any** competitor with the same counts. This selects case 2. The nonconstant-even signature at $s\ge4$ is also conclusive on its own, for a different reason. We give the general test. Suppose $s\ge3$ names are all interchangeable and have a common negative correlation $-t$. A third correlate exists for every pair of these names. The physical representative argument locates them at distinct changing places of the same restrictive site with at least four changing places. Indeed every such pair represents a counted site, representatives sharing a name agree, and after suppressing deterministic transmissions these representatives are its directly available names. In a site having $c$ changing places, $c\ge s$. If the other viable incidences are invariant and have positive zero probabilities $z_j<1$ under their free branch counts, the strength satisfies

$$
\frac{t}{1+t}=2^{2-c}\prod_j z_j\ \le\ 2^{2-s}.
$$

This follows by counting the two excluded rows with uniform fair orientations at the changing places. Equivalently the two-name joint-flip share there is $1-t=(1-2D)/(1-D)$ with $D=2^{2-c}\prod_j z_j$. Equality requires $c=s$ and no invariant incidence. The $s$ represented names then exhaust the physical component. Crucially, this implication holds even in a competing description that originally placed those names inside some larger part. The nonconstant-even signature above has $t=1/(2^{s-2}-1)$ and gives exactly equality. In a roster with other names this detects a real split. [Representative theorem](../../TWO-COUNTS-20261212-001/transfer/proof.md#recognizing-the-counted-knots) · [Direct-name and strength formula](../../OLD-MEETS-NEW-20261212-001/changing/proof.md#the-direct-names-and-the-first-comparison)

It remains that every candidate class has size at least four and within-class $u=1/2$. Throughout the law, at zero correlation the two-letter flip survival share $h$ equals $1-2d$. This uses the physical counting identity, including paths through invariant incidences and independent parts. At an interchangeable such pair $h=1$. Consequently every flip of two letters in one class preserves the whole missing list. Together these flips generate all even flips within each class. Each vector of parities of the classes therefore occurs on either zero words or an entire set of $\prod_S 2^{|S|-1}$ words. Case 2 requires $Z=\prod_S2^{|S|-1}$ by the characterization above. If unequal, case 1 holds. If equal, **exactly one vector of parities occurs**, so every class has fixed parity and cross-class pairs are refused. This proves case 2 from the observed data. In fact its factors are then odd by the physical sign rule. This completes the dichotomy with no assumption on how negative correlations, restrictions or recurrences arose. [Zero-correlation identity](../../TWO-COUNTS-20261212-001/transfer/proof.md#transfer-on-one-pair)

## Which loss levels can be priced exactly

Across independent parts $r=0$. Thus $r_{ij}\ne0$ already places $i,j$ in one part, without imposing a threshold. A third correlate means that $i$ or $j$ has a nonzero correlation with some name outside the pair. On such a path use the physical transfer proof. A path with a nonchanging incidence would have $r=0$, so this path is changing throughout. Its counted sites have strengths $0<t_v\le1/3$. If $m$ of them occur, the transfer gives

$$
h_{ij}=\prod_{v}(1-t_v),\qquad
1-2d_{ij}=h_{ij}-(2^m-1)r_{ij}.
$$

The number **and individual strengths** are recovered here without already knowing any positive $d$. Use representatives $x,y$ having $d_{xy}=0$, $r_{xy}\ne0$ and a third correlate. The first test requires just the least level. Their strengths are $t=|r_{xy}|$. Representatives sharing a name represent the same site. Disjoint representatives of strengths $t,t'$ represent the same site exactly when $r_{xz}^2=tt'$ for respective members $x,z$. For a class of representatives choose one $x,y$, ordered with $x\ne i,y\ne j$. Its site belongs to the $i,j$ path exactly when

$$
|r_{ix}r_{yj}|=|r_{ij}|t .
$$

Every counted site on this path has a representative since at least two of its eight physical places are directly available. Off-path factors have strictly smaller magnitudes, and other components give zero in the path test. Thus these tests from the earlier representation proof apply globally even before parts are recovered. The test uses no exchange magnitude except the derived zero. [Path and representative identities](../../TWO-COUNTS-20261212-001/transfer/proof.md#recognizing-the-counted-knots)

For an isolated nonzero-correlated pair the loss is always zero. With no counted site the double flip preserves the missing list everywhere. With a counted site, its two directly available names must be the pair itself, or they would supply a third correlate. The only remaining physical possibility is a four-place weight-two restriction with two direct names and two odd internal incidences, using $2+3+3=8$ physical places. Its loss on the direct pair is zero and its correlation is $-1/3$. Both possible descriptions therefore give the same loss, even though they need not give the same double-flip overlap. [Isolated case](../../TWO-COUNTS-20261212-001/transfer/proof.md#the-isolated-pair-at-r-13)

Pricing one member of any ordered level prices all of them. Further levels can sometimes be priced by integer bounds. For example, $Zd_{ij}=K_{ij}-2O_{ij}$, where $O_{ij}$ counts outside assignments at which both $01,10$ are missing. This set of outside assignments is closed under complementation. With $N>2$ it has even cardinality. Every pair in the level thus imposes the same numerator $k$, with $0\le k\le\min(K_{ij},Z/2)$ and $k\equiv K_{ij}\pmod4$. Enumerating increasing numerators subject to these bounds, already priced levels and the two possible current menus yields rigorous bounds. One surviving number in a level fixes it. If all levels are fixed, the exact two-table inverse applies to all finite ages. In particular the correspondence preserves the relation, the numerical law and order at every corresponding legal update, and every anonymous finite record jointly with complete replacement. Conditional laws then agree whenever defined. The same reasoning applies immediately when every level is met by a nonzero correlation or is one of the independently known endpoints. [Exact inverse](../../OLD-MEETS-NEW-20261212-001/general/proof.md)

Even a partially calibrated table gives some marked updates. Write $E_{ij}$ for the common count at $00,11$. On a nonzero-correlated pair with a third correlate,

$$
O_{ij}=\frac Z2(u_{ij}-d_{ij}),\qquad
E_{ij}-O_{ij}=2^m\,\frac Z2\,r_{ij}.
$$

When $r=0$ and the level is priced, $E_{ij}=O_{ij}$. For an isolated nonzero pair other than $r=-1/3$, use $m=0$. A legal payment calls for both opposite old fillings at an even mixed six and for both equal fillings at an odd six. Thus $Z'=30O_{ij}+32E_{ij}$. Among missing words the disagreement count is $16(O_{ij}+E_{ij})$ for every pair of fresh names and $Z'/2$ for every fresh name against an old survivor. Subtract each from $2^{N+3}$ to get the allowed count after the payment. This calculates the new rows of $C$ in the stated cases. Old–old entries and the updated ordering require more joint information. [Join identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

## Direct controls and an obstruction on a reached opening

After the first birth, the two strictly lower sets each have six members. The numerical maximum is $1/32$, and all 66 pairs can pay. Reading the maximum as half would refuse 36 of them. The measured $Z=1920$ exceeds the proposed two-factor capacity $32\cdot32=1024$ and correctly certifies a single part.

For a numerical test of calibration, cross the two sixes at the second birth. Mark one of the five remaining names of each original six. A direct join gives $Z=27900$ and $r=-1/6975$ for this pair. The zero-level representatives give two strengths $1/15$, and thus loss $448/6975$. This equals the direct swap count. The priced overlaps are $O=6080$ and $E=6072$. A literal further join gives 376704 missing words, with 194432 disagreements on two fresh names and 188352 on a fresh and an old name, as predicted. The other positive level, $3/62$, has zero correlation throughout. The nonzero-correlation formula by itself does not price that level.

There is an actual split on which the graph, elementary divisibility and covariance tests alone leave the greatest loss unpriced. Start with the two mixed sixes after the first payment. Cross them four times, always taking a remaining name from each. Both release an opposite pair, with four mixed sixes of odd total parity in the other part. Spend each opposite pair to issue an independent mixed-even six. Pay once inside each such six. At rank nine there are two parts each containing a mixed four and a mixed six of odd total parity, and a third part containing the four mixed sixes of odd total parity. The conditional forms and positive witnesses follow at each payment from the two-completion rule. [Reached split and the two types of payment](../../EIGHT-MAKERS-20261211-001/proof/identities.md#a-finite-and-a-contrasting-history)

The missing sizes of the small parts are 432 each. The other part has $((62)^4-(-2)^4)/2=7388160$ missing words. In each small part the within-group correlations are $-4/27,-1/27$. In the larger part each is $-931/28860$. They all appear at zero loss. All between-group correlations are zero by complementing one even-sized group alone. The positive losses are $977/30784$ between groups of the larger part, $1/12$ between the four and six of a small part, and $1/2$ across parts. For example, the two short groups have $6,8$ and $30,32$ mixed words of even and odd parity respectively. Their parity-matched flip survival count is $2\cdot6\cdot30=360$ of 432, giving $d=1/12$. The other value follows using $2\cdot30^2\cdot62^2$ successful flips. The covariance matrix is nonsingular since each diagonal group has off-diagonal $-t$ with $(s-1)t<1$. No negative-correlation class attains the single-site saturation condition. The proposed split passes every size, denominator and rank test above because it really occurs. With $Z=432^2\cdot7388160$, assigning $d'=1/2-4/Z$ on all pairs between these three sets preserves the weak ordering, the known zero level, all nonzero-correlation prices and the displayed elementary numerator constraints. This substituted value is an unexcluded numerical trial for these particular tests. It is **not** a second physical opening. Complete census and inference from special families are stronger than those tests.

For reproduction, run the following from the repository root. The seed and one-birth pilot took 0.02 seconds with 13 MiB resident memory. Fewer than four million pair-word comparisons at the second birth and one additional marked join gave a budget of seconds under 256 MiB. The full check took 0.32 seconds with 51,292 KiB. The rank-nine check counts fillings of each small mixed group by parity and selects odd totals. [Checker](check.py) · [Exact counts](results.json)

~~~sh
prlimit --as=268435456 python3 -B research/ORDER-EXCHANGE-20261215-001/calibration/check.py
~~~

## Remaining obstruction

For a potential comparison with different current permissions there must be at least three loss levels. The greatest pairs must form exactly the complete cross-pairs of a single candidate partition into even sets, have zero correlations, and satisfy the factor-size and marginal constraints. There can be no observed fixed-parity witness crossing such pairs in a purported single part. On an uncalibrated level every correlation is zero, so exchange loss gives a double-flip share $1-2d$ whose scale is absent. The representative formulas locate no path through two names with zero correlation. In particular they cannot distinguish a positive constant share on every pair crossing those sets from a zero share merely by their tie. The tests above sometimes impose the scale from other pairs, cardinality or structure. They do not prove that those constraints always suffice with three or more levels. This is an obstruction to the inversion presented here. It is not a pair of reached counterexamples. A change in a guessed size partition or a different positive loss consistent with an inequality alone would not establish a failure of permission or of an anonymous forecast.
