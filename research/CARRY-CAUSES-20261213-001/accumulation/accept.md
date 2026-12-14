# Charging one return at a time on the birth-35 example

**Result.** From the exact prepayment type at 35, even an observer who takes credit at different times earns less than one in expectation through **161 family services**. The observer sees the entire past and can accept a new reached copy as long as all its daughters are untouched. Its whole family then ceases to be available for further credits. All physical work there continues. This is the [adaptive test](observe.md), with uniform eligible names and then uniform partners. A different bound covers a [single common cut through 387](idle.md).

**Why vary the times?** Taking the first reached copy in every family immediately is insufficient as an upper count on an individual tape. On a [checked preparation](../replay/bypass.md), 35 reaches the first copy at 39. Its receipt is spent at 41. The earlier 35 can still reach 50 and through it the two fresh copies at 53 and 56. Their paths keep birth 39 in the history and skip it in the list of causes. Accepting 39 rules out both credits. The construction pays for all these services. It establishes a possibility only.

## The upper calculation

Let $\tau$ be the first genuine direct successor in the whole family. Use the [same unconditional tail](idle.md#include-the-cost-of-the-first-link) on finite $\tau$, the same first-successor cap $22346422313/283391685720$, and allow **all** physical matches from that time on. No earlier unused copy is eligible. The nine reservations in the [fixed-rank calculation](idle.md#what-can-make-another-copy) still apply. Keep an unclaimed unused copy's pair and sixteen as two separate reservations. Both are present until first service or acceptance.

At rank $j$, write $S=18+4j$ for total size, $U$ for the number of names in still unclaimed families, $z_i$ for the numbers of unclaimed reservations and $D$ for the number of unclaimed unused copies since $\tau$. Allow the future credits
$$
                       d U+\sum_i v_i z_i+uD .
$$
At the horizon take $d=v_i=0$, $u=1$. At an earlier cut of size $S$ use the coefficients at the following cut on the right. Write $s_i$ for each reserved size, $w_i$ for its mean child reservation price on service, and set
$$
 \begin{aligned}
 h &= \max(0,[36(u+v_2+v_{16})+24(v_6+v_{12})+31v_{18}]/91),\\
 d'&=(1+4/S)d+h/S,\\
 v'_i&=(1-s_i/S)v_i+(s_i/S)(w_i-h),\\
 u'&=\max\{(1-18/S)u,\ 1-18d'-v'_2-v'_{16}\}.
 \end{aligned}
$$
The sixteen here is the one with the new receipt. The other sixteen, obtained from the twelve, has its own reservation. An unclaimed service adds four unclaimed names. The opportunity for a new match is charged on the mass $U-\sum_i s_i z_i$. The chance of servicing each dormant copy is $18/S$. The first option in the maximum for $u'$ therefore covers waiting. Taking one credit removes one dormant option, eighteen unclaimed names, and precisely one reservation each for its pair and its sixteen. The second option pays this choice. The terms add across the accepted copies. This proof conditions before the next draw, including before its first name is seen. Outside observations between services do not anticipate the local pair. Already accepted families continue to consume services in the denominator.

At the first direct successor charge $Sd+\max(0,u+v_2+v_{16})$ at that cut. Use the increasing envelope and unconditional finite-arrival tail as [before](idle.md#a-finite-inequality-with-outward-rounding). For acceptance only at birth there is no option carried past the decision. Replace the first entry in the maximum for $u'$ by zero, effectively pricing the newborn at the greater of the value of its reservations and the immediate credit less eighteen names.

## Checks

[Code](accept.py) · [Integer upper bounds](accept.json) · [Independent calculation](../turnover/accept.md). The code stores $Sd$ and rounds each price upwards to multiples of $10^{-12}$. It enforces the acceptance inequality **after** rounding the inventory prices. The 40-service pilot took 0.022 seconds. Scaling quadratically to the cap of 388 gives under three seconds. Both searches ended in under one second with a 128 MiB cap.

| Policy | Through 16 | Through 100 | Through 161 | First unpaid horizon, 162 |
|---|---:|---:|---:|---:|
| While the whole family is unused | 0.155204 | 0.632306 | 0.997595 | 1.003602 |
| Only at the actual birth | 0.155204 | 0.632295 | 0.997590 | 1.003597 |

Each entry rounds upward. The final column is an **upper bound above one**. There is no evidence here of an actual mean above one. The proof did not keep every later link in the estimate. That relaxation [necessarily breaks down](idle.md#a-limit-on-every-calculation-that-discards-the-later-links) for longer horizons.

~~~sh
part=research/CARRY-CAUSES-20261213-001/accumulation
timeout 15s prlimit --as=134217728 -- python3 -B "$part/accept.py" | cmp - "$part/accept.json"
~~~

## Why an observer cannot know the future

As a separate control, offer one credit for the present fresh source itself or allow up to 16 more family services to earn credits from it instead. The only route to a later credit needs at least one true direct successor. At most four disjoint whole families of 18 can have been accepted by the last rank, since there are only $18+4\cdot16=82$ names then. Starting the future trial therefore earns at most $4(0.078854)<1$ in expectation. A decision made before seeing any local service is worth exactly one if it takes the initial credit. A rule allowed to inspect the future takes the [two later copies](../replay/fork.md) whenever that specified tape occurs and takes the opening credit otherwise. Its expectation exceeds one.

This difference concerns an optional **selection test**. Throughout the survival proofs a line may be identified in hindsight on the full history. The [necessity argument](finite.md#positive-survival-would-require-many-independent-new-starts) covers every such line. It is the claim that a selected family starts afresh which would fail under advance knowledge of its own draws.
