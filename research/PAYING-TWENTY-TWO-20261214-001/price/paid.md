# When each ordinary six has already paid once

Take a mixed triple $S$, a mixed five and $n$ stocks each made by doubling two names of a mixed six. There is one total parity. Each stock has four old names $A$ and a mixed new six $U$, with the single additional requirement that $A$ be mixed if $U$ is odd. Here parity always means sum modulo two. The part has $s=10n+8$ names. The [independent construction](../review/doubles.md) supplies the preparation and same-name omission. On it all $30n$ payments from $S$ into those stocks can be genuine direct successors of 35. The estimate using the whole next size alone exceeds the allowance. We can nevertheless include **every** loss on this table, simultaneously with the [other covered kinds](extend.md), at every $n\ge3$.

## Which services need a price?

Every pair avoiding $S$ preserves old meetings. To check this, impose mixing on each residual list of a stock whenever at least three names remain, leaving both old orientations available and the underlying guard satisfied. A cross between two different stocks or one with the five just shortens one list in each. This sufficient section allows every old one- and two-letter flip, with the new six fitting the total. The same works inside a stock for an old letter against a new one or a double in $U$, and within the five. The exceptional double in $A$ leaves only two. For flips within these two or against another stock fix $U$ even. For flips in $U$ or against another stock hold the two opposite. For a flip from one of the two to $U$, one can use the new six even and the paid old pair opposite, which works for either parity of $U$. Fit the one total with another stock or the untouched five. A double inside $S$ preserves the old meetings too by fixing the new receipt even. Only the $3(s-3)$ crosses out of $S$ need rewards. This argument uses one presentation of the full table and covers all its marked choices, including any symmetry.

## What can still change?

Pay from $S$ into one stock. Its opposite pair is silent by the [fixed restored third letter](../arms/five.md). In the other part the new receipt $W$ fits the total. All other predicates outside the nine remaining stock names are still necessary on omission. The affected list is one of these two forms.

* On paying into $A$, $U$ remains mixed and its odd parity requires the remaining three $A$ letters mixed.
* On paying into $U$, the two old orientations require separate mixed groups of four and five.

As long as $W$ is untouched, any such list with all single and double flips available stays together with $W$. A service avoiding it cannot restore a refusal by omitting this issuer. The proof uses the same two-letter witness as for [one shortened group](../arms/five.md#arbitrary-work-while-the-list-is-still-mixed). The exterior flip is necessary on omission. The list can supply any required portion of the flip, and $W$ fits the total.

A single use against another list, avoiding $W$, requires both values of the paid letter at the same remaining setting. In the first case, paying $U$ leaves separate mixing on three and five. Paying $A$ leaves a conditional mixing test on **two**. Every old flip remains possible. For a change on one of those two together with one $U$ letter, put the two opposite in the word with $U$ odd, keeping the other five $U$ letters mixed. For changes confined to the two, keep $U$ even. For changes confined to $U$, keep the two opposite. This proves that even this single use has no immediate reward. In the second case the first single leaves either three and five or four and four, separately mixed. From four and four another single is still free of any reward. In all cases the other shortened predicate and new mixing are necessary on omission. A double in the affected list is allowed both a new reward and a continuing bill.

## Pay the competition at every cut

Let $m$ be the current size of the part with $W$. Use $C/\rho$ as unit and the following opening allowances, **before** the final division by $\rho$.

| Affected group | $r$ | $a$ | $d$ | Charge $a(m-8)+d$ until |
|---|---:|---:|---:|---|
| Conditional three and six | 9 | $9/13$ | 3 | First use |
| Separate four and five | 9 | $22/39$ | 4 | On hitting the five alone move to the next row |
| Separate four and four | 8 | $2/3$ | $11/5$ | First use |

At any ending single return to the ordinary continuation, at most $m-4$ units. A double costs at most $2(m-4)$ including the reward. In fact every opening price is at most $C(m-4)/\rho$ by the ordinary allowance. Multiplying by the common denominator $m-1$, the expiry rate is $k=12m-42$, the internal rate is $v=r(r-1)$, and each affected name has safe outside rate $u=2(m-6-r)$. No other action increases $m$ by more than four or adds a reward. Put $t=5$ on the second row and zero otherwise. With $a'=2/3,d'=11/5$, the drift times this denominator is bounded above by
$$
 4a[m(m-1)-k]-k[a(m-8)+d]
 +u\{(r-t)[(1-a)(m-4)-d]+t[(a'-a)(m-4)+d'-d]\}
 +v[(2-a)(m-4)-d].
$$
The three expressions in order are negative from the respective smallest even $m$, namely 16, 16 and 14. They are linear after cancellation. [Exact arithmetic](algebra.py)

At issue $m=s+2$. The mixed five outside the stocks can be charged at the full ordinary rate. Using the three rows, all rewards sum to at most
$$
 \frac C{\rho^2}\left(30n\left[\frac8{13}(s-6)+\frac{18}5\right]+15\rho(s-4)\right) < 4C P(s).
$$
Indeed after multiplying the slack by $\rho^2/C$ and setting $j=n-3$ its coefficients are $974013/65000,2457939/26000,651888639/3250000$ in descending powers. This pays for every earlier protected placement as well as all exterior comparisons. There is no extra factor for the number of earlier explanations.
