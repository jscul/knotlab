# Recovering all holders from visible agreements

**Theorem.** In the [frozen doubled histories](../instrument.md), let $n$ be the number of knots, $L=n+2$ and $2L$ the number of visible names. Exact agreement probabilities under uniform complete satisfying assignments determine the entire unrooted physical incidence, up to renaming spent names. Independent projected samples suffice with error at most $\delta$ using

$$
 O\!\left(L^{\,2\log_2(65/2)}\log(2/\delta)\right)
$$

rows. No input identifies any holder, hidden part, next offer, or earlier seed. This is an upper bound. Previously, [a logarithmic number of samples sufficed](../../PAIRED-STATS-20261211-001/proof/proof.md) when every knot retained at least two visible names. A doubled history meeting that condition is a chain.

## What the visible support and legal choices determine

Each birth joins its new knot to one earlier knot by two distinct shared names. Replacing that pair by one link records a tree of maximum degree three. A degree-$d$ holder has $6-2d$ visible names. The seed alone has six. Every tree with degrees at most three grows from any chosen first knot by introducing parents before children. Each nonroot has spent two of its six places at birth and can supply two places per child.

At every prefix the missing words have exactly one visible holder group with weight one above or below half its size. All other nonempty groups have half ones. This holds at the seed. At a birth taking two places from one holder, the two opposite completions have the same weight contribution, one. They transfer the old ordinary or exceptional condition to the remainder and require the fresh quartet to be ordinary. Both equal completions can be exceptional precisely with an ordinary remainder. They then transfer the exception to the fresh quartet. These are all ways to cover the four possible inputs by the two local exclusions. An empty remainder is ordinary and drops out. This is the [same-group update](../../SIX-CHOICES-20261211-001/proof/proof.md#every-update). It produces missing words and all-zero gives a solution. To extend every word after forgetting one exterior bit, root the physical tree at that bit's holder, fix one shared name per doubled link arbitrarily and solve upwards using the one-place extension property. Hence all prefixes and all the claimed constructions are legal.

The present menu offers every pair. Across groups one may exchange the exception by flipping one named letter in each of two ordinary groups in turn. Within one group swap opposite named letters and put the exception elsewhere, or use an exceptional seed word allowing that swap. In each case two missing words differ at exactly the chosen places, which is the [two-input offer test](../../SIX-CHOICES-20261211-001/proof/proof.md#the-missing-words-and-the-menu).

The complete missing list identifies exactly the partition of visible names into holder groups as far as hidden arrangement is concerned. For $n\ge2$ write $p,q$ for the numbers of pairs and quartets, with $q\ge2$, and $W=p+4q/3$. Uniformly in the *missing list*, the weight on a choice of exceptional group is proportional to one for a pair and $4/3$ for a quartet, by their exceptional-to-ordinary word counts. Let $\sigma_x=(-1)^x$. Different groups have zero mean spin product, by independent complementation within each group. Two names within a pair have mean $-1+2/W<0$. Within a quartet the mean is $-(1-4/(3W))/3<0$, since the ordinary and exceptional means there are $-1/3$ and zero. These signs recover the groups. The single seed is immediate. Conversely the partition supplies the whole list by the weight description. It also fixes the count $q-2$ of completely hidden degree-three knots, by the tree degree sum. Every arrangement realizing the same named groups and degrees gives the same list.

Answers to all later legal choices also identify this partition, if hypothetical future writes may use any offered pair as in the six-name law. For $n\ge3$ there are at least three nonempty groups. Test a given pair by trying its write and asking if its next menu is complete. A within-group write preserves completeness. A cross-group write leaves every untouched group independently ordinary in the missing words. A single change in that group cannot preserve its ordinary weight, so the next menu is incomplete. For $n=2$ the two groups are quartets. After the first test write, try all second writes using two of the remaining **old** names. If the original pair was together, a second within-group write on the untouched quartet leaves a complete menu. If the original pair crossed, the old remainders are two triples forming one paired set. A second write within one triple makes its fresh quartet independently ordinary. A second write taking one from each triple makes each two-letter remainder independently ordinary. Each case leaves an incomplete menu, by the [two triple updates](../../SIX-CHOICES-20261211-001/proof/proof.md#every-update). The seed has a single group.

Appending the specified fresh local constraint to the present allowed relation and existentially eliminating its two old inputs determines the next allowed relation and hence every later menu. This operation never consults spent names. In particular put four named quartets $A,B,C,D$ at degree-one knots and join them through two hidden degree-three knots. The arrangements grouping $A,B$ on one side and $C,D$ on the other, or $A,C$ and $B,D$, have the same visible support and the same answers along every legal continuation. Their incidences on the fixed names differ. The current menu alone is complete in both and for every other doubled history of that size. With the incidence known, a different first knot or a different allowed birth order can still produce that same incidence.

## The two completion counts

At each holder pair its visible letters arbitrarily within that holder. Regard each pair as a terminal attached to the holder, with the two letters as its link state. These are bookkeeping choices. The completed tree has $L$ terminals and $n=L-2$ internal knots, each with three incident pairs. A degree-two physical holder now has one terminal and a completely hidden holder has none. For ordered pair states $p,q,r$, let $T(p,q,r)$ indicate that the six letters have odd weight or are constant. In a part with one entering pair, the numbers of completions per fixed equal state and per fixed mixed state are $E,M$. At a terminal the message is $(1,1)$. Combining two parts gives

$$
 (E,M)*(F,N)=(EF+4(EN+MF),\ 4(EF+MN)).
$$

For example an equal entering pair permits child pairs of opposite parity, together with the one constant completion of its own sign. For $z=(1\pm\sqrt{65})/8$, the linear form $E-zM$ of the product is $(1-4z)(E-zM)(F-zN)$ because $4z^2-z-4=0$. These two independent forms prove associativity. Thus the message $(E_j,M_j)$ depends only on the number $j$ of terminals on that side. Combining with one terminal gives $(5E_j+4M_j,4E_j+4M_j)$. Consequently, with $\lambda_\pm=(9\pm\sqrt{65})/2$, $u=\lambda_-/\lambda_+$ and $e_j=1-u^j$,

$$
 E_j=\frac{\lambda_+^j-\lambda_-^j}{\sqrt{65}},\qquad
 E_{j+1}-M_{j+1}=E_j,\qquad Z=2(E_{L-1}+M_{L-1}).
$$

The first formula follows from $E_1=1,E_2=9$ and the recurrence with trace nine and determinant four. The last is the total number of full assignments, counting the four possible states at one terminal.

Let $D(p)$ be the mean of the two spins in a pair. It takes $1,-1,0$ on $00,11$, and mixed states, respectively. A single spin at a terminal with just one marked letter can be replaced by $D$ when passing through its neighboring knot, since the two mixed states enter symmetrically. With one off-path message of size $j$ the exact transmission is

$$
 \sum_{q,r}T(p,q,r)D(q)V_j(r)=E_jD(p),
 \quad V_j(r)=E_j\text{ for equal }r,\quad V_j(r)=M_j\text{ otherwise}.
$$

The odd-weight contribution cancels between $q=00$ and $11$. Only a constant triple contributes. Two visible names at the same holder may be paired together by the arbitrary local pairing. Their spin product then has mean

$$
 \rho_*=\frac{2(E_{L-1}-M_{L-1})}{Z}
       =\frac{2E_{L-2}}{Z}\in[1/17,\ 1/(8+\sqrt{65})]\subset[1/17,0.063].
$$

Indeed $E_{j+1}/E_j=\lambda_+e_{j+1}/e_j$ decreases from nine to $\lambda_+$. For names on different terminals, enumerate the intervening holders and let $l_i$ be the sizes of their off-path parts, so $\sum_i l_i=L-2$. Repeated transmission and $\sum_pD(p)^2=2$ give their spin product mean $2\prod_i E_{l_i}/Z$. For positive $a,b$,

$$
 \tau(a,b)=\frac{E_aE_b}{E_{a+b}}=
 \frac1{\sqrt{65}}\frac{e_ae_b}{e_{a+b}}\in[1/9,1/\sqrt{65}].
$$

The fraction increases in either integer argument, has minimum at $a=b=1$ and is less than one. Thus a pair at different holders has mean at most $\rho_*/\sqrt{65}$. The fixed threshold $1/40$ identifies the visible holder groups from exact individual pair agreements, using $\rho=2\Pr(\text{agree})-1$. Within the recovered groups fix a deterministic pairing, for example by the given labels.

## An estimate for a known part

For any rooted part $A$ build a linear statistic $S_A$ of its visible spins having conditional mean $D(p)$ given its entering state $p$. A terminal uses $D$. Suppose parts $A,B$ with $a,b$ terminals meet at one holder. Under the uniform completion measure conditional on the parent pair, either child's statistic has mean $\tau(a,b)D(p)$. This follows from the transmission formula, since the nonzero $D(q)$ terms have completion weight $E_a$. Hence, for any $0\le w\le1$,

$$
 S_{A\cup B}=\frac{w S_A+(1-w)S_B}{\tau(a,b)}
$$

has the required mean. Given both child pair states their interiors are conditionally independent. Their conditional means are in $[-1,1]$, so the conditional cross moment given the parent is at most one. If $V_A,V_B$ bound the second moments for every entering state, a valid bound at the parent is

$$
 \tau(a,b)^{-2}\bigl(w^2V_A+(1-w)^2V_B+2w(1-w)\bigr).
$$

Use a deterministic bound $F_A$ with $V_A\le e_a^2(F_A-4)$. Start with $F_1=e_1^{-2}+4$. Choose $w$ minimizing

$$
 F_{A\cup B}=65\min_{0\le w\le1}
 \left(\frac{w^2F_A}{e_b^2}+\frac{(1-w)^2F_B}{e_a^2}\right)
 =\frac{65}{e_b^2/F_A+e_a^2/F_B}.
$$

To verify the new bound, divide the preceding second-moment estimate by $e_{a+b}^2$ and add four. The extra $4+130w(1-w)/(e_a^2e_b^2)$ is at most $4+32.5/(0.9)^4<54$, since $e_1>0.9$. The subtracted offsets supply $260(w^2/e_b^2+(1-w)^2/e_a^2)\ge130$. This proves the induction for all shapes.

Put $\alpha=\log_2(65/2)>1$. Uniformly in the shape, $F_A\le C a^\alpha$. For the induction use $C_0a^\alpha H_a$, where

$$
 H_a=\prod_{j=1}^{a-1}e_{\max(1,\lfloor j/4\rfloor)}^{-2}.
$$

The increasing $H_a$ are bounded since $\sum_{j\ge1}u^j<\infty$ and each index occurs at most seven times. Write $s=a+b$ with $a\le b$. For $a\ge s/4$, the factor $H_s/H_{s-1}$ absorbs both reciprocal $e$-squares and $a^{-\alpha}+b^{-\alpha}\ge65s^{-\alpha}$ by convexity. For $a<s/4$, using just $A$ gives $F_{A\cup B}\le65F_A/e_b^2$, and $65e_1^{-2}4^{-\alpha}<1$. Taking $C_0\ge F_1$ proves the result. In a perfectly balanced part of $2^h$ terminals the chosen $F$ is of order $(65/2)^h$ by its exact recurrence. A single terminal's conditional signal across these $h$ successive mergers is $\prod_{j=0}^{h-1}\tau(2^j,2^j)$, of order $65^{-h/2}$ since the product of its $e$-factors converges to a positive constant. Combining terminals uses this signal from both children at every level.

## Finding the unknown parts from the same rows

For disjoint pendant parts $A,B$ whose points of attachment are in the remainder, put $c=L-a-b\ge1$. Let the intervening holders have off-path sizes $l_1,\ldots,l_k$ summing to $c$. Conditional independence and the two unbiased messages replace the entering ends by $E_aD$ and $E_bD$ in the sign calculation. Therefore

$$
 \mathbb E[S_A S_B]=\frac{2E_a E_b\prod_i E_{l_i}}{Z}.
$$

If the two parts attach to the same holder the right side is $B_{a,b}=2E_aE_bE_c/Z$. Otherwise it is at most $B_{a,b}/\sqrt{65}$. The comparison has a fixed absolute gap, uniformly in all sizes, since

$$
 B_{a,b}=\rho_*\frac{\lambda_+^2}{65}\frac{e_a e_b e_c}{e_{L-2}}
 \ \ge\ \frac{\lambda_+^2 e_1^3}{17\cdot65}>0.
$$

Reserve one terminal label as root. Start with single-terminal parts. While more than three parts remain, compare all pairs other than the root to $B_{a,b}/2$, and merge any accepted pair, choosing ties by labels. A deepest remaining holder away from the root has two terminal parts, so a correct merger exists. Exact comparisons never merge across two different holders. At three parts place their common holder. Removing the added terminals gives the original physical knots, including holders of degrees two and three. Each original internal link carries two distinct spent names, whose renamings do not affect the answer. Every statistic used for two disjoint parts is bilinear in the visible spins, so the initial exact matrix of individual agreements already determines every comparison.

For finite samples estimate these bilinear means from the same empirical pair matrix. Fix the true tree rooted at the reserved terminal under its true grouping. Every part that could occur after correct mergers is a descendant subtree of this one rooted tree. There are $O(L)$ of them and

$$
 \sum_{A\text{ a true descendant part}} F_A=O(L^\alpha).
$$

Indeed $F_A\ge K>F_1$ forces *both* children to have at least $c_1K^{1/\alpha}$ terminals, by the one-child option and the polynomial bound. For $s\ge1$, keep only the rooted subtrees of size at least $s$. A node having two retained children is a binary split of this pruned tree. There are at most $L/s$ such nodes because its terminal subtrees are disjoint and each has at least $s$ leaves. Thus at most $O(L K^{-1/\alpha})$ parts exceed $K$, and none exceeds $CL^\alpha$. Integrating this count over $K$, with the $O(L)$ small terms, gives the sum. Reserving the root fixes the family to which this count applies.

For disjoint true parts, conditional independence given their entering states gives $\mathbb E[S_A^2S_B^2]\le F_A F_B$. Chebyshev's inequality bounds the error probability of one fixed-gap test on $t$ independent rows by $C_2F_A F_B/t$. Sum over every disjoint pair of true rooted parts to get $O(L^{2\alpha}/t)$. The initial bare-spin comparisons have total error $O(L^2/t)$ by the same inequality at their fixed gap. When all tests are correct, even the empirically chosen order of merges remains correct by induction. The decoder may return any fixed answer if an empirical grouping or merger is inconsistent. Dependence between tests in the same rows costs no extra factor. Thus $C_3L^{2\alpha}$ rows give success at least $3/4$ on every instance. For $k$ independent blocks let $J$ count erroneous whole-tree answers. Then $\mathbb E[3^J]\le(3/2)^k$, and $\Pr(J\ge k/2)\le(\sqrt3/2)^k$. A majority vote on the whole labelled answer gives error $\delta$ in $O(\log(2/\delta))$ blocks.

Per block the raw pair counts use $O(tL^2)$ signed increments. After grouping, the empirical cross means for a newly merged part against each remaining part follow by the same weighted linear update defining $S_{A\cup B}$. Scanning current pairs at every merger takes $O(L^3)$ further arithmetic operations and $O(L^2)$ stored counters or scalars. This is an arithmetic count, separate from sample complexity and bit precision.

## Focused checks

I directly projected the two-quartet history and its two additional writes over all four ordered hidden states per new link. With the first write within a quartet, seven of the 15 second writes on old names left a complete menu. When the first write crossed the two quartets, zero of 15 did. The one-trial pilot took 0.003 seconds, and the full comparison took 0.034 seconds with a 192 MiB limit.

Summing the 16 child-state pairs for each entering state also checked the completion, one-child sign and two-child sign identities for every pair of child sizes from one through 12. A separate scalar calculation maximized the proved moment recurrence over all possible size splits through 384 terminals, using monotonicity in the two child bounds. The four-terminal pilot took 0.0002 seconds and the larger checks took 0.008 seconds under the same limit. These finite controls exercise the formulas and the two-quartet inference. The uniform upper bound comes from the proof.
