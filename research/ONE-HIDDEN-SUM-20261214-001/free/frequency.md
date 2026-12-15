# A positive frequency or no surviving line anywhere

A **local future test** at a birth reads the whole prepayment type in its acting part, the pair paid and the ranked future of that entire family. Use one matching under renaming. For example, count the largest number of successive actual losses reached from **this very payment**, using zero when it causes no loss. Each link makes its own single change. The test can depend on the entire infinite tape, provided the resulting event is measurable. Intervening services in unrelated families can be retained. They cannot affect these comparisons. Telling how long the same work takes in global ranks is a different test.

For a yes/no test write \(g(x)\) for its chance given the part x of the first name. Average uniformly over all local pairs, and over all later family orders with the given drawing. Use the [limiting part law](limit.md). Then almost surely
\[
 {1\over n}\#\{i\le n:\text{test yes at actual payment }i\}
 \longrightarrow \sum_x\pi(x)g(x).
\]
The test at i may need future births beyond n to settle its answer. The formula is for the answers on one entire history. It does not give an online method.

## Counting even when the futures overlap

In an independent family started at x with size v, the mean number of passing births in the next t units of auxiliary time is
\[
          v\int_0^t e^{4b}(P_b g)(x)\,db .
\]
Indeed each part y at time b fires at rate \(|y|\). Conditional on that firing and the past, its pair is uniform and its entire remaining family has the usual law. The fact that counts can be dependent after this averaging is immaterial. Equivalently condition successively at each ranked birth and integrate its waiting time. Summation is legitimate because the total expected number of births in a bounded interval is finite.

Given the state at \(u=t/2\), count the passing births in \((u,t]\). Counts in different then-existing families are independent even if the pass test uses their futures forever. Each count is at most the family's total births **during the interval**. Thus their sum, normalized by \(e^{-4t}\), has the same summable variance bound on a fixed time grid as in the [part proof](limit.md#from-a-mean-to-one-unrestricted-history). By uniform convergence of \(P_b g\), the normalized conditional mean tends to \(W\pi(g)/4\). Indeed \(e^{-4a}\int_0^a e^{4b}P_b g\,db\to\pi(g)/4\) uniformly, and \(e^{-4u} Z_u\to W\). Earlier births give at most \(O_\omega(e^{4u})\) additional answers. Divide by the total births, asymptotic to \(W e^{4t}/4\). The cumulative count is increasing. Squeezing between grid points of mesh a costs factors at most \(e^{4a}\) in the limit. Intersect over reciprocal integer meshes and let a decrease to zero. This proves the statement at all actual ranks and hence also in every fixed positive proportional window of ranks.

For any countable set of outcomes, the empirical law converges almost surely in total variation by the same finite-truncation argument as for the parts. In particular this applies jointly to the full type, the paid pair up to the same renaming and the largest number of losses connected in succession from the birth, allowing infinity.

## Consequence for survival

Each actual loss has finitely many direct successors almost surely. Every legal substitute spends at least one extra original input, whose actual use occurs in finite time, and there are finitely many substitutes. Thus arbitrarily long successions from the same loss give an infinite one: of finitely many children, choose one with unbounded remaining length, and repeat. Infinite survival is measurable by taking an intersection of the countable unions of finite prefix events.

Write \(p_d\) for the limiting proportion reaching length at least d. Write \(p_\infty\) for that of actual starts with an infinite continuation. Then
\[
                    p_d\downarrow p_\infty .
\]
The same holds even when the threshold \(d=d(n)\) tends to infinity as n increases, in the sense that the proportion of the first n starts reaching that threshold in their **complete** futures tends to \(p_\infty\). This follows directly from total variation on the countable extended set of lengths. It does not apply when observations of those futures are truncated at n.

There is a dichotomy. If **any** fixed reachable starting loss has positive survival probability, almost surely a positive fraction of all births start infinite successions. Each full type and paid pair reachable after the seed's first payment has positive mass by [the support argument](limit.md#a-common-contribution-from-every-part). The seed's first payment loses no old meeting. Starting a new comparison at the given source uses only the current whole part, the actual pair and their future. There is no condition on the way that source was reached. Conversely if the limiting fraction is zero, every fixed beginning has survival probability zero, so almost surely none survives, by countability.

The same test restricted to a single full type and pair measures that type's own chance, multiplied by its positive frequency. Positive survival for **some** type would not imply positive survival for every type. At present each finite \(p_d\) is strictly positive by [the earlier succession proof](../../WHICH-SEPARATION-20261214-001/continued/consecutive.md). Their infimum is unknown. As a test of the gap, insist on a particular repeated rule of return through the old pair at J. The condition still holds at every finite depth with positive proportion but its infinite proportion is zero by the bound \((24/455)^d\) per repeated d steps. The existence of the limiting frequency alone does not decide between the two cases.
