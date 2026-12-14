# Counting a visit while an earlier loss can still act

Use the [named test and drawing](../instrument.md) throughout. A link from a loss $h$ to a loss $f$ requires the one physical replay without $h$, keeping the actual order, all other inputs and output identities. One same pair of survivors must lose its meeting at $f$ and regain it with $h$ withheld. An absent input fails. Among a family of possible explanations count a physical loss once at a given number of links. Never use a projected replay to accept a link.

Here are three bounds. The first two pay for reaching even a very well prepared visit from the original loss. The third can be started again at **any** observed small part. None requires a return to a fresh six.

## What counts

Start just after a fixed loss in any reachable finite history. Use its whole actual family, or the entire finite present, for the first count. At a service (a birth in a specified family) replace the acting part by its whole resulting parts, including those which will wait. A visit is the creation of such a whole part of size at most a fixed $b$, including ten when $b\ge10$. A part waiting unchanged is the same visit. A later service in it can give new visits. Parts never merge. All local counts include services in **all** the daughters of the starting part. Outside work stays in every named test.

Record a loss $h$ at a visit if it has been reached in $i$ links from the start, its comparison has not ended, and the part contains at least one of its marks, defined below. Call this one entry $(h,\text{visit})$. Include the possibility that $h$ itself created the visit. For fixed $i$ the entry is identified by the observed prefix even if many paths lead to it. The count bounds all productive first visits on all ancestries together, including ones picked later. Some entries cannot actually be used. For a count independent of $i$ use the shortest length when first recording a loss. In upper estimates we may add charges at several lengths.

A comparison ends no later than the first use of its new six, the first isolation of the intact six, or a payment of the two other names of a whole eight containing it. Allow a final target at the isolating payment. The [isolation proof](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate) gives a conditional ending rate at least eight, with each eligible name having rate one. Actual parts carry independent local draw sequences under this weighting. This follows by drawing the part proportional to its size and then a pair uniformly in it. Running independent rate-one clocks per name gives the same ranking. We use this representation to integrate waits, never to omit intervening inputs.

## A uniform start and all changes of cause

We can instead start at any observed whole part $A$ with $a\le b$ names and **one** earlier effective comparison $h$ entering it. Include any work done before entry. Mark all of $A$ for $h$, then all its descendants until that comparison ends. Write $t$ for the number of services in that family and $N_t=a+4t$. For the fixed original start replace $a$ by the finite starting population. Constants then depend on that start too.

If the receipt of $h$ is already outside, the probability it survives to the $t$th family service is at most
$$
 \prod_{s=0}^{t-1}\frac{N_s}{N_s+8}
 =\frac{a(a+4)}{N_t(N_t+4)} .
$$
Indeed until a local service, outside the family the ending rate stays at least eight at every intervening draw. Thus the expected live root mass just after $t$ services is at most $a(a+4)/(N_t+4)$. Count every candidate on a service on which it could still act. When the receipt is internal the same bound holds, since $1-8/N_s\le N_s/(N_s+8)$ while effective. Once inside the family the receipt stays in it, even after divisions. These bounds are conditional on the starting history. They need no independence between different omissions.

For later changes of cause use the [two-list marking argument](../../PAY-RETURNS-20261213-001/accounting/depth.md#which-payments-could-matter). Before the draw choose an observed description by predicates on disjoint lists with a common parity in each whole part. For a payment within one list mark its entire resulting family. For a payment across two lists mark their surviving names. Two marks spent together mark the fresh six. Spending one removes it and gives no new marks. Spending none gives none. A genuine next loss spends at least one mark, because otherwise the unchanged marked assignment and the restored unmarked assignments would also restore the meeting on the actual tape. Marks cannot move into a waiting or separated unmarked part. Use this just for exclusion. The actual loss and original omission tests decide each entry's ancestry. Every newly reached loss has its own receipt and starts afresh, whether or not the older comparison then expires.

For a block of service indices $[n,2n)$ price the whole prefix through $2n$ with list width bounded by $D=C_b\log(2n+2)\ge6$. Stop the count on the first observed violation. By the [uniform estimate (4)](../../PAY-RETURNS-20261213-001/first/menus.md#an-arbitrary-observed-starting-part), choosing $C_b$ large enough makes the probability of stopping $O_b(n^{-3})$. Choose minimum maximum list width, ties fixed from the present, so that changes of horizon do not change the marks. No future-good-event conditioning is used.

Let $x_i(t)$ be the stopped expected mass of marks at exactly $i$ links. For $i\ge1$ and $N_t\ge8$,
$$
 x_i(t+1)\le(1-4/N_t)x_i(t)+16D x_{i-1}(t)/N_t .
$$
Indeed, on a record with $y$ marks, growth by four requires two marked inputs, of chance at most $y/N_t$. Ending removes $y$ at rate at least eight. For a new loss spending a mark, count both orientations with marked first name. Across lists it costs at most $2D$ marks. Inside one list at most $D-1$ partners cost the whole $m+4\le6(m-1)$ in a part of size $m$. Pool identical children before charging. This gives the displayed inequality, overpaying some children. For an external root still alive at the prior service, any subsequent outside ending before the next service can only reduce its contributions.

For $i=0$ use $x_0(t)\le C_b/(N_t-4)$ from the survival estimate once $t\ge2$. Overpay the first two steps separately, covering even $a=2,4$. Multiplying by $N_{t+1}-4=N_t$ gives a constant majorant at zero and successive additions at most $16D/(N_t-4)$ times the preceding scaled term. The first two steps give bounded coefficients up to degree two. The products of $i$ distinct increments sum to at most their sum to power $i$ divided by $i!$ (the two initial steps can be included as two enlarged increments). Consequently on this block
$$
 x_i(t)\le (C_b/n) A_i,\qquad A_i=(C_b\log^2(2n+2))^i/i! .
$$
Constants may increase between displays.

## The cost of creating small visits

A bound at a single cut is insufficient because many visits can start and end in one block. Count each recorded entry made in the block in one of three ways.

* Its waiting part gets a service in the block while the comparison is still live just before the draw. At most one waiting visit in it is charged to this comparison. The expected charge per draw is at most $b x_i(t)/N_t$, since each such part contains a mark and has size at most $b$.
* The comparison ends first, possibly at the width stop. All its waiting parts are disjoint and each loses a mark. Total removed mass in the block is at most initial mass plus all positive additions. The latter have conditional mean bounded in expectation per draw by $4x_i(t)/N_t+16D x_{i-1}(t)/N_t$, including new losses.
* At the end of the block it is still waiting. Charge one terminal mark.

The same count works for an outside ending between family services. A mark in a waiting part cannot change otherwise. At a block boundary include the prior cut if needed. There are $O_b(n)$ new parts in the block even without stopping, since each service replaces one part and the final total is $O_b(n)$. Each admits $O_b(n)$ distinct reached losses per length from this start. Restoring the exceptional prefixes costs $O_b(1/n)$ for the entire block, also if taking a union over lengths. This proves
$$
 \mathbb E\,\#\{\text{entries at } i\text{ born in }[n,2n)\}
 \le \frac{C_b}{n}(1+A_i+D A_{i-1}) \le
 \frac{C'_b}{n}\left(1+\frac{(C'_b\log^2(2n+2))^i}{i!}\right).       \tag{1}
$$
Here $A_{-1}=0$ and an extra factor $i$ is absorbed by increasing the base. A shortest-length count only reduces the bound.

**Many explanations of the same visit.** Fix the original loss and count distinct reached causes through at most $d$ links. If a visit carries at least $u\ge2$ of them, it takes at least $u-1$ services to get there. Summing (1) over powers of two from that time gives the following upper estimates, with all preparatory work included.

| Count in expectation, from that fixed start | Upper order for fixed $d$ |
|---|---|
| Entries at or after that time | $O_{b,d}(\log^{2d}(u+2)/u)$ |
| Visits with at least $u$ different causes | $O_{b,d}(\log^{2d}(u+2)/u^2)$ |
| Actual direct target payments through those visits | $O_{b,d}(\log^{2d}(u+2)/u^{3/2})$ |
| Renewed visits through those targets | $O_{b,d}(\log^{2d+2}(u+2)/u)$ |

For the third row, a prefix list of $k$ effective causes at one small visit has at most one actual payment at the $j$th family service. Its chance to qualify is at most $\min(1,C_b k/j^2)$ by individual survival through the preceding services. Summing gives $O_b(\sqrt k)$, at most $O_b(k/\sqrt u)$ if $k\ge u$. Apply conditionally at each entry using the full **observed upper list**, never conditioning on future usability. Overlap can only lower the count. For the last row every new entry is later, at depth at most $d+1$. A qualifying next visit having several incoming explanations need only count once. This uses a single fixed history at the start, with constants depending on it. It does not condition away the high cost of the [prepared examples](../many/proof.md).

The first row remains $u^{-\eta+o(1)}$ or smaller for $d\le(1-\eta)\log u/\log\log u$, $0<\eta<1$, and the last row has the same property. Indeed up to this index the factorial terms increase, and $i!\ge(i/e)^i$ gives the bound at the largest index. For larger dyadic blocks use the same estimate with the block size replacing $u$, summing a geometric bound for any smaller positive exponent. The other two rows gain respectively another factor $1/u$ and $1/\sqrt u$. The estimates do not give a tail uniform over all possible depths together.

## A bound reusable at every small visit

Return to an observed whole part of size at most $b$ carrying one comparison. A passage ends at a later small visit carrying a renewed loss reached in $j\ge1$ links in this family. Let $t\ge1$ count services since entry in the **entire starting family**, including all descendants, up to and including creation of that visit. This includes histories on which the last change of cause occurred long before arrival and the part waited elsewhere first. A visit reached in several ways counts once per actual renewed loss and length, without multiplying by the different explanations. The estimates include later revisits as well as first visits.

Fix $0<\epsilon<1$. At any such start there is one finite $C=C(b,\epsilon)$ for which
$$
 \mathbb E\sum_{\text{entries at }j}(1+t)^{1-\epsilon}
 \le C^{j+1}j!\qquad(j\ge1).
$$
Indeed apply (1) at $n=2^r$. The sum of $2^{-\epsilon r}(r+1)^{2j}$ is bounded by $C_\epsilon^{2j+1}(2j)!$ by integrating the exponential times the power, and $(2j)!/j!\le4^j j!$. There is no older-history factor in $C$ at this restart.

Take $L\ge2C$ and charge each new entry
$$
 w(j,t)=\frac{(1+t)^{1-\epsilon}}{L^{j+1}j!}.
$$
The expected sum is at most $\sum_{j\ge1}2^{-j-1}=1/2$. Each entry and the factors up to it are known by its creation. Restart separately for each at that prefix, charging the incoming comparison, even if the later useful path is chosen in hindsight. All its possible next uses must come from the part's descendants. By conditional expectation and summing nonnegative charges first at finite horizons, the expected sum of products over paths of $r$ passages is at most $2^{-r}$. Multiple descriptions may overpay a physical path. One can take a finite initial list at a cost linear in its length.

**Consequence.** The expected number of renewed entries per entering comparison on passages with $(1+t)^{1-\epsilon}\ge L^{j+1}j!$ is at most one half. Almost surely no continuing path eventually uses only these passages. More generally the chance of any length-$r$ path with product exceeding $(r+1)^2 2^{-r}$ is at most $(r+1)^{-2}$. The sum over large $r$ tends to zero. Hence simultaneously for every continuing path, eventually
$$
 (1-\epsilon)\sum_{\ell=1}^r\log(1+t_\ell)
 \le\sum_{\ell=1}^r\big((j_\ell+1)\log L+\log(j_\ell!)\big)
       -r\log2+2\log(r+1).
$$
Take the countable union over finite beginnings. At bounded numbers of links per passage the mean log waiting cost is bounded, so a positive fraction must have bounded family service counts. This frequency consequence requires bounded $j$. A long wait in **unrelated** parts is free in that count but stays on the physical tape.

By the [bounded visits theorem](../../RENEW-CAUSES-20261213-001/renewal/bounded.md), any indefinitely surviving line must visit parts of bounded size infinitely often, almost surely. At each such creation on the line attach the latest loss of the line so far, taking the newly paid loss itself if appropriate. Its next link requires a mark in that part. Skip intervening visits still using the same loss, since every fixed payment on an infinite line has its next payment at a finite index. Thus the argument applies to any surviving line without assuming an endless supply of released sixes or even returns to ten.

**Limit.** The price can be very small for short passages or many changes before the next bounded visit. It is a contraction of a weighted sum, with a direct extinction conclusion only for the stated subclass. For example, one can add these long passages to any family already having a strict contraction with prices bounded above and below by positive constants. Increase $L$ so that the geometric sum times the price ratio is below the remaining margin. This still leaves the cost of frequent short passages or many changes of cause. The physical input checks are essential even when two present relations agree exactly.
