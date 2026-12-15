# What stock does one actual payer see?

Use the physical eight-name preparations and the first-name weighting of the [maximum theorem](proof.md). At every deterministic birth rank from the seed, the chance that the next payment sees at least \(r\ge1\) such preparations in its whole part is at most

\[
                         a_r=\frac{2^{1-r}}{r!}.
\]

The expected stock there is at most one. In the limiting distribution, including when the next payment must separate old survivors, the logarithm of the tail probability is \(-r\log r+O(r)\). The optimum along a realized history and the odds for one prospective draw answer different questions.

## Weight the subsets by their paying parts

At a cut of size \(N\) put \(L_r=\sum_C |C|\binom{K_C}{r}\), including \(L_0=N\). For an existing \(r\)-subset in a size-\(c\) part, a service retaining it adds at most four to its weight. A service killing it loses its entire previous weight. Its rate contribution to the expected increment is at most

\[
                   4c-(c+4)8r\ \le\ (4-8r)c .
\]

This includes every way of dividing the part. Each newly created subset has weight at most \(c+4\). Its formation rate, before multiplication by \(\binom{K_C}{r-1}\), is at most four with \(c\ge4\) for \(r=1\). For \(r\ge2\) both a waiting guard and a disjoint eligible four must be present, so \(c\ge12\) and the rate is at most three. Thus the two weighted creation rates are at most \(8c\) and \(4c\), respectively. These counts let every new subset take the full upper weight even on a division.

Dividing all rates by \(N\) gives

\[
 N\mathbb E_j\Delta L_r\le (4-8r)L_r+d_rL_{r-1},
 \qquad d_1=8,\qquad d_{r\ge2}=4 .
\]

Set \(a_0=1,\ a_r=d_r a_{r-1}/(8r)\). Simultaneous rank induction yields \(\mathbb E L_r(j)\le N a_r\). When \(N+4\ge8r\), the coefficient of \(L_r(j)\) in the next-rank upper bound is nonnegative, and the right side evaluates to \((N+4)a_r\) after inserting the induction bounds. When \(N+4<8r\), the requested next-rank stock is impossible. Since the first payer chooses each part with probability \(c/N\), \(L_r/N\) is exactly the conditional binomial moment of the stock it sees. The case \(r=1\) gives the stated mean, and every stock of \(r\) or more contributes at least one to this moment.

For the registered release, each pre-existing guard can account for at most one first touch releasing its untouched \(U\). Conditional at that release, the chance of the specified three local payments in the independent even \(U\) is \((6/45)(36/91)=24/455\). After the first original double all ten pay together, with six pairs from the remaining original four. After that second original double all fourteen pay together, with 36 crosses between the two fresh sixes. Thus a prospective source payment at any fixed global rank has expected count at most \(24/455\) of these later third payments from guards already in its paying part. This even allows every such release and ignores additional causal and turnover requirements. Condition at each actual first release of a waiting guard and add the bounds. A source conditioned on a specified history can have a much larger count.

## The stationary lower bound, including a genuine source

For clarity about physical provenance, decorate each reachable whole relation with its currently issued groups of size at least three that have been used only singly, and its currently intact co-resident \(R,U\) preparations. Keep both decorations when one list has both roles. Discard a group below size three or on its first double. A group of size at least three stays in one part because the missing relation has the form \(M(G)B(p(G),z)\), and interchanging two opposite slots in \(G\) preserves mixing and parity. The form persists through payments outside it. A single on it forces its remainder to mix through the two backward orientations, leaving dependence on the remainder only by parity. This includes a size-three last roster, which is dropped after its next use. A newly issued six has the initial form. Individual \(R,U\) suffixes separated into different whole parts after formation no longer qualify.

The decorations update using only the present decorated part and its own pair. All states up to renaming form a countable set. In an independent, untouched, genuinely issued mixed even six the only decoration is its own full six. Consequently the uniform [expected number of ready sixes at a fixed time](../../WHICH-SEPARATION-20261214-001/free/supply.md#counting-without-independence-between-attempts) supplies the same common state for **all** decorated initial types. The normalized semigroup

\[
 P_t f(x)=\frac{e^{-4t}}{|x|}\,\mathbb E_x\sum_C |C|f(C)
\]

therefore has a common positive mass at that state after one fixed time. Subtract this mass to get a strict uniform contraction in total variation. Independent families from an observed cut, their square-size bound, and the probability that a present size-\(c\) part receives no service over a short time all stay the same with passive decorations. The [conditional variance and mesh proof](../../ONE-HIDDEN-SUM-20261214-001/free/limit.md#from-a-mean-to-one-unrestricted-history) thus gives almost sure convergence of the decorated size-biased empirical distribution at every rank to a deterministic stationary law \(\pi\).

Let \(g_r(x)\) be the chance of a payment separating any old survivors within \(x\), multiplied by the indicator that \(x\) has at least \(r\) intact guards. This is a bounded function of the decorated whole type. Its limiting next-draw probability is \(\pi g_r\), and its empirical frequency has the same limit by the bounded martingale difference estimate for the realized next draws. The upper bound above gives \(\pi g_r\le a_r\). For the lower bound start with the canonical ready six, which has positive stationary mass. Complete the [construction up to its reserved source](proof.md#a-stock-of-r-at-a-genuine-loss) in the first half of a unit of auxiliary time, then leave the family idle until the unit ends. Its probability is at least \(\exp[-r\log r-O_A(r)]\). The stopping part has size \(c=O_A(r)\) and its specified source is a loss, giving \(c\,g_r(x)\ge2/(c-1)\). Insert just this contribution in \(\pi g_r=\pi P_1g_r\), including the normalization \(e^{-4}/6\) at the starting six. The result is \(\pi g_r\ge\exp[-r\log r-O_A(r)]\). The lower event can also require \(A r\) unused ordinary spare sixes.

Since \(\pi g_0>0\), imposing a loss on the next draw changes the limiting log probability only by a constant. The stationary statement takes rank to infinity first at each fixed \(r\). The single-birth upper bound holds at every rank. Inspecting a stopping cut because it already has many preparations changes the question and can give much larger conditional probabilities.
