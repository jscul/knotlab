# How many names can lie outside ordinary mixed groups?

**Standard statement.** Start from one eight-name seed. Choose a uniform eligible name and then a uniform legal partner. For every actual part $P$ let $u_*(P)$ be the least number of names in a set $U\subseteq P$ for which its full missing relation has the form
$$
 {\bf1}_{p(P)=a}\,F(U)\prod_{G}M(G).
 \tag{1}
$$
Here $M$ requires a nonconstant word, the $G$ partition $P\setminus U$, and each $G$ consists of three to six surviving names of one physical supplier. $F$ is arbitrary. Taking $U=P$ is always allowed. There are absolute $A,C,c,x_0>0$ such that, for $x\ge x_0$,
$$
 \Pr\!\left(\max_{0\le t\le n}\max_{P\ {\rm at}\ t}u_*(P)>Ax\right)
       \le C(n+1)^2e^{-cx}.                                      \tag{2}
$$
Thus every part at every cut through $n$ needs only $O(\log(n+2))$ residual names almost surely, with a finite random additive constant. At $x=\log^2(n+2)$ the exception probability decays faster than every inverse power. This concerns the number of residual names **in each part**.

The running maximum in (2) has exactly logarithmic order almost surely. The lower bound already occurs in the part about to pay an actual dividing loss which needs an earlier loss. It holds even if groups of three to six names may be chosen without reference to their suppliers.

**Nearest known result.** Earlier estimates bound the second-largest child at an actual division and give a persistent mixed collection on an individual succession of largest children. They also bound the expected time spent looking for such a collection. The additional step here is an exponential price for that search from the very first crossing of a size threshold. This covers all successions simultaneously, including ones selected after seeing their later draws. [Two-colour bound and mixed collection](../../RENEW-CAUSES-20261213-001/escape/proof.md) · [Raw-block count on a new succession](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#how-many-threshold-hits-can-be-newly-made)

## Start at the first crossing

Each service consumes two names of a single complete menu and issues six. Its parts after that service contain $m+4$ names in total if its size before service was $m$. Distinct parts have independent missing factors and never reunite. Conditional on a service of a given part the pair is uniform within it. When following a largest child, one may freeze unrelated services to count physical blocks. The retained missing factor and the distribution of its local draws remain the same. Keep the original names on the full history for any actual omission test. [Physical menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) · [Freezing outside services](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part)

Fix $x>62$. Through the first $n$ services, the probability that any division has two children of size at least $x$ is at most
$$
 16(n+1)\,3^{-\lceil(x-62)/4\rceil}.
 \tag{3}
$$
Indeed such a division, just before payment, puts at least $x-14$ available names of each of two colours in one menu. The colours describe two unions of the components obtained by removing an actual older supplier. At its birth the colour balance, summed over parts as the smaller count in each, is zero. Payments using its neutral names contribute at most $48$ in total. Each further increase gains at most four and, through arbitrary waits, has conditional chance at most $1/3$ to occur before a cross of opposite colours invalidates the division. There are at most sixteen choices for colouring all subsequent doubles of the supplier, and at most $n+1$ suppliers. The physical separation and colouring argument apply at every later cut. [Two sides of one physical supplier](../../RENEW-CAUSES-20261213-001/escape/proof.md#two-sides-of-one-physical-supplier)

Whenever a parent of size less than $x$ gives a child of size at least $x$, start a trial in that child. Its observed size $b$ lies in $[x,x+4]$. Follow a largest child, resolving ties by any fixed rule based on the observed history. End this excursion if its size falls below $x$. There are at most $n$ starts since two such children cannot be born of a parent smaller than $x$. On the complement of (3), every part of size at least $x$ belongs to one of these excursions by following its parents backwards. In the estimates for an individual trial we condition only on its observed starting cut.

## How long a large part can lack a dominant mixed collection

For the locally retained history put $\delta=1/2000$ and let $q$ be the fraction of pairs in the current menu whose two suppliers have no common raw block and are distinct. Count blocks incident to a supplier holding at least one name of this menu. There are at most $8b$ at the start. A draw on suppliers with no common block merges at least two counted blocks into one. A draw on one supplier adds at most one. Other draws do not increase the count, and discarding children only reduces it. After the first seed service each supplier holds at most six unspent names, so the same-supplier probability is at most $5/(m-1)$ at current size $m$. These counts include blocks already present when the trial starts. [Incident-block accounting](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#how-many-threshold-hits-can-be-newly-made)

Until $q\le\delta$ or $m<x$, put $D=1$ on the block-merging draws just counted, $D=-1$ on same-supplier draws, and $D=0$ otherwise. The deterministic bound is $\sum D\le8b$ on every such run. Take $x_0$ large enough that $5/(x-1)\le\delta/4$. At each step still in the run,
$$
 \mathbb E(2^{-D}\mid\text{observed past})
 \le 1-\delta/2+\delta/4=\gamma<1 .
$$
Multiplying these bounds and killing the product on leaving the run shows that the chance it lasts for $t$ services is at most $2^{8b}\gamma^t$. This also bounds a run clipped by the final observation. Since $b\le x+4$, for an absolute $C_0$ the chance it needs more than $\lceil C_0x\rceil$ services is at most $C e^{-cx}$. Before then its size grows by at most four per service. Thus all earlier parts on the excursion, including the first one with $q\le\delta$, have size at most $C_1x$ outside this event. This step also covers first crossings whose entire starting relation is put in $F$.

At the first cut with $q\le\delta$ and $m\ge x$, the weighted centroid of the raw block–supplier tree is a block. At most $2qm$ names are supplied off this block. Discarding those names and the directly supplied names in their respective branches leaves at most $18qm$ outside the collection. The other names have an exact description by one total parity, mandatory mixed lists of size three to six, and free individual letters. To see why these suffice, each remaining supplier communicates with other available names through just one incidence on the central block. Its local exclusions can only forbid constant words. Both local parities occur in the complete menu, and complementation preserves its factor. The local list therefore either requires mixing or consists of free letters. The parity equation at the block sees only their combined sum. [Centroid and exact local predicates](../../RENEW-CAUSES-20261213-001/escape/proof.md#finding-a-large-ordinary-collection-using-the-current-history)

Count free letters as singleton lists for the following estimate. Let $g$ be the number of letters in the collection, $u=m-g$, and let $W$ count the size minus two for each mixed group and one per free singleton. Thus $W\le g\le3W$. At this cut $u_0\le18\delta m$, $w=W\ge m/4$ and $u_0\le w/16$. From here follow the exact collection update. A cross of different clean lists reduces each participating list by one unit and adds an ordinary mixed six. A shortened triple gives an independent opposite pair. A clean-to-outside cross reduces one clean list by one unit and adds an ordinary mixed six. A double within a clean group drops the group from the collection. Outside-only draws leave all its groups in place. These rules also hold with a free singleton as an input list. They maintain (1) allowing the temporary free singletons. [Updates by the two completions](../../EIGHT-MAKERS-20261211-001/proof/identities.md#groups-that-can-still-meet-one-another)

Let $s$ count local services after this start. Stop on the first failure of $W\ge (w+s)/2$ or $u\le W/4$. Before failure the child carrying the collection is uniquely largest, since it retains at least $g-6$ old clean names and every other child has at most $u+12$ names. We can stop earlier if the excursion ends. The chance of ever failing is at most $C e^{-cw}$. For detail, $g\ge4m/5$ here. Two different clean lists meet with probability at least $g(g-6)/[m(m-1)]$, gaining two units in $W$. Only a same-list double can lose weight, at most four with probability at most $5/(m-1)$. The drift exceeds $3/4$ by a fixed amount for all sufficiently large $w$. Bounded increments then give a stopped exponential for $-\lambda(W-w-3s/4)$ of initial value one and nonpositive drift, for a fixed small $\lambda>0$. At a first lower failure at $s$ its value is at least $\exp(\lambda(w/2+s/4))$.

For the upper failure, fix $\theta>0$ small enough that $(e^{4\theta}-1)/4<2(1-e^{-\theta})$. The conditional drift of $e^{\theta u}$, multiplied by $m(m-1)e^{-\theta u}$, is at most
$$
 u(u-1)(e^{4\theta}-1)+2gu(e^{-\theta}-1)+5g(e^{10\theta}-1).
$$
The three terms allow gain four on an outside pair, loss at least one on a clean-to-outside cross and gain at most ten on a clean double. While $u\le g/4$ the expression is nonpositive above a fixed $u$. Below this fixed value the positive drift of $e^{\theta u}$ is bounded by an absolute $C$. Accordingly its stopped expectation through local time $s$ is at most $e^{\theta u_0}+Cs$. At an upper failure with the lower bound still holding, $u>(w+s)/8$. Sum the resulting probabilities $(e^{\theta u_0}+Cs)e^{-\theta(w+s)/8}$ over $s\ge1$, using $u_0\le w/16$. Together with the lower-failure bound this gives the asserted $C e^{-cw}$. [Stopped dominance estimate](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#how-many-threshold-hits-can-be-newly-made)

Also stop the same process the first time $u>A_0x$. Through $n$ services the probability of reaching this value before a prior failure is at most
$$
 (e^{\theta u_0}+Cn)e^{-\theta A_0x}\le C(n+1)e^{-c'x}
$$
for fixed $A_0>C_1+1$, since the size at launch was at most $C_1x$. All free singleton lists arose at the initial cut of this collection. Every subsequently added list is a mixed six. Any remaining free singletons can therefore be returned to $U$ at a cost of at most $C_1x$ names. This gives (1) with $u_*\le(A_0+C_1)x$ throughout the excursion outside the priced events. The portions before the collection was found already had size at most $C_1x$.

Summing the uniform conditional estimates over at most $n$ observed starts and adding (3) proves (2). Choosing $x=B\log(n+2)$ with $B$ sufficiently large makes the failure probabilities summable on dyadic $n$. Monotonicity of the maximum in $n$ gives the almost-sure assertion between these cutoffs.

## An arbitrary observed starting part

Start instead from a part of size $b$ in any finite actual history, at an observed stopping cut. Keep all its descendant parts. For $x\ge\max\{x_0,2(b+62)\}$ the conditional probability that some such part has $u_*>Ax$ through its next $n$ **family** services is at most
$$
 C(b+n+1)^2 e^{-cx}.                                             \tag{4}
$$
The constants do not depend on the older physical record. There is no restriction on intervening services elsewhere.

Only the division test requires a new argument. Freeze unrelated services. For an old supplier with at least one neutral name in the starting part, try all colourings of its at most eight incident branches and all future neutral-double colours. There are at most $b$ such suppliers. For old suppliers lacking any neutral name, only the bipartition they induce on the $b$ starting names matters. Two equal initial colourings propagate identically throughout the descendants, and a constant one stays constant. In the minimal raw incidence subtree containing the $b$ holders, suppress unmarked vertices of degree two. Every suppressed chain induces at most one nonconstant bipartition up to exchange. The resulting tree has $O(b)$ links and branching vertices. A branching supplier has degree at most eight and hence only a bounded number of colourings. Every supplier off the subtree induces a constant colouring. This gives $O(b)$ inherited tests in total. [Counting inherited tests](../../RENEW-CAUSES-20261213-001/renewal/bounded.md#how-many-threshold-hits-can-be-newly-made)

The initial smaller colour count is at most $b/2$. All subsequent neutral gains total at most 48. A division with two children of size at least $x$ must again reach balance at least $x-14$ before it. An inherited test needs at least $\lceil(x-62-b/2)/4\rceil$ further gains before killing. This is at least $(x-62)/8$ in the displayed range. Newly born suppliers have the stronger price (3). Union over the $O(b)$ inherited tests and at most $n$ new suppliers bounds the conditional probability of any such division by $C(b+n+1)e^{-cx}$. All family parts at the starting cut have size below $x$ since there is only the one initial part of size $b$. The same observed first crossings and subsequent bounds prove (4).

In particular an $O(b+\log^2(n+2))$ bound is uniform in the past of that starting part. With either (2) or (4), pairs drawn at size $m$ wholly in the residual set of a chosen decomposition have conditional fraction $u(u-1)/[m(m-1)]$. Actual losses still require the named omission comparison. In particular (1) retains one parity across the ordinary lists and the residual set, and says nothing about preserving the whole table after an omitted birth. The [receipt isolation estimate](../review/isolation.md#the-rate) addresses a separate condition for that comparison.

## A large division requires a large residual before payment

Suppose the acting menu has any representation (1) with $u$ residual names. Temporarily set aside every listed group containing either input of the actual birth. At most twelve old ordinary names lie in those groups. All other listed groups still enter the updated missing table only through their mixing predicates and **one combined parity**. Indeed at any supporting exterior both backward input orientations still satisfy the old table after replacing words on these untouched groups by any mixed words of the same combined total.

Consequently the union of all untouched groups belongs to one post-payment menu. Within a single group set the two tested names opposite and fit the total with another letter. For names from two different groups leave two untouched companions opposite in each of them. Each tested name can then take either value there, and its pair with the other tested name can realize either combined parity and flip at that parity. The remaining groups can be held fixed in these tests. The two-flip criterion gives the claimed common menu. If there is just one untouched group its internal pairs suffice.

Every other child has at most $u+12-2+6=u+16$ names, allowing all the names in the set-aside groups and the entire fresh six. The same bound holds for the entire output if there are no untouched groups. At most one child can therefore exceed $u+16$, irrespective of whether it is possible to recognize the chosen representation from a partial inspection. The argument applies to *every* representation of the specified form, also when a listed group may span suppliers.

Under this first-name weighting the greatest second-largest child through birth $n$ is at least $c_0\log(n+2)$ almost surely for all sufficiently large $n$, even on the dividing losses that need an earlier actual loss. This follows from the separately proved construction using growing terminal parts and its independent registrations. At the cut immediately before any such division the residual in every representation has size at least that second child size minus sixteen. Combining with (2) gives the claimed sharp order for the running maximum. It does not assert a lower bound at each individual cut or along one continuing succession. [Logarithmic divisions with a named causal loss](../../RENEW-CAUSES-20261213-001/escape/sharp.md)
