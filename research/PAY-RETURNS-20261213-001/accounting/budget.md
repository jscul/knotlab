# What every other return must cost

**Theorem.** Draw a uniform eligible first name and a uniform legal partner. Start at any [released independent mixed-even six](universal.md) with one live incoming comparison outside. Follow any succession of actual losses from it. Record any later releases of this kind on the line, each after at least one more causal link. The next link must be in the new six's family and need the latest loss. There are no restrictions on the physical waits, on events between the losses or on how the line or those releases are selected afterwards.

For each passage charge zero if covered by the [decreasing return bound](continuing.md). For this count require any prospective nomination to be made at the first independent release of the six nominated. The contraction alone also permits later nominations. On any other passage with $d\ge1$ actual links, charge the **smaller** of
$$
  \log 1024+d\log(2C)+\log(d!)
   \qquad\text{and}\qquad
  \log4096+d\log3+\sum_{f}\log s_f .
$$
Here $C\ge1$ is a finite absolute constant, $f$ ranges over these $d$ new losses and $s_f$ is the larger of the two input-list sizes in a fixed decomposition chosen **before** each draw. Use a single rule for the decompositions, for example one minimizing the largest list, breaking ties in physical order. All logarithms are natural. These charges measure how far the line goes outside the bound. They never change a birth or its probability.

Almost surely, on **every** such infinite succession of releases, the lower limit of total charge divided by the number of passages is at least $-\log(0.998)>0$.

* If the uncovered passages have bounded numbers of links, they must make up a positive fraction of the returns, even with unlimited preparation and waits.
* If they have zero density, their cumulative $d\log(1+d)$ must still grow at least linearly in the total number of passages. The second charge gives the same test using the actual input-list sizes.
* For example if the exceptions have at most three links each and all their input lists have size at most six, their lower limiting fraction exceeds one in ten thousand.

## Which entrances have to be counted

For an actual reached loss $f$, use its own [marks](depth.md#which-payments-could-matter). Follow the family of the original six, across every division. When an intact supplier first becomes an independent mixed-even six, retain the entrance for $f$ if the receipt of $f$ is outside and still effective, and at least one of the six names is marked for $f$. Include a release on the draw paying $f$ itself. A six already independent **before** $f$ cannot transmit its effect. It would either be spent inside or unrelated to its payment. An unmarked separate part can never receive a mark later. Thus every specified return with an actual next link is included. Count at the release, without selecting for future success.

Each distinct such supplier for the same $f$ uses a distinct physical mark. It can be counted at most once, since separations persist and a used supplier cannot regain its original names. A mark is created initially at $f$ or on a later payment of two marks. This avoids charging once per waiting cut, or once per possible watch. One supplier supporting several actual earlier comparisons can be charged separately for an upper bound on existence. All observation rules below are adapted to the physical history, so we can condition again at the new entrance.

## Price using the sizes read at the actual payments

For one effective source starting with $y$ marks, let $a$ be its current mark count, set to zero on ending. Write $m$ for local family size. Its mean drift is at most $-4a/m$ per service, including the draw on which it ends. Therefore the expected sum of $a/m$ over all future services is at most $y/4$. Two-mark draws issue at most six marks at rate at most $a/m$. Hence expected total marks ever issued to this source, including the initial ones, are at most $(5/2)y$.

Weight each later link by $1/s_f$. The [two endpoint calculation](../review/weighted.md#each-new-source-pays-for-its-own-marked-inputs) bounds conditional initial child mass with this weight by $6a/m$ per service. Thus one source issues at most $3y/2$ weighted initial child marks in expectation. This calculation permits counting each full causal path separately. At the start the incoming comparison is outside. There are at most $3/2$ expected services before its effective end by the [independent exterior bound](universal.md#two-deadlines). Count every loss in that interval as eligible for the first link. Its initial mass divided by $s_f$ averages at most three per service, using just the uniform first name and all partners. This first count costs at most $9/2$.

Consequently the expected sum of $3^{-d}/\prod_f s_f$ over all possible next entrances and their paths is at most
$$
     (5/2)\sum_{d\ge1}3^{-d}(9/2)(3/2)^{d-1}=15/2.
$$
The initial-price bound uses no independence between the next cause and the work of the other comparisons. In the second and subsequent steps a comparison with no marks left can have no direct target. A terminal target counted at the last effective draw of its predecessor gets its own full allowance.

## Price independent of the sizes

At depth $d$ pool equal physical payments. The expected number of resulting entrances with their last causes is at most $C^d d!$ uniformly in the original history. Work in services of the entire original six's family, $m_t=6+4t$. The outside comparison can be dominated by the independent rate-eight stop, retaining all interior losses up to it as first targets. After a first target, outside work cannot change the actual probabilities of local service choices, and its omission test factors across the original actual division.

On a block of local indices $n\le t<2n$ use the [uniform estimate for a starting part](../first/menus.md#an-arbitrary-observed-starting-part) through $2n+1$, stopping at failure of a width bound $D=C_0\log(n+2)$. Failure probability is at most $C_1 n^{-5}$. For this estimate one can mark with a width-minimizing decomposition regardless of the decomposition used in the preceding weighted proof. Every productive release passes the mark test for either choice. To take the two estimates together, use their intersection.

Apply the [depth recursion](depth.md#keeping-the-accounts-together) with an initial virtual term
$$
 x_0(t)=m_t\Pr(K\ge t)=m_t\,15/[(2t+3)(2t+5)] .
$$
It satisfies $(m_t-4)x_0(t)=O(1)$ uniformly. At service $t+1$, initial mass at depth one costs at most $16D x_0(t)/m_t$ by the same endpoint count and independent stop. For later levels the original recursion holds. Equivalently write $b_i(t)=(m_t-4)x_i(t)$. For $i\ge1$,
$$
 b_i(t+1)\le b_i(t)+16D b_{i-1}(t)/(m_t-4).
$$
The constant majorant for $b_0$ avoids any small-size issue at six. Higher levels start at zero.

Expected new marks **issued**, including those no longer live at the next cut, at depth $d$ on that service cost at most
$$
             (16D x_{d-1}(t)+6x_d(t))/m_t .
$$
The first term counts new records and the second adds fresh letters on double touches of old records. Iterating the scaled recursion with strictly increasing service indices and summing in the block bounds the mean new marks there by
$$
 \frac{C_2^d}{n}
 \left(\frac{(\log(n+2))^{2d-1}}{(d-1)!}
       +\frac{(\log(n+2))^{2d}}{d!}\right)+O(n^{-3}).
$$
The error restores histories lost at failure. There are at most $2n+1$ causes in the local prefix and $O(n)$ distinct physical letters ever available per cause. This correction would fail for paths counted with multiplicity. Service one has no loss. Sum over $n=2^j$ using $\sum_{j\ge0}2^{-j}(j+2)^l\le C_3^{l+1}l!$ (compare each term with the integral on $[j,j+1]$ of $2^{1-x}(x+2)^l$). Since $\binom{2d}d\le4^d$, the result is at most $C^d d!$ after increasing $C$. This prices every supplier at the creation of its mark, even if separation occurs much later.

## One comparison per actual return

All weights in this proof are determined at the first release. A rule choosing among several already separate sixes using later events cannot retroactively make that first release free of charge. Use weight one for covered destinations, counted once per ending payment and fresh six regardless of descriptions. For other destinations retain the greatest exponential of minus the displayed charge over available explanations. The offers and the comparison rules up to this release suffice for those weights. They do not consult future success. For an upper bound one can add both discounted counts over **all** destinations, pooling by depth for the first count and summing paths for the second. This still applies if an uncovered path can be replaced by a covered one at the same endpoint. All later comparisons from that physical loss are identical whichever proof of ancestry got there.

At each entrance the conditional expected total weight over exits is bounded by
$$
    0.9948792+\frac1{1024}\sum_{d\ge1}2^{-d}+\frac{15/2}{4096}<0.998.
$$
Restart at each actual release. By conditioning individually there, the expected sum of products over $j$ successive passages is at most $0.998^j$. First truncate at finite global cuts and then increase the cuts. For any $a<-\log(0.998)$ the chance of any $j$-passage path of charge below $aj$ is at most $(0.998e^a)^j$. Sum over $j$ and increase $a$ to the stated threshold. This excludes all late violations on one event of probability one, even if the line is chosen afterwards.

**What remains.** The test cannot force the next visit below a bounded size to be a fresh six. Even when every visit is of the right kind, the charge requirement permits sufficiently frequent unpriced preparations, or infrequent ones with growing numbers of links. The two estimates put no cutoff on physical waits and include every intervening birth. [Independent review](../first/budget_review.md)
