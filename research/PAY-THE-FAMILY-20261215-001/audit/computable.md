# Computing survival probability to prescribed additive accuracy

**Statement.** Given a finite reachable history ending in the specified loss \(h\), and rational \(\varepsilon>0\), a terminating algorithm gives rational \(l,u\) and finite \(k\) such that
\[
 l\le \Pr_h(S_{k,k})\le\Pr_h(S)\le u,\qquad u-l<\varepsilon .
\]
Here \(S\) is existence of an unrestricted infinite legal-change line from \(h\), and \(S_{k,k}\) imposes both caps in the [exact family test](../retire/proof.md) from \(h\) onward. Thus the same algorithm supplies a cap losing less than \(\varepsilon\) of the entire probability. All its finite calculations use integer tables and rational pair prices.

The complete reachable input relation in the part paying \(h\) and its marked pair also suffice as input. Every future comparison in this calculation starts with a replacement in that part or one of its descendants. The rest of the actual initial history was already separate before the first replacement. One may therefore use the ranked services of the whole \(h\)-family for every finite enumeration below. Its roster is its initial postpayment size plus four times that local rank; a particular unspent name there has the same \(2/N\) hazard with this roster as denominator.

## Effective lower estimates for the bounded systems

Fix \(B,R\), enumerate all records accessible from the supplied source, and form the finite list of their rational offspring laws. If the opening exceeds \(B\), the bounded answer is zero. Otherwise let \(T_i(s)=1-E_i\prod_j(1-s_j)^{N_j}\), where \(N_j\) is the number of distinct maximal child records of type \(j\), including multiplicity in different actual families. Write \(p_i\) for the survival probability of starting in record \(i\). Then \(T^n(\mathbf1)\) decreases to \(p\), since having a nonempty \(n\)-th generation is a decreasing test for a finitely branching tree.

The [finite inequality test](../retire/test.md) identifies every communicating class \(C\) with a rational \(z_i\ge1\) and \(M_{CC}z\ge z+\mathbf1\). For every such class extend \(z\) by zeros and repeatedly halve a positive rational \(t\) until \(w^C=tz\le\mathbf1\) and \(T(w^C)\ge w^C\). This terminates by the strict first-order gain on \(C\) and nonnegativity elsewhere. The coordinatewise maximum of these vectors, using zero if there are none, still satisfies \(T(w)\ge w\). Apply \(T\) another \(d\) times where \(d\) is the number of records. This spreads a positive lower estimate to every type that can reach a successful class. The finite test proves these are all positive types, including ones in an upstream critical class with a path into a different, successful class. The resulting rational vector \(w_*\le p\) has \(T(w_*)\ge w_*\) and \(w_{*,i}>0\) for every \(p_i>0\).

Here is why iteration from this single effective lower estimate converges all the way to \(p\). Every record has positive probability of extinction: through at most \(R(R+1)\) services, give each initially live flag its remaining turns in its own whole family, using successive doubles of a latest unused issue there. No new loss is made and every initial flag expires. One ray alone might leave a younger flag dormant in a sister, which is why the sweep treats every still-live flag. Equivalently a reachable type of survival probability one would always have a child of some probability-one type. Keeping that child and every part during each intervening bounded trial contradicts the [fixed-width observer theorem](../../KEEP-SEVERAL-20261215-001/width/roster.md). These checks rule out an immortal exceptional class in the accessible physical list.

For an initial state \(i\), let \(Z_{n,j}\) be the actual number of type \(j\) records in branching generation \(n\), and \(K_n=\sum_{j:p_j>0} Z_{n,j}\). Reveal just the offspring of earlier generations. Independence of the future *records* gives conditional survival probability
\[
             1-\prod_j(1-p_j)^{Z_{n,j}} .
\]
This is the branching generation filtration; it need not be the physical prefix through the last sibling retirement. The displayed probability tends to the indicator of survival, by conditional probability convergence. All \(1-p_j\) are strictly positive. Since there are finitely many types, on survival \(K_n\) must tend to infinity: a subsequence with \(K_n\le k_0\) would leave conditional extinction probability bounded below by \((\min_j(1-p_j))^{k_0}>0\). On extinction the whole population is eventually zero. Hence
\[
             1-\prod_j(1-w_{*,j})^{Z_{n,j}}
                 \ \longrightarrow\ {\bf1}_{\rm survival}
                 \quad\text{almost surely}.
\]
Its expectation is \(T_i^n(w_*)\), by conditioning through the finite independent generations. Bounded convergence proves \(T^n(w_*)\uparrow p\) simultaneously in every coordinate. Both bracketing iterates are rational, and their observed difference gives a stopping test for any rational requested error. This includes reducible systems, accessible critical classes and zero entries; iteration from a strict certificate for just one class could miss a different positive class.

## Effective upper estimate without imposing either cap

At each finite rank after \(h\), compute every loss reached so far with the unrestricted comparison on the actual finite history. For each such loss list the other names of its prepayment part besides the two actually spent. A genuine different pair spends at least one of these extra names on the rival. While that rival can still prove a future link, this particular extra must remain unspent on the actual common suffix. Let \(U_n\) be the probability that at **every** cut through rank \(n\) there was a reached loss with at least one listed extra still unspent. Include \(h\) from its birth. Testing this condition by enumerating the finite ranked histories gives a rational, decreasing \(U_n\); no positive-type oracle enters the finite reachability and replay checks. All actual work in all parts can be enumerated.

On an infinite line, at every cut take its last loss so far and a rival for the next link. Its extra is present. Conversely, each named extra that was actually available is spent eventually almost surely: at global roster size \(N\) its spending hazard is \(2/N\), and the roster grows by four per service. Every loss therefore has finite outgoing degree almost surely. If there are infinitely many reached losses from \(h\), finite branching gives an infinite line of them. Off \(S\) only finitely many losses are reached and their finite list of extras is eventually exhausted. These arguments give \(U_n\downarrow\Pr_h(S)\).

## One stopping rule for both bounds

By the [bounded-line result](../../MANY-VISITS-20261215-001/visits/bounded.md), almost surely every survival history contains a line with eventually bounded part sizes and eventually bounded whole-source-family gaps. Its own finite initial segment has finite maxima for both quantities, so
\[
                    \Pr_h(S)=\sup_{k\ge1}\Pr_h(S_{k,k}).
\]
At stage \(n\) compute the lower iterates above at depth \(n\) for \(1\le k\le n\). Keep the greatest value \(L_n\) and its witnessing \(k\). These rational values increase to \(\Pr_h(S)\), since each fixed \(k\) is approximated at arbitrarily large depths. Stop when \(U_n-L_n<\varepsilon\), and return \(L_n,U_n,k\). Finite convergence on both sides proves termination on every supplied reachable starting history, including one of zero survival probability. If supplied a finite list of starts, take the largest returned cap to obtain the same additive guarantee on all of them. All possible starts through any given finite birth rank can themselves be listed.

On the promise \(\Pr_h(S)>0\), stopping instead when \(L_n>0\) and \(U_n-L_n<\varepsilon L_n\) captures at least a \(1-\varepsilon\) fraction conditional on survival. An arbitrarily narrow bracket at zero still permits a small positive value. Exact detection of zero, a common numerical cutoff for all possible starting histories, and practical evaluation remain open.

## Preserving a prescribed family wait

Fix \(R\) and write \(S_R\) for survival with that wait at arbitrary part sizes. At each finite rank, test whether at every cut there was at least one reached flag still below its \(R\)-turn expiry, imposing the same wait when computing reachability. The next genuine link guarantees such a flag on survival. On extinction there are only finitely many reached flags by the bound of \(R\) on each flag's outdegree. Each flag expires at a finite global rank almost surely. This gives decreasing rational upper bounds for \(\Pr_h(S_R)\). The [return theorem](../retire/return.md) gives \(\Pr_h(S_R)=\sup_B\Pr_h(S_{B,R})\). Use the bounded rational lower iterations at those same \(R\) and increasing \(B\). Their observed gap from the upper bound returns \(B(h,R,\varepsilon)\) retaining all but \(\varepsilon\) of this probability and a rational bracket of width less than \(\varepsilon\). This computation requires neither a numerical small-visit threshold nor an effective error on the mean return matrix.

## Nearest prior evidence

The earlier finite-copy criterion gives exact rational witnesses for **strictly positive** probability. The fixed-width calculation enumerates a related finite-prefix upper test for individual observers. I found no explicit arbitrary-additive-error conclusion in those records. In fact the later simultaneous-fresh-copy theorem already implies an alternative lower approximation for the unrestricted probability: enumerate certified types with a rational one-type survival lower bound \(a_X>0\). At a finite rank with \(n_X\) disjoint unused reached copies of one such type, \(1-(1-a_X)^{n_X}\) is a lower conditional price. Use the maximum across the finitely many certificates inspected so far. Almost surely on survival the simultaneous-copy theorem supplies a fixed certified type with \(n_X\) growing without bound. On extinction all reached copies are eventually used. Bounded convergence gives the unrestricted lower approximation by averaging over finite prefixes. The bounded-system construction above additionally returns an explicit whole-line size and gap allowance for the requested accuracy. [Finite copy criterion](../../RESTARTING-SIXES-20261214-001/positive/proof.md) · [Fixed-width finite prefixes](../../KEEP-SEVERAL-20261215-001/width/slow.md) · [Simultaneous fresh copies](../../MANY-VISITS-20261215-001/visits/growth.md)
