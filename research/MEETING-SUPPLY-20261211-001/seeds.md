# A connected later part on the same scale as proof width

**Theorem.** Start from one eight-place odd-or-constant knot. At size $n$ mark the available names. Write $D_n$ for the largest number of them that could enter a single connected part of later knots, over all finite legal continuations. Write $R_n(t)$ for the largest such number in the actual history by size $t$, or zero if there is no later knot yet. Only later knots connect the part. Set
$$
 p=\begin{cases}
 \alpha=0.87382233467\ldots &\text{uniform eligible first name, then uniform partner},\\
 1 &\text{uniform legal unordered pair}.
 \end{cases}
$$
For either weighting almost surely there are positive finite history-dependent constants $a,A,K$ such that for **every** sufficiently large integer $n$,
$$
         a n^p\le R_n(\lceil Kn\rceil)\le D_n\le A n^p.
$$
The proof does not estimate a useful numerical $K$. It gives one large connected meeting in the actual subsequent growth. It never asks the draw to hit a particular set or order.

## The available supply

At each finite time the eligible pairs form [disjoint complete menus](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus). Under either weighting, conditionally on a menu acting, its unordered pair is uniform. A menu of size $c$ has chance $c/(4n+4)$ under the first draw and $\binom c2/M_n$ under the second, where $M_n$ is the number of eligible pairs and $n$ includes the seed. A menu can split and never combines with another. By the [criterion](criterion.md) all old inputs of one connected later part already belong to one menu. The [maximum menu upper bound](../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together) therefore proves the upper estimate for $p=\alpha$, and the full list suffices for $p=1$.

For the lower bounds use one continuing **tracked collection** inside a menu. Its groups of three to six letters each have to be mixed in a missing word. Their only other interaction with the rest of the missing predicate is through their combined parity. Follow surviving groups, adding the fresh six on a cross involving a tracked group and dropping any two-letter remainder or group hit twice in a single draw. It is permissible to continue a larger collection through a merger inside its complete menu. For the estimates it suffices that crossing two distinct tracked groups adds a fresh tracked six and retains their remainders of size at least three. Color propagation also uses that one tracked letter meeting a name outside its group adds a fresh tracked six, even when its partner was untracked. These are the [actual update rules](../RANDOM-WIDTH-20261211-001/tracking/proof.md#exact-description-of-the-missing-words). Unrelated changes may occur within that menu. All surviving tracked groups stay together, since all pairs between them remain eligible.

Almost surely some continuation from a finite prefix has, eventually at every $t$, tracked name count $g_t$ and containing menu size $c_t$ satisfying
$$
                  a_0 t^p\le g_t\le c_t\le A_0 t^p.                   \tag{1}
$$
For uniform eligible first names use the [surviving finite launch](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md) with its positive limits at all four group sizes and the global maximum menu estimate. For uniform unordered pairs use one of the [surviving linear collections](../INTRINSIC-FORKS-20261211-001/immediate/proof.md) after the finite choice of tags and their last mergers. Its containing menu is at most $4t+4$. Counting past the seed instead changes none of the estimates. Even deterministically, at a start with such a collection one can hold one zero and one one in each group, leaving $\sum_G(|G|-2)\ge g_n/3$ letters in one parity class by fixing a missing context. The remaining question is whether a large meeting actually happens.

In probability estimates take each deterministic finite launch rule and start size with rational positive $a_0,A_0$ separately. This is a countable family, including a launch specified by its finite prefix and the list of groups there, with its prescribed update rule. Stop before any failure of (1), loss of that continuation or exit from its defining phase. All estimates on a stopped experiment are for events intersected with reaching the indicated stages **before stopping**. Only after establishing their almost-sure conclusions for all tests do we choose a test that never stops. Thus we never give the next draw information about survival.

## A short initial list of actual meetings

Fix a start at $n$ in such a test, and abbreviate $g=g_n$. Follow local draws of its containing menu, updating to the continuing child at every split. Initially $c_n\le Cg$, $C=A_0/a_0$. After $j$ local draws its size is at most $Cg+4j$. During $r=\lfloor\delta g\rfloor$ local draws at most $12r$ of the names in the original groups can belong to original groups already touched. Indeed each draw can hit at most two of those groups, each of initial size at most six. Untouched original groups still belong to the continuing menu. Choose $\delta\le1/48$. For large $g$ at least $3g/4$ untouched original names remain. Hence the conditional chance that a local draw uses two of them from distinct groups is at least
$$
           p_0=1/[4(C+1)^2],
$$
by counting ordered choices and deleting up to six choices for the second name. Record the new knot on such a draw as an origin. These actual knots each receive two distinct names from size $n$, and the original groups used by different origins are disjoint.

Cross an origin off this initial list if its fresh six is touched in the rest of the $r$ draws. There are at most $6r$ names to avoid on each draw. The conditional chance of crossing off even one origin is at most $2(6r)/(3g/4)\le16\delta$, with at most two lost per draw. Fix $\delta$ also so that $16\delta\le p_0/32$. Except with probability at most $2\exp(-\Omega_C(r))$, at least $p_0r/2$ origins appeared and fewer than $p_0r/8$ draws crossed any off. To see these bounds, for the first count multiply the conditional estimates for $e^{-X}$ with a success indicator $X$, each at most $\exp(-(1-e^{-1})p_0)$. For the second use $e^Y$ for the loss indicator $Y$, at most $\exp((e-1)p_0/32)$ in expectation. Apply Markov's inequality to the products. Conditional uniformity applies just before each local draw, with stopped paths assigned zero contribution as in the [propagation proof](propagation/proof.md). No waiting time was conditioned on future activity.

Keep $b=\lfloor p_0r/4\rfloor$ of the intact origins in order of appearance. For large $g$, $b$ is bounded above and below by positive constants times $g$. Their complete menu now has at most $(C+1)g\le C_0 b$ names for a fixed $C_0$. The [two-color estimate](propagation/proof.md) applies at this finite observation. Within the next $2\lceil Lb\rceil$ local draws, except for an exponentially small probability intersected with reaching them, a single later component contains more than $2b/3$ origins. It therefore spends more than $4b/3$ distinct names available at $n$. Every connecting link in the color argument uses knots born after $n$. Other later births can only add contacts.

## Paying for the local draws in total births

The required number of local draws is at most $B n^p$ for a deterministic constant depending on the stopped test. Before the stop the conditional chance of a local draw at size $t$ is at least $d t^{p-1}$ for some fixed $d>0$. For equal pairs use $c_t\ge a_0t$ and $M_t\le\binom{4t+4}{2}$. For first names use $c_t/(4t+4)$ directly. Choose a fixed integer $K$ so that
$$
        d\sum_{n\le t<Kn}t^{p-1}\ge4 B n^p
$$
for all sufficiently large $n$, possible since $p>0$. The same negative exponential estimate applied to the indicators of local draws bounds failure to reach $B n^p$ by $\exp(-\Omega(n^p))$ on surviving paths. The estimate charges every physical birth and allows the menu to change size during the interval.

All three failure estimates are summable over the integer starts. On a test that never stops, only finitely many starts fail almost surely, by summing the probabilities of the tails. This proves the theorem with the countable localization above. The same conclusion can be expressed with a deterministic horizon, for example by $\lceil n\log(n+1)\rceil$, since it eventually exceeds $Kn$ for every fixed $K$.

**Comparison.** The [ordinary proof cost](../MANY-MAKERS-WIDTH-20261211-001/rates.md) and [uniform-pair comparison](../RANDOM-WIDTH-20261211-001/consequence.md) give the same orders for width and for the logarithm of length under these two draws. This is a common growth rate. It is not a deterministic equivalence for every history or a claim that the later component was used to refute the earlier word.
