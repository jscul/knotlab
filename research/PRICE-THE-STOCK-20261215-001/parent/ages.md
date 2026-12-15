# Chronology with the order of the two primary losses hidden

Use the [two sides of a single part](proof.md). Stop after the first two private \(T,B\) crosses on each side. There are eight earlier payments from the seed and all 40 available names still meet. In each side the current ordinary groups have sizes \(3,4,6,6\). One specified word reaching this entrance has its full seed probability
\[
 \prod_{j=0}^{7} \frac{2}{(8+4j)(7+4j)} .
\]
The seed names and those eight payments specify the start of this bounded test. There is no change to the drawing after it.

## Three services on each side

In the next six payments allow three private services on each side, in every order. At a service, the payers must be in two distinct ordinary groups of that side. Keep all possible slots. Retain the event that exactly one opposite pair leaves each side, that its payment \(e\) shortens the only triple eventually left on that side, and that the two resulting profiles are one each of \(U=(3,4,4,6,6,6)\) and \(V=(3,4,5,5,6,6)\). Neither side is assigned a type beforehand. The event counts its price including payments elsewhere, including any redemption of a recently departed pair that would prevent the event. All subsequent draws are free.

In a qualifying arm \(A\) is the group that releases an opposite pair at \(e\), \(B\) the other payer's group. The source watch uses surviving members of each. To verify the later fourth of \(B\), replace \(e\) by one cross between two other old groups of that same side. There are at least two such groups. Their surviving sizes immediately before the later \(f\) are at least four: only \(B\) has size three, \(A\) left at \(e\), and the only further departure admitted below comes from \(H\), which is issued at \(e\). Pick an eventual survivor from each, avoiding \(f\) and the watches. During the rest of the named prefix the two substitute groups now have one fewer old name apiece, always at least three. \(A\) remains mixed of size three and \(B\) retains one extra name. \(H\) is a fresh ordinary mixed six on both routes. Thus all prescribed later payments, including its redemption if present, remain legal. The receiving side sums may change offset, but they still fit the four-entry table. Through \(f\), use an outsider on \(B\)'s side outside the group of \(f\)'s other payer. At most one substitute group can newly release an opposite pair there. There are enough untouched groups to choose this outsider and realize the two orientations of the watch. Both source and later watch pass the literal same-input rival test. No other earlier loss among \(B\)'s first three uses exists on this event. Before these services its earlier singles, if any, were crosses with two mixed remainders of size at least three, preserving all surviving meetings. Thus the time referred to below is the time of an actual causal parent for this surviving meeting.

For an exact count, let \(r\) be the local rank of \(e\), and \(h\) the number of singles already spent from its issue \(H\) by the end of local rank three. The next table counts named local words, before interleaving and pricing.

| \((r,h)\) | \(U\) | \(V\) |
|---|---:|---:|
| (1,0) | 32,400 | 51,840 |
| (1,1) | 0 | 155,520 |
| (1,2) | 43,200 | 51,840 |
| (2,0) | 32,400 | 51,840 |
| (2,1) | 0 | 51,840 |
| (3,0) | 32,400 | 51,840 |

To reproduce the counts, start with the four labelled groups. For each of three turns choose an unordered pair of different groups of sizes \(a,b\), multiply its count by \(ab\), reduce each by one and add the issue of size six. Remove each new size-two remainder from the active groups. Kill any term with more than one such removal. At the one removal mark its other payer's remainder and its newly issued six. Retain exactly the terms with the prescribed profile and the marked remainder of size three. Tracking sorted group sizes and these two roles retains all multiplicities, including transitions between equal-sized groups. No missing-word calculation enters this recursion.

## Spending both primary issues

A longer event gives each side eight local turns. Its first three are as above. Its next four are singles whose first helper is an old whole six \(K\), followed each time by the immediately preceding issue. The fourth of these services must be the fourth lifetime single of \(H\). Thus \(4-h\) of the four non-helper payers are in \(H\), including the last. When \(h>0\), all the other \(h\) non-helper payers must come from one previously whole \(Q\ne K\). When \(h=0\), there is no nomination of \(Q\). The eighth turn must redeem \(H\)'s opposite pair. Admit every choice satisfying these conditions, in all interleavings of the two eight-turn words, including a redemption in one arm while the other arm has yet to prepare. Other services still compete. The two pre-\(f\) physical profiles are the same as the two spent profiles in the [opening table](proof.md#opening-from-the-eight) at every accepted endpoint. Indeed the changes due to the primary and \(Q\) remove one six in total from their size inventory, for each \(h\). The four successive helpers leave four fives plus a whole six in place of \(K\). The side gains 14 available names, the counts of fours and triples agree with their values at turn three, and an independent even six goes outside.

Let \(t\) be the number of whole sixes at local turn three, namely \(3\) in \(U\), \(2\) in \(V\). The three multiplicities for choosing old helper roles and the \(H,Q\) service pattern are
\[
 M_0=t-1,\qquad M_1=\binom t2+2t(t-1),\qquad M_2=3t(t-1).
\]
For \(h=0\), \(H\) itself is among the \(t\) groups. For \(h=1\) with \(Q\) first, the choice \(Q,K\) is unordered and no subsequent row identifies which was which. If the lone \(Q\) use is second or third, \(K\) and \(Q\) are distinguished. With \(h=2\) the two \(Q\) positions among the first three always identify \(Q\) and \(K\). To include slots multiply by the common \(6^4(6\cdot5\cdot4\cdot3)\) on each side. This is because \(H\) is used from size \(6-h\) through three, \(Q\) from six through \(7-h\), and every corresponding helper is a whole six. The last redemption has just one pair. Hence a complete physical word has been counted only once, including the initially ambiguous \(Q,K\) case.

## Interleaving prices and the null control

For type assignment \(U,V\), fix \(r_U,r_V\). Sum over every shuffle with those two ranks. At a prefix with \(i,j\) local turns already done, write \(P=40+4(i+j)\) and \(a=\mathbf1_{i\ge r_U}+\mathbf1_{j\ge r_V}\). For the long event put \(d=\mathbf1_{i\ge7}+\mathbf1_{j\ge7}\), \(v=\mathbf1_{i=8}+\mathbf1_{j=8}\); take both zero for the short event. The main size is \(c=P-2(a+d)-4v\). The next prescribed unordered pair has probability \(2/[P(c-1)]\), except at its local turn eight when it is \(2/P\). These denominators include every other accessible pair. Multiply along the shuffle and sum, recording which of its two primary turns came first. Multiply the sum by the local multiplicities above, sum over the two primary ranks, then double for the other assignment of \(U,V\). This is a finite exact recursion. For example the per-arm counts by primary rank for the long event, before the common slot factor, are \((842400,64800,64800)\) in \(U\) and \((1140480,311040,51840)\) in \(V\).

| Retained event from the common 40 | Full probability including either assignment | Probability that \(U\)'s real parent was earlier | \(P(D\mid\text{earlier only})-P(D\mid\text{later only})\) |
|---|---:|---:|---:|
| Three turns | \(49768585056/49746755534541065\) | \(105268493/230410116\) | \(28484723613205/1763016871278825733428\) |
| Eight, requiring \(H\) whole at three on each side | \(24621617640640008974553/3194535848596457712164970066707730411949475000\) | \(1/2\) | \(0\) |
| Eight, all \(h=0,1,2\) | \(10041378160774563619749/24019066530800433926052406516599476781575000\) | \(2465995878897655013915/4710770001351029846302\) | \(-15854339153263618999471283233/12538340213423601644839446387272016639\) |

To get the last column let \(p\) denote column three. Conditional on a single-side fourth, each side is selected with probability \(1/2\) irrespective of the preparation. Thus the age gap is \((2p-1)[P_U(D)-P_V(D)]\). The table conditions on the anonymous matched endpoint **and the stated preparation event**. Its right column can be read without revealing the assignment or the relative order. Through the two payments beginning at \(f\) the same comparison is exactly zero. To obtain an unconditioned joint contribution from the common 40, multiply each conditional age probability by the event price in column two and by the one-side probability of \(f\) in the opening table. Other outcomes, including the two-parent case, remain in the normalization.

The middle row is an intervention on the study's history filter. If both primary issues are required to stay whole at the cut, each of the three possible primary ranks has the same local multiplicity within a type. The shuffle is invariant under interchanging the ranks, giving an exactly fair order. All eight-turn endpoints have the same final inventory and logical relation up to renaming, regardless of the filter. Their unconditional anonymous future laws agree. What varies with the filter is the distribution of the joint observation of historical parent time and later use. This finite calculation does not condition only on reaching that unmarked relation by *all* seed histories. It gives no renewal theorem for a fixed cause.

Independent forward enumeration reproduced all three order probabilities. A seed replay also followed the two-prior-use option on both primary issues, with a common raw-name fourth payment after both redemptions. [Order check](../controls/private_orders.json) · [Two-prior-use replay](../controls/prior_two.json)

The [exact recurrence and odds](odds.py) ran with a 2 GiB cap. The three-turn pilot took 0.02 seconds and 12,952 KiB. The full timing calculation including both spending controls took 0.03 seconds and 13,052 KiB.
