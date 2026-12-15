# Two earlier losses in one part, with every fourth use admitted

At one reachable opening there are exactly two issued groups on their fourth single use. Both groups belong to the same part. Every available partner outside the group counts. When exactly one group pays, the full distribution of part sizes after payment and the size of the part containing its new six are the same for both groups. The first difference in the anonymous payment record is detectable at the third payment counting the fourth use itself, even when each of the next two payments uses its predecessor’s issue. The difference survives spending both sixes issued by the earlier losses. A finite calculation also finds it after hiding which earlier loss came first. [Chronology and complete prices](ages.md)

## Opening from the eight

A word is mixed when it contains both letters. Write $p$ for parity. In the seed missing words are mixed and even. Take three original names, pay the first two to issue $T$, then pay the third with one member of $T$ to issue $B$. The surviving five of $T$ and six of $B$ must each mix. Their total parity $y$ equals the sum of the three original letters. A backward filling making all three letters $c$ exists exactly at $y=c$. Indeed the second payment fixes the used $T$ bit upon setting the third original to $c$. The first two can then both equal $c$ exactly when $p(T)=1$. Do this on two disjoint original triples, leaving two raw singletons $x,z$. Backward fillings of the triples are independent at their fixed outputs. The whole remaining requirement is that exactly two of $(y_L,y_R,x,z)$ equal one. [Three-input calculation](../../WHICH-SEPARATION-20261214-001/reverse/branches.md)

Call the two sets of ordinary mixed groups the two sides. Each side contributes its total parity up to a known offset. Two names within a side can meet at fixed side sum. For two names in different entries of the four-entry table, choose opposite values in those entries and opposite values in the remaining two. There are then two compatible orientations. Each ordinary group on a side has at least three names, so a chosen member can flip with a mixed remainder. Other groups allow either required side sum. Thus the two sides and the two raw names form one complete paying part. These arguments apply with either offset on either side.

On each side cross the five and the six three times using different original members. Denote the three new groups by $F,G,H$ in order. A private cross requires the two remainders and the new six to mix, changing only the side offset. At the third cross $e$, the last two of $T$ separate as an independent opposite pair. The side now contains $B_3,F_6,G_6,H_6$, the subscripts giving sizes. The first two crosses removed no surviving meeting. On each side cross $F,G$ for $K$. On side $U$ cross $F,G$ again. On side $V$ cross $F,K$. The sides now have the profiles below. Each contains all its indicated mixed groups at either side sum. [Private cross and double identities](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

| Opening | Side $U$ | Side $V$ | Whole paying parts |
|---|---|---|---|
| After 14 payments | 3,4,4,6,6,6 | 3,4,5,5,6,6 | 60,2,2 |
| After 24 payments | 3,4,4,5,5,5,5,6,6 | 3,4,5,5,5,5,5,5,6 | 88,2,2,6,6 |

For the second row, pay four singles of each primary issue $H$ against an old whole six and then each preceding new six, and redeem its remaining opposite pair. The two independent sixes outside the common part are mixed even. Those ten payments completely spend both primary issues, retain both triples and add four mixed fives in place of one six on each side. Before the ten, $y_i$ equals the present side parity. After the ten it is the opposite parity on both sides. All prices of the displayed words are products of $2/[N_j(c_j-1)]$, with $N_j=8+4j$ and $c_j$ the paying part before that row. The two private preparations may be performed in either order. Reversing their order puts the other primary first while preserving the completed unmarked relation. All probabilities below use the unrestricted eligible-first drawing.

## Which parent qualifies

Let $f$ be the next free payment. For a fourth use of $B$, watch the meeting between an unspent member of $B$ and a survivor in another mixed group on its own side. Use an outsider outside the group of the other payer at $f$. The actual fourth use forces $B$'s last two members opposite. Replace its earlier $e$ by a legal cross on two other surviving groups of that side. On the displayed words these can be the issues $F,G$, choosing slots unused in all the later named rows and in the watch. The earlier loss itself is certified by a survivor of $T$ and a survivor of $B$, which remain able to meet on that change. The same $f$ now leaves $B$ a mixed triple. The outsider can be chosen outside the two substitute slots and in a group still of size at least three. A spare group fits either required sum on the paying side, even if a raw name pays or the other side separates. Thus the watched meeting is possible before $f$ on both routes, disappears on the actual route and remains possible on the changed route. The issued slots, all other named inputs and their order are held fixed. A substitute use of a group reduced to three may itself release a pair when $f$ next spends from it. This is why the choice of outsider excludes that partner group.

Any successful earlier change for this watch must be among the first three singles of this particular $B$. Otherwise all four of its actual singles persist with the same payers, and its last two are necessarily opposite at every viable exterior. Hence $e$ is the only earlier loss for its watch. The two original $B$ triples are the only eligible groups at either opening. The nine pairs paying both groups are a single class of shared successes. Either earlier loss restores its own side's watch there. Changing just one cannot restore a meeting of the two surviving pairs with each other, since the other pair still has its four actual singles. An unrelated separation involving the raw names is a different watch. [Necessity for the same surviving meeting](../../AFTER-RESET-20261214-001/fourth/proof.md#locate-every-possible-earlier-cause)

## Exact payment laws

Write $n$ for each side's size and $s=2n+2$ for the common part. Among fourth payments of exactly one triple, the partner of each chosen triple member has $n-3$ possibilities on its side, $n-3$ on the other side and two raw choices. In order these produce a receiving part of size $s+2,s,n+3$. The full splits, in addition to the previously independent parts, are respectively $(s+2,2),(s,2,2),(n+3,n+1,2)$. A payment of both triples gives $(s-2,2,2,2)$. For a cross across the four-entry table, the two changing entries must be opposite and the unselected entries must be opposite. The latter release the raw pair when both paying entries were sides. If one paying entry was raw, the untouched side together with the unspent raw name forms a separate ordinary part. The paying side and the new six form an ordinary part. A private cross maintains the four-entry table. Each mixed remainder of size two leaves as its own opposite pair.

Let $D$ be the event that the two payments immediately *after* $f$ spend, at the second, two names just issued by the first. This event requires neither previous names nor part membership. Here $P_U,P_V$ condition on exactly the indicated side's fourth use at $f$. The joint, unconditional contribution for one side equals its $P(D)$ column times the common single-side probability.

| Side size | One specified side only | Both together | All other outcomes | $P_U(D)$ | $P_V(D)$ | $P(D\mid\text{both})$ |
|---:|---:|---:|---:|---:|---:|---:|
| 29 | $81/944$ | $9/1888$ | $1555/1888$ | $4322314358031157/288910887166715814$ | $2161184238824330/144455443583357907$ | $75/4148$ |
| 43 | $41/754$ | $3/1508$ | $1341/1508$ | $51248864981645119/5493610215120730248$ | $51249012902701973/5493610215120730248$ | $205/19224$ |

At either opening the single-side and shared probabilities are $6(s-6)/[N(s-1)]$ and $18/[N(s-1)]$. They include all competing pairs, including internal doubles and work in the outside parts. The differences $P_U(D)-P_V(D)$ are $-2866657/15303293986266$ and $-1720012289/63879188547915468$. They remain nonzero even after specifying that the partner belonged to the paying side. The distinct-arm comparison also differs. The raw-only comparison agrees.

The full anonymous law through two payments starting at $f$ agrees. The only old/new information in its second payment is how many of the six slots of $f$ pay and, if fresh slots have internal names, which slots they are. Their marginal chance of selection is uniform, and each two-slot event has price $2/[(N+4)(c-1)]$ conditional on their receiving size $c$. The distribution of $c$ agrees across the two sides. This proves first legibility at the third row for this record. Reversing the two private preparations ends at an isomorphic full relation and preserves its unconditional future law. It is the free selection among inequivalent roles at $f$ that correlates the realized parent time with $D$.

## Following the two consecutive issues

There is also a direct readout using the issue of $f$ itself. Let $g,t$ be the next two unrestricted payments and $D_*$ the joint event that $g$ spends exactly one member of the issue $W$ of $f$, and $t$ spends two members of the issue of $g$. All older partners and all uses at $t$ compete. Given a sole-side fourth use at $f$, the $U$ minus $V$ probability differences for $D_*$ are $-2/150326631$ before spending the two primary issues and $-5/6268941861$ afterward.

To see the general formula, if the partner at $f$ shortened a four to a triple, the next $W$-single has eighteen possible pairs that changed their receiving size from $r+4$ to $r+2$. These are the six $W$ choices with each of those three older slots. On a private fourth the slots in question are on $W$'s own side and $r=s+2$. On an across-side fourth the receiving part is ordinary and $r=s$. The raw choice at $f$ gives an identical law for the two sides. In the weighted reciprocal count below, the increment in either case is
$$
 \delta(r)={36\over(r-1)(r+1)(r+3)}.
$$
With $h_U,h_V$ the numbers of names in fours on each side, the two sole-side probabilities therefore differ by
$$
 {60(h_U-h_V)[\delta(s+2)-\delta(s)]\over(N+4)(N+8)(s-6)}
 = {-60\cdot216(h_U-h_V)\over
 (N+4)(N+8)(s-6)(s-1)(s+1)(s+3)(s+5)} .
$$
The marginal chance of a single $W$ use at $g$ is $12/(N+4)-60/[(N+4)(c-1)]$ at receiving size $c$. Its mixture is equal on the two sides. The conditional chance of the double at $t$ given that actual use consequently differs as well. This proves a difference in the free use of successive products. The entire anonymous event $D_*$ records two uses. The following subset also passes a new causal test.

### When the next use is itself a new dependent loss

Restrict the **score** to $g$ spending one member of $W$ and making a fourth single of an older group, with that group's survivor watch genuinely dependent on $f$. Every free draw still competes. On the sole-side paths this happens exactly when the other payer of $f$ came from a four $C$ and the older payer of $g$ is one of its three remaining members. Necessity follows from the fourth-single result: $f$ must have been one of the first three singles of the group suffering this new loss. Its $B$ payer already completed four, so only its other payer could qualify. All 18 $W$-by-$C$ pairs then work.

For sufficiency change $f$ to a cross between two other ordinary groups on $C$'s side. Choose groups disjoint from $B,C$, each of size at least four, and avoid the watched slots. This saves the original $B$ survivor watch. The changed $f$ issues $W$ into $C$'s side, and the identical $g$ remains legal. On the changed route it leaves $C$ a mixed triple, whose members can still meet other survivors of that side. On the actual route $g$ leaves an opposite pair and removes that same meeting. No change of $e$ alone can save this $C$ watch: $e$ paid members of $A$ and $B$, neither of which is $C$. If a changed route loses a required input, it also fails that comparison.

One can even retain the same $g$ and its subsequent issue-double on a route changing only $e$ and saving the $B$ watch at $f$. The original within-side alternative may have shortened $C$ and made $g$ illegal. Instead at $e$ cross between other groups on the two sides, avoiding $A,B,C$. Pick eventual survivors unused on the later tape. The root rule now releases the two raw singleton names as an opposite pair and keeps the ordinary groups in one fixed-parity part with the new $H$. Neither raw name pays on the path under test. All intervening private services and redemptions still work. In the common 40-name experiment each arm has at least four groups at $e$; in the opposite arm one can avoid the departing group, its future triple and $C$. On the explicit word the as-yet unprepared opposite arm can still have just its initial five and six. Take an eventual survivor of that six. The extra use may separate it at its last private cross but it is untouched afterward, since the scored path uses only one of the two final triples. The substituted groups on $e$'s own side can be kept at least three. At $f$, the changed $B$ retains a triple, while $C$ still goes from four to three. At the same legal $g$ its surviving pair still separates. The double using the next issue remains legal in each route. This exhibits the change of cause on one named continuation.

At paying-side size $n$, the two sole-side probabilities of such an actually reached $g$ are
$$
 {36\over(N+4)(s-6)}
 \left({h_U\over s+1}+{h_V\over s-1}\right)
 \quad\hbox{and}\quad
 {36\over(N+4)(s-6)}
 \left({h_V\over s+1}+{h_U\over s-1}\right).
$$
Indeed after a private $f$ the serving size for each $W$-by-$C$ pair is $s+2$. After a cross-side $f$ it is $s$. In the two explicit openings these chances are $358/183549$ versus $362/183549$, and $526/952389$ versus $530/952389$. One can also require the next $t$ to spend two of $g$'s issue. Multiply each contributing term by $30/[(N+8)(r+1)]$ for $r=s+2,s$ respectively, since $g$ grows that part by two. The resulting pairs of probabilities are $905/69381522$ versus $925/69381522$, and $1325/808895724$ versus $1345/808895724$. The common probabilities of a sole-side $f$ in the table above convert these to joint probabilities from the opening. Relative to the age-hidden cohorts in [the chronology calculation](ages.md), the early-minus-late differences are again the displayed differences times $2p-1$.

These probabilities refer to the actual matched survivor test, which needs the history to validate. The separate $D_*$ readout uses just three anonymous payment rows. Neither the double at $t$ nor every event counted in $D_*$ has been shown to be a third dependent loss.

## Census and general sign

For a part of size $m$ with $k$ names in clean triples, let $d(m,k)$ be the sum over all within-part pairs of $1/[(m-1)(u-1)]$, where $u$ is the size of the part holding the next issue. For an ordinary part the counts for
$$
  u=6,\quad m,\quad m+2,\quad m+4
$$
are respectively $k, k(k-3)/2, k(m-k), \binom{m-k}{2}$. A double in a triple separates its even issue. Each triple single releases an opposite pair. A double in a group of size at least four leaves a mixed new six $W$ with the guard “the residual is mixed or $W$ is even.” Choosing the even section permits every residual slot to flip, and mixing the residual permits each new slot to flip. Other intact groups can fit the required sum. This keeps all the names together even when the residual is two. An ordinary free singleton counts outside the triples for the same cross rule. An independent opposite pair has contribution $1/5$ and an independent mixed even six has contribution $1/3$. For total opening population $M$, the chance of $D$ is the sum of these contributions over its parts times $60/[M(M+4)]$.

Write $d_R(a,k;b,l)$ for the corresponding sum in the four-entry part with two mixed sides of sizes $a,b$, triple masses $k,l$, and two raw singletons. Put $c=a+b+2$. Within side $a$ use the same counts as for ordinary size $a$, but replace receiving sizes by $6,c,c+2,c+4$. Do the same on side $b$. Across sides, counting zero, one or two triple payers gives $c+2,c,c-2$. A raw payer with side $i$ gives $n_i+5$ or $n_i+3$ depending on whether the other payer is outside or inside a triple. For the two raw payers their new six is independently even, since the two old raw entries must be opposite. For each receiving size $u$ multiply its count by $1/(u-1)$, sum and divide by $c-1$. All the counts add to $\binom c2$.

Let $h_i$ count the names in four-member groups on side $i$, and suppose each side has exactly one triple. A private fourth use leaves a new triple precisely when the other payer came from a four. In a cross between sides, that same shortening adds a triple to the post-use ordinary part, in addition to the other intact triple. The raw contribution cancels. Therefore $P_U(D)-P_V(D)$ equals
$$
 {60(h_U-h_V)\over (N+4)(N+8)(s-6)}
 \big[d_R(n+2,3;n,3)-d_R(n+2,0;n,3)-d(s,6)+d(s,3)\big].
$$
This bracket is strictly negative for every admissible integer $n\ge6$. Direct substitution in the displayed multiplicities gives its negative times
$$
 Q(n)=5(2n+1)^2(2n+3)^2(2n+5)(2n+7)(n+4)(n+6)
$$
as $\sum_{j=0}^{6}c_j\binom{n-6}{j}$, where
$$
(c_j)=(7128900,9678870,9209412,5953104,2506752,622080,69120).
$$
All coefficients are positive. After clearing $Q$ the displayed counts give a polynomial of degree at most ten, so the eleven consecutive values in the forward-difference check determine it. Its leading ratio to $Q$ is $3/(10n^2)$. The tested $h_U-h_V=4$. After the spent entrance one can repeatedly cross a five and a six on each side, each time using the resulting five and new six at the next step. This adds four names and exactly one four to each side at every round, preserving the difference and both eligible triples. Slots used in the $e$ rival can be chosen among the final four survivors, and the watched outsider in another group. Thus the contrast persists at arbitrarily large finite prepared sizes, with magnitude asymptotic to $9/n^5$ without outside work. All births in each such word have their normal prices. This construction gives no positive-probability statement for following an infinite prescribed word.

If a symmetry of the full current relation interchanges two eligible triples while preserving the whole eligible set, every free draw and every subsequent anonymous observation transport through it, with equal prices. This gives an exact null when every fourth single of each side qualifies for its respective matched watch. With the same private preparation in both arms this null has two genuine parents. A current symmetry by itself does not transport causal qualifications defined by nonisomorphic pasts. The unequal construction compares two roles at the same opening and even controls their full size summaries after use. [Exact calculation](odds.py) · [Independent physical replays](../controls/two_triples.json)
