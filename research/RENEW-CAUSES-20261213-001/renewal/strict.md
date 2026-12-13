# A strict first-generation bound before any fours are paired

**Theorem.** At the [unpaired tip loss](unprepared.md) let $Y_L$ count **all distinct** later paid losses needing this one loss $G$, at any waiting times in the actual history. With a uniform eligible first name and uniform legal partner,
$$
             0 < \inf_L \mathbb E Y_L
             \le \limsup_{L\to\infty}\mathbb E Y_L
             \le \frac{1267}{1375}<1 .
$$
Only admissible sizes are intended. Thus for all sufficiently wide unpaired lists, the expected number of immediate causal children, including those that wait, is strictly below one. We give no effective first width for this assertion. A child need not start with another such list. No survival conclusion for arbitrary kinds of children follows.

## Charging separately without losing any watch

Refine the [coverage argument](../escape/unprepared.md). In the actual missing table, apart from the total and the intact receipt $D$, **keep the affected predicates separate**. Each is a predicate on its own current names. A double within a predicate adds its six to that predicate. A payment between predicates takes the intersection over both values of its input in each, then issues a new common mixed six. The last assertion follows because at either required input sum the two orientations realize both letters separately on each side. This is exact in the paid table. A predicate already necessary in the omission remains necessary under these operations. New mixing on the receipt is necessary under every omission permitting this payment.

A mixed group of size at least four need not be charged at its first single while it still leaves at least three. It keeps all one- and two-letter flips, so the local reconstruction with $D$ in the coverage proof applies. Thus each of the two fives can wait until its third single or an earlier internal double. Each original four waits for two singles or an earlier double, with permanent cancellation under the spoiler test. Through other payments these remaining groups stay complete in the menu containing $D$. If a payment triggers or touches two different lists we are free to count it on both. A newly released opposite pair is an independent part with no possible later cross to other parts. An ordinary single completing its release can cost at most **one** immediate payment. From then on the opposite pair gives only its own internal descendants. The original $P$ starts already separate.

The next service of a separate opposite pair beats use of $D$ with chance at most $2/(2+6)=1/4$ through arbitrary outside work. Its own payment loses no old meeting. The independent mixed-even six it issues has expected total number of later losses before expiry of $D$ at most $4/5$, [including all its descendants](../../FIRST-DEPARTURE-20261213-001/restart/proof.md). Thus $P$ costs at most $1/5$, and each release on singles costs at most $1+1/5$. An activation by a double costs at most six in conditional expectation, since it can issue at most nine current marks, then [half their number](../escape/unprepared.md#charging-the-services) pays all their later touches. This bound does not depend on whether a second predicate participates at some later draw. Tracking the affected groups separately means that an input in another list cannot start an uncharged change there.

## A finite set of distinguished names in a growing menu

For each fixed $d\ge0$ take an original four $R_i$ with exactly $d$ fours on its nearer end, breaking ties arbitrarily. Watch its own four, $D$, and the $4d+5$ old names on the nearer side, including the five at that end. Until the first use of any of these, they share a complete menu. After a single on the target with a name on the other side, its remaining triple still shares that menu with all the others.

At the first touch of the watched set, and at the second if appropriate, the chance two watched names pay together tends to zero with $L$. Here is a justification covering arbitrary delays. Follow services in the continuing menu. Certify its ordinary lists as in the [supply argument](../paired/lines.md#a-supply-in-the-same-menu). Initially $4L+16$ names are certified. Crossing two different certified lists cannot decrease the count, since a new six replaces at most two triples. Crossing one certified and one other also cannot decrease it. A double in one certified list costs at most six. No service on other predicates can separate two continuing certified groups, since they can exchange a letter flip and have independent mixing guards apart from the total. Up to the first fall below $2L$, the probability of a same-list double per service is at most $5/(2L-1)$. Over $\lfloor L^{3/2}\rfloor$ services the probability of such a fall tends to zero by the expectation bound on the number of doubles.

The menu at local step $a$ has size at most $4L+16+4a$. As long as a relevant touch is awaited the hazard from $D$ alone is at least $6/(4L+16+4a)$. The sums of these hazards tend to infinity both before $\lfloor L^{5/4}\rfloor$ and between that index and $\lfloor L^{3/2}\rfloor$. Thus a required first and second touch occur, or the test stops, except with probability tending to zero. At each such first contact the conditional chance of two watched inputs while the menu is large is $O_d(1/L)$ by direct pair counting. The same argument with three successive intervals of powers $L^{7/6},L^{4/3},L^{3/2}$ applies to a five and $D$. These bounds use observed stopping events, without conditioning the draw on subsequent success of the size estimate.

## Why the nearer side cancels the watch

Except for those vanishing collisions, a touch of the nearer side before the target's two singles cancels the target for good. In fact every other available name of that menu is then of the far side, propagating the side through payments on two of its names or through a payment of one of them with the first target name. Parts already separated can never send a name back to the menu. The opposite pair $P$ and its descendants stay separate. On the tape omitting $G$, fix its restored letters. For a purported constant remainder of $R_i$, undo any earlier single of that four with its spent letter fixed equal to the constant. At fixed original target letters the parity of the far side at entrance is its current parity plus a fixed shift. Each reverse payment on that side changes that parity by one and each reverse target single changes it by one plus the fixed spent letter. The nearer side is untouched until the crossing. This reasoning is on the entire family, including surviving names no longer in the menu. Hence the two orientations of the crossing toggle the entrance parity on each side. In particular the suffix $a_i$ toggles, whereas a constant $R_i$ requires $a_i=0$ in **both** orientations. This contradiction remains valid when the nearer side includes the tip five itself, since the restored tip letter is fixed. The now necessary mixing guard follows every later payment. [Earlier two-color calculation](../../REMEMBER-CAUSES-20261213-001/wait/proof.md)

With no collisions, the first touching name is uniform among the watched names. Thus for each fixed $d$ the upper limiting chance to activate by singles is at most
$$
 \frac4{4d+15}\frac3{4d+14}.
$$
The upper limiting chance of a double is zero. For either of the two fives, testing just against $D$, the corresponding bounds are $(5/11)(4/10)(3/9)=2/33$ and zero.

## Summing over the whole list

The [uniform arrival bound](unprepared.md#cost-of-registering-a-four) is a summable majorant independent of $L$ for either end at each $d$. The stronger cancellation used above can only reduce that count. The conditional cost of any one activation is at most six. Truncate to fixed distances from the ends, take the upper limit there, then send the truncation to infinity. This controls the sum over **all** doubles and all interior positions, including every alternative to the displayed pairings.

With at most two positions at each $d$ the resulting estimate is
$$
 \limsup_L\mathbb E Y_L\le\frac15+
 \frac65\left(\frac4{33}+24\sum_{d=0}^\infty
                    \frac1{(4d+15)(4d+14)}\right).
$$
For $x=4d$, $(x+14)(x+15)-(x+25/2)(x+33/2)=15/4$. Thus the sum is at most the telescoping sum
$$
 \sum_{d\ge0}\frac14\left(\frac1{4d+25/2}-\frac1{4d+33/2}\right)=1/50 .
$$
Substitution gives $1267/1375$. The positive lower bound was [paid separately](unprepared.md#a-physical-lower-bound-at-every-width).
