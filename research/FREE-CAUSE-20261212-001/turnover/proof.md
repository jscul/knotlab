# How long can the six made by a payment stay unused?

**Theorem.** Under a uniform eligible first name then a uniform partner, every name goes eventually, almost surely. Yet almost surely only finitely many payments can be withheld on their actual later names all the way until every name present immediately before the payment is spent. More strongly, fix $\epsilon>0$. For every sufficiently late payment numbered $t$, every literal omission test with all subsequent inputs retained still has more than $t^{2/3-\epsilon}$ old survivors, almost surely. Under uniform legal pairs, almost surely some names remain permanently. Neither statement requires commitments about what the next loss looks like or when to test it.

**Nearest result.** The [earlier preference](../../MOVE-CHOICES-20261212-001/lasting/renewal.md) reserves each public payment's six through its own test and can replace all preceding names by then. The [overlap obstruction](../../MOVE-CHOICES-20261212-001/free/overlap.md) concerns one way of replacing them. Here the price follows from the intervention alone.

## A literal omission means a race

Use the [two backward completions](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything). Omit one actual birth $e$ at $(x,y)$ with fresh six $D$. If any later retained input comes from $D$, the test is undefined on the same names. Otherwise all later births are automatically legal in the omission. In fact the update for $e$ commutes with every such birth. They use disjoint input and output names, and the conjunctions over both old orientations commute. Both orders give the same missing relation after both births. This calculation also makes sense for an empty missing relation, which stays empty forever. Move $e$ to the end. Every intervening prefix still has a nonempty missing relation since the actual end does. This proves legality. It applies unchanged to any further proposed list that works on the actual history and does not use $D$.

For a new loss at $f$ we test a pair $p$ whose two names survive $f$. On the history with $e$ omitted just before $f$, the three payments $e,f,p$ are then possible in every pair but impossible together, whenever the earlier omission restores the meeting. Indeed $ef$ is actual, $ep$ expresses that $p$ was available, and $fp$ is the restored proposal. All their inputs are disjoint. Conversely these three tests with the common later rows give exactly the claimed loss with restoration. This is a relation among **proposals**, with no assertion that the process asked for the refused proposal.

Hence a link $e\to f$ cannot mean that the omission makes a retained actual move impossible. It tests the change to a *different* possibility. It is also stronger than common ancestry. Each link uses its own omitted history. No common intervention erasing the entire line is assumed. The later event can be chosen after observing the complete history.

## Uniform first name

At a cut with $N$ names the [complete menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) are disjoint. Each has fixed parity and is even in size by complementation, so every name is eligible. In a menu of size $c$, each name has probability $1/N+(c-1)/(N(c-1))=2/N$ of being used at the next draw. Since $N=8+4n$ after $n$ births, the probability of avoiding a fixed living name forever vanishes. Take the countable union over its possible birth and slot.

Fix $e$ and mark the $m$ other names surviving its payment. At each new draw let $r$ count the still-living marked names and let $\Delta$ be the number removed by that draw. Until the six $D$ are first touched, the conditional expected value of $\Delta$ is $2r/N$. The conditional chance of touching $D$ is at least $6/N$ just by first choices. For integers $r\ge0$ put
$$
                  F(r)=\frac{48}{(r+2)(r+4)(r+6)} .
$$
It is positive, decreasing and convex on $[-1,\infty)$, by differentiating the product of reciprocal factors. For $r\ge1$ and $\Delta\in\{0,1,2\}$ with $\Delta\le r$,
$$
 F(r-\Delta)-F(r)\le \frac{\Delta}{2}[F(r-2)-F(r)]
                   =\frac{3\Delta}{r} F(r).
$$
The extension to $-1$ only bounds the chord at $r=1$. Give the test value zero when any of $D$ is used, even if that draw also spent a marked name. Stop with value $F(r)$ the first time $r\le b$ for an integer $0\le b\le m$ with $D$ still untouched. At each live step the expected increase is at most $6F(r)/N$ and the killing event subtracts at least $6F(r)/N$. The expected stopped value through any finite time is therefore at most $F(m)$. On reaching the target it is at least $F(b)$. Taking the increasing union of finite hitting events proves
$$
   \Pr(\text{reach }r\le b\text{ before touching }D\mid\text{history through } e)
            \le\frac{(b+2)(b+4)(b+6)}{(m+2)(m+4)(m+6)} .
$$

This also holds for any specified subset of $m$ survivors fixed at that cut. For all older names $m=4t+2$ at payment $t$ beyond the seed. With $b=0$ the bounds sum. With $b=\lfloor t^{2/3-\epsilon}\rfloor$ the bounds are $O(t^{-1-3\epsilon}+t^{-3})$, also summable. The probability of any such success after a given time is bounded by the tail sum, tending to zero. This covers arbitrary retrospective matching of loss times on actual names. A comparison requiring only a few specific old names to go has no such summability guarantee.

## Uniform legal pairs

Almost surely some strict separation takes place. Until one does, all names occupy one complete menu. From any fresh six, wait for the next touch or separation. Avoiding both forever has probability zero by the same divergent sum. If a touch is a cross with an outside name, the remainder is mixed, since each orientation of the removed letter must work. This persists through arbitrary outside births, by the same two-completion rule. Conditional on a touch while still in one menu with $s=6,5,4,3$ survivors, at least half the touching pairs are crosses. Indeed the counts are $s(N-s)$ and $\binom{s}{2}$, with $N\ge12$. Four such touches force a separate opposite pair. A separation earlier during the wait also suffices. If a same-group double spoils this attempt, restart from its new six unless already separated. The chance of no separation in $k$ trials is at most $(1-2^{-4})^k$.

Upon separation take the two disjoint nonempty factors, combining other factors with one of them. No subsequent draw can cross them. By the [one continuing part theorem](../../EIGHT-MAKERS-20261211-001/clock/proof.md#comparing-any-two-descendants) at most one of those families receives infinitely many draws. The family that eventually stops has at least one permanent name because each of its draws increases its size by four. The argument covers any finite separation time and hence the first one. This alone would not exclude repeated local losses in the continuing part. A [separate argument](pairs.md) deals with their dependence.

## Scope

The [nine-birth comparison](../more.md) and an ordinary cross can test an omission while many older names remain. Under the first draw every one of those survivors still goes in the long run. That weaker sense of continual replacement is genuinely different from clearing a whole cut before the next causal test. Under either draw any claim that a single birth keeps its literal omission test valid forever would need its fresh six left untouched forever, which conflicts with eventual spending of those six. No conclusion about a test that changes later names follows.
