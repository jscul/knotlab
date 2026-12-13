# Independent check of the cost of unrestricted returns

The two discounted prices in the [return theorem](../accounting/budget.md) cover every passage in its stated class. They apply conditionally at the first observed release of an intact independent mixed-even supplier six, with the latest actual cause still effective outside it. The next link must use the entered family. The positive lower bound on average charge is per such return. No bound on the number of intervening physical births is needed.

## Charging a release and its waits

Fix an actual loss $f$ and choose its input-list decomposition before that payment. For a payment within one list the marks cover the entire acting family. For inputs in different lists a direct successor must spend one of the surviving marks or one of their later marked outputs. Inside a separate part containing zero marks, a first later marked birth is impossible. Every birth there spends zero marks and produces zero marks. Hence a release through which $f$ has an actual next link must contain a mark already at the release. This holds for **each** choice of initial decomposition. Intersecting the mark tests for the width-minimizing and the measured decompositions is an observed condition covering every productive release, including when the decompositions differ. A candidate marked by only one test need not be included. [Two-completion mark rule](../accounting/depth.md#which-payments-could-matter)

For the same $f$, choose one surviving mark of each qualifying intact supplier. These are distinct physical names because each name has one supplier, and no intact six can separate twice. An older six put aside before $f$ was already independent of its payment, unless the payment occurred inside it and spent its names. A mark is first assigned at $f$ or at a later two-mark payment issuing fresh names. Thus we can pay at mark assignment even when the release is arbitrarily late. The same name can be charged to two distinct source losses, and each occurrence is included in the source-by-source upper bound.

## Uniform factorial estimate

Run the local tape of the six and all its descendants. Its $t$-service population is $m_t=6+4t$. Conditional on the actual release history, the exterior effective deadline is bounded by an independent rate-eight time on this local tape. Its local survival count satisfies
$$
 \Pr(K\ge t)=\frac{15}{(2t+3)(2t+5)},\qquad
 m_t\Pr(K\ge t)=\frac{30}{2t+5}.
$$
The exterior can decide which local losses are true first successors. Counting every physical local loss through $K$ dominates these choices. Interior causes then have their own ending events inside the family, including the possible last link on arrival at an isolated receipt. The factor $1-8/m_t$ for a live **interior** record is never applied to the exterior cause at the six-name start. The virtual term $b_0(t)=(m_t-4)m_t\Pr(K\ge t)$ stays below 60 throughout. [Independent exterior clock](../accounting/universal.md#two-deadlines)

Through $2n+1$ local draws, the width cutoff $D=C_0\log(n+2)$ fails with conditional probability $O(n^{-5})$, uniformly at the six-name start by the [arbitrary-part estimate](menus.md#an-arbitrary-observed-starting-part). Stop at the first observed failure. For an interior live source of $y$ marks, expected retained mass is at most $(1-4/m_t)y$. At the next service it can issue at most $6y/m_t$ new marks of its own in expectation. A new source needing it costs at most $16Dy/m_t$ initial marks in expectation, including marks spent before the next observed release. Pool equal physical losses at each depth before estimating their future issue. Consequently the scaled live masses satisfy the displayed recurrence in the return proof. The usual product bound uses strictly increasing service indices. The contribution from assignments in $[n,2n)$ at depth $d\ge1$ is bounded by a constant to the power $d$ times
$$
 \frac1n\left(\frac{\log^{2d-1}(n+2)}{(d-1)!}
              +\frac{\log^{2d}(n+2)}{d!}\right)
$$
plus $O(n^{-3})$. The error uses the following deterministic cap. Through $2n+1$ draws there are $O(n)$ possible source payments at that depth and $O(n)$ distinct physical letters assignable to each. This cap would not hold if every chain of witnesses were registered separately. Counting all post-failure assignments by that cap proves the bound without conditioning a draw on future narrow menus.

On summing over $n=2^j$, the two factorial ratios are $(2d-1)!/(d-1)!=\binom{2d}{d}d!/2$ and $(2d)!/d!=\binom{2d}{d}d!$. Both are at most $4^d d!$. This proves the claimed uniform $C^d d!$ bound for the marked entrances. It permits different physical waits at every source and a new receipt at every link.

## The second discount and the path conclusion

I also checked the separate price using actual list sizes. For a specified first endpoint in a list of size $s$ in a menu of size $c$, the conditional initial child mass divided by $s_f$, averaged over all partners, is at most
$$
 \frac{2(c-s)+(s-1)(c+4)/s}{c-1}\le3 .
$$
The inequality is equivalent to $2s+(c+4)/s\ge7$ for $1\le s\le c$ and even $c\ge2$. For an interior source either endpoint can be a mark, giving at most $6y/m$ per local service. The expected sum of $y/m$ over its own lifetime is at most its initial mass divided by four, from the retained-mass drift. Its total assigned marks cost at most $5/2$ times its initial mass, including fresh marks on two-mark services. At the initial outside stop only one ordered first endpoint is needed and $\mathbb E K=3/2$, giving first weighted mass at most $9/2$. Summing the full-path upper bounds gives $(5/2)(9/2)\sum_{d\ge1}3^{-d}(3/2)^{d-1}=15/2$. [Endpoint calculation](../review/weighted.md#each-new-source-pays-for-its-own-marked-inputs)

An exit with several explanations is one physical pair $(f,Q')$. A covered pair gets weight one only once under the fixed prospective nomination rule. For an uncovered pair, the greatest allowed weight among explanations is bounded by the sum of the two discounted bills. The factorial bill pools by physical endpoint and depth. The list-size bill may overcount full paths. Conditional expected total weight is at most
$$
 0.9948792+1/1024+(15/2)/4096=0.9976868171875<0.998 .
$$
One can condition separately on each reached exit's own finite prefix before continuing. This avoids assuming independence between overlapping candidate passages. Through $p$ returns the expected weighted sum is at most $0.998^p$. For every $a<-\log(0.998)$ the chance that even one such path has charge below $ap$ is at most $(e^a\,0.998)^p$. Summing and taking countably many $a$ proves the common lower limit for paths selected in hindsight. At three links with all $s_f\le6$ the cost is at most $\log4096+3\log18$, which gives lower limiting fraction above $10^{-4}$ in the stated example.

The conclusions require a new actual loss between recorded returns and the next causal link inside the entered six's family. Recording a still-intact six repeatedly while one source waits would not meet these hypotheses. Prospective delayed nominations retain the same rule across the covered count. The result permits an infinite succession with sufficiently costly uncovered passages and does not decide whether one occurs.
