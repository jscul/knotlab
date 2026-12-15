# A logarithmic number of retained parts suffices whenever a finite copy test succeeds

**Standard statement.** Fix a reachable loss \(h\) and its finite history. Under uniform eligible first name followed by uniform legal partner, the following are equivalent.

1. With positive probability the actual history contains an infinite causal line from \(h\).
2. Some rule using the past and independent randomness has positive probability of retaining an infinite such line, and keeps at most \(C\log(j+2)\) whole parts at every point of its \(j\)-th round. Each round after entry has the same fixed auxiliary duration \(T>0\). The bound includes daughters still being used to prepare a transfer.

Each link has its own single legal rival, tested at the target on the same intervening payments, issue slots and watched pair. Earlier links are recorded when established. The observer sees the past, can forget parts and can acquire children only from a currently retained part. The constants and rule may depend on the finite source history. Statement 2 immediately implies 1. Both statements assert positive probability. This leaves the sign for any particular source open. [Observation rules](../plan/width.md)

**Nearest known result.** The finite positive test gives a reachable full loss type \(X\) and a family rank \(r>0\) with mean \(m=m_X(r)>1\) under statement 1. That test already counts unused copies in disjoint families. A prior growth proof uses their discounted time awaiting service to obtain a common-time mean above one. Here we keep one fixed generation in that integral, bound *all* preparatory work in each whole family, and enforce the simultaneous part allowance while the free process continues. [Finite positive test](../../RESTARTING-SIXES-20261214-001/positive/proof.md) · [Growth from a finite certificate](../../OLDER-CAUSES-20261215-001/survival/proof.md#rate-of-a-finite-certificate)

## One trial at a common time

Write \(v\) for the total size of *all* parts immediately after a fresh \(X\) paid. Start with this payment as sole source. After the next \(r\) services in that entire family, register every distinct reached later \(X\) whose entire postpayment family remains unused. There are \(Z\le r\) registrations. They are disjoint because a payment inside an earlier copy would have served that copy. With rate-one clocks on first names, the time \(\sigma_r\) to registration is a sum of independent exponentials of rates \(v,v+4,\ldots,v+4(r-1)\). The ranked choices, hence \(Z\), are independent of \(\sigma_r\). Choose \(\beta>0\) small enough that
\[
   \mu=E[Z e^{-\beta\sigma_r}]
       =m\prod_{i=0}^{r-1}\frac{v+4i}{v+4i+\beta}>1.
\]

Repeat the rank test inside each registered whole family. Start its clock at registration, even if its payment occurred earlier. At each such cut the whole copy is untouched, so all its clocks have their fresh law. Work in disjoint copies is independent. Within one trial all sibling work remains available for the comparisons needed to reach its outputs. On restarting from an output, its own legal rivals act in its prepayment part and its actual exterior factors separately. These facts allow fresh trials independently of the earlier explanation reaching the copy.

In this auxiliary construction let \(D_g(t)\) count generation-\(g\) registrations already made and still waiting for their first service at elapsed time \(t\). There are at most \(r^g\) registrations in this generation. The expected sum of their registration-time discounts is \(\mu^g\), by conditioning each trial on its own start and adding over its strict children. For a registration at time \(a\) the unused interval contributes \(e^{-\beta a}/(v+\beta)\) in conditional expected discounted time. All these intervals count, including intervals overlapping in time in disjoint families. Consequently
\[
  \int_0^\infty e^{-\beta t}E D_g(t)\,dt
     =\frac{\mu^g}{v+\beta}.
\]
Take one finite \(g\) for which this exceeds \(1/\beta\). There must be a deterministic \(T>0\) with \(E D_g(T)>1\). This is a simultaneous mean at a time fixed before observing the trial.

Let \(J(T)\) count **all** services by \(T\) inside the original trial family, including those which never contribute to a link. The rates \(v+4i\) give nonexplosion, and \(D_g(T)\le r^g\). Hence some finite \(L\) gives
\[
       Y=D_g(T)\,{\bf1}_{\{J(T)\le L\}},\qquad E Y>1 .
\]
Implement the trial by keeping all parts of this starting family through \(T\), dropping the entire trial if service \(L+1\) occurs first. On a successful trial retain the whole unused families of the counted copies and drop the other parts. Before discarding, even at the service which exceeds the cap, \(Q=v+4(L+1)\) bounds the number of names and therefore the number of simultaneous parts in that trial. Different trials share the same endpoint \(T\) relative to their round start. Their counts \(Y\) are conditionally independent with this same law at the round boundary. Every paid draw, including those in discarded parts, still occurs under the original growth law.

## Filling the allowed places

Choose \(1<a<EY\). Bounded \(Y\) gives some \(\theta>0\) with \(E e^{-\theta(Y-a)}=e^{-c}<1\), by the derivative at zero. For \(k\) fresh trials, the probability that their total falls below \(ak\) is at most \(e^{-ck}\). Set \(b_j=\lceil A\log(j+j_0)\rceil\) with \(cA>1\). Choose \(j_0\) large enough that \(b_{j+1}\le a b_j\) and \(\sum_{j\ge0}e^{-c b_j}<1/2\).

From one fresh copy first fill \(b_0\) places with a finite number of rounds, using cap \(b_0\). The event that every trial in these rounds yields at least two copies has positive probability since \(EY>1\). Truncate excess copies by a fixed ordering of the observed births. Starting with \(b_j\) copies, run independent whole-family trials, then keep up to \(b_{j+1}\) fresh copies. Conditional on having filled all rounds through \(j\), the chance of the first shortfall is at most \(e^{-c b_j}\). The sum bound gives probability at least \(1/2\) of filling every subsequent round. The observer uses at most \(Q b_j\) parts during a round. By round \(j\), a surviving rule has made between \(j\) and \(O(j\log(j+2))\) attempts, so either count gives the same logarithmic order. For entry from \(h\), retain the whole family along one specified finite prefix reaching a fresh \(X\). Stop at the first mismatch. This positive-probability entry and the filling rounds cost only fixed initial allowances.

On this success event the accepted copies form a finitely branching tree with nonempty generations at every round. Recursively taking a child with arbitrarily deep descendants gives an infinite chain of accepted copies. Each step expands into a finite nonempty sequence of genuine losses passed through the parts actually kept during that round. Each link keeps its original rival and intervening physical draws. The retrospective choice of this chain uses the definition of success. The observer's retention decisions use only the available history.

## Rank implementation and the lower bound for these trials

The clock is independent observer randomization. At global rank \(n\) with \(N\) names, generate an exponential gap of rate \(N\) independently of the actual ranked draws. Apply any intervening round boundaries before reading the next paid pair. This produces exactly the joint law of unit first-name clocks and their ranked choices. A round can expire with zero births. The physical ranked growth keeps its original distribution. Averaging over this private clock tape also gives existence of a fixed tape for which the rank-based retention rule has positive success.

There is also a deterministic \(O(1+\log(2+\log(n+2)))\) part allowance at global rank \(n\) attaining positive success. The elapsed time to rank \(n\) is \(\tfrac14\log n+O_\omega(1)\) almost surely, by summing the independent gaps of means \(1/(N_0+4i)\) and summable variances. This holds also at the next rank, so it bounds all intervening round indices. The actual width of the successful rule is thus bounded at all ranks by a deterministic multiple of \(\log(2+\log(n+2))\) plus an almost surely finite additive constant. Some deterministic bound on this constant keeps a positive-probability subset of its successes. Drop everything at the first prospective violation of that deterministic allowance to implement it on every run.

For the synchronized protocol under the independent clocks, \(p_0=\Pr(Y=0)\ge e^{-vT}>0\), since an unserved parent produced no strict new copy. A round starting with at most \(u_j\) trial families has conditional probability at least \(p_0^{u_j}\) of losing them all. Thus \(\sum_j p_0^{u_j}=\infty\) forces extinction, by iterating conditional survival bounds. In particular \(u_j\le\log(j+2)/(vT)\) eventually suffices, and so does every \(u_j=o(\log(j+2))\). A cap in parts also bounds the number of disjoint starting trial families. This lower bound requires replacement by strict fresh outputs at every round. A policy carrying idle parents into further trials, or using different return times and types, requires a separate argument.
