# How far the finite test reaches at birth 35

**Claim.** Knowing the entire 14-name missing-word factor and chosen pair at the [two-double cross](../turnover/proof.md), begin with just that paid loss. Under uniform eligible first names and then uniform partners, for **every fixed** $1\le n\le387$ the expected number of new unused occurrences of this type reached by the [full causal test](finite.md) is below one. Count the services in the entire family, starting with its two and sixteen. Other draws interleave freely. The first unpriced horizon of this bound is 388. We did not compute the actual mean there.

## An actual two-copy trial

At 16 further services there is positive probability of two such copies. Redeem the pair, spend nine births on a division producing two independent mixed-even sixes, then use two disjoint doubles and a cross on each. [Four histories](../replay/fork.md) have the specified type by matching all 16,384 words and the paid pair. Omitting the common loss restores all 20 refused meetings in each copy separately. Both copies have unused daughters at the same cut. The older loss at 35 also restores them, so this example does not exclude a shortcut. Omitting one copy has no such effect on the other. Quantifying the future of **each fresh copy** uses neither older explanation.

The type test gives an upper bound **0.071247** on the mean at precisely 16, including all other routes. This is compatible with an arbitrarily large number of fresh descendants being possible in a finite chosen order. The four histories are not four independent trials. Keeping all real inputs and order even when there is a shortcut is essential.

**How much branching a positive test would need.** At any horizon, a nonzero count requires a direct successor. Conditional on there ever being one, a mean above one before conditioning would require a mean above $1/p>12.68$. In particular some histories must have at least thirteen unused copies together. That count is physically attainable. Starting with one fresh copy, use the checked 16-service continuation on one untouched copy at a time. It consumes one and gives two, so twelve repetitions give thirteen in 192 services. After each division, pre-existing independent families still have the same comparisons on all subsequent tests. Requiring the entire exact order has probability at least
$$
              \prod_{j=0}^{191}\binom{18+4j}{2}^{-1}>0 .
$$
The bound pays all the waiting among the competing families. At 192 the unrestricted unconditional mean is at most 0.503124 by the calculation below. This is a test of a finite preparation and an upper estimate on the whole drawing, with no frequency inferred from the construction.

## Include the cost of the first link

Write $\tau$ for the first service with a genuine direct successor, with infinity allowed. There is none at the first service. The [two-list and exterior estimates](../turnover/first.md) give
$$
 \Pr(\tau<\infty)\le p=22346422313/283391685720<0.078854 .
$$
This uses the full unrestricted drawing on both daughters. For $\tau\ge j$ to be finite, the original receipt must survive effectively through $j-1$ family services. With $S_i=18+4i$ names after $i$ services and the [expiry rate](../../PAY-RETURNS-20261213-001/review/isolation.md#the-rate) at least eight,
$$
 \Pr(j\le\tau<\infty)\le t_j=\min\left(p,\prod_{i=0}^{j-2}\frac{S_i-8}{S_i}\right)
             =\min\left(p,\frac{35}{(2j+3)(2j+5)}\right).
$$
Use the product only up to the preceding service. A draw first isolating the original receipt can itself be a last target. From $\tau$ onward allow **every** physical occurrence of this type, even if it has no causal explanation. This overcount buys a finite upper estimate and has a provable limitation below.

## What can make another copy

At the opening fourteen let the two old names be $R$ and the two mixed sixes be $A,B$. With parities $r,a,b$ the missing words have $r+a+b=0$ and $(a,b)\ne(1,1)$. Exactly the coordinate sets $A$ and $B$ among the six-element subsets lack a projected word. Indeed up to four entries in each group can be extended mixed at either parity. If five lie in one group, complete it mixed, choose the other group even and use the remaining old freedom to fit the total. Hence any naming that matches the full table must preserve or exchange these two groups. All permutations within them and the old pair do work. Exactly 36 of the 91 pairs pay a matching cross. In particular, any intact physical receipt within a qualifying fourteen has to be one of the two mixed sixes, since it enforces mixing. Both are touched by the payment. Any earlier cause directly accounting for that cross must therefore have its receipt **outside** the fourteen.

The [local enumeration](../replay/stock.md) checks the following full transitions. Reserve a part while its present table excludes a qualifying payment. Never reserve any of its names twice. An unused copy has two reserved parts for its daughters and also earns one at the terminal horizon if neither has been served.

| On servicing the same opening fourteen | Pairs | Parts to reserve |
|---|---:|---|
| Cross its sixes | 36 | New unused copy with two and sixteen |
| Use one old name and one of a six | 24 | An even six and a twelve |
| Other pair | 31 | An eighteen |

* In each pair, redemption gives an even six. From an even six the next service gives a ten. From that ten 39 of 45 services give a fourteen that cannot pay this exact type on its next service. Reserve that fourteen until its next service. Release the other six choices to the unreserved population immediately.
* The sixteen from a copy becomes a whole twenty at its first service. The twelve from a failed attempt becomes a whole sixteen, with no further condition assumed about that sixteen. Reserve each until its following service.
* Drop the reservation at a service in the bad fourteen, the eighteen, the twenty or the latter sixteen. All charges from their descendants then go through the unrestricted part of the estimate.

These are analytical reservations only. Every available name can be drawn on every service. All earlier approvals and preparations made while the receipt waited are allowed.

## A finite inequality with outward rounding

At a fixed terminal service $n$ the cost is the count of unused copies. Bound its conditional mean from time $j$ by a constant $c$, plus $u$ per current unused copy, plus $v_i$ per part in reservation state $i$. At $j=n$ use $c=0,u=1,v_i=0$. Write $v_{16}$ for the copy's sixteen. Stepping backward, use the old coefficients on the right. The maximal possible addition on one service in the unreserved population is
$$
 h=\max\{0,[36(u+v_2+v_{16})+24(v_6+v_{12})+31v_{18}]/91\}.
$$
This follows by conditioning on the acting part. If it has the right table the displayed average applies. Otherwise issue no reservations and no copy. If a reserved part acts, the changes are paid by the transitions above. Let $w_i$ be the mean sum of the next reservation coefficients after servicing part $i$ of size $s_i$. Then a valid replacement at step $j$ with $S_j$ names is
$$
   c'=c+h,\qquad u'=(1-18/S_j)u,\qquad
   v'_i=(1-s_i/S_j)v_i+(s_i/S_j)(w_i-h).
$$
Indeed a part acts with probability $s_i/S_j$, and exactly eighteen names can spend the opportunity to count a given idle copy. Subtracting $h$ on the reserved population removes the double charge. Counting all possible effects of the same draw by addition does not require independence.

At the first target $j$ there is at most one new unused copy and no earlier ones. Start with no other reservations. The bound is $B_j=c_j+\max(0,u_j+v_{2,j}+v_{16,j})$. Even if that target has a different type, its later descendants may all be used. Put $W_1=0$, $W_j=\max_{2\le i\le j}B_i$. The desired unconditional mean is at most
$$
           \sum_{j=2}^n(W_j-W_{j-1})t_j .
$$
This is obtained by expanding $W_\tau$ on finite arrivals only. No independence between $\tau$ and the resulting type was used.

[Code](idle.py) · [Recorded integer ceilings](idle.json) · [Independent check](../qreview/idle.md). Round every backward coefficient **up** on a grid of step $10^{-12}$. This is valid even for negative reservation values because every population count multiplying a coefficient is nonnegative. Compute $h$ exactly from those rounded coefficients for the next substitution. Use the same rounded tail at each horizon. The pilot through 50 took 0.02 seconds, giving an estimate under a minute for the quadratic sweep bounded at 2,000. The two checks through their first missed inequalities together took 0.2 seconds under 128 MiB.

| First-link ceiling | Last consecutive horizon paid | Largest upper bound through it | First allowance at or above one |
|---|---:|---:|---:|
| 0.10 | 304 | 0.999169 | 1.002381 at 305 |
| Exact fraction above | 387 | 0.998958 | 1.001505 at 388 |

~~~sh
part=research/CARRY-CAUSES-20261213-001/accumulation
timeout 45s prlimit --as=134217728 -- python3 -IB "$part/idle.py" | cmp - "$part/idle.json"
~~~

## A limit on every calculation that discards the later links

This failure cannot be cured for all horizons simply by counting **physical** copies more accurately after one direct success. In the original pair family, redemption and three more services have a positive chance to give a genuine direct copy while the sixteen waits. Its separate new pair is an independent fresh start. The same observation holds after any prescribed finite number of such genuine transfers with positive probability. No wait is then required in the continuing process.

From a separate pair the [independent releases argument](../../RENEW-CAUSES-20261213-001/escape/sharp.md) finds $T<\infty$ and $\mu>1$ giving exponentially many unexamined reserved pair births in expectation by auxiliary times $jT$. The test designating those pairs does not read their tapes. From each pair the four local payments just described give a physical occurrence of the type within a further unit of time with a fixed positive chance. A physical occurrence contributes expected unused time at least $(1-e^{-18})/18$ through the following unit. The disjoint trials therefore give an exponential lower bound on the **integral** of expected physical unused counts, after the fixed initial finite event. It follows that their supremum over times is unbounded. The service-count mixture in the [finite test](finite.md#one-type-one-finite-number-of-services) gives the same conclusion for discrete horizons. One may take the initial event to be a finite ranked prefix and start this argument anew at its last payment.

The extra copies may have no causal path back to 35. Even paying a fixed number of genuine links before relaxing that condition cannot give an all-horizon exclusion by this method. The distinction between a repeated population and an inherited consequence is decisive here.
