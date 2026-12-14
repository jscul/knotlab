# Ever larger intervening losses cannot be the only escape

**Theorem.** Use the fixed loss at birth 35, [the stated drawing](../instrument.md) and literal causal links. Let $K$ be a finite class with a strict [joint price](proof.md), omitting sterile types. For some finite $M$ above its largest width and some $\delta>0$, almost surely the following holds simultaneously for all endless causal lines from this start.

1. Infinitely many losses on the line act on at most $M$ names.
2. Of the first $j$ such losses, at least $\delta j$ are outside $K$ for all sufficiently large $j$.

An escape cannot consist solely of the priced types interrupted by losses acting in larger and larger parts. The fraction concerns **visits to bounded widths along a causal line**. It says nothing about the fraction of all services, elapsed time, or even all losses on the line. Neither constant is numerical here.

Further, survival with positive probability is equivalent to a [fixed-rank certificate](../../CARRY-CAUSES-20261213-001/accumulation/finite.md) for some reachable type **outside $K$ of width at most $M$**. This bounds the set of types in principle. It supplies no practicable enumeration of that set or bound on the service rank of a successful test.

## Pay a bounded endpoint only once

From a source at an observed birth count as a next endpoint any later reached loss of width at most $M$ having a path whose strictly intermediate issuers all have width above $M$. Width is the size of the whole acting part just before payment. Many such paths to one endpoint count once from this parent. Existence is determined by the endpoint's birth. Omit sterile endpoints for continuing lines. Each step still uses a single physical omission.

By the [integrable excursion estimate, items 1–3](../../CARRY-CAUSES-20261213-001/accumulation/finite.md#a-finite-set-of-sizes-that-every-surviving-line-has-to-use) and its [uniformity check](../../CARRY-CAUSES-20261213-001/turnover/large.md), we can take a finite threshold $M_0$ beyond $K$. The estimate applies also at each larger finite threshold. In the earlier small-visit intervals pass on only issuers above the increased threshold and permit endpoints of every bounded kind. The mean number of distinct next endpoints is finite from each bounded start. Descendants reached solely through larger losses also have finite mean total from any fixed start.

Fix $h\in K$ fresh. The count of $K$ endpoints through **one or more** issuers above $M$ is dominated by the integrable count of next bounded endpoints at $M_0$. Almost surely the latter list is finite. Each of its births has only finitely many preceding widths. Eventually none can have such an indirect witness. By dominated convergence the extra expected $K$ price tends to zero. The direct $K$ price is already at most $\rho p(h)$ for $\rho<1$. There are only finitely many marked relations in $K$. Choose a single $M$ and $\rho<r_0<1$ so the entire next-$K$ price, allowing these intervening issuers, is at most $r_0p(h)$ for every $h\in K$.

## How many exceptions an endless line would need

Write $U$ for the other nonsterile reachable types through $M$. If $U$ is empty, iteration already proves extinction. Otherwise give each member of $U$ the same small price $\eta>0$. The expected number of next bounded endpoints is uniformly finite over the finite list of starting types. Choose $\eta$ small enough that from every $K$ start the next total price is at most $rp(h)$ with $r_0<r<1$. Then choose $0<\theta<1$ so small that from a start in $U$ the same holds after multiplying the next total price by $\theta$. These discounts measure the path after the fact. They never affect a draw.

Follow the sequence of bounded endpoints, counting each choice once per parent. At every observed new endpoint the same comparison law starts afresh for its future. Possible overlap with older still-active comparisons causes no conditioning on the future. Sum by finite arrival times, and then take increasing limits. At length $j$ the expected sum of terminal prices multiplied by $\theta$ for every departure from $U$ is at most $r^jp(h)$. Multiple explanations across different parents can enlarge this upper sum. If some such sequence has at most $\delta j$ departures from $U$, its contribution is at least $p_{\min}\theta^{\delta j}$ where the smallest price on the bounded list is positive. Thus its existence has probability at most
$$
                  \frac{p(h)}{p_{\min}}(r\theta^{-\delta})^j .
$$
Choose $0<\delta<\log r/\log\theta$. The sum is finite. Almost surely only finitely many lengths violate the required proportion. Infinite paths with a last bounded visit were already excluded by the finite-mean larger-only estimate. A zero-price loss with no successors cannot lie on an infinite path.

## Which types could certify survival?

Suppose a reachable type $X$ has a successful fixed-rank test. With positive probability it generates a nested infinite sequence of fresh $X$ copies by the [unused-family proof](../../CARRY-CAUSES-20261213-001/accumulation/finite.md#one-type-one-finite-number-of-services). Join each to the next by an actual causal path on that tape. The finite history reaching $X$ from 35 has positive probability, and the tests of its future use $X$ alone. Unless $X$ itself is in $U$, somewhere between two copies lies a type $Y$ in $U$. The finite portions supply a genuine route in **both** directions.

At a fresh $Y$, require a fixed route back to an unused $X$ in one unit of auxiliary time. Conversely from a fresh $X$ require the other route to an unused $Y$ in one unit. Each event has positive probability, including the final wait, because only fixed finite families are prescribed. At any middle time apply the last conversion to each distinct unused copy then present. Their families are disjoint. By linearity, the expected number of unused $Y$ copies at age $t+2$ is at least a positive constant times the corresponding $X$ mean at age $t$. Interchanging the roles gives the reverse comparison. Thus both types have the same positive exponential rate by the [rank and time criterion](../../CARRY-CAUSES-20261213-001/active/rate.md). In particular $Y$ must pass some finite-rank test. The converse follows directly from the survival criterion. This reduces the **location** of every possible positive rate without deciding its sign.
