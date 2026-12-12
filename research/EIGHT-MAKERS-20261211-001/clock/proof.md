# Under uniform choice of pairs, at most one separated part keeps acting

At each write choose uniformly among the legal unordered pairs. An exact factor refers to the missing words on the currently available names. Follow the factor together with every part subsequently separated from it. Call each write in that collection a local write. The [projection identities](../proof/identities.md) show that separate factors keep their own offers and choices forever.

**Claim.** From any finite reachable stage, any missing factor which has an offer can perform infinitely many local writes in isolation. If its successive numbers of offers are $M_0,M_1,\ldots$, then
$$
\mathbb{E}\sum_{k\ge0} M_k^{-1}<\infty .
$$
There is a common finite upper bound over all such starts. In the full discrete order, almost surely no two separated parts both perform infinitely many writes, counting all their respective descendants. This holds simultaneously at every finite separation and also for a choice of parts made after seeing the infinite history.

## The waiting time up to one specified kind of write

Give each eligible pair a unit-rate exponential waiting time, using the earliest one. With $M$ offers the wait has exponential rate $M$ and the chosen pair is uniform, independently of the wait. Indeed the probability all $M$ waits exceed $s$ is $e^{-Ms}$, and permutation symmetry gives each pair the same chance conditionally on that minimum. The waiting times here are auxiliary variables. The logical law and its discrete order are those in the [instrument](../instrument.md).

Suppose that until a specified kind of write occurs there are at least $a>0$ offers of this kind at each stage. Its first occurrence will be called a hit. The expected sum of the waiting times up to and including the first hit, or over the whole remaining sequence if there is no hit, is at most $1/a$. To see this, at a stage reached without a hit, the expected next wait is $1/M$, while the chance of a hit on that draw is at least $a/M$. Sum over all stages with their probabilities of being reached. The probabilities of first hitting at these stages sum to at most one. Consequently an endless sequence of other writes before a hit has finite total wait almost surely on the event where this happens. We count this outcome as a completion of our estimate. The same summation shows that a bound $q$ on the fraction of unfavorable offers among hitting offers at every stage gives
$$
\Pr(\text{unfavorable first hit})\le q\Pr(\text{a first hit occurs}).
$$
Both statements apply after any actually observed finite history, including changes in offers caused by intervening writes.

## One attempt from any state with an offer

The account of groups below uses the exact [mixed-group changes and restart identities](../proof/identities.md). It describes the state of the whole chosen collection even after a split. A tracked group has three to six names. Let $g$ be their combined size, $b$ the number of tracked groups and $W=g-2b$. All $\binom{g}{2}$ pairs of tracked names are eligible. A hit uses at least one tracked name. A hit between different groups or between a group and another name raises $W$ by at least two. A hit within one group reduces $W$ by at most four. Writes using only other names preserve the tracking. When $g\ge2$, the chance of a within-group hit, conditional on a hit in the current draw, is at most
$$
\frac{\sum_i\binom{|G_i|}{2}}{\binom{g}{2}}\le \frac{5}{g-1}.
$$
Each tracked name has at most five partners in its own group. The first-hit estimate therefore applies even if many writes on other names come first.

1. **Starting the groups.** Use the next local write, whose expected wait is at most one. Its fresh six $G$ remain mixed with a fixed total parity and a condition on the other names. The first hit of $G$ has fifteen internal pairs available until it occurs. If it uses an outside name we have $W=7$. An internal hit leaves four $R$ and a fresh six $U$ with the extra condition stated in the restart identities. At every stage before the first touch of $R$ or $U$, all 24 pairs between them are offered. A touch using one name from each of $U,R$, or using one name from $U$ and an eligible outside name, gives $W\ge7$. For $m$ outside names that can change singly in the condition on those names, at least $24+6m$ favorable pairs occur among at most $45+10m$ touching pairs. Their share is at least $8/15$. End the attempt and start a new one if this touch is unfavorable. Reaching $W\ge7$ or completing by infinitely many outside writes consequently has conditional probability at least $8/15$. The expected sum of waits in this part is at most $1+1/15+1/24$.

2. **Reaching 72.** While $7\le W<72$, wait for a hit. A within-group hit ends this attempt and starts a new one. Otherwise $W$ rises by at least two. There are at least two groups because one contributes at most four to $W$. Thus $g=W+2b\ge11$, giving at least 55 hitting offers and a within-group fraction at most $1/2$. There are at most 33 waits of this kind. Conditional on reaching this part, the probability of attaining $W\ge72$ or completing earlier by infinitely many outside writes is at least $2^{-33}$. This follows by successive conditional bounds, with an earlier completion counted as a success at every remaining step. The expected duration is at most $33/55$.

3. **Continuing from 72.** After $j$ further hits put $D_j=W_j-64-j$, so $D_0\ge8$. While $D_j\ge0$, a hit within one group has fraction at most $5/(g-1)\le5/63<1/12$. For every other hit $D$ increases by at least one. At a within-group hit it decreases by at most five. Restart on the first $D_j<0$. Until then let $Z_j=(5/6)^{D_j}$. Keep its value fixed after a restart has been decided, and set it to zero if there are infinitely many outside writes before the next hit. The first-hit inequality gives
$$
\mathbb{E}[Z_{j+1}\mid\text{history}]\le Z_j
\left(\frac{11}{12}\frac{5}{6}+\frac{1}{12}\left(\frac{6}{5}\right)^5\right)\le Z_j
$$
at every continuing stage. A missing hit contributes zero to this expectation. Iterating the inequality and using $Z_j\ge1$ after a restart decision shows that the probability of restarting by any fixed $j$ is at most $(5/6)^8$. Taking the union over $j$ gives the same bound for ever restarting. The expected duration of this part, including histories where the attempt runs forever, is at most
$$
\sum_{j\ge0}\binom{64+j}{2}^{-1}=\frac{2}{63}.
$$
At interval $j$ there are at least $\binom{64+j}{2}$ hitting offers, all preserved until the next hit. This also covers arbitrarily many intervening births in a separated part.

Every restarted attempt begins after a finite observed write. Its state still offers a pair, since the fresh six of every legal write have internal offers. All identities and estimates apply afresh even if earlier descendants have separated. The probability of finishing the infinite sequence in the present attempt is at least
$$
\epsilon=\frac{8}{15}\,2^{-33}\bigl(1-(5/6)^8\bigr)>0 .
$$
One attempt has conditional expected duration at most $C=1+1/15+1/24+33/55+2/63$. The probability of beginning attempt $n+1$ is at most $(1-\epsilon)^n$, by successive conditioning on the finite restart histories. Summing their contributions gives an expected total auxiliary time of at most $C/\epsilon$. The fresh six guarantee a next write at every finite stage. Almost surely only finitely many attempts fail, and the finite sum of waits includes infinitely many discrete writes. Finally the expected holding time of write $k$, conditional on its starting state, is $1/M_k$. Summation of these nonnegative expectations proves the claim about $\sum_k 1/M_k$.

## Comparing any two descendants

Fix a finite history and an exact division into two factors. Each factor with an offer can now run on an independent copy of its local clocks, with all its future descendants included. Merge the two lists of local event times, choosing the earlier pending event at every finite step. A waiting exponential of rate $r$, after surviving time $s$, still has survival probability $e^{-rt}$ for another $t$. Thus the merged process has exactly the uniform-pair law on the union at every step. The same construction works for any finite number of parts. A part without an offer stays inactive.

For each active side its local accumulation time $T$ is almost surely finite by the expectation bound. Its first wait is an exponential independent both of the selected first pair and of all future local randomness. Adding that wait to the subsequent accumulation time gives $T$ no atoms. Two active sides therefore have independent finite accumulation times with probability zero of equality. If both supplied infinitely many merged events, each would have a subsequence tending to the limit of the same increasing list of merged times. Their local accumulation times would be equal. This proves the obstruction. In a complete finite division at least one part acts infinitely often, by counting, so exactly one does. Each initially active part has positive probability of supplying even *all* future draws from that division, since the other first waiting times have positive probability of exceeding its finite independent accumulation time.

A finite roster has only finitely many divisions. The argument holds conditionally at each finite step for every exact division then present. Taking the countable union of these zero-probability exceptions covers divisions selected from the entire future. Any two separated persistent families have some finite step where their descendant collections are already disjoint factors, even if either part has split again by the time both families are named. Thus the requested coexistence of recursively producing families has probability zero under uniform pairs. The estimate leaves open how many parts the one continuing family releases. This argument assigns no physical meaning to its auxiliary time or to these factors of the missing words.
