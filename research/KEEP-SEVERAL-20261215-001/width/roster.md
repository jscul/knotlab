# A fixed number of observed parts cannot preserve a line

[What is observed](../plan/width.md) · [Price of one excursion](../duration/proof.md) · [Keeping more parts later](slow.md)

**Theorem.** Start with any fixed actual loss \(h\) at any finite reachable beginning. Keep the complete eight-name drawing, uniform eligible name then uniform legal partner. A rule can keep up to any fixed finite \(w\) current parts under observation. At the loss and at each later division it can take as many children of a kept part as fit, discarding other parts at will. A part once discarded and its descendants cannot come back. The rule can see the whole past, including outside work, and use independent randomness. With probability one there is no infinite line of successive [matched legal changes](../context.md) from \(h\) on the retained parts.

The rule chooses the parts as growth happens. It can pick the actual causal line, watches, and alternative payments within those parts **after seeing everything**. The theorem holds for each rule. It does not intersect null sets over all rules. It includes the stricter check that also saves a source watch.

## What must still be available

Put unit clocks on the first names. Their total rate is the actual number of available names and each name pays at rate two until spent, by adding its own rate to the sum of its partners' rates. Separate parts' future families evolve independently on this clock. Holding times for the whole history can equally be sampled independently after the fact, since the total grows by four at each payment. The clock runs forever with finitely many payments in finite time. [Derivation](../../CHOOSE-A-PART-20261215-001/descend/cost.md)

Call a loss reached if a chain from \(h\) through retained payments already leads to it, including \(h\). A rival for any such loss must spend at least one extra name, present on the actual history just after that payment. Once spent later on the actual history that rival irrevocably fails. At time \(t\) list every still available name that was in the acting part just before a reached loss. Include those now outside the retained parts. This list \(R(t)\) covers every extra of every earlier comparison still usable. Count a name once regardless of the number of comparisons.

A payment made after its part was discarded cannot cause a loss inside a retained part by changing just that payment. The two families were already separate and will never meet. An older payment before separation could affect both. This is why we still list its extras even in a discarded child. Keep the full real history when testing the comparisons.

## Charge every possible continuation between small visits

Use \(K\) of the [duration bound](../duration/proof.md). Account for the initial service \(h\) separately. At **every** subsequent service of a retained part of size below \(K\), start a new account, even if that service is harmless. Its conditional rate, summed over retained parts, is at most \(Kw\). After this first paid row, charge all children of size at least \(K\), and all their children down to but excluding the next services of parts smaller than \(K\). Allow all decisions in hindsight inside this account, including routes the rule will not keep. A departure certified permanently inaccessible from the earlier causes can be ignored from its certification onward. The rule can still see all work there.

The duration bound gives a random upper price \(T\) in elapsed clock time for this account with these properties.

* It bounds the time of every reached loss charged here, relative to launch, including a possible loss at the launching row itself.
* At age \(s>T\), a continuing large child on any charged route is either permanently protected already or in an observed clean interval which never again fails. Smaller active parts wait for their own service.
* The status of being in such an interval **so far** is observable. Its continuing without failure from the cut can be tested locally in the current large part. It excludes all later reached losses there and in what it puts aside, including direct entry by an older comparison. A protected departure is safe even if the large part later fails its test.

At each launch, from the history through that paid row, the tails of \(T\) are bounded by a common integrable decreasing function \(f(s)\) for \(s\ge0\). Take the sum, capped at one, of the tails \(\Pr(T\ge s)\) over a finite list of representative current parts, pairs and outcomes. Inherited threats are all allowed at each new start. For \(h\) allow its own integrable bound with fixed initial size. The price can use the future. We never treat it as a stopping time or use a price conditional on being retained later.

In particular, if a property of a launch of age \(s\) has conditional upper price \(g(s)\), the chance that any launch older than \(H\) has it at a deterministic \(t\) is bounded by
\[
                  Kw\int_H^\infty g(s)\,ds
\]
plus the initial term. Condition at each launch, sum the upper prices, then use the rate bound on the observed process of launches. Equivalently first use step functions of the ages, bounding expected counts by rate times interval length, then approximate decreasing prices. No conditioning on which launches matter at \(t\) is needed.

## Late observations

For one launch of age \(s\), the probability that it contributes a name to \(R(t)\) is at most
\[
                   f(s/4)+(K+4)e^{-s/2}.
\]
Indeed either there is a reached loss after the first quarter, or every such surviving name was already present at that quarter in the *entire* launch family. The expected family size at that time is at most \((K+4)e^s\), since it gains four at its current size as rate. Given the history there each name still has probability \(e^{-3s/2}\) of lasting to the cut. We do not condition on \(T\) when making this estimate. The analogous initial term vanishes with \(t\).

Likewise, a large, unprotected part from an account older than \(H\) that is outside a clean interval, or in one which later fails, costs at most \(f(s)\) per launch. These two integrable prices allow the combined exception probability to be made arbitrarily small by increasing \(H\), uniformly at large deterministic \(t\). An account follows the last small service on the actual retained descent. Upon entering a small part we need no bound on the time until that part pays.

At the cut, set aside permanently protected parts. Of the rest, take each large part on an old account currently in a clean interval. Let \(G\) be the event that **all** these intervals continue without failure. The preceding price shows that \(\Pr(G^c)\) is arbitrarily small. Therefore, except with at most twice this small probability, the **observed** conditional chance \(\Pr(G\mid\mathcal F_t)\) is at least \(1/2\). It would be wrong to suppose that every interval still clean has a uniform chance of continuing clean.

All remaining retained parts form a collection \(D\). Except for the charged failures, their total size is bounded by \(Kw\) plus the sum of the current whole family sizes of launches within the last \(H\) time units. The latter sum has mean at most \(KwH(K+4)e^{4H}\), even counting overlaps. It also bounds the number of names from those recent accounts in \(R(t)\). Consequently for any \(\epsilon>0\) there are fixed finite \(B,L\) such that, at every sufficiently late deterministic time, with probability at least \(1-\epsilon\) all three **observable** conditions hold:
\[
           |D|_{\rm names}\le B,\qquad |R(t)|\le L,\qquad
           \Pr(G\mid\mathcal F_t)\ge1/2 .
\]

## One common chance to end all routes

At such a cut choose a fixed \(q\) with \(Le^{-2q}\le1/4\). In the exterior of \(D\), require \(G\) and actual spending within \(q\) of every listed name outside \(D\). This has conditional probability at least \(1/4\) by the union bound. Some extras may be in the very parts required to stay clean. **No independence** of those two requirements is needed. Independently require all of \(D\) to remain idle for \(q\), at cost at least \(e^{-Bq}\).

Now perform the [bounded clearance](../../CHOOSE-A-PART-20261215-001/clear/small.md) on the whole collection \(D\). In each part first sweep the originals, keeping isolated issues idle. Complete this first pass in **all** parts before the final cleanup. This spends every remaining earlier extra. During the sweep a new reached loss may be made. Its own rivals are local to the part in which it was made. Retire every ordinary group at the post-sweep cut there, including redemptions, and then pay the three disjoint doubles on each isolated issue. The protected fourth uses and the independent clean continuations exclude both an active handover and a bypass from the sweep. The bound in the clearance proof applies with the sum \(B\) for the size and with the prescribed services ordered across the collection. There are at most \(m=5B(W_*+10)+100B\) of them and the conditional probability is at least
\[
            \binom{B+4m}{2}^{-m}2^{-5B}
\]
for \(B\ge2\). Use probability one for an empty collection. This event uses only the real futures of the parts in \(D\). No newly reached loss elsewhere can affect them or conversely. It is a sufficient event for failure, irrespective of later retention decisions. This proves a uniform positive conditional chance \(\delta\) of extinction on the three observed conditions, for the chosen \(\epsilon\).

Let \(A\) be the existence of an infinite retained causal line. The event is measurable: every payment has finitely many rivals, each expires almost surely in finite time, and only finitely many later payments occur before then. Hence arbitrarily long finite lines from this fixed loss in the retained history imply an infinite line by successive finite choices. Conditional probabilities of \(A\) at integer times converge to its indicator since the increasing histories reveal the whole record. If \(\Pr(A)>0\), take \(\epsilon<\Pr(A)/2\). For every large integer time at least \(\Pr(A)-\epsilon\) probability lies in \(A\) with conditional chance at most \(1-\delta\), contradicting convergence.

The argument charges every retained small service and all its competing descendants. It does not supply such a rate bound for the observer who keeps **every** child.
