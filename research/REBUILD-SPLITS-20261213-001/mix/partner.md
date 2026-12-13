# When the other input also comes from a double

**Result.** The [mixed extinction theorem with doubles](doubles.md) continues to hold when the other input can supply either a joint list or two new ordinary lists from one earlier double. Up to three lists can continue from one change. The probability that any route from a specified small entry completes $j$ passages through these entries is at most $\min(1,(200/19)(0.99)^j)$. This is a bound on the whole count, including alternatives after seeing the draws. The same method permits [arbitrarily wide prepared entries](wide.md) with the stated extra test on their next draw.

## A repeating reason to count both inputs

Write $A,B$ for the fives after $g$. Cross $A_1,B_1$ to issue $X$, then $A_2,X_1$ to issue $C$. Double $X_2,X_3$ to issue $U$, leaving $H_3(S,U)$ with $S=(X_4,X_5,X_6)$. Pay $h$ on $A_3$ and one of $U_1,X_4$. Either payment makes $A_4,A_5$ opposite. With $g$ omitted, the first cross restores an additional $A$ and $B$ letter as in [the ordinary calculation](../inside/proof.md#creating-the-new-source). This leaves a mixed triple in place of the pair. The meeting of $A_4$ and $B_3$ remains possible.

Spend the other of $U_1,X_4$ with one letter of a fresh ordinary six. In either order $X_5,X_6$ now have to be opposite, losing the meeting of $X_5$ with $B_3$. Without $h$, if $U_1$ was restored, take all of $U$ even and mixed so $S$ is unrestricted. If $X_4$ was restored, hold it opposite $X_6$ after the cross on $U_1$. In both cases the meeting returns. Mixing the tails and choosing the new receipt's parity fits the total. Retaining both uses forces the pair even if the original $g$ was omitted.

One can repeat this test. After $h_i$ cross the first letter of the reserved $C_i$ with $B_2$ initially, then with the second letter of the already used $U_{i-1}$ in later repetitions. This issues $C_{i+1}$. Double the next two letters of $C_i$ for a new $H_3(S_{i+1},U_{i+1})$. Pay the second of the two preceding inputs against the first of the next two. Each successive pair of distinguished losses is exactly the calculation above. The other input is in a separate list with either orientation available, the $B_3$ tail stays mixed and no distinguished receipt is used. A still earlier distinguished omission keeps the cross that shortened $C_i$, its double and both determining uses, so the forced pair stays opposite. This is a chosen history. It shows why allowing just the survivor list of the other physical supplier would miss a continuing possibility.

## Cost of the alternatives

At each actual cut before drawing, identify disjoint whole $H_3,H_4$ lists available as external partners in the same complete menu as the followed list and the untouched six. Use a fixed rule for the description before the pair is seen. Each joint list must have the stated predicate with only the shared total connecting it to the rest. It is disjoint from the followed list and receipt. The drawing rule is unchanged. A hit on $S$ leaves $H_2$ or $H_3$ respectively. A hit on $U$ requires the remaining five and the old $S$ mixed. Thus both can be followed when eligible. The other individual names can still offer an ordinary continuation as before. An $H_2$ used as the partner can offer the surviving five on a $U$ hit, with its other two letters separating.

Let $B_3,B_4,B_5,B_8,B_9$ have the meanings in [the five-state calculation](doubles.md#counting-changes-at-unbounded-ages). In an external hit the upper bound on the sum of continuation prices from the partner is now
$$
 Z=\max\left\{ B_3,B_4,B_5,\
   (B_8+2B_3+2B_5)/3,\ (2B_9+3B_4+3B_5)/5\right\}.
$$

Indeed the external endpoint is uniform over external slots at that cut. Average first over the three and six slots of each nine, or the four and six of each ten, then bound the mixture by the maximum. Also keep the separate $3sB_5/4$ continuation when following $H_2$ itself. Its internal $S,U$ use counts the current reward plus $B_5$ only. A different decomposition chosen *after* seeing the partner could invalidate the average.

The following coefficients bound expected cumulative rewards from each list in units of $(m-4)^p$, with reward $(m_h-4)^p$ per change. For each row the additional numerator of the recurrence is at most $(t-4p)B_r$ with the new continuation values. This suffices since $m[1-(1-4/m)^p]\le4p$ for the two positive powers. The same affine endpoint test as before checks all sizes.

| $p$ | 3 | 4 | 5 | 8 | 9 |
|---:|---:|---:|---:|---:|---:|
| 0 | $3/4$ | $33/100$ | $4/25$ | $27/20$ | $3/5$ |
| 1 | $5/4$ | $13/20$ | $3/8$ | $54/25$ | $9/8$ |
| $3/2$ | 2 | $6/5$ | $4/5$ | $17/5$ | 2 |

Starting the analytic bounds at size 260 and evaluating all earlier sizes gives from the two original fives $\mathbb E\sum_h k_h<0.695$ and $\mathbb E\sum_h 1<0.098$. For fixed future prices the wait plus hit expression is affine in $1/(c-1)$, so the two extreme admissible menu sizes suffice. [Exact script](partner.py), including a check starting the analytic bounds at sizes 264 and 516. No histories are truncated.

## One count for all the alternatives

Use the [same charge for further entries](doubles.md#combining-all-the-entries), now with weights $19/20$ for a sixteen and $19/200$ for a twelve containing its receipt. Other weights are unchanged. Thus $v_6=57/500$, the largest slope to earlier loose counts is $981/5000$ and the extra trigger allowance per safe service is $513/25000$. At each change, the exit price is at most $(9693/12500)k_h+1293/1000$. After summation this adds at most $104007/156250$ to the original sixteen's direct price $936313989/3496000000$.

| Entry | Relative outgoing weight, rounded up |
|---|---:|
| Ten or pair | 0.956764 |
| Outside twelve | 0.985785 |
| Inside twelve | 0.970543 |
| Sixteen | 0.982600 |
| Parity less at most two words | 0.834263 |

The conditional sum over all next entries is strictly below $0.99$ times the current weight. Count all paths as before, with minimum entry weight $19/200$. The count row also excludes infinite continuation entirely through intermediate changes. [Review of the averaging and large excursions](../late/partner.md). This includes every earlier small entry under the stated observations. Preparation of a more complicated other partner can still lead to uncounted ways of continuing.
