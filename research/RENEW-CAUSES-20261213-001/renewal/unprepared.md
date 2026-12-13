# Before making the triples, the expected number of actual children stays bounded

**Theorem.** Use the [tip loss](../paired/proof.md) $G$ on any list of $L$ fours at the even entrance. Start immediately after $G$, **before** the payments pairing off fours. Under uniform eligible first names and then uniform legal partners the expected number of all later payments directly needing $G$ is bounded by a numerical constant independent of $L$. All watches, all alternative payments and arbitrary waits are included. If $n_0=4L+18$ is the size of the entire resulting family, the expected number strictly after $t$ local services is
$$
                    O\left(\sqrt{\frac{n_0}{n_0+4t}}\right)
$$
with a uniform constant. In contrast, after the $L/2$ chosen pairings for even $L$, already the direct links witnessed on survivors of those triples have logarithmically growing mean. There is no contradiction. They condition on a preparation that growth must pay for.

**Nearest result.** The [earlier obstruction at a four](../../REMEMBER-CAUSES-20261213-001/wait/proof.md) applies to a particular survivor watch. The other supplier in the same payment can carry a different effect. We first cover [every physical loss](../escape/unprepared.md) by the union of marked predicates. We then pay for every addition to that union.

## Which fours need a price?

Write $D$ for the receipt of $G$. Initially track the original opposite pair and the two shortened fives, twelve names. While $D$ is intact, an original four is under consideration until its first internal double or its second single, whichever comes first. Such a draw activates its surviving list for counting. Cancel it permanently if before then an original four strictly to its left and one strictly to its right pay together, both of these other fours still wholly untouched up to that draw. These comparisons use the original list order of the specified preparation.

By the [coverage proof](../escape/unprepared.md), each restored loss must be at an activation or a touch of a tracked name. At activation add the old list (at most four names) before doing the usual update. On a double in the tracked names add the new six and remove both inputs, on a single remove the used name. Work confined to other predicates does not need to be tracked. An activation can add at most ten names beyond what would have been counted using the old marks. This allowance also covers an activation simultaneous with an old touch or a second activation.

## Cost of registering a four

Use services of the **whole** family, including all the earlier separated parts on every draw. Its size is $n=n_0+4a$ after $a$ services. While a candidate is pending, its four or three still mixed names, $D$ and all wholly untouched fours are in one complete menu of size $c$. Indeed these mixing predicates meet one another freely at the fixed total. The chance of any particular pair there on this service is $2/[n(c-1)]$. Birth histories outside this family are retained. They do not change this service law.

Let $d$ count the smaller number of other fours on the two strict sides of the candidate. The two end positions need only the bound one. For $L\ge64$ take $T=\lfloor L/16\rfloor$. During these first $T$ services at least $L$ slots on the larger side are still in wholly untouched fours, since at most two fours are touched per service. Before half of the $d$ smaller-side fours have been touched there are at least $2d$ such slots on that side. In this period $L\le c\le n\le6L$ and $c-1\ge L/2$. The following bounds hold at each cut, until a stopping event occurs.

* A cancelling cross has probability at least $d/(9L)$.
* Any touch of the target has probability at most $2/L$ by the two endpoint marginals. A double in the target has probability at most $6/L^2$.

Consequently a first or subsequent required single before cancellation and the other stops has probability at most $18/d$. This compares conditional rates by summing them at all still pending cuts, up to the first such hit, without assuming independent waiting times. Apply it again starting immediately after the first single. A double at any pending stage before the stops has probability at most $54/(Ld)$ by summing against the same cancelling rate. This bounds activation before the first stop by
$$
                         (18/d)^2+54/(Ld).
$$

Depleting half the smaller-side groups without cancellation takes at least $\lceil d/4\rceil$ payments touching then-untouched slots on that side. Given such a touch, the chance its other input is on the untouched larger side is at least $1/6$ by counting pairs in the complete menu. Thus this escape costs at most $(5/6)^{\lceil d/4\rceil}$. Remaining pending and undepleted for all $T$ services has probability at most $\exp(-d/288)$ by the cancellation hazard. These last two bounds also count **every possible later activation** on those histories.

Summing over $d$ gives a uniform finite bound on the expected number of activated suppliers. There are at most two positions at each $d$, the double term is at most $54/d^2$, and the other tails are geometric. For $L<64$ use the count of all original fours.

## All intervening draws and every later payment

Write $b$ for the number of tracked names at a cut while the comparison is live, zero after expiry. The rate convention here multiplies a probability by $n$. For safe doubles and singles on the **old** tracked names let the rates be $i,x$. Then $2i+x\le2b$ and the expiry rate is at least six. Ignoring new activations, the mean change in $b$ plus twice the number of safe touches, in rate units, is bounded by
$$
                        4i-x-6b+2(i+x)\le0.
$$
Adding ten units per activation restores the inequality with the new marks included. Sum to finite horizons and pass to the increasing counts of actual touches and activations. All such rates are on the original physical services. Thus the expected number of actual direct children is bounded by six plus six times the expected number of activations. This includes effects in another supplier and in parts already separated.

For the tail let $A_{>t}$ count activations after service $t$. At $T$, the expected number of still pending candidates is bounded by the two geometric tails above, including candidates that depleted the smaller side, and at most two end positions. From any cut, future activations require continued survival of $D$, whose first-name hazard alone gives
$$
 \Pr(D\text{ still untouched at }t\mid\text{history to }T)
 \le\prod_{a=T}^{t-1}(1-6/(n_0+4a))
 \le ((n_0+4T)/(n_0+4t))^{3/2}
$$
for $t\ge T$ on live histories. Hence $\mathbb E A_{>t}\le C(n_0/(n_0+4t))^{3/2}$ for all $t$, increasing the constant for the earlier interval.

The one-step expected tracked count **without** counting touches is at most $(1-2/n)b$ plus ten per activation, since $4i-x\le4b$. Iteration gives
$$
 \mathbb E b_t\le 12\sqrt{n_0/n_t}
       +10\sum_{j=1}^t \mathbb E A_j\sqrt{n_j/n_t},
 \qquad n_t=n_0+4t ,
$$
where $A_j$ counts new activations at service $j$. Group the summands by $2^l\le n_j/n_0<2^{l+1}$. Their expected activation counts in each range are $O(2^{-3l/2})$ by the tail just proved. The factors $2^{(l+1)/2}$ are summable against this bound, giving $\mathbb E b_t=O(\sqrt{n_0/n_t})$. Start the earlier cost inequality at time $t$ to obtain the claimed bound on actual later losses.

The estimate is uniform over width and other activity in parts already separate at $G$. It is neither below one nor a bound for every starting loss. For example the [paired preparation](turnover.md) changes the need for two single uses to a need for just one and makes the expected number grow. A new loss can also start with a different predicate altogether. The present cost cannot simply be multiplied along such changes.

## A physical lower bound at every width

Even before any preparation there is a uniform positive chance of a genuine later restoration. Start with the separate opposite pair $P$. Protect the two fives and $D$, sixteen names, while the family of $P$ receives four services. This has probability at least
$$
          \prod_{m\in\{2,6,10,14\}}\frac m{m+32}
$$
where the product is over those four sizes. Their family's service rate is $m$. The union of the competing touches has rate at most 32 by the endpoint marginals, and any intervening payments on other names are retained.

Redeem the pair and perform the first three local services in its mixed-even six. In the omission of $G$, the exterior can allow odd entrance at that six. Indeed fix an actual supporting word elsewhere. In all lifts to the original fours their combined parity is constant, since these exterior payments stay within that family of names and each reverses total parity by one. Each four is mixed in every lift. The actual fives remain mixed. Choose the two restored tip inputs so that $a_0=p(B)=0$ in the [entrance equations](../paired/proof.md#the-full-next-menu). The original pair can now take both equal orientations at one fixed exterior, permitting odd entrance. The [third-service calculation](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md) gives a distinguishing loss on a fraction $128/455$ of the local choices. The lower race factors apply independently of the identity of the local pair at each service. Thus their product times $128/455$ bounds the direct-success probability from below at every width. Together with the upper bound this gives order one for the expected direct count.
