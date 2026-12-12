# Tracking every fresh six through later choices

**Standard statement.** Every finite legal order of the [eight-name law](../instrument.md) admits the simultaneous description below of its exact missing words. It exhibits collections of $g_i$ names within each of which every physical pair is offered. Writing $W_i$ for the sum of group sizes minus two per group, the total weight after $n$ births satisfies

$$
W_n=2n+8-Z_n+2A_n+2R_n.
$$

Here $Z_n$ counts the names held outside the groups and explicit pairs, $A_n$ counts uses within a single group, and $R_n$ counts uses of an explicitly separated pair. The proof gives the changes of each collection, how many births can combine collections, bounds for the largest one, and a bound on the weight that later collections can acquire after a fixed stage.

**Nearest known result.** The [eight-name projection theorem](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) follows one collection of mixed groups, putting other names into an arbitrary predicate. The simultaneous description keeps every fresh six, permits dependence on the parities of different collections, and accounts for their changes even when a proposed pair uses different collections. The representation and bounds below are deterministic.

## Exact description of the missing words

Each birth consumes two currently available names and introduces six new ones. There are $8+4n$ available names after $n$ births beyond the seed. For a list $S$ write $p(S)$ for its parity and $M(S)$ for the condition that both letters occur. A collection $C_i$ is the disjoint union of nonempty groups $G_{ij}$ with $3\le |G_{ij}|\le6$. Besides the collections, keep a list $z$ of other names and a list $\mathcal P$ of disjoint, explicitly separated pairs. These lists partition all available names. The missing relation is exactly

$$
\left(\bigwedge_{P\in\mathcal P}M(P)\right)
\ \land\
\left(\bigwedge_{i,j} M(G_{ij})\right)
\ \land\
B\bigl(z,p(C_1),\ldots,p(C_k)\bigr).
$$

$B$ is an arbitrary joint predicate on the actual letters of $z$ and the stated parities. The physical allowed relation is the complement of this missing relation on the available list. At the seed take all eight names in $z$, no groups or pairs, and $B(z)$ the nonconstant words of even weight. Apply the following instructions to this one representation throughout. Further independent factors of $B$ may exist.

Fix the letters of the new six $V$, and write $u=p(V)$. The old measured list has a nonempty missing set of fixed parity. By the projection theorem, the new word is missing precisely when $M(V)$ holds and **both** assignments to the two consumed letters $x,y$ satisfying $x+y=1+u$ were missing in the old list. All parity expressions below are modulo two. A pair is offered exactly when two old missing words differ on just that pair. A legal birth thus keeps the displayed relation nonempty. All unchanged groups, old explicit pairs and unaffected arguments of $B$ carry through each instruction.

1. **Names of two distinct groups.** Shorten the two groups by one each. Each remainder must be mixed because each consumed letter takes both values in the two required completions. This condition suffices for the old group tests. When a remainder has size two, place it in $\mathcal P$. A mixed pair has fixed parity one, so its two orientations are independent of every other restriction. Let $d\in\{0,1,2\}$ count the pairs just separated.

   If the two groups were in the same collection, put $V$ in that surviving collection. At its old parity argument in $B$ substitute $1+a+d$, where $a$ is the new parity of that collection. Indeed the old inputs total $1+u$, the new six contributes $u$, and each separated pair has been removed from the collection sum.

   If the groups were in different collections $i,j$, combine all their surviving groups and $V$ into one collection of parity $a$. In the new predicate require the two old $B$ rows with $(p(C_i),p(C_j))=(t,1+a+d+t)$ for $t=0,1$. As $x,y$ run over the two required completions the two old total parities both toggle, and their sum is $1+a+d$. These are exactly the old rows required, even if one or both shortened groups leave no tracked remainder.

2. **One group name and one letter of $z$.** Shorten the group by one, require its remainder mixed, separate it if its size becomes two, and put $V$ in the affected collection. Remove the consumed letter from $z$. Let $d$ count the separated pair and $a$ be the new collection parity. Require both old $B$ rows in which the consumed $z$ letter is $t$ and the old collection parity is $1+a+d+t$, for $t=0,1$. The consumed group letter was $1+u+t$. This calculation keeps the dependence between the two changing old arguments.

3. **Two names of the same group $G$.** Remove this entire group from its collection. Keep the other groups of the collection together, and drop the empty collection if this was its last group. Put $S=G\setminus\{x,y\}$ in $z$ and start a separate new collection consisting of $V$ alone. Write $a$ for the parity of the old collection's surviving groups, using zero when there are none. Evaluate $B$ at the old collection parity

   $$
   a+p(S)+1+u
   $$

   and also require $M(S)$ or $u=0$. For $u=0$ the two old completions are opposite and both make $G$ mixed. For $u=1$ they are $00,11$ and both work precisely when $S$ itself is mixed. This includes $|S|=1$, which forces $u=0$. Keep the entire remainder in $z$ even when the actual predicate has additional factors.

4. **Two letters of $z$.** Remove them from $z$ and give $V$ a new collection of its own. In $B$ require the two rows having the consumed letters $(t,1+u+t)$ for $t=0,1$ with all old collection parities fixed. At the first seed birth this gives $M(z')$, $M(V)$ and $p(z')+u=1$ on the two residual sixes. Our bookkeeping keeps the old six in $z'$.

5. **The two names of one $P\in\mathcal P$.** No use of just one member of $P$ is offered. Such a two-letter flip would leave $M(P)$ false in one of the two old words. Using both members of $P$ is always possible since the other restrictions are independent and have a satisfying assignment. Remove $P$ and start a fresh collection on $V$. Keep the old $B$ and impose $u=0$. The two opposite old completions are exactly what the old pair admits. The fresh six at this particular birth is an independent mixed even factor.

These cases exhaust the physical pairs, including two names whose respective explicit pairs are different, which are refused. Each displayed update enforces both and only the two required old rows, giving the invariant by induction. Combining collections in case 1 refers to the parity arguments in this bookkeeping. It does not join previously separated factors of the missing relation. New collections in cases 3 and 4 can still have joint restrictions with others through $B$. An earlier combination is never undone into its original collections. Groups may subsequently shrink, be removed, or begin new collections on fresh names.

## Exact offers and the changes in weight

Every pair inside one collection is offered, for every reachable predicate $B$. Fix attainable values of $z$ and the collection parities. For names in different groups of the same collection, choose mixed remainders and choose the two consumed bits with the required total parity. Flipping both keeps those remainders mixed and the collection parity fixed. Within a single group choose the two bits opposite and adjust the group remainder, which has at least one place, to meet the target parity. Both opposite completions make that group mixed. A mixed group of size at least three can realize either parity.

For two different collections a physical cross-pair is offered exactly when, for fixed $z$ and other parities, $B$ admits a pair $(a,b)$ and its simultaneous flip $(a+1,b+1)$. One can choose both group remainders mixed and then choose the consumed letters separately to realize the first two parities. Flipping those letters realizes the other two. For a group and a $z$ letter the same test applies to their collection parity and that letter. A pair of $z$ letters uses the old two-letter flip test on $B$ with the collection parities held fixed. Thus the guaranteed within-collection counts need no independence assumption about offers between collections.

For each live collection put $b_i=\#\{G_{ij}\}$, $g_i=\sum_j|G_{ij}|$ and $W_i=g_i-2b_i$. Write $W=\sum_iW_i$, $g=\sum_i g_i$, and $L=\max_i W_i$, with $L=0$ at the seed. Each group contributes its size minus two, so

$$
\tfrac32 W_i\le g_i\le3W_i.
$$

Shortening a group reduces its weight by one, also when its two remaining names are separated. A fresh six adds four. All counts start at zero before the first birth.

| Consumed names | Weight of affected continuing collection | Change in total $W$ | Change in $Z=|z|$ |
|---|---|---:|---:|
| Different groups of $i$ | $W_i+2$ | $2$ | $0$ |
| Groups of different $i,j$ | $W_i+W_j+2$ after combining | $2$ | $0$ |
| Group of $i$ and a $z$ letter | $W_i+3$ | $3$ | $-1$ |
| One group of size $s$ in $i$ | $W_i-(s-2)$, plus a new collection of weight $4$ | $6-s$ | $s-2$ |
| Two $z$ letters | New collection of weight $4$ | $4$ | $-2$ |
| One explicitly separated pair | New collection of weight $4$ | $4$ | $0$ |

In particular total weight never decreases, but a particular collection can lose four at once. Denote cumulative counts of same-group uses by $A$, of separated-pair uses by $R$, of group and $z$ uses by $H$, and of two-$z$ uses by $J$. Then

$$
 Z=8+\sum_{\text{same group}}(s-2)-H-2J,\qquad
 W-2n=H+2J+2R+\sum_{\text{same group}}(4-s).
$$

Eliminating $H+2J$ proves the stated identity. In particular $0\le Z\le8+4A$, $H+2J\le8+4A$, and $-2A\le W-2n\le8+2A+2R$.

Let $Q$ count combinations of two existing collections, and $T$ count same-group uses that emptied the old collection. A *new* collection for this count is created exactly at a same-group use, a two-$z$ use or a separated-pair use. A fresh six added to an existing or combined collection does not create a new collection. The number of live collections is exactly

$$
 k=A+J+R-Q-T.
$$

Hence $Q\le A+J+R$. A draw is **internal** when both names are in the same current collection, including a same-group use. The number of all other draws is $Q+H+J+R\le8+5A+2R$. The count $R$ increases when an explicit pair actually acts, which can be arbitrarily long after it separates. At stage $n$ the number of available same-group offers is $\sum_{ij}\binom{|G_{ij}|}{2}\le5g/2$. The number of offers using an explicitly separated pair is exactly $|\mathcal P|$. Their sum is at most $5(8+4n)/2$.

## The largest collection and the cost of internal errors

Having $s$ names contributes $4-s$ to $g_i-2W_i$. Write $e_i=(g_i-2W_i)_+$, $E=\sum_i e_i$. Shortening a group increases its signed contribution by at most one. A size-three group leaving as a mixed pair loses its contribution $+1$. A new six contributes $-2$. Combining two old collections therefore cannot increase their combined positive parts, even when two groups shorten. Within one collection a different-group use and a group with $z$ also cannot increase its positive part. Removing a whole group at a same-group use increases the old collection's signed discrepancy by at most two, while the new collection has zero positive part. Other new singleton-six collections likewise add none. Thus

$$
 E\le2A,\qquad
 \sum_i g_i^2\le 2L\sum_i g_i+3LE\le4LW+5LE.
$$

For the first inequality on the squares, multiply $g_i\le2W_i+e_i$ by $g_i$ and use $W_i\le L$, $g_i\le3L$. For the second use $\sum_i g_i\le2W+E$. Individual collections can have $g_i>2W_i$, so a pointwise bound by $2W_i$ would give an unjustified denominator.

Fix any largest collection $m$ using only the current history. Its internal different-group offers number at least $g_m(g_m-6)/2$, since each name has at most five same-group partners. The total number of internal offers is $\sum_i\binom{g_i}{2}$. Conditional on a uniformly chosen eligible unordered pair being internal at this stage, the share belonging to different groups of this chosen largest collection is at least

$$
 \frac{g_m(g_m-6)_+}{4LW+5LE}.
$$

Such a use raises the new maximum by at least two. The maximum can fall only on a same-group use of this chosen collection, by at most four. If $g_m>6$, there are at most $5/(g_m-6)$ such adverse offers per internal different-group offer of $m$. If the cumulative counts $A,R$ are $o(n)$, the deterministic bounds give $W=2n+o(n)$, $k=o(n)$, $L\ge W/k\longrightarrow\infty$, $Z=o(n)$, $E=o(n)$ and all but $o(n)$ draws internal. The displayed share is consequently at least $(9/16-o(1))L/W$. This share conditions on the *current* draw being internal. The count of previous internal draws supplies no such condition on the next draw.

For following one collection through a wait, a **hit** here means any draw using at least one of its names. Every intervening nonhit preserves its $g_i,W_i$ and all $\binom{g_i}{2}$ of its internal offers even when $B$ changes. On a hit combining two collections, continue with the entire combined collection. A different-group internal hit or a combination increases its weight by at least two, and a $z$ hit by three. At a same-group hit keep only the old remnant as its continuation, losing at most four, or ending it if empty. At every waiting stage the fraction of same-group offers among all hitting offers is at most $5/(g_i-1)$, and the number of hitting offers is at least $\binom{g_i}{2}$. These are the two hypotheses of the [stopped waiting argument](../../EIGHT-MAKERS-20261211-001/clock/proof.md#the-waiting-time-up-to-one-specified-kind-of-write), including the possibility of infinitely many outside writes before the next hit. No advance is charged to a collection merely because a separated descendant writes.

## Collections begun after a fixed stage

At a given stage $s$, mark all current collections. In a combination the result keeps a mark if either input had one. A same-group use preserves the mark of the surviving remnant, if any, while its fresh six starts unmarked. New collections from two $z$ letters or a separated pair are also unmarked. Thus the number of marked collections never exceeds their number at $s$.

Let $U_t$ be the total weight in unmarked collections and, for $t\ge s$, let $D_{s,t}$ count draws during these births using names in **different groups**, both belonging to unmarked collections immediately before their draw. These groups can already belong to the same collection. The table gives the interval bound

$$
 U_t+3Z_t
 \le U_s+3Z_s+16(A_t-A_s)+4(R_t-R_s)+2D_{s,t}.
$$

Indeed a combination with a marked input cannot add unmarked weight. A use counted by $D_{s,t}$ adds precisely two. A group with $z$ adds at most three to $U$ and consumes one $z$ letter. Two $z$ letters give four new units and consume two such letters. A same-group event adds at most four to $U$ and at most four names to $z$. A separated-pair use adds four units to $U$. These cases account also for previously waiting separated pairs and previously accumulated $z$ names. The term $3Z_s$ is present even when $U_s=0$.

The number of offers that can increment $D$ at a stage is at most

$$
 \binom{\sum_{\text{unmarked }i} g_i}{2}\le \tfrac92 U^2.
$$

This upper bound requires both selected names to be in unmarked collections. The $3Z$ term handles a use with a $z$ name without bounding its potential partners. If the total $W$ at late stages is linear and the later unmarked weight is sublinear for one fixed marking, finitely many marked collections carry linear weight. The largest then has linearly many names, so its internal offers alone give a quadratic lower bound on the full physical menu. The matching quadratic upper bound is $\binom{8+4n}{2}$. The [uniform-pair rate argument](../rate/proof.md) supplies the required frequency and persistence estimates for that weighting.
