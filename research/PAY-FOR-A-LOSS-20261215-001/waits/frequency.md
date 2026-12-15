# If expensive links are sparse, their targets must supply increasing stock

Use the actual-descent cost \(L\) of [the one-part observation](descent.md). Call a link expensive when \(L>1/40\). Write \(s(f)\) for the actual size just before its target pays. From any fixed loss, the following bound with \(a=19,b=6/5\) holds almost surely on **all** its finite causal paths.
\[
        d/20\ \le\ O_\omega(1)
                +\sum_{\substack{(g,f)\in\pi\\ L(g,f)>1/40}}
                    [a+b\,s(f)] .                                      \tag{1}
\]
In particular, if every expensive link lands at size at most \(K\), such links occupy a positive lower fraction \(1/[20(a+bK)]\) on any infinite line. The other losses may act at unbounded sizes. The expensive links may wait arbitrarily long, take arbitrarily many draws in sisters and **start** at arbitrarily large sizes. If only \(o(d)\) links are expensive, their average landing size along the prefix must grow at least on the order of \(d/\#\{\text{expensive links}\}\). A few exceptionally long waits all ending at small parts cannot finance an arbitrarily long line of short links. This changes the earlier [expense in an entire family](../../PRICE-THE-PARTS-20261215-001/arrivals/excess.md) into a requirement on the frequency or the physical size of new starts.

## Start a sequence of short links at an arbitrary observed loss

At a fixed loss of size \(s\), condition on the whole prefix. Write \(u=1/40,\ \theta=1/20\). Give every admitted payment a **deterministic** allowance \(u\) on the auxiliary size-proportional descent. In [equation (2)](descent.md) take \(z_A=3,z_D=4,\ k_A=27,k_B=39,\ m_i=e^{k_i u}\). The same product proof gives
\[
 \Pr(N\ge n)\le C_s e^{-\gamma n},\quad
 C_s=e^{39u}4^{s/2-1},\quad
 \gamma=\min(\log3-27u,\log4-39u)>.41.
\]
Here \(N\) counts all new admissions on the auxiliary descent. With no random budgets the same budget multiplier is identically one. In particular \(\gamma-12u-\theta>.06\).

On the **unrestricted original history**, include every payment \(g\) that can be reached from this start by short links alone, as well as the start. At \(g\), let \(j(g)\) be the maximum number of links in such a path to \(g\). Its membership, maximum length and a realizing path can all be decided through the physical prefix at \(g\). Use a fixed tie order. They do not require seeing a single later draw. For an endpoint with \(j(g)=j\ge1\), the conditional probability that the auxiliary descent follows its realizing path is at least \(2e^{-4uj}/(s+4)\) by [equation (3)](descent.md). The size of the endpoint on that same path satisfies
\[
                  s(g)\le(s+4)e^{4uj}.
\]
This upper bound also follows by telescoping \(c_{\rm next}\le c+4\). It holds on the original history. Conditional on following the path, all its payments are admitted. Sum over physical endpoints of the same \(j\) on a finite prefix and then remove the prefix cutoff. On the auxiliary descent at most \(N\,{\bf1}_{N\ge j}\) such endpoints could have been followed. Hence for \(n_j\), the number of distinct original endpoints of maximum length \(j\),
\[
 \mathbb E n_j\le\frac{s+4}{2}e^{4uj}\mathbb E[N{\bf1}_{N\ge j}]
 \le\frac{s+4}{2} C_s (j+c_\gamma)e^{-(\gamma-4u)j},
 \quad c_\gamma=(1-e^{-\gamma})^{-1}.
\]
This counts endpoints, never the exponentially many possible arrangements of short links among them.

Every fixed actual loss of size \(x\) has at most \(D(x)=120(x+4)(x-2)\) direct successors in conditional expectation, **over all ages and all legal rival payments together**. This uses the [single-source all-delay theorem](../../PRICE-THE-SIX-20261215-001/price/tail.md). Distinct continuations of different sources can be dependent. Because membership and \(j(g)\) are settled at \(g\), the theorem applies there conditionally, without conditioning on any future choice of a successful path. Combining the last two bounds gives
\[
 \mathbb E\sum_{g\ {\rm short\ reachable}}\!
       e^{\theta j(g)}[1+D(s(g))]\le M(s),\qquad
 M(s)=C(s+4)^3\,4^{s/2},
 \tag{2}
\]
where one may use \(C=10^6\). Indeed \(s(g)+4\le3(s+4)e^{4uj}\) and the series is bounded by a constant times \(\sum_{j\ge1}(j+c_\gamma)e^{-(\gamma-12u-\theta)j}\). To check the constant, use \(1+D(x)\le121(x+4)^2\), \(c_\gamma<4\), \(C_s<(3/4)4^{s/2}\), and \(1-e^{-0.06}>0.05\). The series without its prefactor is below \(400+4(20)=480\). Include \(g\) equal to the start with \(j=0\). Thus the conditional mean total weight of endings in this block of short links is at most \(M(s)\). The conditional mean total weight of **all** next expensive steps out of it is at most \(e^\theta M(s)\), assigning each prospective pair \((g,f)\) weight \(e^{\theta[j(g)+1]}\). This overcounts a shared \(f\) when useful for this upper bound only.

## Join the estimates across unrestricted waits

Begin a new block at the actual target of each expensive link. In the sum for an expensive step from a block starting at size \(s\), divide its weight by \(2e^\theta M(s)\). The conditional total mean of all extensions is at most \(1/2\). In a final short block divide its endpoint weight by \(M(s)\). Its conditional total mean is at most one. To iterate formally, index candidate endpoints by increasing full physical ranks, use the full prefix at each candidate, and sum nonnegative terms. Every block ending may be used for the next conditional bound. No independence assumption about blocks or copies is made. Sum over every number of expensive steps. The expected sum of all final weights is at most \(\sum_{r\ge0}2^{-r}=2\).

For any actual finite path, the resulting sum includes its ordered expensive steps and an ending which accommodates each cheap subsequence at its maximum possible length. If its expensive targets have sizes \(s_1,\ldots,s_r\), its contribution bounds from below
\[
       \frac{e^{\theta d}}{M(s_0)\prod_{i=1}^r[2e^\theta M(s_i)]}.
\]
Its logarithm is therefore bounded above by a single almost surely finite random variable for **every** path, with initial size charged once. Since \(\log[2e^\theta M(s)]\le a+bs\) on all \(s\ge2\), using \(\log(s+4)\le\log6+(s-2)/6\), this proves (1) with the stated constants. It also gives an exponential upper tail on the additive random term after the fixed entry price. If a candidate never reaches a qualifying later loss it contributes only the block ending. Opening a new branch on survival alone would invalidate the conditional bound.

## What the size refers to

The bound distinguishes a large part **before** an expensive link from a large part **at its target**. The former has only a polynomial all-direct price. The exponential charge arises on starting the next block at the latter because previously paid preparations may finance many short links there. Indeed [the prepared comparison from the fixed loss at birth 35](../../PRICE-THE-PARTS-20261215-001/unequal/bank.md) gives an exponential-in-size lower bound on a positive per-link reward at reachable prepared starts, even charging the entire family. It rules out a polynomial uniform startup price for that reward. It does not show that expensive landings can repeatedly build these stocks with positive probability. A large part lost in a division before the target need not be charged as its startup size. The size-proportional observer already paid for that choice of daughter when counting endpoints.
