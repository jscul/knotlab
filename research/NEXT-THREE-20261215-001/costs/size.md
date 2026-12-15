# A price depending only on size cannot cover all physical first losses

**Standard statement.** Give a loss paid in an $s$-name part a finite nonnegative value $w(s)$ with $w(14)>0$. Count the first physical loss of an old meeting along each descendant path, provided it falls in the first $R$ payments of the previous loss's whole family, paying it once when it is first observed. For every $R\ge2$ there is no such price with

$$ \mathbb{E}\!\sum_{\text{first losses}}w(\text{paying size})\ \le\ w(s) $$

at every reachable starting loss. This also holds at $R=3$ when only starting losses genuinely reached from the original 35 with three-service links are tested. It applies to this enlarged physical test, which includes losses independent of the preceding marked loss. The proof joins two different preparations. The [nested genuine gains](nested.md) force $w$ unbounded; the following ordinary parts force it bounded on every sufficiently large even size. No monotonicity of $w$ is assumed.

## Reach every large even starting size

Use an integer $k$ and $\ell\in\{0,1,2\}$. Start with a mixed six $D$ of effective parity $q$. Double an original pair for issue $A$ and then pay an original from the remaining four against a member of $A$, issuing $B$. At even entrance the result is three ordinary mixed groups $X_3,A_5,B_6$ at a fixed total. At odd entrance the three $X$ names are free apart from the total, with $A_5,B_6$ still mixed. Indeed, after the first double the original four must mix at even entrance and are unrestricted at odd entrance. The cross requires both values of the spent member of those four, and both values in $A$. [Two exact entrances](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws)

Make two crosses of distinct unused members of $A_5$ and $B_6$. This leaves an ordinary triple and four, and two full mixed sixes, besides the untouched $X$. Repeat $k$ batches of three disjoint crosses of two currently full sixes. Each batch replaces two sixes by two triples and three whole sixes. There are now $2k+2$ triples in all, the ordinary four, and $k+2$ ordinary sixes. Keep one full six $S$. On each other full six perform its four-payment odd test, which fixes its effective parity to one and separates its private factor. All these tests can hold together at either entrance, with the remaining ordinary groups fitting the total. Double two slots in each of $\ell$ ordinary triples distinct from $X$. Each double issues an independent mixed even six and leaves one free singleton in the main part. This ordinary construction keeps its earlier work on both entrances. [Private odd test](../../OFFERED-RETURNS-20261214-001/positive/proof.md#physical-opening-and-return) · [Preparing arbitrary numbers of triples](../../PRICE-THE-SIX-20261215-001/checks/general.md#why-the-standalone-section-has-physical-menus)

The remaining part has

$$ s=6k+16-2\ell $$

names, with $2k+2-\ell$ actual mixed triples, one mixed four, $S$ and $\ell$ free names at their common total. Every sufficiently large even $s$ occurs. At the odd $D$ entrance the only change in the internal qualifications besides the total is that $X$ is unrestricted. This description gives the whole part: all member pairs can flip together while the unaffected letters of each implicated mixed group fit one total. There are ample spare groups.

To reach the test from fixed 35 with actual causal links, perform these $8+7k+\ell$ private payments on the guarded issue $D$ in the [three-service entrance](nested.md#a-genuine-entrance-from-the-same-fixed-loss-and-its-cost), with its first additional private payment for creating $D$. The final $Y$-against-$R$ payment detaches this entire even $s$-name part. Its rival $Q_1,Q_2$ saves the source watch and gives the full odd-$D$ section at one exterior by fixing the residual $R$ opposite. Immediately in the separate part pay $e_s$ by crossing one member of $X$ with a member of $S$. Actually this detaches the two remaining $X$ names as an opposite pair. In the odd-$D$ section they stay free at the total. One of them can still flip with a member of the ordinary four, whose remaining tail can be kept mixed. The same named watch was possible before this payment in both versions. Thus $e_s$ is itself genuinely reached. The exact prescribed entrance through $e_s$ has the positive product price in the cited entrance with $d=9+7k+\ell$ private slots. These are differently prepared histories, all from the one 35.

## The two competing family draws

After $e_s$ its entire family is the detached pair and the continuing part of size $c=s+2$. The latter contains $t=2k+1-\ell$ ordinary triples. All its other $a=c-3t=15+\ell\le17$ names are the ordinary four, a five, the new six, and the free singletons. Denote the whole-family size by $N=s+4$. On its first service:

* A main payment involving a triple and a different holder, including a free singleton, separates that triple's two surviving names from old outsiders. It gives a physical first loss at prepayment size $s+2$. This includes a cross of two distinct triples, which costs one payment even though two opposite pairs separate.
* A double in a triple occurs with probability $D=6t/[N(c-1)]\le2/N$. It fixes its fresh six even. Its one old survivor is free at the main total, and all the other old survivors are still in the same main part as that free name. Hence this division has **no** old meeting loss. It leaves the continuing main at size $s$ with $t-1$ triples.
* The separate pair redeems with probability $P=2/N$. This loses no old meeting. The main stays at size $s+2$.
* Main pairs using no triple have total probability $V=a(a-1)/[N(c-1)]\le272/[N(c-1)]$. Discard all their possible successes for this lower estimate.

These classes exhaust the first draw. After a triple double or a pair redemption, use a second family service which pays in the main using a triple and a different holder. This has conditional probability at least

$$ 1-\frac{10}{s+8}-\frac{18\cdot17}{(s+8)(s-1)}. $$

Indeed, the other parts have at most eight names, main doubles of a triple cost at most $2/(s+8)$ and the main now has at most 18 nontriple names. The resulting physical loss is first on its main descent in both cases. Its acting size is exactly $s$ after a triple double and exactly $s+2$ after a pair redemption.

Let $A_s$ be the probability just counted for a first loss at $s+2$, and $B_s$ the probability counted at $s$. For every even $s\ge400$ these disjoint events satisfy $A_s\ge1/2$ and

$$ 1-A_s-B_s\le \frac{272}{s^2}+\frac4s\frac{11}{s}\le\frac{316}{s^2}.$$

The hypothetical price must therefore satisfy $w(s)\ge A_sw(s+2)+B_sw(s)$. Rearrangement gives

$$ w(s+2)\le\left(1+\frac{632}{s^2}\right)w(s). $$

Iteration bounds all even $w(s)$ for $s\ge400$, since the sum of $1/s^2$ over these sizes is finite. Every candidate is charged at its service, even when another service in its family follows before the older source's allowance ends. Requiring that candidate to remain unused at the end of the older window would instead miss a currently continuing path.

On the other hand, the [nested first-loss construction](nested.md#a-lower-bound-keeping-every-competitor) has, already using only the first two family services on every internal link, an unbounded expected number of terminal losses with paying size exactly 14 as the prepared starting height increases. All are physical first losses along their respective descents, and in that construction the links even have matched legal rivals. Applying the proposed inequality successively would bound their total expected value by $w(14m^t)$, contradicting boundedness and $w(14)>0$. With the allowed three-service entrance all its internal counted parents are genuinely reachable from fixed 35: select any particular physical finite prefix of the construction and its indicated rival chain. For gaps above two the lower bound uses just the first two services and remains valid. At gap two the conclusion here ranges over all reachable starting losses, without a claim that their long entrance from 35 used only two services per link.

This obstruction rules out a size-only step estimate for *all physical first losses*. In the ordinary preparation the bulk of the freshly separated pairs come from triples already present before $e_s$; the counting argument does not say their separations were caused by changing $e_s$. Pricing the actual comparison or tracking which groups were already prepared may therefore give a different conclusion. The proof gives no supercritical class of repeatable types.

## No fixed number of generations repairs a size-only price

More strongly, fix any integer $L\ge1$. No such $w$ can bound the expected sum of the values of the **$L$th generation** of these first physical losses by the starting value, at every required source. This concerns any fixed $L$ independent of size. The proof still uses at most two whole-family services per physical link.

Start at $e_s$ as above and continue in its main part. A normal service pays names in two distinct ordinary triples in the main. It is an old loss, puts aside two opposite pairs, and adds four names, so the continuing main's size is unchanged. With no departures from this rule, the prepayment size of each of the next $L$ losses is $s+2$. Count also the histories making just one of the following departures anywhere up to the $L$th loss.

* A service in a separate part of the current source's family. Before a first departure these parts are only its one or two released pairs. Redeeming one consumes a service and leaves the main unchanged. Require the next service to be normal to make this link within two.
* A double inside a main triple. Its independent even receipt leaves a continuing main two smaller, with all old survivors in that main still able to meet. This pays no old loss, so require a normal service next.
* A cross from a main triple to a different, nontriple name in the main. Before a first departure the nontriple names lie in ordinary groups of size at least four or are free singletons. Exactly the old triple's opposite pair separates. A growing number of other ordinary triples support the common total in both orientations; the new issue and all remaining ordinary groups stay in the main. This is the next old loss and increases the following continuing size by two.

After one listed departure require only normal services, stopping as soon as the $L$th main loss is observed. Payments anywhere outside the *present* source's family remain unrestricted. For example a previous source's two pairs that were already separate before a new main loss are outside that new loss's clock. The counted target at every link is first along its actual descent. Its paying size at generation $L$ is among $s,s+2,s+4$, including a possible departure at the last service itself.

Uniformly over prefixes of this test, at most $L+1$ services are inspected before it either succeeds or fails. After normal services and at most one listed departure the main has $s+O(1)$ names, all but $O_L(1)$ of them in intact ordinary triples, and the rest of the currently charged family has $O_L(1)$ names. Indeed each normal payment removes just two triples and adds one full six. The one departure introduces at most one additional fresh six and a bounded number of singletons, other ordinary names or separate parts; each new marked source starts charging only its own daughters. The chance of any nonnormal service on such a prefix is therefore $O_L(1/s)$. Before a first departure the only unlisted nonnormal possibility is a pair of nontriple names in the main, with probability $O_L(1/s^2)$. The probability that this is the first departure, or that a second nonnormal service occurs after a listed departure, is $O_L(1/s^2)$ altogether. For the latter statement sum the two conditional estimates over the at most $(L+1)^2$ ordered positions. Thus, writing $p_0,p_2,p_4$ for the disjoint success probabilities at the three respective increments, there are constants $K_L,C_L<\infty$ such that

$$ 1-\frac{K_L}{s^2}\le p_0+p_2+p_4\le1,\qquad p_2\ge1-\frac{C_L}{s} $$

for every sufficiently large even $s$. In particular the time at which a delayed payment is charged cannot conceal work in an older sibling that still belongs to its current family.

A proposed $L$-generation inequality would imply

$$ w(s)\ge p_0 w(s)+p_2 w(s+2)+p_4 w(s+4).$$

Remove the possible hold by dividing by $1-p_0\ge1/2$ for sufficiently large $s$. Interpret the resulting coefficients as probabilities on an auxiliary increasing sequence of sizes, with the remaining mass assigned to termination. At size $s$ the termination probability is at most $2K_L/s^2$ and the probability of jumping four is at most $2C_L/s$. These transitions combine **size inequalities available from separately constructed sources**. They make no assumption that a physical child has become the same ordinary preparation as $e_{s+2}$.

Start the sequence at a large fixed even $s_0$ with $\sum_{s\ge s_0}2K_L/s^2\le1/4$ and $2C_L/s_0\le1/4$. Each size is visited at most once. For any larger even $b$, termination before reaching or passing $b$ costs at most $1/4$ by the sum bound. The sole way to pass $b$ without hitting it is to jump four from $b-2$, of probability at most $1/4$. Thus every such $b$ is hit with probability at least $1/2$. Iterating the nonnegative inequality to first reaching or passing $b$, for at most $(b-s_0)/2+1$ steps, gives $w(b)\le2w(s_0)$. This bounds every sufficiently large even size, including sizes at which a hold was possible in the original inequality.

Apply the [genuine nested construction](nested.md#a-lower-bound-keeping-every-competitor) at prepared heights that are multiples of $L$. Its paid terminal fourteens are physical first losses at every link of their descents. Each counted child's future is fresh when its parent returns it. The presumed $L$-generation inequality can therefore be iterated on these sufficient histories in batches of $L$, including all competitors and retaining only this subset of outputs. Their unbounded expected count forces the starting values unbounded, contrary to the preceding common bound. A test that adapts its depth to the type or carries the actual earlier comparison is left open.
