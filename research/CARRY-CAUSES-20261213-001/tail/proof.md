# First visits through an intervening loss of any size

Start at an observed whole twelve with one effective comparison $h$. Under uniform eligible first name and then uniform legal partner, count the first whole parts of size at most ten on each ancestry. Before or at such a visit, any actual loss $f$ needing $h$ can open a new search in **all** its daughters, including the one with its receipt. Both searches may continue. Give each small part of size $s$ price at most $s/10$. Count the same part separately for different causes and pool identical physical payments within each cause. The total conditional expected price is at most **$192/35$**. The expected contribution from visits created after $t$ services in the *entire* starting family is $O((1+t)^{-0.252355\ldots})$, with the exact exponent below. Both estimates include every older preparation, outside competition, arbitrary delay, and possible dependence between the two receipt deadlines. For an unweighted count of visits, multiply these bounds by five since the smallest part has two names. [Registered test](../instrument.md)

This charges even first visits with no surviving name through which their comparison could matter. For first visits capable of a further genuine loss the final section gives a sharper rate. The finite estimate is greater than one. A strict renewal price needs additional information about the early payments and the terminal prices.

## What a dividing payment buys

Parts are the complete classes of offered meetings. They never recombine. A loss on a pair of surviving names must split its acting part, since those names were in one complete class before the draw and are in separate classes afterwards. The omission can only reduce the set of qualifying divisions. Use this as an upper bound on the physical draws, and keep the original named, single-omission replay for accepting any link. [Part factorization](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

While a comparison is effective, hard events disqualifying a direct target occur at rate at least eight in units of rate one per eligible name. They include first use of its receipt and service of an eight containing it. If a payment first isolates its receipt, that payment itself can qualify. It ends the subsequent comparison. These are observed necessary tests. [Receipt isolation](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate)

From an $f$ acting at size $m$, all daughter searches together start with at most $m+4$ names. Give a newly reached small part its price and retire that ancestry from this search. Each service on unresolved names occurs at rate equal to their count $U$ and can add four. A disqualification removes the entire unresolved $U$ at rate at least eight, even if a different part acts. Paying the removed names at $1/10$ each on a viable arrival gives a supermartingale bound $(m+4)/10$ for all transfers. This includes daughters already small at $f$. Death on the service that creates a small part cannot give a subsequent use of the expired cause. Growth elsewhere remains on the actual tape. [Mass account](../../DELAYED-VISITS-20261213-001/accounting/renew.md#paying-for-the-first-visits)

For the old $h$ keep $V_h=\sum\phi(m)$ over its unresolved parts, with $\phi(m)=m(m+4)$. In an unsplit service of a part of size $m$, its rate times its provisional increase is exactly
$$
m[\phi(m+4)-\phi(m)]=8\phi(m).
$$
The common hard ending pays the sum of these rates over all unresolved parts, including when the receipt is elsewhere. At a division into sizes $s_1,\ldots,s_d$, $d\ge2$, $\sum s_i=m+4$, the decrease from that provisional value is
$$
\phi(m+4)-\sum_i\phi(s_i)=2\sum_{i<j}s_i s_j\ \ge\ 4(m+2).
$$
The minimum uses sizes $2,m+2$. At a possible $f$ its incoming part has $m\ge12$. Hence this decrease divided by 35 covers $(m+4)/10$. At any simultaneous first visit for the **old** $h$, removing $\phi(s)/35$ covers its separate $s/10$. A service that first isolates $h$ can still use the division decrease to pay for $f$. A hard disqualifying event need issue no new $f$, so its removal of the full old account is available even when its provisional service increase was included. Summing the drift to a finite horizon, then increasing the horizon, proves the bound $\phi(12)/35=192/35$. Each new search is priced conditionally at the observed birth of its own $f$. No independence between searches is used.

## A quantitative tail for the whole physical count

Let $j$ count all family services from the original twelve, including those in previously transferred parts, and put $N_j=12+4j$. Write $L_j$ for the old comparison still being effective just after service $j$. Until the next family service the total family rate is $N_j$. If the receipt is outside, the chance the service beats the hard ending is at most $N_j/(N_j+8)$. If it is inside, a hard ending at that service has probability at least $8/N_j$. Further observed endings can be included. Thus
$$
\Pr(L_j)\le\frac{192}{N_j(N_j+4)}.
$$
This one-receipt bound alone does not justify multiplying it by an unconditional bound on the sizes at $j$. A large part's size can depend on the draws that kept the receipt untouched.

Use the [sum of squared menu weights](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together) for the entire actual twelve-family, continuing its physical tape after any ending. Initialize its twelve old names as untracked. Each new six, each single shortening a group, its release at two, and each same-group double use the same updates from an arbitrary starting predicate. [Fresh groups from an arbitrary factor](../../EIGHT-MAKERS-20261211-001/proof/identities.md#a-start-from-an-arbitrary-factor) Write $V_P$ for the weight of a part of size $c$ and $F=\sum_P V_P^2$. The comparison $c/10\le V_P\le c/4$ gives $\sum_P\phi(c)\le300F$.

One feature of the squared-weight calculation allows a correlated ending. At every draw it establishes $F'-F\le B$ for a **nonnegative** upper increment with
$$
\mathbb E[B\mid\text{current family}]\le (2\lambda/N_j)F+C,
\qquad \lambda=4\alpha,\quad \alpha=0.87382233467\ldots .
$$
Indeed, acting in weight $V$, take $B=2VD+D^2+1/2$. The provisional total weight increment omitting newly separated pairs is $D=1-\delta_x-\delta_y\ge0$, since each decrement is below $1/2$. On a same-group draw of size $s$ it is $D=1-a_s+(s-2)/4\ge0$, since $a_s\le1$. The released pairs contribute at most $1/2$ to the additional squared weights. Splitting the other children can only decrease their sum of squares. The cited computation averages precisely this upper increment. The constants are absolute. [Weight recurrence](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#drift-at-a-surviving-launch)

Now $Y_j=\mathbb E[{\bf1}_{L_j}F_j]$ satisfies
$$
Y_{j+1}\le\left(1-\frac8{N_j+8}+\frac{2\lambda}{N_j}\right)Y_j
       + C\,\frac{192}{N_j(N_j+4)} .
$$
At a live cut the old $F$ carries only its survival probability. The increase on a surviving service can be overpaid by $B$ on **every** draw because $B\ge0$. When the receipt is outside, the subsequent local draw without killing has the same local law, irrespective of other births during the wait. This proves the inequality without conditioning future draws on success.

Put $\gamma=(8-2\lambda)/4=2-2\alpha=0.25235533066\ldots$. The multiplier is $1-4\gamma/N_j+O(N_j^{-2})$. Summing logarithms bounds its product from $i$ to $j-1$ by $C((1+i)/(1+j))^\gamma$. The inhomogeneous sum converges after multiplication by $(1+j)^\gamma$, since $\sum_i(1+i)^{\gamma-2}<\infty$. Hence $Y_j=O((1+j)^{-\gamma})$ uniformly in the observed entrance. The earlier quadratic proof restarted at cut $j$ now bounds the remaining old first visits plus all *new* $f$-charges by $300Y_j/35$ in expectation. It also shows, for $m_f$ the acting size and $i_f$ its family service index,
$$
 \mathbb E\sum_{i_f>j}(m_f+4)=O((1+j)^{-\gamma}).
$$
Daughter size greater than $12+4j$ requires a service later than $j$. Thus choosing among unbounded daughters after seeing the history does not evade this bound.

An older $f$ can give its first small visits after $j$ as well. Conditional at its birth $i<j$, its unresolved mass started at most $m_f+4$. At each subsequent service on the full root-family clock, the expected surviving unresolved mass is at most $(1-4/N_k)U$, allowing growth at $4U/N_k$ and hard disqualification at $8/N_k$. Its receipt lies in this family, even if it is in another daughter or a previously transferred part. Apply the mass bound again just before service $j$. The expected price at and after $j$ is at most
$$
  \frac{m_f+4}{10}\,\frac{N_i-4}{N_{j-1}-4}.
$$
Let $a_i$ be the expected sum of $m_f+4$ issued at service $i$. The preceding tail estimate gives $\sum_{i\ge u}a_i=O((1+u)^{-\gamma})$. Summation by parts gives $\sum_{i<j}(1+i)a_i=O(j^{1-\gamma})$. The older $f$ therefore add $O(j^{-\gamma})$ at or after $j$, as do the recent $f$. This proves the claimed rate for the creation indices of the actual first visits, including outstanding comparisons with long waits.

## A sharper tail when a visit can transmit the new cause

At an $f$ across two lists of a fixed-parity product description, mark just the two old list remainders. At a within-list draw mark the whole acting family's result. Subsequently two marks spent mark their six, a single mark spent disappears, and an unmarked draw gives no mark. A genuine next loss needing $f$ must spend a mark, by the [two-completion comparison on the two named tapes](../../PAY-RETURNS-20261213-001/accounting/depth.md#which-payments-could-matter). Distinct parts never reunite. Thus each first visit which can transmit this $f$ contains a mark. Retire the marks there and pay one per such visit. With $y$ remaining marks the rate of two-mark growth is at most $y$, its gain at most four. The common ending removes $y$ at rate at least eight. This gives at most the initial marks in expected transfers for this $f$. The price $s/10$ of a small visit is at most one.

At the cut before service $i$, choose a description minimizing the largest list width. By the [uniform twelve-family bound (4)](../../PAY-RETURNS-20261213-001/first/menus.md#an-arbitrary-observed-starting-part), the probability that width exceeds $D_i=C_0\log(i+2)$ in any part is $O((1+i)^{-4})$ for large enough fixed $C_0$. On good prefixes the conditional mean number of new marks issued is at most $8D_i$ even if all dividing payments qualify. At a cross it is at most $2D_i$. Within a part of size $c$, same-list probability is at most $(D_i-1)/(c-1)$, and its charge $c+4$ is at most $6(c-1)$. On a bad prefix the charge is at most $N_i$. Goodness and viability through the preceding cut are observed before drawing the pair. Combining these estimates with $\Pr(L_{i-1})$ bounds expected issued marks per service by $O(\log(i+2)/(1+i)^2)$, uniformly.

Thus all genuinely usable first visits from $f$ born at or after service $j$ have expected count $O(\log(j+2)/(1+j))$. For first visits themselves created at or after $j$, the same surviving-mass recurrence and summation by parts give $O(\log^2(j+2)/(1+j))$. The sharper rates use a necessary condition for *future* named dependence. Neither rate asserts that a marked visit admits such a dependence. All size-eligible first visits, including unmarked ones, are already covered by the quadratic estimate.
