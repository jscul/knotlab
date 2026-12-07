# What an uninterrupted upper history can hit

Start at any finite faithful roster on \(V>4\) names whose written knots are connected by sharing held pairs. A ready A454 lower has this property, and every accepted upper write preserves it. Set \(f=1/10\) and \(q=9/10\). At each raw offer choose one of the \(P\) distinct held pairs uniformly. Offer a fresh name with probability \(f\), or a uniform present name with probability \(q\). A repeat or a failed gate consumes the offer. Use the entire history through the preceding raw offer as the filtration. [Registered rule](../instrument.md) · [Actual draw and gate](../../../experiments/CHANGING-READINGS-20261206-001C/CHANGING-READINGS-20261206-001C-E001_join_frequency/physical.py)

## Enough pairs always admit a fresh name

In a faithful roster every written triple permits all six mixed words, and every unwritten triple permits all eight words. For a held pair \(u,v\), the fresh write \(N(u,v,z)\) passes exactly when there is no pair \(a,b\) with both \(N(a,b,u)\) and \(N(a,b,v)\) written. Indeed, those two rows force \(u=v=1-s\) when \(a=b=s\), and the new row then forces \(z=s\). This loses a mixed word on \(a,b,z\). Conversely every old state extends to the fresh row. A missing word with one fresh name and two old private names would require those two pins to force both \(u\) and \(v\) to the proposed value of \(z\). Faithfulness forces the two indicated rows. When one pin is itself \(u\) or \(v\), a forbidden mixed word on an old triple would already be required. The enrolled new triple has precisely its six mixed words by freedom of the old pair. [Fresh-payer theorem](../../../proofs/GROWN-RECURSION-20261205-001F/GROWN-RECURSION-20261205-001F-P001_fresh/proof.md)

Write \(n\) for the current number of names and \(G\) for the number of held pairs passing that fresh test. Then

\[
G\ge n-1 .
\]

To see this, suppose \(u,v\) fails with witness \(a,b\). Every written holder \(N(u,v,c)\) has \(c\in\{a,b\}\). Otherwise \(a=b=0\) forces \(u=v=1\) and then \(c=0\), excluding 001 on \(a,b,c\). Every faithful triple must permit this mixed word. Four names carrying all four possible written triples therefore cannot share any pair with an outside knot. The assumed connection by shared pairs and \(n>4\) rule out such a complete four-name roster inside the current one.

Interchange \(a,b\) if necessary so that \(N(u,v,a)\) is written. The fourth triple \(N(u,v,b)\) is absent. The held pair \(a,u\) already has the distinct thirds \(b,v\). Were \(a,u\) to fail its fresh test, the preceding holder argument would force its witness pair to be precisely \(b,v\). This would require the absent fourth triple. Thus \(a,u\) accepts a fresh name, as does \(a,v\) by symmetry. Replace any failed held pair \(u,v\) along a co-knotted route with the two accepting pairs \(u,a\) and \(a,v\). The accepting pairs alone connect all \(n\) names and hence number at least \(n-1\).

The size condition matters. The four-name roster with all four triples written is faithful and accepts no fresh name. The bound \(n-1\) is sharp on the general upper domain. Take one common name \(a\) and write \(N(a,i,j)\) for every pair of other names. Exactly the \(n-1\) pairs containing \(a\) pass the fresh test. This example can grow from one knot by creating each new name on a pair containing \(a\), then writing its relations with the remaining names on pairs containing \(a\). At every intermediate age the rows have the form \(N(a,i,j)\). Conditional on \(a=s\), the peripheral names set to \(s\) may be any set having no pair \(i,j\) with a written row. This realizes the required words on every triple. [Small direct checks](checks.json)

## The cost over all future widths

Within a fixed width \(n\), \(P\le n(n-1)/2\). Each raw offer therefore increases the width with conditional probability \(fG/P\ge 2f/n\). The first subsequent fresh birth is a finite stopping time almost surely, from any finite history. Every larger finite width is eventually reached.

Consider a list of at most \(h\) exact old spellings known before the current draw. Its members may change after any preceding raw offer. Here one spelling means a particular paying pair and a particular current third name. Its raw probability is at most \(qh/(nP)\), whether the physical gate would accept it or refuse it. The ratio to the fresh-success probability is at most

\[
r_n=\frac{q h}{f n(n-1)} .
\]

Sum the one-step probabilities up to the first fresh success at this width. The expected number of monitored old proposals through that time is at most \(r_n\), since the summed conditional fresh hazard equals one. Alternatively stop at the first monitored proposal or fresh success. The probability that fresh comes first is at least \(1/(1+r_n)\). Both statements hold conditionally at entry to the width, including entry partway through a width at a raw stopping time. They allow arbitrary remote births, rejected offers and changes of payer.

For a uniformly bounded list, the expected total number of monitored old proposals over the entire remaining history is at most \(9h/(V-1)\), using \(\sum_{n=V}^{\infty}1/[n(n-1)]=1/(V-1)\). The conditional probability of ever hitting one is bounded by

\[
1-\prod_{n=V}^{\infty}(1+r_n)^{-1}
\ \le\ 1-\exp[-9h/(V-1)]<1 .
\]

This includes a policy that abandons each unsuccessful candidate and names another before the next draw. One old physical triple has at most three raw spellings. More generally, a bound \(h_n\) on their number at width \(n\) still leaves a positive probability of perpetual avoidance whenever \(\sum_n h_n/[n(n-1)]<\infty\).

There is also an exact sufficient condition for genuinely many opportunities to help. If before the first qualifying physical hit there are always \(S\) *distinct* old raw spellings that would complete the funded observation, with \(S/G\ge d_n\) at width \(n\), then the chance of reaching the next width before the hit is at most \((1+9d_n/n)^{-1}\). If \(\sum_n d_n/n=\infty\), the hit occurs almost surely. This is a conditional criterion. A single observation of many candidate copies supplies no such bound at every future offer.

## All fresh assignments, including assignments recognized afterward

Fix a finite required sequence grounded in named originals. Each fresh role is a new name actually born on its prescribed pair of previously bound roles or originals. Each old row uses three previously bound names. The sequence may skip any number of intervening raw offers and accepted writes. Distinct choices of which accepted fresh births fill its roles are all allowed. Stop the sequence at its final required old row, and let \(r\ge1\) count its required old rows. Write \(c=9\) for a prescribed payer or \(c=27\) if any held payer of each old physical triple counts.

**Embedding bound.** The conditional expected number of distinct chronological embeddings of this sequence in the entire future is at most

\[
\left(\frac{c}{V-1}\right)^r .
\]

In particular this bounds the probability of even one funded realization. The gate, signed controls and any additional requirement on preparations can only reduce that event. For a collection of \(J\) prescribed orders or original assignments, sum their individual bounds. Arbitrary reordering of finitely many fixed rows with causal introductions gives a finite such collection. The constant depends on the chosen orders and can grow with depth.

Prove the expectation bound by backward induction on sequence length, conditionally after any finite raw stopping time with all earlier roles already bound. The empty suffix has one embedding. If the next requirement is one physical old row, at width \(l\) its expected number of candidate starts is at most \(c/[l(l-1)]\) by the width argument. Count only real accepted starts; each leaves the width at \(l\). If \(s\) old rows remain afterward, each such start has conditional expected suffix count at most \((c/(l-1))^s\). Sum over all possible starting draws by the tower property and nonnegativity. The required upper bound follows from

\[
\sum_{l=V}^\infty\frac{c}{l(l-1)}
       \left(\frac{c}{l-1}\right)^s
\le \left(\frac{c}{V-1}\right)^{s+1}.
\]

If the next requirement is a fresh birth on its specified pair, there is at most one fresh birth at width \(l\). Its probability of using that pair is at most \(1/(l-1)\), by summing its raw hazard \(f/P\) against the whole fresh hazard \(fG/P\). The pair can become available after unrelated writes at that width. Its next name is the actual fresh name, so the resulting suffix starts at \(l+1\). Its remaining number \(s\) of required old rows is at least one, since the sequence ends at an old row. Now

\[
\sum_{l=V}^\infty \frac{1}{l-1}\left(\frac c l\right)^s
\le \frac{c^s}{(V-1)^{s-1}}
      \sum_{l=V}^\infty\frac1{l(l-1)}
=\left(\frac{c}{V-1}\right)^s .
\]

This summation counts every possible fresh start and every admissible later binding. There is no cap on the number of partial embeddings alive at a time. The conditional bounds concern the actual evolving roster after each chosen start.

The registered ten-write constituent has seven fresh roles and three old rows, all paid on specified pairs. On its 47-name lower the chance of any such subsequence in the entire stream is at most \((9/46)^3<0.0075\). The prescribed depth-\(k\) order has \(r=4m-1\) old rows for \(m=2^{k-2}\). At fixed \(k\), even \(O(V)\) nominated copies, each with a fixed finite set of orders, have total chance \(O(V^{1-r})\) from a ready lower of width \(V\). For the leaf this is \(O(V^{-2})\). Overlapping embeddings need no independence for this upper bound. An additional raw- or accepted-birth ceiling gives a subevent. [Ten actual births](../../../artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules/module.json) · [Higher orders and counts](../../FIFTH-JOIN-TAIL-20261206-001D/finding.md)

## At most a fixed number of new enrollments per fresh width

Let \(T_n\) be the stopping time of first arrival at width \(n\), taking \(T_V\) as the start. An observer may enroll at most \(b_n\) new attempts during \([T_n,T_{n+1})\), at stopping times using the then-observed history. Bind the originals and any already present upper roles at enrollment. Future fresh roles may range over all their later realizing births. Each enrolled template still needs at least \(r\) actual old writes at distinct later times and has at most a fixed number \(J\) of paired causal orders. Fix the template size. From the embedding bound its conditional expected number of completed embeddings is at most \(C(n-1)^{-r}\), with \(C\) uniform in the chosen assignments and the age in the width. For a fixed order with precisely \(r\) old writes one can take \(C=c^r\).

Count all eventual completions credited to these enrollments, even if they occur far later than the width at enrollment. For any \(N\), conditional on the history at \(T_N\), their expected count from widths \(n\ge N\) is at most

\[
C\sum_{n\ge N}\frac{b_n}{(n-1)^r}.
\]

Apply the tower property at each enrollment, treating a slot which is never opened as zero, then sum nonnegative counts. If the series converges, the total count is almost surely finite. The probability of any completion from the tail is at most the corresponding tail sum, which tends to zero. This is the first Borel–Cantelli argument in conditional first-moment form. Outcome events for distinct enrollments can overlap and need not be decided by the next width.

For one or any bounded number of new enrollments per width this applies whenever \(r>1\). For the full array \(3m\) old rows belong to the constituents and \(m-1\) old rows join their outputs. Thus \(r=4m-1\) and summability already holds for a single constituent, \(m=1\). The proposed series with exponent \(2m-1\) gives a weaker consequence for \(m\ge2\). It is the actual remaining count if the first two old rows in each constituent are already earned and one old constituent closing plus the \(m-1\) higher closings remain. If all leaves are already earned, there are \(m-1\) enclosing old rows left. A single final prepared closing has \(r=1\), for which the harmonic upper series gives no verdict about infinitely many completions from one enrollment at each width.

A432 samples payers and thirds. It does not associate one prospective role assignment with each new name. A physical write may fit multiple earlier preparations, an observer can select far more than \(b_n\) candidates, and a join might use a different ancestry. Summability here counts the enrolled assignments under their stated remaining requirements. It gives no bound on all possible join births without a separate covering argument.

## One stream can miss every anchored copy on a finite lower

On a fixed finite lower, consider any finite family of grounded templates with at least one old requirement each. The family may include *all* assignments of its finitely many original roles to names of this starting lower, and all admitted causal orders. For each member the number of realized embeddings through its last old row has finite expectation by the preceding bound and hence is finite almost surely.

There is strictly positive probability of seeing no member realized, even if the sum of their bounds at the initial width exceeds one. Prescribe a finite delay consisting only of fresh draws. Begin on any fresh-admitting held pair \(a,b\), introducing \(z_1\). Introduce \(z_2\) on \(b,z_1\) and thereafter \(z_j\) on \(z_{j-2},z_{j-1}\). Each intended pair contains the just-born name whose sole holder includes the other payer name, so it passes the fresh criterion. Any desired finite delay has positive raw cylinder probability.

Let \(F\) be the greatest number of fresh roles in any enrolled template. During this delay a partially bound role must lie within \(F\) co-knotted steps of the original name set. Each fresh role was introduced on a pair of earlier bound names or originals, and every write so far is fresh. In the delayed roster \(z_j\) is precisely \(\lceil j/2\rceil\) steps from the original set. There are only the first two links to old names and subsequent links change the birth index by at most two. Therefore only \(z_1,\ldots,z_{2F}\) can fill a role in a partial embedding before the delay ends. This bounds the total number \(D\) of possible partial embeddings, including empty ones, by a finite number independent of the delayed width \(W\). Every template still requires all its old rows.

Choose \(W\) sufficiently large that the sum of the \(D\) suffix bounds is below one half. Every subsequent success extends some counted partial embedding, including one that begins after the delay. Conditional on the prescribed delay the probability of no eventual success is at least one half. The delay itself had positive probability. Conversely, a ready lower has a positive probability of an immediate fully paid run by taking its actual finite sequence of positive-probability offers. Thus for the registered anchored event on a ready lower the unrestricted one-stream probability is strictly between zero and one.

Independent restarts at the same ready lower repeat a positive cylinder and eventually hit almost surely. An uninterrupted upper cannot reset its original set. Retrospectively choosing its actual fresh introductions is covered above. Allowing later grown names to become new originals, changing the target grammar, or assuming a uniformly dense supply of successful old draws changes the event. The arguments here do not settle that broader somewhere-on-the-growing-upper question.
