# Quadratic accounting from one whole twelve

Use uniform eligible first name and then uniform partner. Let $P(s)\le s/10$ be the price of an observed first whole part of size $s\le10$, with either location for the earlier cause's receipt. Starting at a twelve carrying $h$, the total expected price of the following entries is at most $24/5$.

* Count the first visits of $h$ on every ancestry. End that search on an ancestry once its first visit occurs.
* At every true $h\to f$ before such a visit on its ancestry, including the service creating it, also count all first visits carrying $f$ in all daughters of this payment. This new search can outlive $h$.

Entries for different comparisons can share the same physical part. Summing their prices includes both uses. For first tens only, a unit price is allowed. For the **unweighted** count of every first part through ten, use $1\le s/2$, giving an upper bound of 24. The computations below do not direct the drawing.

## The bound

Write $\Phi(m)=m(m+4)$. A payment in size $m$ gives daughters of even sizes $c_i$ with sum $m+4$. The exact reduction on dividing is
$$
 \Delta=\Phi(m+4)-\sum_i\Phi(c_i)=2\sum_{i<j}c_i c_j .
$$
Without division, $m\Phi(m+4)=(m+8)\Phi(m)$. Every true direct target divides its acting part, since two previously meeting survivors must separate. The still-unresolved input size is at least twelve.

For the new comparison $f$ the expected first-visit price in a daughter of size $c$ is at most $c/10$. If $c>10$, there must first be a service there. The sharper bound is $c(c+4)/[10(c+8)]$, by racing that first service against the independent exterior termination at rate at least eight, or using the interior safe fraction at most $1-8/c$. At the next cut keep all actual daughters and apply the ordinary unresolved-mass bound. The same estimates follow directly from the [first-visit mass inequality](../../DELAYED-VISITS-20261213-001/accounting/renew.md#paying-for-the-first-visits). They are conditional at $f$ and do not condition on which later daughter proves useful.

If at least two daughters have size at least four, or there are at least three daughters, then $\Delta\ge4(m+4)$. Indeed two parts with smaller size at least four cost at least $8m$. For three or more parts the minimum occurs at $2,2,m$, giving $8m+8$. Thus $\Delta/40$ pays all the new $f$ costs. For the remaining two-part case $2,c$, $c=m+2$, the slack is exactly $c/10$. The mandatory service in the large part saves $4c/[10(c+8)]\ge2/10$, enough for the pair as well. Directly charging $(m+4)/10$ without this saving would need the weaker $\Phi/35$ bound for $m\ge12$. A small part being transferred for the old comparison costs $P(c)\le c/10\le\Phi(c)/40$, so these transfers are paid separately from $\Delta/40$.

Keep $\Phi(m)/40$ on each unresolved live part for $h$. At a service in an outside part, the bound on its bill including continuing allowances, old-visit transfers and new grants is pointwise $\Phi(m+4)/40$. Its possible excess at rate $m$ is eight times its opening allowance. Ending $h$ elsewhere at rate at least eight simultaneously discards the allowances in all these parts. In a part holding the old receipt, a potential target must avoid it, of probability $q_m=\binom{m-6}{2}/\binom m2$. For $m\ge12$, $q_m\le1-8/m$, so its local expected bill is at most its opening allowance. A safe service first isolating the old receipt can still be an $f$. Include its grant and discard subsequent old allowances. If the receipt is in an already transferred part, its ending still acts on the unresolved parts. Sum to a finite horizon and increase the horizon. Conditional expectation at the physical $f$'s then replaces the grants by all their actual visits. The opening price is $\Phi(12)/40=24/5$.

## Large divisions at any observed time

The same ledger in units of $\Phi$, retiring first visits and recording the full division losses, gives $\mathbb E\sum_f\Delta_f\le192$. Write $S=m+4$, $c_*=\max_i c_i$. Since $\sum c_i^2\le c_*S$, we have $\Delta_f\ge S(S-c_*)$. The expected price of *all* new first visits issued by those $f$ with at least $u$ names outside their largest daughter is consequently at most $192/(10u)$. This includes arbitrarily large daughters and any number of other splits. With $d\ge k\ge2$ daughters the same price is at most $192/[20(k-1)]$, because $S-c_*\ge2(d-1)$. The probability of any such issuer is at most $192/[4k(k-1)]$, using $S\ge2d$ as well. Thus the only large-sidedness regime still capable of retaining a fixed positive bill as the issuing sizes increase has a largest daughter with bounded total size left outside it on a subsequence. The [literal narrow-split family](thin.md) attains the minimum outside size of two.

## What the size-only lower bound rules out

Consider specifically *additive* certificates which charge the continuing old comparison and, at each candidate target, a separately maximized first-visit allowance for the new one. Impose only the complete-menu size, intact receipts, effective rate and surviving-name tests. Normalize an external terminal ten to one. The price of an unresolved external twelve in this relaxation is at least $24/5$.

Allow successive nonsplitting draws to reach $M=12+4a$ with external survival factor $\Phi(12)/\Phi(M)$. Next repeatedly permit the split $2,n+2$, new receipt on the large side, continuing the old exterior cause there. Immediately at such a split the internal new account on size $v=n+2$ must admit a safe service distributing $\lfloor(v-8)/10\rfloor$ external tens and a part of size 12 through 20 holding both sixes. Its allowance is therefore at least $q_v\lfloor(v-8)/10\rfloor\ge v/10-O(1)$. This uses none of the special two-part receipt-eight choices once $M$ is large.

Set $n_i=M+2i$, $p_i=n_i/(n_i+8)$ and $J_i=\prod_{a=0}^i p_a$. Since $\Phi(n_i)=p_i[\Phi(n_i+2)+4(n_i+5)]$, summation gives $\sum_iJ_i(n_i+5)=\Phi(M)/4$. Also $\sum_iJ_i=M/6$ by the same calculation with $n_i=p_i[(n_i+2)+6]$. Both terminal terms vanish by the explicit product $J_i=M(M+2)(M+4)(M+6)/[(n_i+2)(n_i+4)(n_i+6)(n_i+8)]$. The accumulated grants at size $M$ cost at least $\Phi(M)/40-O(M)$. Pulling back to twelve and letting $M$ increase proves the lower bound.

From a *live* external ten the relaxation permits nonsplitting services to fourteen and eighteen, then outputs $8,2,12$ with the fresh six in the eight. The external unresolved twelve must be funded at that payment. Thus even ignoring all other returns the ten's allowance is at least $(10/18)(14/22)(18/26)(24/5)=168/143>1$. A unit-priced ten cannot contract by these inequalities. The continuing account that repeatedly chooses the narrow split and each new account that chooses an immediate many-ten split use competing futures of the same part. This is a lower bound on the separate worst-case invoices. It is neither a lower bound on a single coupled stochastic history nor a prohibition on certificates using current relations or shared comparisons.
