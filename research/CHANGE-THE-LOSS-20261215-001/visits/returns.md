# If one cause survives, it keeps reaching the fourteen

[Why the delay matters](../plan/recurrence.md) · [The common fourteen](../reach/limits.md) · [Counting returns of different kinds](certificate.md)

**Claim.** Start from any one fixed loss in any reachable finite history. Use the full-spending comparison on the later watch. Almost surely, if a line survives, infinitely many reached payments have the complete kind \(J\). More locally, fix any observed whole part at a finite cut. If an infinite line from the source continues inside that part's family, there are infinitely many reached \(J\)'s there. Both assertions hold at every such cut at once. They do not say that the same line visits \(J\) or that reaching \(J\) forces further effects.

A loss is reached by an actual finite succession of links, with the initial loss included. Count each reached loss once. Call a kind productive here if some finite continuation gives a fully spent direct successor. This property of the complete prepayment relation on the acting part and the actual pair is determined up to one renaming. It can be tested by the [two finite tests](../../WHICH-SEPARATION-20261214-001/continued/decision.md) on its finitely many alternatives. [Redirection](../reach/limits.md) gives a positive probability of reaching \(J\) from each productive kind, with no prescribed source watch required. For any fixed size bound the minimum over productive kinds up to that size is positive by finiteness. Each trial merely describes an outcome of the legal draw. Previously selected changes impose no condition on the rival tested from this newly reached payment.

Fix the part family in the claim and a deterministic rank \(n\). Let \(E\) be the event of a reached \(J\) somewhere in this family at or after rank \(n\). Write \(p\) for its conditional probability given the actual prefix. On \(E^c\), \(p\) tends to zero almost surely by conditional probability convergence. Use visits inside this family at or after this rank.

## Small visits and waiting elsewhere

Use the [physical small visits](../../MANY-VISITS-20261215-001/physical/returns.md) for one sufficiently large fixed \(K\). A whole part of size below \(K\) counts at its arrival, even if the previous service also took place in a small part. Waits are real. Its next generation consists of the first such visits along all descents after its first service. Omit only permanently protected children by the physical rule, which works even without the spending requirement. Restart the bookkeeping at small entries. Every surviving line passes through infinitely many retained visits almost surely by the [large-part exclusion](../../ESCAPING-CAUSES-20261214-001/gap/proof.md), since each link here was also available without the additional spending test.

At a visit \(B\) consider all previously reached payments \(h\) that can have a direct fully spent **productive** successor in this family on some future extension of the actual prefix. Keep all required names and the order already paid on actual and rival histories. This is a condition on the prefix, since it asks only about countably many finite continuations. A future payment already external to \(B\) cannot start a new influence inside. A transfer from before \(B\) possible at a later descendant was also possible at \(B\).

Let \(m_B\) count those \(h\)'s with at least one issued name still waiting **outside** \(B\). Give \(B\) weight \(1+m_B\). The count is of earlier payments, not their available rivals. The other possible parents have all remaining issue slots in \(B\), possibly none. Use the [independent clocks](../../MANY-VISITS-20261215-001/visits/proof.md) for the proof, with each name paid at total rate two. Conditioning at entries uses the observable past, never a sibling's eventual success.

## Three estimates at an observed entry

**1. Earlier inputs that are still waiting at a later visit.** At all generation \(l\) descendants \(C\) of \(B\), consider the contribution to \(m_C\) from sources already born on entry at \(B\). Its conditional expected sum is at most
\[
                            (6m_B+K)\delta_l,\qquad \delta_l\longrightarrow0.
\]
Indeed a pending exterior name at \(C\) is one of at most \(6m_B\) possible earlier outputs from these exterior-waiting sources, or was one of the fewer than \(K\) names in \(B\). It is unspent through entry at \(C\). All rivals with this name still waiting are covered by the same price. If such a source can still supply a productive successor in \(C\), the common comparison also works when the initial restrictions on \(B\) are removed. Project all future exterior work out by fixing reverse completions there at the terminal two-word witness. The resulting test retains every issue since \(B\) and every sibling service **already made**. Any earlier missing name is unneeded on this successful list. This gives the hypothesis of the [pending-input estimate](../audits/visits.md).

For clarity, its discount is not assumed independent for a name initially in \(B\). Use the physical calculation with that name forbidden and all other rates unchanged. A small descendant that could still support a comparison need not have time to make it. Price the chance it lasts to its first service. If that chance is above a fixed threshold, a uniformly priced short continuation gives a real loss in the general comparison before expiration. One such payment can pay for only boundedly many of these visits. Below the threshold the number of next small visits contracts. This is why even a large and rapidly changing exterior does not have to be held fixed.

**2. Newly reached causes.** For fixed \(l\) the conditional expected contribution to the same sum from sources born *after* entry into \(B\) tends to zero uniformly as the entry value \(p_B\to0\). Only a reached productive loss in the local ancestry of the descendant can count. Include losses at a service which produces the descendant. Before \(r\) services of the whole \(B\)-family have elapsed, all these sources have size at most \(K+4r\). Stop at the first actually reached productive loss up to this rank. From that stopping prefix the conditional chance of \(E\) is bounded below by \(a_r>0\) by redirection. If \(E\) already happened its conditional chance is one. Thus the chance of such a stop is at most \(p_B/a_r\). Work in the exterior continues normally throughout.

The [excursion estimate](large.md) gives an integrable upper count on the sum over children of one plus the number of possible reached losses on the way, uniform over the inherited history. Its construction uses only local physical services, with a finite choice of local histories at bounded entry sizes. The same is true after any fixed number of generations. To see this, sum the earlier charges over the descendant multiplicity using the bounded conditional first moment of the next generation. Add the fresh charges by the same conditional bound. Iterate a fixed number of times and use the actual local construction, independently of exterior data. Thus there are finitely many integrable local bounds. For each such realization there are finitely many charged visits and each occurs at a finite rank of the \(B\)-family. Discarding the portion beyond rank \(r\) costs uniformly vanishing mean. The remaining contribution tends to zero by the stopping estimate, first truncating its integrable bound at a constant. In particular no independence of the high-count cases and the stopping event was used.

Combining the first two estimates gives
\[
         {\mathbb E}_B\sum_{C\text{ at }l}m_C
            \le(6m_B+K)\delta_l+o_l(1)
\]
where the small term is uniform as the posterior at \(B\) goes to zero.

**3. The base cost of one more generation.** When \(m_C=0\), use the [earlier first-service argument](../../MANY-VISITS-20261215-001/visits/proof.md#price-the-first-turn-then-the-shorter-transfer) with one change. The test includes a mask of the issue names still inside \(C\), all of which must be spent **before** the productive loss in the internal word. There is no required future exterior payment. For each earlier cause use one fixed-exterior section of its changed table and any subtable. Include the mask of absent actual names separately. Include all eligible causes and never combine two sections. These tests have finitely many possible data at bounded \(C\). Choose one shortest successful word per affirmative datum, requiring its last payment to be productive.

In the calculation let the exterior advance alone. Eligibility can now only decrease. Pulling a later exterior section back through one service embeds it in an earlier section without changing either internal mask. If a genuine continuation exists inside, some test is available just before the first internal service. Call this last event \(V_C\) and its conditional chance \(q_C\). With \(b=|C|\) let \(D\) be the last time that any test is available on that exterior path. Then \(q_C=\mathbb E_C(1-e^{-bD})\). If \(L\ge1\) bounds the shortest lengths, the chance that \(L\) services of the entire local family fit before \(D\) is at least \((q_C/L)^L\), using the independent holding times of rates \(b+4i\) and convexity. Pick a word still available at the last such service. It works with every intervening exterior payment through its own length, by reversing the unused later exterior work. Conditional on this timing calculation its prescribed local pairs have a uniform positive lower price. At the first actual reached productive type of this bounded size, return to ordinary prefix conditioning for the continuation to \(J\). Thus \(p_C\ge c q_C^L\) for a constant \(c>0\). If there are no affirmative data, \(q_C=0\).

## A contracting count

Let \(M\ge1\) bound the conditional mean number of children, even given all work through the parent's first service. Choose \(l\) with
\[
                 (M\delta_l+\delta_{l+1})\max(6,K)<1/4 .
\]
Work in blocks of \(l+1\) generations. Start at any small entry \(B\) with \(p_B\le\epsilon\). Discard descendants on paths with any intermediate or final entry posterior above \(\epsilon\). At generation \(l\), also discard the children of any \(C\) with \(m_C=0\) unless \(V_C\) occurred. This test is known by the first service. It cannot exclude an infinite line passing through a retained \(C\). If \(m_C>0\) keep all children for this step. Conditional on the past at \(B\), the expected weight of retained final entries is bounded by
\[
 M\,\mathbb E_B\!\sum_{C\text{ at }l}m_C
 + M^{l+1}(\epsilon/c)^{1/L}
 + \mathbb E_B\!\sum_{C'\text{ at }l+1}m_{C'} .
\]
The first term pays one per child of each entry with an exterior wait. The second pays the corresponding cost for entries without one, using the conditional bound through the first service. The last pays the pending sources themselves. Each test for keeping a final entry uses only its prefix. Nothing is conditioned on the eventual roster of retained siblings.

With \(l\) fixed, choose \(\epsilon>0\) small enough to make this at most \((1+m_B)/2\) by the preceding estimates. Iterate by summing at each actual retained prefix. From any finite beginning there is zero probability of an infinite line passing through a fixed such visit while all future entry posteriors on it remain small. On \(E^c\) this eventual smallness holds at **all** late entries almost surely. Taking the countable union over entries, ranks \(n\), and possible fixed part families proves the claim.
