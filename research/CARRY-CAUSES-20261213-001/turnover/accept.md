# Independent exact check of accepting a return while its daughters are unused

**The expected number of credits is less than one through 161 family services**, both when the observer may wait and when the decision must be made at birth. At 162 the upper estimate crosses one in both cases. The actual mean at 162 remains undetermined. I checked the rule for waiting and computed the boundary with integer arithmetic in different coordinates from the [primary calculation](../accumulation/accept.md).

The start is the named loss whose payment divides its fourteen-name part into a pair and a sixteen. A credit requires a new causally reached copy of that payment, including the whole prepayment relation. Under the weighting, the first eligible name is uniform and its partner is uniform among its legal partners. The observer can inspect the past and accept while both daughters are wholly unused. Acceptance withdraws the entire physical descendant family from further credits. All its subsequent draws still count toward the service horizon. These conditions matter if a later descendant has another causal explanation.

## Reserving the whole unused copy

Let the remaining prices be $d$ per unclaimed name outside all reservations, $a_i$ per separate reservation in state $i$, and $b$ for each wholly unused candidate with both of its daughters. In the last case the pair and sixteen are included in $b$. The terminal prices are $d=a_i=0,\ b=1$. This is a disjoint accounting of the names. Forming a further copy inside an older candidate requires a service there, which ends the older candidate's unused status. Accepting a still unused copy therefore removes precisely its own bundle. Accepting several at the same cut can be done successively.

Use reservation states in the order $2,6,10,14_b,12,16_o,16_X,20,18$, where $14_b$ cannot pay the desired loss at its next service, $16_X$ is the sixteen left by that loss, and $16_o$ is the sixteen produced by servicing the twelve. If the respective reservation acts, the mean prices $E_i$ for its resulting parts at the next cut are
$$
 \left(a_6,\ a_{10},\ \frac{39a_{14_b}+6(14d)}{45},\
 18d,\ a_{16_o},\ 20d,\ a_{20},\ 24d,\ 22d\right).
$$
An outgoing wholly free part costs its number of names times $d$. A qualifying unreserved fourteen, known before its payment, has mean outgoing price $C/91$, where
$$
 C=36b+24(a_6+a_{12})+31a_{18}.
$$
These probabilities use the whole fourteen. The physical cases and the different first services of the two sixteens are given in the [transition check](../replay/stock.md).

Let $S$ be the total family size before the service, including all descendants of accepted copies. The primes below are the prices at this earlier cut, with prices at the next cut on the right. The upper costs satisfy
$$
 \begin{split}
 d'&=\max\bigl\{(1+4/S)d,\ (1-14/S)d+C/(91S)\bigr\},\\
 a_i'&=(1-s_i/S)a_i+(s_i/S)E_i,\\
 b'&=\max\bigl\{1,\ ((S-18)b+2(a_6+a_{16_X})
                         +16(a_2+a_{20}))/S\bigr\}.
 \end{split}
$$
Here $s_i$ is the reservation's size. An unreserved service adds four free names or replaces fourteen free names by the paid outcome. The same maximum of these two increments bounds every unreserved service, whose total probability is its free population divided by $S$. A reservation acts with probability $s_i/S$. For a waiting bundle, the probabilities that its pair and sixteen act are $2/S$ and $16/S$. When either acts, the untouched sibling keeps its own reservation. A draw in an already accepted family earns nothing and advances the service count.

The waiting observer can instead take one immediately. Decisions between family services can use outside observations. Until the next local first name is revealed, these observations provide no advance information about its local pair. This follows also by giving the independent parts separate service clocks. Therefore the maximum covers adapted waiting, including decisions at different cuts. With acceptance only at birth the newborn value is $b'=\max\{1,a'_2+a'_{16_X}\}$. Declining it leaves both ordinary reservations for later service. In the primary notation these coordinates are $a_i=s_i d+v_i$ and $b=18d+v_2+v_{16_X}+u$. In particular, the $18d'$ subtracted on acceptance there is exactly the mass surrendered.

## Charging the first causal link

Write $\tau$ for the first genuine direct successor. Before $\tau$ a later copy cannot already be causally reached from the opening loss. At $\tau=j$ there is at most one newly issued copy and the remaining names can all be carried as free. From this cut onward the bound admits every new physical match. Starting with $S_j=18+4j$, charge
$$
 B_j=\max\{S_jd_j,(S_j-18)d_j+b_j\}.
$$
The [first-successor calculation](first.md) and [receipt expiry bound](../accumulation/idle.md#include-the-cost-of-the-first-link) give
$$
 \Pr(j\le\tau<\infty)\le t_j
  =\min\left\{\frac{22346422313}{283391685720},
               \frac{35}{(2j+3)(2j+5)}\right\},\qquad j\ge2.
$$
Put $W_1=0,\ W_j=\max_{2\le i\le j}B_i$. Expanding $W_\tau$ through horizon $n$ gives the upper bill $\sum_{j=2}^n(W_j-W_{j-1})t_j$. This permits the type at arrival to depend on $\tau$.

The two adjacent boundary comparisons suffice. All recurrence coefficients in these coordinates are nonnegative at the sizes used. One service back from terminal prices gives $d,a_i\ge0,\ b\ge1$. Increasing the horizon can therefore only increase every fixed-cut $B_j$ and $W_j$. Summation by parts gives weights $t_j-t_{j+1}\ge0$ on the prefix maxima and $t_n$ on the last one. This proves horizon monotonicity for both bills, including the extra final cut.

| Credit rule | 161 services, exact value enclosed | 162 services, exact value enclosed |
|---|---:|---:|
| While both daughters are unused | [0.997594143545, 0.997594143546] | [1.003601362267, 1.003601362268] |
| At birth | [0.997589206447, 0.997589206448] | [1.003596415206, 1.003596415207] |

The [independent script](accept.py) takes maxima as integer comparisons over a shared denominator at each cut. It combines the finite-arrival tails as exact rationals and rounds only the displayed endpoints. The primary upper roundings exceed the exact values by less than $5\cdot10^{-11}$ at these four comparisons. The pilot at 16 and 40 services and the exact boundary check each took 0.02 seconds. Peak resident memory was below 13 MiB.

~~~sh
script=research/CARRY-CAUSES-20261213-001/turnover/accept.py
timeout 15s prlimit --as=134217728 -- python3 -IB "$script" --pilot
timeout 20s prlimit --as=134217728 -- python3 -IB "$script"
~~~
