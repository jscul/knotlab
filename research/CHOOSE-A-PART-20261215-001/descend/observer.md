# Every fixed rule for choosing one child as growth proceeds loses the cause

[What is chosen](../plan/descent.md) · [Cost to the next test](cost.md) · [Clearance with a bounded exterior](../clear/small.md) · [The clearance at a large part](../clear/clean.md)

**Theorem.** Fix any loss h at a reachable finite prefix of the eight-name law. Use a uniform eligible first name, then a uniform legal partner. An observer starts with the part where h pays, and at each service of the part being followed, including h, retains any one resulting part. This choice may use the entire observed history, including every other part, up to and including that service. Independent private randomization is permitted. It has no effect on any payment. With probability one the retained succession cannot contain infinitely many successive A608 links from h. The choice of losses along that succession can use the **entire future**, including any of their legal rivals and any of their surviving watches. In particular the conclusion is not a bound only on the success of guessing the next payment.

The event concerns a single predeclared rule for retaining children, not a common null set for all rules. A selection still allowed to compare *futures of different children* before making its choice may do better. A literal omission is not the legal replacement and is outside this statement.

## Count the names which could invalidate an explanation

Work on the original unaltered history with the auxiliary clocks of the [cost proof](cost.md). On each selected part, remember for the proof every currently unspent name that has belonged to this part or any earlier retained part, including the entire part where h paid. Thus the set includes names in other children of such parts which were available before the division. Do not continue adding later issues in discarded children. Denote by R the number on this list **outside** the current part. The list need not be provided to the actual drawing.

A rival replacing any selected payment spends at least one extra actual name, because an unchanged pair is not a rival. To remain possible on the literal matched order that extra must never subsequently have paid on the actual history. It was available in the selected paying part. Hence every live rival of every earlier payment of interest has its extra names on this list or still inside the retained part. If a rival steals an actual name used even once since then, that later input would be missing. The lost links do not revive when further uses are made.

A payment made later in a discarded part cannot itself become a link leading back to the retained succession. At its own cut it and its alternatives operate in a separate factor of the actual relation. A much earlier rival, paid before the separation, could still affect both. It is included in the list. This argument counts neither possible explanations nor candidate watches as independent trials.

## Return or stop, without conditioning on a return

Call the part small when its size b is less than the fixed K of the cost proof. Take any small visit. Observe the next service, then run the [stopped account](cost.md) until another small visit or the obstruction on the retained succession. All decisions, including detecting that obstruction, are made using only observed information. If the next part is already small, it is the next visit. For the expense calculation alone kill the account at an obstruction and assign \(R'=0\) there. On an actual next small visit let \(R'\) be the updated exterior count.

Let H be the number of the R old exterior names still present at the first service of the current part. Each particular such name has spending rate exactly two until it is spent. At any cut before that service the local rate is b. The events are disjoint, the part size is unchanged and every intervening payment elsewhere is allowed. Thus
\[
                 E[H\mid\text{current history}]=\frac{bR}{b+2}.
\]
No independence between the R fates is required. Independence from the eventual return is not used either.

Every other possible addition to \(R'\) comes from the b present names and the issues since this visit within its actual family. Even when leaving a very large part for a very small one, we have
\[
                  R'\le H+D,
\]
where \(D\) includes all b and all those issued names up to the test. By the cost proof \(\log(1+D)\) is uniformly integrable over the conditional laws of these visits and over all choices in the excursion. We charge the entire family for this inequality. The same later name is included at most once in the actual list.

For \(R\ge1\) use the concavity of the logarithm on \(1+H+\sqrt R\). On \(D>\sqrt R\) the additional logarithm is at most \(\log(1+D)\). We obtain
\[
 E[\log(1+R')\mid\text{current history}]-\log(1+R)
 \ \le\ \log\!\left(\frac{1+KR/(K+2)+\sqrt R}{1+R}\right)+o(1).
\]
The error is uniform by the preceding integrability. Its vanishing is why a bound on the largest conditional *mean* charge alone would not have been enough. The right side tends to \(\log(K/(K+2))<0\). Thus there are constants L and \(\epsilon>0\) for which the expected decrease is at least \(\epsilon\) whenever \(R>L\). The price at bounded R is finite. The estimate would not follow on conditioning on a successful return.

## Applying the decrease on the unrestricted drawing

Start from any observed small visit. Until either an obstruction or \(R\le L\) is met, the stopped nonnegative logarithm has expected decrease at least \(\epsilon\) per visit. Summing through a finite number of visits bounds the conditional mean number needed by \(\log(1+R)/\epsilon\) when the initial R exceeds L. All next visits or stops are almost surely finite by the cost proof. Taking increasing horizons and applying the argument at every possible finite start shows that on infinitely many small visits with only finitely many obstructions, infinitely many of those visits have \(R\le L\). If an obstruction occurs and the actual succession continues, restart the test at the next small visit. A test stop is an observation only. It neither kills the actual history nor assumes failure of its causal line.

Suppose the event A of an infinite linked line from h on the retained succession has positive probability. The [bounded-visit theorem](../../ESCAPING-CAUSES-20261214-001/gap/proof.md) implies almost surely on A that there are infinitely many small visits. This uses the intervening parts as well as parts at the actual losses. At every large obstruction the conditional chance of A is at most \(1-\delta\). At every small visit with \(R\le L\) the [finite exterior argument](../clear/small.md) bounds it by \(1-\delta_{K,L}\). Both constants are positive independently of the prior history. Almost surely on A one or the other test therefore occurs infinitely often.

For completeness, A is measurable on the full draw and observer record. Each earlier payment has only finitely many rivals, each expiring no later than the first subsequent actual use of an extra name. Every available name pays eventually almost surely. Thus from h each vertex has finitely many candidate successors almost surely. Arbitrarily long finite successions on that same retained history are equivalent to an infinite one, by repeatedly keeping a child of unbounded remaining depth. The finite-prefix conditional chances of A converge almost surely to its indicator. One direct proof approximates A by finite-observation events with errors at most \(2^{-3j}\). From the approximation rank onward the probability that the conditional error ever exceeds \(2^{-j}\) is at most \(2^{-2j}\), by stopping the conditional mean of the disagreement indicator at its first crossing. Sum these probabilities and the approximation errors. This also works with all independent private observer choices drawn beforehand and independent of the growth.

On A the conditional chance must consequently tend to one, contradicting the infinitely many uniform bounds away from one. This proves the theorem. It allows different earlier rivals for different links and makes no assumption that one common change restores a whole series.

## What is still possible

The same conclusion applies to a countable list of separately specified rules, with a choice among them afterwards. It applies if after a finite rank the line uses one such rule, since restarts of the argument at finite ranks also allow all earlier live comparisons on a fixed finite prefix. For the latter extension start the list with the entire finite current exterior as well. This cannot exclude a line which decides anew at infinitely many divisions using what will happen in different children. Nor does it suppress the [actual succession of divisions](../../PRICE-THE-SWITCH-20261215-001/update/repeat.md), which persists without satisfying the successive causal tests.
