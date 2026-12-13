# How long can a whole separated part remain untouched?

**Standard statement.** Under a uniform eligible first name followed by a uniform legal partner, almost surely there is a finite stage after which the following holds simultaneously for all $t,T$ and all complete separated parts present at $t$. If such a part has $s$ names and none is spent through stage $T\geq t$, then

$$
\log(T+2)\leq \left(1+\frac{16}{s}\right)\log(t+2). \tag{1}
$$

Consequently no single indefinite calculation can keep the required disabled part of report $j$ intact to its delayed comparison at $2j+2$ for every $j$. This allows arbitrary pauses, interleaved births elsewhere in the same continuing part or in other parts, and even a retrospective choice of the calculation.

**Nearest known result.** The [first-name service theorem](../../EIGHT-MAKERS-20261211-001/names/proof.md#waiting-for-a-local-choice) ensures eventual use of each fixed eligible name. The [finite-calculation theorem](free.md) realizes every finite word in infinitely many separate attempts and bounds uninterrupted adherence from a given start. Here each required part only has to wait for a *finite* return, and the calculation need not occupy consecutive global births. [Scope under test](survival_question.md)

## One estimate for all stages and parts

Count physical births from the seed. At stage $t$ all $N_t=8+4t$ names are eligible. Distinct [complete menu components](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) are independent factors of the missing words. An outside first name cannot take an inside partner, and outside births preserve the part. Thus for a whole component of size $s$ specified from the history through $t$, its conditional probability of no use in births $t+1,\ldots,T$ is

$$
\prod_{u=t}^{T-1}\left(1-\frac{s}{4(u+2)}\right)
\ \leq\ \exp\!\left(-\frac{s}{4}\sum_{u=t}^{T-1}\frac1{u+2}\right)
\ \leq\ \left(\frac{t+2}{T+2}\right)^{s/4}. \tag{2}
$$

For each part take the *first integer* $T$ violating (1), a threshold fixed by $t,s$. Reaching it untouched costs at most $(t+2)^{-4}$ in conditional probability. There are at most $4(t+2)$ components at $t$, so the probability of any violation starting there is at most $4(t+2)^{-3}$. The sum over starting stages is finite. The tail of that sum bounds the probability of a violation at any later start and tends to zero. This proves (1) uniformly, without a second union over ending stages. Its conclusion applies to choices made after seeing the whole history because every actual component at every sufficiently late start was covered.

In fact **any fixed $c>4$ can replace 16**. Register a component at inception and register the resulting components afresh after each of its uses. Only the acting component is retired. If $K_t$ is the number of components, the total number of registrations through $t$, including the seed, is $t+K_t=O(t)$. This counts every new component even when one use makes several. In the block $2^k\leq t<2^{k+1}$ a newly registered component has conditional probability at most $2^{-kc/4}$ of surviving to its threshold. Sum these conditional bounds over the registrations: their total number in the block is deterministically $O(2^k)$, so the expected number of failures is $O(2^{k(1-c/4)})$. This is summable in $k$. Almost surely only finitely many registrations fail. Each of those finitely many components is eventually touched by (2). Every sufficiently late untouched interval therefore comes from a successful registration at some $u\le t$, whose bound with $\log(u+2)$ implies the asserted one with $\log(t+2)$. The argument needs no claim of optimality at $c=4$.

## The delayed comparison

Let $t_j$ be the global stage just after the two immediate sends for public report $j$ in the next comparison. The disabled component has already separated by then and has

$$s_j=6+4d_{j,1-r_j}\geq 8j+14.$$

This is the component containing the six that must refuse the later outside payment. The [physical construction](delivery.md#which-terminal-six-can-pay) leaves that whole part untouched until the delayed input on occasion $2j+2$. In particular it must remain untouched through $t_{2j}$, which occurs earlier, in occasion $2j+1$. No estimate on how many other births intervene is used.

On the probability-one event of (1), take any sufficiently large $j$ on a proposed infinite calculation. Iterating along $j,2j,4j,\ldots$ would give, for every $k$,

$$
\log(t_{2^k j}+2)
\leq \log(t_j+2)\prod_{\ell<k}\left(1+\frac{16}{8\cdot 2^\ell j}\right)
\leq \log(t_j+2)\exp(4/j).
$$

The strictly increasing physical stages on the left cannot be bounded. The contradiction is pathwise on a single uniform event. A later start, alternative matching or retrospective selection cannot rescue an infinite sequence of *actual whole components* meeting these same survival requirements.

## Other growth lengths and return times

Suppose at stages $t_j$ some required component of size at least $s_j$ must survive through $t_{g(j)}$, where $g(j)>j$. Write $j_{\ell+1}=g(j_\ell)$. Since stages of successive reports strictly increase, $t_j\ge j$ up to an immaterial starting offset. The strengthened (1) gives the necessary condition, for each $c>4$ along any late such sequence,

$$
\log\log(j_k+2)\le O(1)+\sum_{\ell<k}\log\left(1+\frac{c}{s_{j_\ell}}\right). \tag{3}
$$

Summable reciprocals along one of these sequences already give a contradiction. For example, for $g(j)\ge\lambda j$ with $\lambda>1$, even $s_j\ge\gamma\log j$ suffices if $\gamma>4/\log\lambda$. Choose $4<c<\gamma\log\lambda$. The sum in (3) is at most $(c/(\gamma\log\lambda))\log k+O(1)$ while its left side is at least $\log k+O(1)$. Alternatively a fixed size lower bound $s$ suffices when $g(j)\ge j^\lambda$ and $\lambda>1+4/s$. Here the left side increases by at least $k\log\lambda+O(1)$ and the right side by at most $k\log(1+c/s)+O(1)$ for $c$ sufficiently close to four. Failure of these exclusions gives no existence assertion.

The size in this argument counts names of one whole separated component that is physically left untouched. If the old terminal six alone survives while births alter other names in its component, the large $s_j$ in (1) is unavailable. Recreating the same reading on a changed carrier, or substituting a later component of the same size, is a different requirement. The calculation also uses the uniform **first-name** weighting throughout.
