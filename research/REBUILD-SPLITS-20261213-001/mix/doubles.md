# Keeping both effects of a double

**Result.** Under a uniform eligible first name and uniform legal partner, the [previous exclusion](extended.md) survives a first double within the followed group at every change. One such change can carry the cause in **two** directions. Include both, arbitrary intervening work, arbitrarily wide preparations and all the [listed returns](proof.md#what-is-counted). From a specified entry the probability of even one path completing $j$ passages between entries is at most $\min(1,10(0.98)^j)$. Infinite succession without another completed passage also has probability zero.

**Nearest result.** The earlier single uses miss a loss after three draws. In the sixteen, double two names of $A$, issuing $U$. Cross $U_1$ with $B_1$ to issue $X$, then a remaining $A$ with $X_1$. The second row forces the $A$ triple mixed since one old orientation of $U$ is odd. The third separates an opposite pair. With the original $g$ omitted take the old two survivors opposite. Then the original $A,B$ are mixed at odd joint parity with one restored name apiece. The second row leaves a mixed four on $A$ and the third a triple. Keep the restored letter opposite the unwatched survivor. The watched $A$ survivor can now flip with $B_2$, fitting the total with the fresh receipt.

## What the estimate follows

Keep the [age calculation](extended.md#which-changes-are-allowed). At a double in an ordinary list of size four or five, follow the residual $S$ and new six $U$ with their exact joint condition
$$
 H_{|S|}(S,U)=M(U)[M(S)\ \text{or}\ p(U)=0].
$$
While followed, this list and the untouched protected six have only the total connecting them with the remainder. Each letter in the list admits a single flip, so all share the six's complete menu. This property survives service elsewhere. Apply the [two-orientation rules](../../FIRST-DEPARTURE-20261213-001/renewal/proof.md#which-parts-are-covered).

* In $H_3$ one external use of $S$ gives $H_2$. An external use of $U$ gives an ordinary triple on $S$ because one old orientation of $U$ is odd. Keep following that triple under the same deadline.
* In $H_2$ one external use of $S$ separates a mixed-even six, and one of $U$ separates an opposite pair. Either can be a new loss $h$. Charge every eligible later exit from it and follow the eligible ordinary three to five of the external input supplier. On a hit of $U$ **also** follow the five surviving $U$ letters. Both comparisons use the new receipt for their deadline.
* Also allow one $S$ with one $U$ in $H_2$ as $h$. This makes the [twelve with the receipt](../../FIRST-DEPARTURE-20261213-001/renewal/twelve.md#what-separates). Follow the eligible $U$ five. There is no second outside supplier. This can overlap a direct entry into that twelve.
* At an ordinary triple keep the original rule. An unlisted use inside a followed list ends just that way of following. All work elsewhere stays unrestricted, even inside another list followed in parallel. Each change requires actual restoration on withholding its immediate predecessor.

The extra five matters. Cross $A_1,B_1$ to issue $X$, double $A_2,A_3$ to issue $U$, then pay $h=(U_1,X_1)$. At $h$, $A_4,A_5$ separate. Without $g$ the first cross restores a third letter to this residual list and $A_4$ can still meet $B_2$. Pay $(U_2,X_2)$ to issue $Y$, $(U_3,X_3)$ to issue $Z$, then $(U_4,Y_1)$ and $(X_4,Z_1)$. These last two payments lose the meetings of $U_5$ and $X_5$ respectively with $B_2$. Omit only $h$ and take $A_4,A_5$ opposite. The two sixes were then ordinary, and the restored first letter of each can stay opposite its last unwatched survivor. This restores both meetings on one tape.

## Counting changes at unbounded ages

Use $r=3,4,5$ for ordinary lists and $8,9$ for $H_2,H_3$. Use $m,c,s,t$ from the [single-hit calculation](extended.md#the-age-at-the-changes) with these list sizes. For any vector of future prices $B$ at size $m+4$, add $(m-t)B_r$ for a wait, then the following terms before dividing by $m$.

| List | Additional numerator |
|---|---|
| 3 | $sB_2$ |
| 4, 5 | $sB_{r-1}+[r(r-1)/(c-1)]B_{r+4}$ |
| 8 | $[s+24/(c-1)]B_2+(3/4)sB_5$ |
| 9 | $s(B_8+2B_3)/3$ |

Here $B_2$ pays once for the observed change and adds the largest ordinary continuation price. The term $24/(c-1)$ counts twelve internal pairs. Six of eight external hits are on $U$ and can continue in two ways. In list 9 three of nine hits leave list 8. The remaining six leave list 3. These are upper bounds at each physical cut. Sum future prices without assuming independence, including when the same service is seen twice.

| Reward summed over later changes | Divide by | 3 | 4 | 5 | 8 | 9 |
|---|---|---:|---:|---:|---:|---:|
| 1 | 1 | $1/2$ | $1/5$ | $1/10$ | 1 | $1/2$ |
| $m_h-4$ | $m-4$ | $3/4$ | $3/8$ | $11/50$ | $7/5$ | $7/10$ |
| $(m_h-4)^2$ | $(m-4)^2$ | 3 | 4 | 3 | 6 | 4 |

To verify these expected upper bounds, take $B$ equal to the five coefficients of each row and $B_2=1+\max(B_3,B_4,B_5)$. The additional numerator is at most $(t-\delta)B_r$ for $\delta=0,4,8$ respectively. Multiply the difference by $c-1$. It is affine with nonnegative slope and nonnegative value at the smallest even $c\ge r+6$. The [exact check](doubles.py) tests both endpoints in this form. Induct on a finite horizon and increase it, using $m[1-(1-4/m)^2]\le8$. Thus even squared sizes are integrable at these changes. The [infinite second moment](../late/start.md#a-sharp-waiting-time-tail) concerns the time available without requiring any such changes.

Take the first two rows at size 104, with $k_h\le(m_h-4)/4$. Use the one-step formulas backwards over all even menu sizes. Summing the two initial lists gives
$$
 \mathbb E\sum_h k_h <0.49,\qquad \mathbb E\sum_h1<0.085.
$$
The [exact recursion](doubles.py) checks the same inequalities with the analytic bounds starting at 108 and 204. There is no cutoff on the histories.

## Combining all the entries

Use weight $4/5$ for the sixteen and the [preceding weights](extended.md#charging-every-possible-exit) otherwise. Each eligible service of a ten outside the deadline leads to one complete fourteen regardless of the local pair. Its next service precedes expiry with chance at least $14/(14+12)=7/13$, since each protected name has marginal hazard $2/N$. These services are distinct, disjoint from services of tens, and in the same remaining interval. Thus in expectation at most $13/20$ of safe services in the interval are eligible services of tens. This compares expected counts.

The additional trigger allowance per expected safe draw is therefore
$$
 c_*=(13/20)(4/5-1/10)(6/45)(14/20)(36/91)=21/1250 .
$$
Use the whole interval for the ten. For the twelve and sixteen count only the remaining interval after the three averaged draws. None of those three was on a ten. At each later $h$ the [whole-family bound](extended.md#charging-every-possible-exit) becomes $(3863/5000)k_h+1283/1000$. It counts all qualifying entries after that change regardless of the preparation. The total added price from both initial fives is at most $487629/1000000$.

| Entry | Expected outgoing weight at most | Relative upper bound |
|---|---:|---:|
| Ten | $5671/6000$ | 0.945167 |
| Twelve with outside receipt | $4608311/4719000$ | 0.976544 |
| Twelve with inside receipt | $382541/4180000$ | 0.915170 |
| Sixteen, direct and through changes | $658452561/874000000$ | 0.941723 |
| One parity class less at most two | $85909/105000$ | 0.818181 |
| Pair | $5671/48000$ | 0.945167 |

Each relative bound is below $0.98$. The [iteration](proof.md#check-and-iteration) proves the stated result. The finite expected total number of changes also excludes an infinite succession of just those changes. [Independent check and large excursions](../late/unbounded.md).

Further internal uses of a still joint predicate, or following additional outputs of another previously prepared predicate at the same change, can exceed this description. There is no restriction preventing those births.
