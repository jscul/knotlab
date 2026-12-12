# Counting histories whose missing words have narrow refutations

**Standard statement.** Fix the arity $r\ge3$ and use the [two-input law and proof convention](../instrument.md). Copies receive their chronological labels $1,\ldots,n$. At a birth, an unordered pair of distinct names occurring once enters the new copy. All other positions introduce fresh names in a canonical naming convention. A shared name occurs in exactly two different copies and is never available to a later birth. For a legal history let $w_n$ be the least width of a resolution refutation, with weakening, minimized over the missing words on the currently available names. All used initial lines count. Write $W_n=\max(1,w_n)$.

**Nearest result.** The [balanced-clause argument](../../HARD-BINDING-20261211-001/width/proof.md#a-proof-clause-must-mention-many-names) assigned cost to designated copies to prove a lower bound on a chosen construction. Here the same proof gives balanced cuts simultaneously on **all induced subsets** of a single history. Counting the histories that could pass all these cuts gives a probability statement for the actual discrete growth. No auxiliary time or weighting occurs in the count.

**Theorem.** For integers $n,w\ge1$ put $u=\min(n,w)$. The number of legal histories of $n$ copies for which $W_n\le w$ is at most

$$
 n!\,C_r^n u^{n-2}\qquad(n\ge2)
$$

for a constant depending only on the arity. In particular $n!(C_r u)^n$ is an upper bound at every $n$. The eight-name law allowing odd words and constants has at least $n!(c\min(n,w))^n$ such histories for an absolute $c>0$ whenever $w\ge8$. The lower count holds even when **every** missing word of each counted history has such a refutation. These bounds are within a constant to power $n$ of each other throughout this range. They count actual labeled histories of the rule, without identifying them under permutation of their chronology or visible names.

## One proof splits any induced subset

Use the multigraph with a vertex per physical copy and an edge per shared name. Parallel edges are distinct names. For any subset $U$ of $m\ge2$ vertices let $b(U)$ be the least number of edges **within $U$** crossing a split whose two part sizes lie in $[m/3,2m/3]$. Let $B_n$ be the maximum of $1$ and all these $b(U)$, taking one for the seed. As the physical history grows, every induced subgraph on old vertices stays identical because newly shared names join a previously existing vertex to a new one. Consequently $B_n$ is nondecreasing.

Fix a missing word and one of its refutations. Its pinned network is unsatisfiable, while any proper subcollection of the knots with the same pins is satisfiable. Indeed each remaining connected component has an edge to an omitted knot. That hidden name is now a free place. Solve along a tree of the component, proceeding from its leaves to the vertex with the free place. Every vertex can fit its last unassigned letter by K2. This also handles arbitrary additional omitted knots and fixed visible names that no longer occur. [Fixed-list omission proof](../../HARD-BINDING-20261211-001/blocks/proof.md#existence-projections-and-prefixes)

For a clause $D$ assign cost $\mu(D)$ equal to the minimum number of members of $U$ in any collection of knots implying $D$. The empty clause costs $m$. Initial clauses cost at most one, weakening never increases cost, and a resolvent costs at most the sum of its premises' costs. Starting at the empty clause, move backwards to a premise of largest cost while the current cost exceeds $2m/3$. Since the proof is finite and $m\ge2$, this reaches a line with cost between $m/3$ and $2m/3$ inclusive. At a resolution step the chosen premise costs at least half the previous cost. At a weakening the premise costs at least as much. These observations include the splits of two or three vertices.

Choose a collection implying that line, of minimum cost and then minimum total cardinality. Every edge crossing from this collection to its complement must appear in the line. Otherwise omit its holder on the inside. The remaining collection no longer implies the line, by the two minimizations. There is thus an assignment satisfying the remaining collection and falsifying the line. It violates the omitted knot. Flipping only the crossing name repairs the knot by binary K2, changes no other knot of the collection, and keeps the line false. This contradicts implication by the chosen collection. Intersecting the collection with $U$ gives the required split of $U$. All its crossing names are among the literals just charged, whether or not $U$ or either side is connected.

It follows that $B_n\le W_n$, and indeed $B_n$ is a lower bound for $W_m$ at **every** subsequent stage $m\ge n$. For the seed a missing word gives the empty initial clause, of width zero. From two copies on, every holder has at least two distinct shared names, so its surviving initial clauses contain at least two literals and zero width cannot occur. The hidden variable count $2n-2$ also bounds the needed width from above for $n\ge2$. To see this, weaken a falsified input clause to the clause forbidding each full assignment of those variables, then resolve all the pairs of alternatives successively.

## The count with labeled physical slots

We count even syntactic histories with $B_n\le w$, without testing their words. Recursively split a set of size $m>u$ into two balanced parts with at most $u$ crossing edges. When $w\ge n$ there is just one leaf. Every leaf size $l$ satisfies $u/3\le l\le u$, including the unsplit root. There are thus $L\le3n/u$ leaves and $L\le n$. Keep an order on the two children for an upper count. The ordered full binary tree costs at most a constant to power $n$ possibilities, for instance by encoding a leaf or an internal vertex in preorder. The leaf sizes have at most $2^{n-1}$ possible ordered compositions of $n$. Their chronological label sets can then be chosen in exactly

$$
 \frac{n!}{\prod_{\text{leaves}}l!}
$$

ways. There is no additional permutation of the labels within each leaf.

Assign each of the $2n-2$ edges to its unique internal split where its endpoints diverge, or to their common leaf. The **counts** in the at most $2L-1$ boxes have at most $2^{2n-2+2L-1}$ possible allocations by separating a row of identical tokens. We restrict to allocations with at most $u$ edges at each split. Give all $r$ slots at every vertex fixed distinct auxiliary positions. Among $m$ vertices there are at most $r^2m^2$ possible slot pairs. Choosing $t$ distinct slot pairs costs at most $(r^2m^2)^t/t!$. The actual matching of slots has no repeated slot pair, including when two vertices share two names. Dropping the other restrictions on simultaneous choices only increases the count.

Within a leaf use

$$
 \frac{(r^2l^2)^t}{t!}\le(r^2u)^t e^l,
$$

since $l^2/u\le l$. At a split of $m>u$ with $t\le u$ use

$$
 \frac{(r^2m^2)^t}{t!}\le(r^2u)^t e^u (m/u)^{2u}.
$$

There are fewer than $3n/u$ internal nodes. Moreover their sum of $u\log(m/u)$ is at most a constant times $n$. Charge $u\log(m/u)/m$ to each vertex in that node. Above a fixed vertex, on going upwards from its smallest internal node, the ratios $m/u$ grow by a factor at least $3/2$ each time. Since $\log x\le\sqrt{x}$ for $x\ge1$, the charges sum to at most $\sum_{j\ge0}(2/3)^{j/2}$. This pays for all the factors $(m/u)^{2u}$.

Thus the slot-pair choices cost at most $(r^2u)^{2n-2}$ times a constant to power $n$. On the other hand $l!\ge(l/e)^l\ge(u/(3e))^l$, using the integral lower bound for $\log(l!)$. The leaf allocation contributes $n!(3e/u)^n$ at most. Multiplication gives the asserted $n!C_r^n u^{n-2}$ bound for $B_n$.

A chronological slot matching specifies which earlier name was used at each later slot. The earlier occurrence is always the birth occurrence of that name. There is no independent ordering or labeling of the $2n-2$ hidden edges. If the rule numbers incoming roles or assigns a canonical roster of fresh names to the remaining positions, recording a permutation of the $r$ positions per birth suffices for all such conventions. Recording which endpoint was picked first would cost at most another factor two per birth. These factors fit in $C_r^n$. Arbitrary extra labels or unobserved random tapes are outside the history count.

## Sharpness for the eight-name growth rule

Here all slots have the same physical role. For the construction we distinguish canonical fresh **names** for placing future uses. The algorithm below is decoded from the actual unordered pair at each birth, so its lower count does not charge permutations of a symmetric knot. Put $k=\min(n,\lfloor w/8\rfloor)$, which is positive at $w\ge8$.

If $k=1$, let each holder make two specified pairs of fresh names available to launch children, and keep two other fresh names private. Each child takes one whole unused launch pair. With $j$ holders there are $2j-(j-1)=j+1$ possible pairs for the next child. This gives $n!$ histories. If $k=n$, one may instead take a single group of all $n$ holders. Every new holder keeps two names permanently private and introduces four local names for later choices. Start with four local names at the seed. With $s$ local holders at least $2s+2$ remain, so each next use has at least $s^2$ possibilities. This gives at least $((n-1)!)^2$ histories.

For $2\le k<n$ put $g=\lceil n/(k+1)\rceil$. First build $g$ holders by the launch-pair rule just described. This gives $g!$ choices and $g+1$ unused launch pairs. Reserve one unused pair arbitrarily by a deterministic rule. Partition the remaining $n-g$ chronological labels into $g$ nonempty groups of sizes $l$ as equal as possible. All sizes lie between $k/4$ and $k$. Indeed $g\le n/2$, $n/g\le k+1$, and $n/g\ge(k+1)/2$. Taking integer parts gives the lower bound for $k\ge3$, and size at least one handles $k=2$. There are at least $(n-g)!/(g!\prod l!)$ such unordered partitions, since dividing by $g!$ charges all permutations even for groups of different sizes.

Assign the $g$ groups bijectively to the $g$ remaining launch pairs, in $g!$ ways. The first birth in each group takes its assigned pair. Each member introduces four local names and keeps two further names private. All later births of that group use any two available local names of that group. The local supply after $s$ births is $2s+2$, independent of intervening births in other groups. A group of size $l$ therefore gives at least $((l-1)!)^2$ choices. The first $g$ labels identify the initial family. After that, taking a reserved pair starts its group and the other draws have an identifiable single group of origin. This distinguishes the counted partitions, assignments and local histories by their actual chronological physical records.

Combining the counts gives at least

$$
 g!(n-g)!\prod_l\frac{l!}{l^2}.
$$

Here the product is over groups with repetitions. Use $g!(n-g)!\ge n!/2^n$, and $l!/l^2\ge(k/(16e))^l$ since $l^2\le4^l$. The missing $k^g$ in this estimate costs at most $e^{2n}$, since $g\le2n/(k+1)$. This proves a lower bound $n!(c_0 k)^n$ for an absolute $c_0>0$. The $k=1$ and $k=n$ counts satisfy that bound after decreasing $c_0$ if needed. Finally $k\ge\min(n,w)/16$ for $w\ge8$.

All these are **legal** histories. Pin two private letters at each holder to zero and one respectively. This removes its two constant alternatives and forces odd total parity there. The newest holder has additional private letters, so choose one to make the demanded sum of all local parities on the shared names odd. Each shared name occurs twice, a contradiction. The exterior word is missing. This certifies every prefix, since K2 gives a free projection after forgetting any exterior letter and a completely free prefix would stay free at every subsequent two-input attachment. The [prefix proof](../../HARD-BINDING-20261211-001/blocks/proof.md#existence-projections-and-prefixes) gives the details for any primitive.

For the width upper bound, give each of the first $g$ holders its own bag of physical names and give each later group one bag containing all names its members use. The bags form a tree, joining each initial child to its parent and each later group to its launching holder. Each constraint is in one bag, and a shared name occupies just one bag or two incident bags. Their sizes are at most $8k$. The same construction gives one bag for $k=n$, or a tree of one-holder bags for $k=1$. For any missing word, substitute its pins and propagate forbidden assignments on the intersections from the leaves upwards. For each failing assignment on a bag weaken a falsified local clause or a child's exclusion to its full excluding clause. Resolving away the bag variables outside the parent intersection gives every failing intersection assignment, and at the root the empty clause. This is an ordinary refutation of width at most $8k\le w$. The constants and exponents above concern the number of possible narrow histories, independently of their probabilities under any specified draw. At $k=2$, enumeration of the construction gives 72 distinct unordered-pair histories for $n=5$, 432 for $n=6$ and 1,296 for $n=7$, with no collision of the underlying pair sequences.

## The probability of the actual trajectory

Let $q_i$ be the conditional probability of the **actual recorded transition** from $i$ to $i+1$ holders and let $L_n=\prod_{i=1}^{n-1}q_i$, with $L_1=1$. Given only the recorded history and a fixed seed, $L_n$ is exactly the probability of the observed labeled prefix. It is generally different from a product of maximum transition probabilities. If the first endpoint of an unordered pair is selected first by a random mechanism, use the sum of the probabilities of its two selection orders when the order is unrecorded. If a further choice of literal positions is recorded, $q_i$ is at most the conditional chance of the selected unordered pair. A largest conditional probability $p_i$ of **any** offered unordered pair always bounds it from above.

For $D>0$ a fixed count bound at stage $n$ gives

$$
 \Pr\left(B_n\le b,\ L_n\le\frac1{D n!(C_r b)^n}\right)\le D^{-1}
 \qquad(b\ge1).
$$

There are at most $n!(C_rb)^n$ possible prefixes of this kind, each of at most the stated probability. The same inequality holds if the draw probabilities are conditioned on additional information available at each step. For a fixed target prefix, start with one and at each draw multiply by the indicator that the requested transition occurs, divided by its current conditional probability. Use zero if that probability is zero. The conditional expected multiplier is at most one, so the final nonnegative product has expectation at most one. On the event of the target prefix it equals $1/L_n$ almost surely. Thus the probability of that prefix with $L_n\le t$ is at most $t$, sufficient for the same sum. This version does not identify the product under extra information with a marginal prefix probability.

Use $D=n^4$ and take a union over the at most $2n$ integer values of $B_n$, since there are $2n-2$ edges. The exceptional probabilities are at most $2/n^3$. The probability that any exception occurs beyond $N$ is at most the corresponding series tail, which tends to zero. Consequently, almost surely at every sufficiently large reached stage,

$$
 W_n\ \ge\ B_n\ \ge\
 \frac{1}{C_r (n^4)^{1/n}(n! L_n)^{1/n}}. \tag{1}
$$

The same lower bound from stage $n$ applies to all later $W_m$. The factors $(n^4)^{1/n}$ tend to one. Arbitrary history-dependent draws and zero chances for some moves are allowed. Limit statements concern infinite trajectories. Since $B_n$ is nondecreasing, even $\limsup_n(n!L_n)^{-1/n}=\infty$ forces $W_n\to\infty$ almost surely on that event.

Put $a_1=1$ and $a_{i+1}=q_i$. Write $g_n=(a_1\cdots a_n)^{1/n}=L_n^{1/n}$. Because $(n!)^{1/n}\le n$, (1) bounds $1/(nB_n)$ by a fixed constant times $g_n$ at all nonexceptional stages. For any nonnegative sequence,

$$
 \sum_{n\ge1}(a_1\cdots a_n)^{1/n}\le e\sum_{j\ge1}a_j .
$$

For a direct proof put $c_j=(j+1)^j/j^{j-1}$. The product of $c_j$ up to $n$ is $(n+1)^n$. The arithmetic-geometric mean inequality on $c_j a_j$ gives $g_n\le\sum_{j\le n}c_ja_j/[n(n+1)]$. Sum first over $n\ge j$. This gives $c_j/j=(1+1/j)^j\le e$ as the coefficient of $a_j$.

Also, for a summable sequence, $n g_n\to0$. For each fixed cutoff $k$, apply arithmetic-geometric mean only to the factors beyond $k$. Writing $T_k=\sum_{j>k}a_j$ gives

$$
 n g_n\le n(a_1\cdots a_k)^{1/n}
          \left(\frac{T_k}{n-k}\right)^{(n-k)/n}.
$$

At fixed $k$ the right side tends to $T_k$ if all initial factors and $T_k$ are positive. A zero factor makes the assertion immediate. Now take $k$ arbitrarily large. This argument proves divergence of the widths without relying on the convergence of a weighted series to exclude sparse small widths.

**Consequences.** Almost surely on $\sum_i q_i<\infty$ along an infinite trajectory,

$$
 B_n\longrightarrow\infty,\qquad
 \sum_{n\ge1}\frac1{nB_n}<\infty,
 \qquad\text{hence}\qquad
 w_n\longrightarrow\infty,\quad \sum_{n\ge2}\frac1{n w_n}<\infty.
$$

In particular it suffices that $\sum_i p_i<\infty$ on the trajectory. If $\mathbb E\sum_i q_i<\infty$, the series of reciprocal stage times reciprocal width also has finite expectation. Indeed exceptional terms are at most $1/n$ and their probabilities are at most $2/n^3$. On the other terms use the preceding arithmetic-geometric mean bound, including the first dummy factor. For a law that may stop the expectations of these series can be taken over reached stages by setting subsequent factors to zero.

The same argument on $a_i^\alpha$, $\alpha>0$, yields $\sum_n(nB_n)^{-\alpha}<\infty$ and $B_n/n^{1/\alpha-1}\to\infty$ on $\sum_i q_i^\alpha<\infty$. There is also an often weaker sufficient test using the conditional probabilities $Q_i(z)$ of the possible recorded transitions. The conditional expectation of $q_i$ is $s_i=\sum_z Q_i(z)^2$. Almost surely $\sum q_i<\infty$ on $\sum s_i<\infty$. To see this, sum $q_i$ only at times when $\sum_{j\le i}s_j\le K$. This condition is known before the draw, so the expectation of that sum is at most $K$. It is finite almost surely. Take the union over integer $K$. All these tests charge the moves actually available under the supplied law.

The monotone physical lower bound gives a stronger rate at $\alpha=1$. On $\sum q_i<\infty$,

$$
 \frac{w_n}{\log n}\longrightarrow\infty
 \quad\text{almost surely along infinite growth}.
$$

Indeed the tail sum of $1/(mB_m)$ from $\lceil\sqrt n\rceil$ to $n$ tends to zero but is at least $(\tfrac12\log n-O(1))/B_n$. If the full series has finite expectation, the same comparison gives $\mathbb E[(\log n)/B_n]\to0$ for an almost surely infinite law. Also, for any specified positive sequence $h_n$ with $\sum_n1/(n h_n)=\infty$, the attained ratios $w_n/h_n$ have unbounded limsup on the same event. Otherwise the reciprocal-width series would diverge by comparison. This last conclusion concerns a subsequence and does not replace the all-stages logarithmic bound.

## Which eight-name weightings this covers

For uniform choices among $M_i$ unordered offers, $q_i=p_i=1/M_i$. The [earlier waiting-time result](../../EIGHT-MAKERS-20261211-001/clock/proof.md#under-uniform-choice-of-pairs-at-most-one-separated-part-keeps-acting) gives $\mathbb E\sum_i 1/M_i<\infty$ at the seed. Therefore the minimum width over missing words divided by $\log n$ tends to infinity almost surely, and $\mathbb E\sum_{n\ge2}1/(n w_n)<\infty$. This use of the earlier result does not require recurrent service of multiple separated families.

More quantitatively, (1) gives the geometric mean of the **actual successive menus**,

$$
 B_n\ge \frac{(\prod_{i<n}M_i)^{1/n}}{C_r (n^4 n!)^{1/n}}
 \qquad\text{almost surely eventually.}
$$

If $M_i\ge a i^{1+\gamma}$ eventually on a trajectory for some $a>0$ and $\gamma>0$, this yields $B_n=\Omega(n^\gamma)$ there, with possibly trajectory-dependent constants. Use $n/e\le(n!)^{1/n}\le n$ and absorb the finitely many early factors. In particular an eventual quadratic lower bound for the number of offers would give linear minimal width. The [width-to-size inequality](../../HARD-BINDING-20261211-001/size.md) then gives exponential ordinary-resolution size, since the pinned encoding has $2n-2$ hidden variables and bounded initial width. More generally for $\gamma>1/2$ it gives $\exp(\Omega(n^{2\gamma-1}))$ lines, by using half the width lower bound as the cutoff in that inequality. Divergence without a rate does not give this size conclusion.

For the name-first convention write $d_x$ for the number of eligible partners of a name and $A_i=\sum_{d_x>0}f(d_x)$. The [earlier weighting theorem](../../EIGHT-MAKERS-20261211-001/threshold.md) assumes $0<f(d)<\infty$ nondecreasing. The conditional probability of an unordered offered pair is

$$
 Q_i(\{x,y\})=\frac{f(d_x)/d_x+f(d_y)/d_y}{A_i}.
$$

* If $\sum_d 1/(d f(d))<\infty$, the earlier proof bounds the expected total auxiliary holding time from the seed. The mean holding time at each reached draw is $1/A_i$, so $\mathbb E\sum_i 1/A_i<\infty$. When also $f(d)\le C d$, one has $p_i\le2C/A_i$. This gives $w_n/\log n\to\infty$ almost surely and finite expected reciprocal-width series. It includes $f(d)=d^\alpha$ for $0<\alpha\le1$ and $f(d)=(\log(d+1))^a$ for $a>1$.
* If $\sum_d1/(d f(d))=\infty$, the prior [repeated-release width proof](../../HARD-BINDING-20261211-001/random/proof.md) already gives $w_n\to\infty$ almost surely, including uniform first names. Thus divergence holds for **every** positive nondecreasing at-most-linear $f$, and also for every $f$ in the divergent-series case. The present argument gives the stronger summability claim whenever one of its probability tests is met.
* Without a bound on $f(d)/d$, finite total auxiliary time alone controls $1/A_i$. A valid sufficient test at the actual degrees is $\sum_i A_i^{-1}\max_{x:d_x>0} f(d_x)/d_x<\infty$. Another is $\sum_i A_i^{-2}\sum_{x:d_x>0} f(d_x)^2/d_x<\infty$, since expanding pair probabilities and using $(b+c)^2\le2(b^2+c^2)$ bounds $\sum_zQ_i(z)^2$ by twice this last summand. A full classification for convergent-series superlinear weights remains open here.

All geometric-mean, summability and width conclusions concern the discrete law on labeled growth histories and ordinary resolution on the pinned direct clauses. The counting lower examples give sharpness of the number of possible narrow histories. They assign no probability to those histories under a particular weighting.
