# A comparison using every loss

**Standard statement.** The following calculation registers every actual loss paid on the chosen part ancestry, even if no earlier omission restores anything there. Allowing arbitrary daughters in hindsight, it gives a time-averaged effective receipt count at most one sixteenth of local service mass on ancestries which spend an asymptotically negligible fraction of their draws at every bounded size. It is an independent upper comparison for the [logarithmic theorem for genuinely reached causes](proof.md).

**Nearest known result.** Each new independent part needs a separate restrictive original site or a subsequent actual supplier with at most two direct names left. A birth on the current part uses two names and issues six. [Rank bound from the current table](../../SMALL-RETURNS-20261213-001/parts/virtual.md#how-many-holders-can-be-relevant)

Consider any one ancestry from an observed part. Use the virtual initial description of its full missing table. At each division freeze all service in the discarded daughters. The retained actual table of the chosen daughter agrees by factor independence. Keep the discarded names and their suppliers in this pruned record. It is used only to count rank. All receipt deadlines and physical omission tests continue to refer to the full actual history.

For a restrictive site with $r$ direct names still available in the pruned family, set $\phi(r)=\min(1,\max(0,(6-r)/4))$. Include every new supplier as a site. Let
$$
    A=\sum_v\phi(r_v)-(\#\text{parts in the pruned family}-1).
$$
The rank bound gives $A\ge0$ at every prefix. Each local service contributes a new term $\phi(6)=0$ and gains at most $1/4$ for each of the two names spent. If the actual service lost an old meeting in its current part, at least one additional part was created, and the same is true in the pruned record. Thus the number of raw losses on every such ancestry of $s$ local births is at most $A_0+s/2$. This amortized assertion is compatible with menus where the next draw loses a meeting with probability tending to one.

Let $K$ include all effective receipts of losses paid along this ancestry, plus a specified finite starting list. On an exterior service $A$ does not change. With $d$ the number of charged old deadline hits and $H$ their total rate, on local and exterior events respectively,
$$
       \Delta(K+A)\le 1/2-d,\qquad \Delta(K+A)\le-d,\qquad H\ge8K.
$$
This holds also at a division: each child starts with the same new pruned record and can only drop further labels. Rates charge only actual receipt hits and the eight-name stops, so $d\le2$ as in the [deadline proof](proof.md#keeping-every-old-deadline). A part at size six cannot support a still-effective receipt.

Give all children the mass shares $w_\pi$ of that proof. For $\theta>0$ and $a_\theta=(1-e^{-2\theta})/2$, the sum over current ancestries of
$$
  w_\pi\exp\!\left(\theta(K+A-K_0-A_0)+a_\theta\int H
                    -(e^{\theta/2}-1)\int m\right)
$$
is a nonnegative supermartingale. The rate $m$ is the size of the current part. Indeed the exponential of an increase followed by a decrease is at most one plus the two separate relative changes, and $e^{-\theta d}-1\le-a_\theta d$ for $d=0,1,2$. Every compensating integral follows that ancestry up to the current time. Stopping the sum at a finite level gives the simultaneous inequality
$$
 \theta(K+A)+a_\theta\int H
 \le (e^{\theta/2}-1)\int m+\log(1/w_\pi)+O_{\omega,\theta}(1).
                                                               \tag{1}
$$
There is no rule choosing a preferred child.

For local service count $s$, an independent application of the same argument gives, simultaneously on all paths, $\lambda s\le(e^\lambda-1)\int m+\log(1/w_\pi)+O_{\omega,\lambda}(1)$. Suppose along an infinite ancestry the proportion of the first $s$ local draws at size at most $B$ tends to zero for each fixed $B$. Then $s^{-1}\sum 1/m\to0$ by first restricting to $m\le B$ and then sending $B$ to infinity. The share identity gives $\log(1/w_\pi)=o(s)$, hence this log share is also $o(\int m)$. In (1) take limsups, then send $\theta$ to zero along positive rationals. The resulting bounds are
$$
              \limsup\frac{\int H}{\int m}\le\frac12,\qquad
              \limsup\frac{\int K}{\int m}\le\frac1{16}.
$$
If for each fixed $B$ the time-integrated number of listed receipts in parts of size at most $B$ is $o(\int m)$, the last bound improves to $1/24$. Indeed the touch rate at $c\ge10$ is $12-30/(c-1)$ and the eight-name rate is eight. A chronological run may have isolated high-load cuts even when these time-integrated bounds hold.

There is a simple obstruction to lowering the $1/2$ just by changing the uniform per-slot accounting. Suppose each newly issued six contributes $v_6\ge0$, two remaining names must already pay $v_2\ge1$, and one charges each of the two inputs the largest of the four increments $v_{r-1}-v_r$ for $3\le r\le6$. The uniform service charge is at least $v_6+2(v_2-v_6)/4\ge1/2$. This claim concerns that particular accounting method. The presence of susceptible triples is the additional physical information that lowers the supply rate for actual dependences in the main theorem.
