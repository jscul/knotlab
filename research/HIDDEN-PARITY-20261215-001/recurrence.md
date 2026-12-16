# Both compulsory payments recur in one continuing part

A first double spends two members of an intact six together. Call the four it leaves R and the six it issues U. Follow their next three touches, ignoring all payments involving neither. Suppose the first two each take one R with an outsider, keeping U intact. If the third also takes one R outside, U must next pay internally. If the third takes one U outside, the remaining R pair must next pay internally. These are [local implications](orders.md) even if the intervening histories are exceptional. Both antecedents occur infinitely often almost surely in **one continuing part** from one unprepared eight. The required payments occur, including after the obligated group leaves that part.

In a continuing collection as specified below, among **its tracked initiating doubles**, the two shares tend almost surely to $1/30$ and $1/10$, respectively. All other cases count in the denominator. The same limits hold when we count a success only when its required payment has actually occurred by the observation rank. The event that both orders recur and give these obligations can be tested on the record of payer origins without consulting any proof marks. The numerical limits use a specific selection of initiations.

[Registered test](test.md) · [Two orders](design.md) · [Finite controls](comparison.md)

## What is monitored

Use every draw under uniform eligible name then uniform legal partner. At $n$ payments, $N=8+4n$. Every part is complete and every living name is eligible. An unordered pair in a part of size $c$ costs $2/[N(c-1)]$. Each name has chance $2/N$ to pay on the next draw. Since the sum diverges, waiting forever for a specified living name has probability zero by multiplying the conditional chances of delay. This holds for all actual names together. No stop or outside-attempt clock has been removed.

Take a finite observed launch of the [mixed-group collection](../EIGHT-MAKERS-20261211-001/names/proof.md) at stock at least 41. Use the [exact updates](../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another) until stock falls below 32. Each tracked group is a mixed group from one birth, kept through singles down to size three. A double drops that group and leaves its freshly issued six untracked. Groups created at initialization can be ignored as initiators until only actual fresh tracked sixes are counted. Count an initiation only for an intact tracked birth. The launch construction uses whole births for these sixes. They never gain members. Write $X_s$ for the number of tracked groups of size $s$, $g=\sum_{s=3}^6 sX_s$, $c$ for the size of the complete part containing them, and $u=c-g$.

There is almost surely a launch that never exits. On every such launch, almost surely, $X_s/n^\alpha\to L v_s$ for each size, with $\alpha>0$, $L>0$, $v_s>0$, and $u=O_\omega(\log(n+2))$. In particular $X_6/c\to b>0$, where $b=v_6/\sum_s sv_s$. These are the [established estimates](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) in **global** payment rank. All assertions below are proved on the stopped launch, taking consequences on no exit only afterwards. We can take the countable intersection for every finite launch and then use existence. This does not bias an individual draw toward a long-lived trial.

## Initiations and interruptions

The probability of initiating at a draw is $30X_6/[N(c-1)]$ while active. Ignore any exceptional initial groups as above, a finite change in the count and eventually none in the formula. The price is at most $6/N$ since $6X_6\le c$ and $c\ge 6$. On no exit, the cumulative price through $n$ is asymptotic to $(30b/4)\log n$. The actual count $D(n)$ has this same asymptotic.

Here is the counting argument, also used below for subsequent touches. For indicators with predictable prices $p_j$, write $S_j=\sum_{i\le j}p_i$ and $Z_j$ for indicator minus price. The partial sums of $Z_j/(1+S_j)$ are a martingale with sum of expected squared increments at most one, since $\sum p_j/(1+S_j)^2\le \int_0^\infty (1+x)^{-2}dx$. The sums converge almost surely. For example the probability that a tail starting at a given deterministic rank ever moves by at least $\epsilon$ is bounded by its remaining expected sum of squares divided by $\epsilon^2$, by stopping the squared sum at the first such crossing and then increasing the terminal horizon. Take a subsequence with summably small tails to get the Cauchy property. Summation by parts now gives $\sum_{j\le n} Z_j=o(S_n)$ wherever $S_n\to\infty$. Where $S_n$ stays bounded the unweighted centered series converges by the same argument with bounded monotone multipliers, so the actual count is finite. This proof permits all prices to be set to zero after exit.

Follow each initiation only until it fails the antecedent or has the stipulated response. Before the third touch, as long as it remains eligible for the test, its remaining $h=4,3,2$ members of R and its six U are **untracked**, disjoint across pending trials, and in the same part as the tracked groups. To see the last point, write their exact condition apart from total parity as
$$
 M(U)\,[M(R)\ \text{or}\ \pi(U)=0].
$$
Here $M$ means mixed and $\pi$ is the sum modulo two. Outside actions preserve that condition, including actions in other pending groups. A single from R with a tracked partner preserves it on the shortened R for the first two touches. In fact the same is true with any legal outside partner. Each R place can change alone in the condition by keeping U mixed even. Each U place can change alone by keeping R mixed and the other U letters mixed. Change one tracked name with it, keeping its remainder mixed, and use a spare whole tracked group to fit the total. The [exact formulas](orders.md) justify this on the common remainder. Thus all these candidates remain in the continuing part. No member left from a dropped group becomes a tracked payer again. If two pending groups meet one another, they count among the exceptional touches below.

The chance of two untracked names meeting in this particular part is
$$
 \frac{u(u-1)}{N(c-1)} .
$$
Its sum is finite on no exit, by the growth estimates. Almost surely only finitely many such touches occur there. Each can affect at most two pending trials. This does not exclude any actual payments in released parts.

## Count both orders

Call a touch with a **tracked** partner a counted touch. Until the first three touches have occurred, at a stage with $h$ remaining older members the two prices for this particular pending trial are
$$
 \frac{2hg}{N(c-1)},\qquad \frac{12g}{N(c-1)} .
$$
They count all such partners, including either orientation of payment. The ratio is unchanged upon summing over all current trials at that stage. A counted touch cannot serve two of them. A double within R, within U, between them, or a hit with any other untracked payer in the same part is covered by the preceding finite-exception bound. A counted touch of U before the third touch simply ends this test unsuccessfully. The conditions for entering or leaving each stage are determined at the draw, with no look ahead.

The following delay check allows actual counts at a common horizon. A pending initiation needs at most four further touches including its response. At any stage, a particular one of the names we are waiting on has chance $2/N$ of paying. A touch either finishes the wait or advances one stage. Monitor up to exit, declaring outstanding waits finished then. On any deterministic interval from rank $a$ to $b$ with $b>a\ge1$, the conditional probability of no progress if still waiting is at most $C((a+2)/(b+2))^{1/2}$ by the product of $1-2/(8+4j)$ over its draws. This holds also after the responding group separates.

Fix $0<\delta<1$ and $m=2^\ell$. For an initiation by rank $\lfloor m^{1-\delta}\rfloor$ to remain unfinished at $m$, some one of four consecutive intervals with endpoints $\lfloor m^{1-\delta+i\delta/4}\rfloor$, $i=0,\ldots,4$, must have made no progress. The conditional bound at the start of the four intervals is at most $4C' m^{-\delta/8}$ per outstanding trial. The expected total initiated by then is $O(\log m)$ by the price bound. Thus the probabilities of *any* such old wait at $m$ sum to a finite value over $\ell$. Almost surely, eventually all pending trials at any rank $n$ between $m$ and $2m$ began later than $\lfloor m^{1-\delta}\rfloor$, except that a trial may have finished already. On no exit their number is at most $D(2m)-D(\lfloor m^{1-\delta}\rfloor)$. Divide by $D(n)$, use its logarithmic asymptotic and take a countable sequence of $\delta$ decreasing to zero. The pending count is $o(D(n))$. The same bound applies before or after requiring the actual response.

Now the first counted touches number $D(n)+o(D(n))$. At a fixed stage, the predictable price of an R touch is always $h/(h+6)$ of the total counted price. The counting argument gives this same fraction in the limit whenever the number of counted touches diverges. The first stage thus passes a fraction $4/10$ to the second, the second passes $3/9$ of these to the third, and the third divides them $2/8$ to $6/8$. Subtracting finitely many exceptions and a negligible number still waiting at each stage gives the two asserted limits
$$
 \frac4{10}\frac3{9}\frac2{8}=\frac1{30},
 \qquad
 \frac4{10}\frac3{9}\frac6{8}=\frac1{10}.
$$
The responses themselves are compulsory and actual by the local proof and the delay bound. Counting eventual responses by initiations up to $n$, or only responses already paid by $n$, makes a difference of at most the pending count. The same conclusion follows when indexed by successive initiating doubles. These are fractions among specified doubles. Neither fraction is an independent per-birth success probability.

## A public test and the alternatives

Give the reader only the two birth origins per payment, with the eight initial names treated as one origin. At each issue check whether it first pays twice together. When it does, the required waiting history and the subsequent response depend only on the origin pairs. Consider the event that both antecedents occur infinitely often, and that **all but finitely many** have the stated compulsory payments. One can strengthen this to no failures at all for the logical rule. The preceding proof gives probability one for both versions. It is enough that one continuing part supplies the initiations. The reader need not infer which part.

For ordinary living siblings the older pair has already separated when it reaches two. The R-first antecedent is impossible. For one permanent part, or living siblings with the older remainder exempt from separation after a double, consider every R-first case. U is still intact and belongs to the acting part together with the last R and the new six issued at the outside single. This gives size at least 14 by evenness. The part cannot shrink while U stays untouched. A payment adds four net names and puts aside at most two pairs, and other parts cannot take away any members. The newly issued groups themselves have no exemption unless they later pay twice together. Thus the share of internal pairs among possible first touches of U at size $c$ is
$$
 \frac{15}{15+6(c-6)}=\frac5{2c-7}\le\frac5{21}.
$$
All competitors and waiting draws remain. Sum the price comparison over the possible histories before that first touch. Select successively the first R-first antecedent after the preceding selected response, without knowing that response in advance when selecting its own antecedent. The chance of getting $k$ such responses with no failure from any fixed starting rank is at most $(5/21)^k$ by conditional multiplication, allowing for missing antecedents. Infinite antecedents with only finitely many failures have probability zero by taking the countable union over starting ranks. This suffices to exclude the public event under both alternatives.

**Interpretation.** These three rules fail a test that the more permissive rival given an explicit association can imitate locally. [Cost of that imitation](orders.md). The proof uses repeated distinct trials on one continuing part. A line that follows only first **single** uses ends at such a double. We have not shown that an answer from one trial supplies an input to the next, that one pending distinction is preserved forever, or that growth performs a calculation on the observer's record.
