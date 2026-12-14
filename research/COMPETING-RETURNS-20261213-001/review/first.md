# Review of the first double and the paid entry into two successions

The supplier succession is infinite almost surely under uniform eligible first name followed by uniform legal partner. From every issued six the proportion of first doubles that cut off all earlier single-omission effects in the new family has lower limit at least $8/495$. Three singles followed by a double can already give the same actual independent mixed-even six while a genuine earlier loss still reaches inside it. The number of singles matters to the omission, even when the new six has the same full actual relation. [First-double theorem](../accounting/first.md) · [Two-completion law](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

## The ten names under an arbitrary exterior

At its issue a six $A$ enters exactly through $M(A)J(p(A),Z)$. Payments on $Z$ preserve this form by testing both old input orientations. A first double leaves four old names $R$, and issues $Q$, with exact predicate

$$
 M(Q)\,[M(R)\text{ or }p(Q)=0]\,J(1+p(R)+p(Q),Z).
$$

At any further cut before a touch of $R\cup Q$, replace $J$ by its updated predicate on the same combined parity and the new exterior. Fix any supported exterior and an admitted combined parity there. All 45 pairs among the ten names work at this very exterior. For two watched letters of $R$ or two of $Q$, put opposite bits on them and use the other group mixed at the required parity. For one watched in each, hold the other three old names mixed and the other five fresh names mixed. Their bits can fit either combined parity and the two flips preserve it. Thus all ten belong to one complete menu until the first touch of their union. This covers an exterior allowing just one parity. A payment in $R$ alone ends this particular wait, including an immediate second double in $R$. [Complete-menu theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

If that menu currently has $z$ others, a single of $Q$ is at least a fraction $6(4+z)/(45+10z)\ge 8/15$ of the next touch. The denominator counts pairs touching at least one of the ten. Under the first-name drawing the unordered pairs have equal weights inside this complete menu. Re-evaluate the ratio at each draw before the touch, allowing $z$ to change. Eventual service follows from the divergent sum of first-choice probabilities $1/(8+4n)$ for any persistently available name.

After one single on an original six, its $r$ surviving slots and the latest fresh six have mandatory mixing on each and an additional predicate of their combined parity and the exterior. To see the combining, sum the paid input bits modulo two to $1+p(F)$. At a fixed value of the outsider's bit this expresses the old original parity in terms of $p(R)+p(F)$. Testing both values of the outsider then gives the claimed predicate. Unrelated draws preserve it. For $r=5,4,3$ these groups share a complete menu at each waiting cut. A single on $R$ accounts for at least $r(6+z)/[\binom{r+6}{2}+(r+6)z]\ge r/(r+6)$ of the touches. Each success supplies the next companion. The product is $2/33$ from the first single. Four singles force the remaining original two to be opposite, independent of their exterior. They must eventually redeem together. Since each original name is eventually spent, every issued six has some first double.

At any issue, split by whether its first touch is a single or a double. In the former case the chance of a four-single redemption on that step is at least $2/33$. In the latter case the new six has chance at least $(8/15)(2/33)$ on the following step. In blocks of two steps the conditional break probability is therefore at least $\delta=16/495$. The exponential lower-tail estimate or the bounded martingale-difference law gives the claimed lower density $\delta/2$. Conditioning at successive issues avoids assuming that these events are independent.

## What each earlier omission can still do

Keep any legal one-birth omission through the redemption. If it omits the original six's issuer, the four singles cannot all use their required names. Otherwise at most one original single is absent. Should a mixed odd new six have support, choose one of the two required equal backward assignments $bb$ at redemption. Take $b$ equal to the extra restored original letter if there is one. Going backwards through every retained single on the original six, choose that same $b$ for its consumed original letter. The contemporary receipt parity determines the other input. Intervening payments may have used an earlier receipt, but at the time of each backward choice its word has already been supplied. If any required word or orientation fails, the proposed support already fails its universal test. Otherwise the original six would be constant at its issue. Hence odd is impossible. Each supported exterior of a fresh six then allows the entire mixed-even factor. Later actual work on that factor and in its exterior preserves the product in every still-defined omission. The redemption on the separate pair removed no meeting between surviving old names. These facts prohibit a path of successive true loss dependencies from entering the new family from before its redemption. Effects in other parts remain possible.

### A three-single counterexample

Use the seed and number fresh names from 9 in groups of six. Take this legal order.

| Birth | Paid inputs | Role |
| --- | --- | --- |
| 1 | 1, 2 | Issue the original six 9 through 14 |
| 2, 3 | 9, 3 then 10, 4 | First two singles on that six |
| 4 | 5, 15 | Shorten the other original group to 6, 7, 8 |
| 5 | 11, 6 | Third original single, loss $e$ |
| 6 | 12, 13 | Issue $Q=39,\ldots,44$ |
| 7, 8 | 39, 40 then 41, 42 | Issue $X,Y$ from $Q$ |
| 9 | 45, 51 | Cross $X,Y$, loss $f$ |

At $e$ the names 7, 8 become an opposite pair. The previously offered 7, 14 is refused. At birth 6 the actual original remainder is the single letter 14. An odd $Q$ would require both equal orientations of 12, 13, one of which makes the old triple constant. Thus $Q$ is an independent mixed-even six. With only $e$ withheld, the remainder is 11, 14. Choose these opposite. This now admits an odd $Q$, with an ordinary exterior supplier fitting the total.

Write $P=(43,44)$ and $t=p(X^-)+p(Y^-)+p(F)$, where $F$ is the last cross receipt. For initial $Q$-parity $q$ the last cross requires $p(P)=q+1+t$ and either $t=0$ or $P$ mixed. Indeed $p(X)+p(Y)=1+t$ in its two old orientations, and when both these parities can be odd the four earlier doubled slots can all equal a constant $P$. With $q=0$ the two tail names must be opposite. With $q=1$ the guard is automatic, even after flipping 43 together with 46 from $X^-$. Both shortened fives can remain mixed. Thus $f$ loses 43, 46 in actuality and keeps it offered on the omission of $e$. The nine actual inputs, all four retained inputs after withholding $e$, and all three comparisons also pass the independent [raw-roster checker](occurrence_control.py) in 0.05 seconds under a 256 MiB cap.

## Choosing the ancestry after seeing the draws

Each supplier has at most six physically distinct children. Mark its first double as the distinguished one. Each alternative can be specified when it occurs, for example by its ordinal as a single or later double. An unavailable ordinal ends the candidate. For an $n$-step script with $k$ exceptions, at least $L=\lfloor n/2\rfloor-k$ of the fixed disjoint blocks are pairs of first doubles. At the beginning of such a block the bound $\delta$ applies to the unconditioned future. The event that a later exceptional ordinal exists need never be conditioned on.

In fact one can count breaks as well as deviations. Let $S$ count the successful unmodified blocks of this script. Iterating the bound on the conditional mean of $4^{-I}$ for the indicator $I$ of success gives

$$
 \mathbb E[\mathbf1_{\text{script completed}}4^{-S}]\le (1-3\delta/4)^L=(161/165)^L.
$$

Take $x=1/1000$. Sum over $k\le xn$ and multiply by $4^{xn}$ for $S\le xn$. Using at most $\binom nk6^k$ scripts with $k$ exceptions gives exponential rate at most

$$
 x\log(6e/x)+x\log 4+(1/2-x)\log(161/165)<-0.0011 .
$$

The polynomial prefactor and integer rounding preserve summability. Almost surely, eventually **every** such prefix from a fixed start has either more than $n/1000$ exceptions or more than $n/1000$ reset blocks. The statement holds simultaneously for all countably many starts. A finite cut has finitely many supplier roots, and every later payment is in the physical descent of one of them. Finitely many children per supplier give an infinite path if arbitrarily late effects of an earlier loss are reached. A reset subtree is unavailable to that earlier loss, giving the claimed necessary restriction even for a retrospectively chosen path. The proportions use supplier steps.

For uniform legal pairs the established two-hit registration estimate also counts doubles on the *new* supplier of a first double, allowing arbitrary intervening time. Given a supplier born at $t$, each later draw $u$ has at most fifteen nominated internal pairs. At a hit identify its fresh six immediately, giving at most fifteen nominated pairs at $v>u$. Restrict both previsible draw counts to at least $cu^2,cv^2$ total offers as appropriate. Conditional summation over $t<u<v$ gives a finite expectation proportional to $\sum_u(u-1)u^{-2}\sum_{v>u}v^{-2}$. Some rational $c>0$ applies eventually almost surely by the quadratic-menu theorem. Each earlier exceptional draw has finitely many eligible registrations and hits. The finite count is of two successive internal hits along supplier ancestry. [Accepted two-hit estimate](../../MOVE-CHOICES-20261212-001/free/occurrences.md#two-hits-on-the-same-producer-under-uniform-pairs)

## Entry from the paid 24

For the bridge, paying $p=(U_1,B_1)$ forces $V$ even in both backward orientations. Before $p$ the flip of $U_5,V_1$ works with opposite $U,V$ parities. On omission of $h$, use the actual twelve total and fix $\beta\ne s$. The previously forbidden parity combination is now possible and mixed tails in $B,U,V$ support the same watched flip. The other restored bit sets the common total. The survivors on the continuing side are an ordinary five $U_{2:6}$, four $B_{2:5}$, singleton and two ordinary sixes at one total. [Bridge](../accounting/bridge.md) · [Entire omission sections](../structure/proof.md)

With $p$ present, the first two returns each force the tail of their respective four to be opposite. On omitting $p$, keep $V$ even and choose the restored $B_1\ne B_5$, $U_1\ne U_6$ so each tested older supplier stays mixed through all orientations and either watch. At $f_0$ the orientations on $U_2$ now force $V$ even for the first time, so this retained payment loses the different watch $U_5,V_1$. On omitting only $f_0$, its restored $U_2$ can stabilize the second return's tail. This gives both individual parents of $f_1$ and the joint omission. The subsequent recurrence uses the same four and five. A neutral cross receipt can be used after its pending children have been tested. Two such neutral receipts are available by continuing the alternating order another step when needed. A retirement double in an ordinary receipt can keep its remaining four mixed, allowing either required old parity. Actually spending $W$ or $F$ prospectively ends the respective literal omission at its first missing input. [Mutual returns](../rhythms/proof.md) · [Unequal counts](../rhythms/rates.md)

I used the [physical roster](../replay/bridge.json) as input to the independent [constant-exception SAT test](occurrence_control.py). The 39-birth tape and its control with the two retirements left out passed 59 two-cut tests and 174 distinct retained-input checks, including the shift of the surviving loss at $f_0$. The first 23 births took 0.14 seconds. Both full tapes together took 1.84 seconds and 37,432 KiB under a 512 MiB cap. These checks cover the stated named comparisons through $f_6$. The infinite recurrence follows from the supplier calculation on its prescribed order.
